"""Offline tests for the read-only/cleanup RunPod qualification helper."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('runpod_check.py')
SECRET = 'offline-secret-91f2'

FAKE_API = '''\
import json, logging, os, sys
from pathlib import Path
state_path = Path(os.environ['STATE'])
def state(): return json.loads(state_path.read_text())
def save(value): state_path.write_text(json.dumps(value))
def list_pods(key):
    assert key == os.environ['RUNPOD_API_KEY']
    assert key not in ' '.join(sys.argv)
    logging.getLogger('fake-provider').error('provider diagnostic ' + key)
    value = state(); value['calls'].append(['census']); save(value)
    if value.get('error'):
        raise RuntimeError('provider diagnostic ' + key)
    return [p if isinstance(p, dict) else {'id': p} for p in value['pods']]
def terminate_pod(pod_id, key):
    assert key == os.environ['RUNPOD_API_KEY']
    assert key not in ' '.join(sys.argv)
    value = state(); value['calls'].append(['terminate', pod_id])
    if not value.get('terminate_timeout') and not value.get('retain_target'):
        if pod_id in value['pods']: value['pods'].remove(pod_id)
    save(value)
    if value.get('cleanup_pending'):
        raise RuntimeError('cleanup_pending after polling ' + key)
    if value.get('terminate_timeout'):
        raise TimeoutError('provider diagnostic ' + key)
'''


class RunpodCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        package = self.root / 'runpod_lifecycle'
        package.mkdir()
        (package / '__init__.py').write_text('')
        (package / 'api.py').write_text(FAKE_API)
        self.state = self.root / 'state.json'
        self.env = dict(os.environ, PYTHONPATH=str(self.root), STATE=str(self.state),
                        RUNPOD_API_KEY=SECRET, PYTHONDONTWRITEBYTECODE='1')

    def invoke(self, *args, with_key=True):
        env = self.env.copy()
        if not with_key:
            env['RUNPOD_API_KEY'] = ''
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                                env=env, capture_output=True, text=True)
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        return result

    def write_state(self, pods=(), **extra):
        self.state.write_text(json.dumps(dict(pods=list(pods), calls=[], **extra)))

    def invoke_receipt(self, source, destination, *, attested=True, **kwargs):
        flag = ('--owner-attests-same-credential',) if attested else ()
        return self.invoke('receipt', '--input-dir', str(source),
                           '--output-dir', str(destination), *flag, **kwargs)

    def test_reviewed_agent_serializer_contract(self):
        agent = SCRIPT.resolve().parents[3] / 'astrid-agent'
        if not agent.exists():
            reason = 'Agent serializer check skipped: sibling astrid-agent checkout unavailable'
            print(reason, file=sys.stderr)
            self.skipTest(reason)
        code = ("from pathlib import Path; from astrid.core.generation.backends.base import GenerationResult; "
                "import json; print(json.dumps(GenerationResult(task_id='task-1', image_paths=[Path('image.png')]).to_dict()))")
        env = self.env.copy()
        env['PYTHONPATH'] = str(agent)
        result = subprocess.run([sys.executable, '-c', code], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertIsNone(payload['error'])
        self.assertEqual(payload['task_id'], 'task-1')
        self.assertEqual(payload['image_paths'], ['image.png'])
        self.assertNotIn('ok', payload)

    def test_default_commands_are_dry_run(self):
        for args in (('census',), ('absent', 'pod-1'), ('terminate', 'pod-1', '--yes')):
            with self.subTest(args=args):
                self.write_state(pods=['pod-1'])
                result = self.invoke(*args)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_go_census_redacts_provider_logs_and_warns_partial(self):
        (self.root / 'sitecustomize.py').write_text("import logging, os\nlogging.basicConfig(filename=os.environ['LOGFILE'], level=logging.DEBUG)\n")
        self.env['LOGFILE'] = str(self.root / 'provider.log')
        self.write_state(pods=[{'id': 'pod-1', 'name': 'qualification',
                               'desiredStatus': 'RUNNING', 'costPerHr': 0.74,
                               'env': {'RUNPOD_API_KEY': SECRET}}])
        result = self.invoke('census', '--go')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('partial', (result.stdout + result.stderr).lower())
        self.assertEqual([{'id': 'pod-1', 'name': 'qualification',
                           'desiredStatus': 'RUNNING', 'costPerHr': 0.74}],
                         json.loads(result.stdout)['pods'])
        self.assertEqual([['census']], json.loads(self.state.read_text())['calls'])
        self.write_state(error=True)
        failed = self.invoke('census', '--go')
        self.assertEqual(2, failed.returncode)
        self.assertIn('LIFECYCLE_ERROR', failed.stderr)
        self.assertNotIn(SECRET, (self.root / 'provider.log').read_text())

    def test_absent_requires_valid_id_and_proves_absence(self):
        self.write_state(pods=['pod-1'])
        result = self.invoke('absent', 'pod-2', '--go')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual([['census']], json.loads(self.state.read_text())['calls'])
        for bad_id in ('', '../pod', 'id with spaces', 'x' * 129):
            with self.subTest(bad_id=bad_id):
                result = self.invoke('absent', bad_id, '--go')
                self.assertNotEqual(0, result.returncode)

    def test_terminate_requires_explicit_confirmation_and_valid_id(self):
        self.write_state(pods=['pod-1'])
        result = self.invoke('terminate', 'pod-1', '--go')
        self.assertNotEqual(0, result.returncode)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])
        result = self.invoke('terminate', '../pod', '--go', '--yes')
        self.assertNotEqual(0, result.returncode)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])
        result = self.invoke('terminate', 'pod-1', '--go', '--yes')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual([['terminate', 'pod-1'], ['census']], json.loads(self.state.read_text())['calls'])

    def test_terminate_rejects_abbreviated_destructive_flags(self):
        for flags in (('--g', '--yes'), ('--go', '--y'), ('--go', '--ye'), ('--g', '--y')):
            with self.subTest(flags=flags):
                self.write_state(pods=['pod-1'])
                result = self.invoke('terminate', 'pod-1', *flags)
                self.assertEqual(2, result.returncode)
                self.assertEqual({'pods': ['pod-1'], 'calls': []},
                                 json.loads(self.state.read_text()))

    def test_terminate_reports_target_still_present_and_leaves_foreign_id(self):
        self.write_state(pods=['pod-foreign', 'pod-1'], retain_target=True)
        result = self.invoke('terminate', 'pod-1', '--go', '--yes')
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertEqual('PRESENT', json.loads(result.stdout)['status'])
        state = json.loads(self.state.read_text())
        self.assertEqual(['pod-foreign', 'pod-1'], state['pods'])
        self.assertEqual([['terminate', 'pod-1'], ['census']], state['calls'])

    def test_terminate_timeout_keeps_cleanup_uncertain(self):
        self.write_state(pods=['pod-foreign', 'pod-1'], terminate_timeout=True)
        result = self.invoke('terminate', 'pod-1', '--go', '--yes')
        self.assertEqual(2, result.returncode)
        self.assertIn('LIFECYCLE_ERROR', result.stderr)
        self.assertEqual('', result.stdout)
        state = json.loads(self.state.read_text())
        self.assertEqual(['pod-foreign', 'pod-1'], state['pods'])
        self.assertEqual([['terminate', 'pod-1']], state['calls'])

    def test_terminate_cleanup_pending_after_poll_keeps_attempt_unresolved(self):
        self.write_state(pods=['pod-10', 'pod-1'], retain_target=True, cleanup_pending=True)
        result = self.invoke('terminate', 'pod-1', '--go', '--yes')
        self.assertEqual(2, result.returncode)
        self.assertEqual('', result.stdout)
        self.assertIn('LIFECYCLE_ERROR', result.stderr)
        state = json.loads(self.state.read_text())
        self.assertEqual(['pod-10', 'pod-1'], state['pods'])
        self.assertEqual([['terminate', 'pod-1']], state['calls'])

    def test_capture_first_evidence_excludes_both_credentials(self):
        host_key = 'distinct-host-secret-48ab'
        cases = [
            ('setup', {'preferences': {'credential_ref': host_key},
                       'runtime_user_app_state': {'data_root': '/runtime', 'realm': 'realm-1'}},
             ('--expect-data-root', '/runtime', '--expect-realm', 'realm-1')),
            ('claim', {'ok': False, 'unknown': True, 'error': host_key + ' ' + SECRET,
                       'policy': {'preferences': {'credential_ref': host_key}}}, ()),
        ]
        for kind, payload, extra in cases:
            path = self.root / (kind + '.json')
            result = subprocess.run([sys.executable, str(SCRIPT), 'capture', kind,
                                     '--output', str(path), *extra],
                                    input=json.dumps(payload), text=True, capture_output=True, env=self.env)
            self.assertEqual(0, result.returncode)
            saved = path.read_text()
            for text in (saved, result.stdout, result.stderr):
                self.assertNotIn(SECRET, text)
                self.assertNotIn(host_key, text)
            self.assertEqual('FREE_TEXT_OMITTED', json.loads(saved)['diagnostic'])
        self.assertTrue(json.loads((self.root / 'setup.json').read_text())['realm_matches'])
        self.assertTrue(json.loads((self.root / 'claim.json').read_text())['unknown'])
        bad = self.root / 'bad.json'
        result = subprocess.run([sys.executable, str(SCRIPT), 'capture', 'claim', '--output', str(bad)],
                                input='failure ' + SECRET + ' ' + host_key,
                                text=True, capture_output=True, env=self.env)
        self.assertEqual(2, result.returncode)
        self.assertNotIn(SECRET, bad.read_text() + result.stdout + result.stderr)
        self.assertNotIn(host_key, bad.read_text() + result.stdout + result.stderr)

    def test_go_without_key_never_calls_provider(self):
        self.write_state(pods=[])
        result = self.invoke('census', '--go', with_key=False)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_receipt_filters_redacts_and_requires_new_output_directory(self):
        input_dir = self.root / 'inputs'
        input_dir.mkdir()
        fixed = ('metadata.json', 'claim.json', 'generation.json', 'release.json',
                 'census-before.json', 'census-after-1.json')
        for name in fixed:
            (input_dir / name).write_text(json.dumps({'status': 'ok', 'message': 'safe'}))
        for name in ('census-before.json', 'census-after-1.json'):
            (input_dir / name).write_text(json.dumps({'pods': []}))
        (input_dir / 'metadata.json').write_text(json.dumps({'notes': 'key=' + SECRET}))
        # Unknown files and free-form secret fields must never enter the receipt.
        (input_dir / 'unlisted.json').write_text(json.dumps({'leak': SECRET}))
        (input_dir / 'generation.json').write_text(json.dumps({'task_id': 'task-1', 'logs': SECRET,
                                                                'image_paths': ['/tmp/result.png']}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(input_dir, output)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(output.is_dir())
        rendered = '\n'.join(p.read_text() for p in output.rglob('*') if p.is_file())
        self.assertNotIn(SECRET, rendered)
        self.assertNotIn('unlisted', rendered)
        self.assertIn('/tmp/result.png', rendered)
        existing = self.invoke_receipt(input_dir, output)
        self.assertNotEqual(0, existing.returncode)
        self.assertNotIn(SECRET, existing.stdout + existing.stderr)

    def test_receipt_preserves_claim_limits_and_blocked_generation(self):
        source = self.root / 'evidence'
        source.mkdir()
        policy = {'max_usd': 1, 'max_hourly_usd': 1, 'retention_seconds': 1800,
                  'capacity_timeout_seconds': None, 'wait_for_capacity': False,
                  'deadline': '2026-11-30T18:00:00Z'}
        (source / 'claim.json').write_text(json.dumps({
            'ok': True,
            'machine': {'id': 'pod-1', 'state': 'idle', 'lease': 'lease-1'},
            'policy': {**policy, 'preferences': {'credential_ref': SECRET}},
        }))
        issue = {'code': 'generation_route_unqualified', 'severity': 'error',
                 'message': 'Generation route is unavailable'}
        (source / 'generation.json').write_text(json.dumps({
            'status': 'blocked', 'task_id': 'task-1',
            'entry': {'id': 'z-image'}, 'target': None, 'fixes': [],
            'issues': [{**issue, 'details': {'private': SECRET}}],
        }))
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output)
        self.assertEqual(0, result.returncode, result.stderr)
        rendered = (output / 'receipt.json').read_text()
        payload = json.loads(rendered)
        self.assertEqual(policy, payload['claim']['policy'])
        self.assertEqual('pod-1', payload['claim']['machine']['id'])
        self.assertEqual('idle', payload['claim']['machine']['state'])
        self.assertEqual('blocked', payload['generation']['status'])
        self.assertEqual('task-1', payload['generation']['task_id'])
        self.assertEqual([issue], payload['generation']['issues'])
        self.assertEqual('recorded', payload['steps']['claim'])
        self.assertEqual('recorded', payload['steps']['generation'])
        self.assertNotIn(SECRET, rendered)
        self.assertNotIn('credential_ref', rendered)

    def test_receipt_reports_partial_evidence_and_preserves_originals(self):
        source = self.root / 'evidence'
        source.mkdir()
        originals = {'claim.json': b'', 'generation.json': b'{"status": "blo',
                     'release.json': b'[]', 'census-before.json': b'{"pods":[]}',
                     'census-after-1.json': b'{"pods":[{}]}'}
        for name, content in originals.items():
            (source / name).write_bytes(content)
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output)
        self.assertEqual(0, result.returncode, result.stderr)
        payload = json.loads((output / 'receipt.json').read_text())
        self.assertEqual({'metadata': 'missing', 'claim': 'empty',
                          'generation': 'invalid', 'release': 'invalid',
                          'census_before': 'recorded', 'census_after_1': 'invalid',
                          'census_after_2': 'missing'},
                         payload['steps'])
        self.assertEqual([], payload['census_before'])
        for step in ('metadata', 'claim', 'generation', 'release', 'census_after_1', 'census_after_2'):
            self.assertNotIn(step, payload)
        self.assertEqual(originals, {path.name: path.read_bytes() for path in source.iterdir()})

    def test_receipt_retains_both_census_observations_and_final_name(self):
        source = self.root / 'evidence'
        source.mkdir()
        (source / 'metadata.json').write_text(json.dumps({'final_census': 'census-after-2.json'}))
        (source / 'census-after-1.json').write_text(json.dumps({'pods': [{'id': 'pod-1'}]}))
        (source / 'census-after-2.json').write_text(json.dumps({'pods': []}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output)
        self.assertEqual(0, result.returncode, result.stderr)
        payload = json.loads((output / 'receipt.json').read_text())
        self.assertEqual([{'id': 'pod-1'}], payload['census_after_1'])
        self.assertEqual([], payload['census_after_2'])
        self.assertEqual('census-after-2.json', payload['metadata']['final_census'])
        restricted = self.root / 'restricted'
        result = self.invoke_receipt(source, restricted, attested=False)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual('census-after-2.json', json.loads((restricted / 'receipt.json').read_text())['final_census'])

    def test_receipt_rejects_missing_input_directory(self):
        output = self.root / 'receipt'
        result = self.invoke_receipt(self.root / 'missing', output)
        self.assertEqual(2, result.returncode)
        self.assertIn('RECEIPT_ERROR', result.stderr)
        self.assertFalse(output.exists())

    def test_two_credentials_without_same_credential_attestation_are_restricted(self):
        source = self.root / 'evidence'
        source.mkdir()
        host_key = 'distinct-host-secret-48ab'
        (source / 'claim.json').write_text(json.dumps({
            'ok': False, 'error': 'failure ' + host_key + ' ' + SECRET}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output, attested=False)
        self.assertEqual(0, result.returncode, result.stderr)
        for name in ('receipt.json', 'receipt.md'):
            rendered = (output / name).read_text()
            self.assertNotIn(SECRET, rendered)
            self.assertNotIn(host_key, rendered)
        payload = json.loads((output / 'receipt.json').read_text())
        self.assertEqual('restricted', payload['redaction_context'])
        self.assertEqual(False, payload['claim']['ok'])

    def test_restricted_handoff_distinguishes_open_and_closed(self):
        source = self.root / 'handoff-input'
        source.mkdir()
        host_key = 'distinct-host-secret-48ab'
        (source / 'claim.json').write_text(json.dumps({'ok': False, 'error': SECRET + host_key}))
        outputs = []
        for disposition in ('OPEN', 'CLOSED', 'invalid', None):
            (source / 'metadata.json').write_text(json.dumps({
                'disposition': disposition, 'owner_ref': 'owner-12',
                'next_check_utc': '2026-11-30T18:00:00Z', 'notes': SECRET + host_key}))
            dest = self.root / ('handoff-' + str(disposition))
            self.assertEqual(0, self.invoke_receipt(source, dest, attested=False).returncode)
            for name in ('receipt.json', 'receipt.md'):
                rendered = (dest / name).read_text()
                self.assertNotIn(SECRET, rendered)
                self.assertNotIn(host_key, rendered)
            outputs.append(json.loads((dest / 'receipt.json').read_text())['handoff'])
        self.assertEqual(['OPEN', 'CLOSED', 'OPEN', 'OPEN'], [o['disposition'] for o in outputs])
        self.assertEqual('owner-12', outputs[0]['owner_ref'])
        self.assertEqual('2026-11-30T18:00:00Z', outputs[0]['next_check_utc'])
        self.assertNotEqual((self.root / 'handoff-OPEN' / 'receipt.md').read_text(),
                            (self.root / 'handoff-CLOSED' / 'receipt.md').read_text())

    def test_receipt_without_redaction_context_drops_unlabeled_secret(self):
        source = self.root / 'evidence'
        source.mkdir()
        (source / 'metadata.json').write_text(json.dumps({'notes': SECRET}))
        (source / 'generation.json').write_text(json.dumps(
            {'error': None, 'task_id': SECRET, 'image_paths': ['/tmp/' + SECRET + '.png']}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output, with_key=False)
        self.assertEqual(0, result.returncode, result.stderr)
        for name in ('receipt.json', 'receipt.md'):
            self.assertNotIn(SECRET, (output / name).read_text())
        payload = json.loads((output / 'receipt.json').read_text())
        self.assertEqual('restricted', payload['redaction_context'])
        self.assertEqual('recorded', payload['steps']['generation'])


if __name__ == '__main__':
    unittest.main()
