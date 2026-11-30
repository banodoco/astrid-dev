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
    return [{'id': p} for p in value['pods']]
def terminate_pod(pod_id, key):
    assert key == os.environ['RUNPOD_API_KEY']
    value = state(); value['calls'].append(['terminate', pod_id])
    if pod_id in value['pods']: value['pods'].remove(pod_id)
    save(value)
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
            env.pop('RUNPOD_API_KEY', None)
        result = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                                env=env, capture_output=True, text=True)
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        return result

    def write_state(self, pods=(), **extra):
        self.state.write_text(json.dumps(dict(pods=list(pods), calls=[], **extra)))

    def test_reviewed_agent_serializer_contract(self):
        agent = SCRIPT.resolve().parents[3] / 'astrid-agent'
        if not agent.exists():
            self.skipTest('Agent checkout unavailable')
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
        self.write_state(pods=['pod-1'])
        result = self.invoke('census', '--go')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('partial', (result.stdout + result.stderr).lower())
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

    def test_go_without_key_never_calls_provider(self):
        self.write_state(pods=[])
        result = self.invoke('census', '--go', with_key=False)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_receipt_filters_redacts_and_requires_new_output_directory(self):
        input_dir = self.root / 'inputs'
        input_dir.mkdir()
        fixed = ('metadata.json', 'claim.json', 'generation.json', 'release.json',
                 'census-before.json', 'census-after.json')
        for name in fixed:
            (input_dir / name).write_text(json.dumps({'status': 'ok', 'message': 'safe'}))
        for name in ('census-before.json', 'census-after.json'):
            (input_dir / name).write_text(json.dumps({'pods': []}))
        (input_dir / 'metadata.json').write_text(json.dumps({'notes': 'key=' + SECRET}))
        # Unknown files and free-form secret fields must never enter the receipt.
        (input_dir / 'unlisted.json').write_text(json.dumps({'leak': SECRET}))
        (input_dir / 'generation.json').write_text(json.dumps({'task_id': 'task-1', 'logs': SECRET,
                                                                'image_paths': ['/tmp/result.png']}))
        output = self.root / 'receipt'
        result = self.invoke('receipt', '--input-dir', str(input_dir), '--output-dir', str(output))
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(output.is_dir())
        rendered = '\n'.join(p.read_text() for p in output.rglob('*') if p.is_file())
        self.assertNotIn(SECRET, rendered)
        self.assertNotIn('unlisted', rendered)
        self.assertIn('/tmp/result.png', rendered)
        existing = self.invoke('receipt', '--input-dir', str(input_dir), '--output-dir', str(output))
        self.assertNotEqual(0, existing.returncode)
        self.assertNotIn(SECRET, existing.stdout + existing.stderr)


if __name__ == '__main__':
    unittest.main()
