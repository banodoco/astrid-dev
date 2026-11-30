"""Offline qualification wrapper tests. All provider and Agent calls are fakes."""
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('generate_runpod.py')
SECRET = 'secret-for-offline-test-923'

FAKE_API = '''\
import json, os
from pathlib import Path
p = Path(os.environ['STATE'])
def read(): return json.loads(p.read_text())
def write(s): p.write_text(json.dumps(s))
def list_pods(key):
    assert key == os.environ['RUNPOD_API_KEY']
    s = read(); s['calls'].append(['census']); write(s)
    if s.get('census_fail') and len([x for x in s['calls'] if x[0]=='census']) > 2: raise RuntimeError('census failed ' + key)
    return [{'id': x} for x in s['pods']]
def terminate_pod(pod_id, key):
    assert key == os.environ['RUNPOD_API_KEY']
    s=read(); s['calls'].append(['terminate', pod_id]);
    if pod_id in s['pods']: s['pods'].remove(pod_id)
    write(s)
'''
FAKE_ASTRID = '''\
#!/usr/bin/python3
import json, os, sys
from pathlib import Path
p=Path(os.environ['STATE']); s=json.loads(p.read_text()); args=sys.argv[1:]
s['calls'].append(['astrid']+args)
case=s['case']; command=args[:2]
if command == ['machines', 'claim']:
    if case in ('claim_fail', 'uncertain'):
        if case == 'uncertain': s['pods'].append('unknown-pod')
        result={'ok':False, 'unknown':case == 'uncertain', 'error':'failure '+os.environ['RUNPOD_API_KEY']}; rc=1
    else:
        s['pods'].append('owned-pod');
        if case == 'wrong_account': s['pods'].remove('owned-pod')
        result={'ok':True,'machine':{'id':'owned-pod','cost_usd':0.2, 'state':'live'},'policy':{}}; rc=0
elif command == ['generate', 'image']:
    Path('image.png').write_bytes(b'' if case == 'empty_image' else b'image-data')
    from astrid.core.generation.backends.base import GenerationResult
    result=GenerationResult(task_id='job-1', image_paths=[Path('image.png')], logs=[{'message':os.environ['RUNPOD_API_KEY']}]).to_dict()
    rc=0 if case != 'generate_fail' else 1
elif command == ['machines', 'release']:
    if case not in ('fallback', 'wrong_account'): s['pods'].remove('owned-pod')
    result={'ok':True, 'machine':{'id':'owned-pod','cost_usd':0.4,'state':'ended'}}; rc=0
else: raise Exception('unexpected command')
p.write_text(json.dumps(s)); print(json.dumps(result)); sys.exit(rc)
'''


class WrapperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'runpod_lifecycle').mkdir()
        (self.root / 'runpod_lifecycle' / '__init__.py').write_text('')
        (self.root / 'runpod_lifecycle' / 'api.py').write_text(FAKE_API)
        (self.root / 'astrid').write_text(FAKE_ASTRID)
        (self.root / 'astrid').chmod(0o755)
        # Exercise the unfinished logic only in an isolated subprocess using fakes.
        # Production CLI remains held until the remaining blockers are fixed.
        self.test_script = self.root / 'offline_wrapper.py'
        source = SCRIPT.read_text()
        hold = "    # SAFETY HOLD: remove only after all R16-Q-27 blockers are resolved.\n    print('Refused: R16-Q-27 safety hold; paid execution is disabled.', file=sys.stderr)\n    return 2\n\n"
        self.assertEqual(1, source.count(hold))
        self.test_script.write_text(source.replace(hold, ''))
        self.state = self.root / 'state.json'
        self.env = dict(os.environ, PATH=str(self.root) + os.pathsep + os.environ['PATH'], PYTHONPATH=str(self.root) + os.pathsep + '/home/user/codex/q23/astrid-agent', STATE=str(self.state), RUNPOD_API_KEY=SECRET, PYTHONDONTWRITEBYTECODE='1')

    def run_case(self, case, argv, pods=(), key=True, **extra):
        shutil.rmtree(self.root / 'generate-receipt', ignore_errors=True)
        self.state.write_text(json.dumps(dict(case=case, pods=list(pods), calls=[], **extra)))
        env = self.env.copy()
        if not key: env.pop('RUNPOD_API_KEY')
        result = subprocess.run([sys.executable, str(self.test_script), *argv], cwd=self.root, env=env, capture_output=True, text=True)
        state = json.loads(self.state.read_text())
        self.assertNotIn(SECRET, result.stdout + result.stderr)
        self.assertNotIn(SECRET, json.dumps(state))
        for file in self.root.rglob('*'):
            if file.is_file(): self.assertNotIn(SECRET, file.read_text())
        return result, state

    def test_production_paid_path_is_held(self):
        self.state.write_text(json.dumps(dict(case='success', pods=[], calls=[])))
        result = subprocess.run([sys.executable, str(SCRIPT), '--go', '--budget-usd', '3'], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertEqual(2, result.returncode)
        self.assertIn('safety hold', result.stderr)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_dry_run_and_refusals(self):
        for argv, key, expected in [([], True, 0), (['--dry-run'], True, 0), (['--go'], False, 2), (['--go'], True, 2), (['--go', '--budget-usd', '2'], True, 2)]:
            with self.subTest(argv=argv, key=key):
                result, state = self.run_case('success', argv, key=key)
                self.assertEqual(expected, result.returncode, result.stderr)
                self.assertEqual([], state['calls'])

    def test_foreign_pod_refuses(self):
        result, state = self.run_case('success', ['--go', '--budget-usd', '3'], pods=['foreign'])
        self.assertEqual(2, result.returncode)
        self.assertEqual([['census']], state['calls'])
        self.assertEqual(['foreign'], state['pods'])

    def test_scenarios(self):
        for case, exit_code, actions, remaining in [
            ('success', 0, ['census', 'astrid', 'census', 'astrid', 'astrid', 'terminate', 'census'], []),
            ('claim_fail', 1, ['census', 'astrid', 'census'], []),
            ('generate_fail', 1, ['census', 'astrid', 'census', 'astrid', 'astrid', 'terminate', 'census'], []),
            ('fallback', 0, ['census', 'astrid', 'census', 'astrid', 'astrid', 'terminate', 'census'], []),
            ('uncertain', 1, ['census', 'astrid', 'census'], ['unknown-pod']),
            ('wrong_account', 1, ['census', 'astrid', 'census', 'census'], []),
            ('empty_image', 1, ['census', 'astrid', 'census', 'astrid', 'astrid', 'terminate', 'census'], []),
        ]:
            with self.subTest(case=case):
                result, state = self.run_case(case, ['--go', '--budget-usd', '3'])
                self.assertEqual(exit_code, result.returncode, result.stdout + result.stderr)
                self.assertEqual(actions, [x[0] for x in state['calls']])
                self.assertEqual(remaining, state['pods'])
                self.assertEqual(1, sum(x[:3] == ['astrid', 'machines', 'claim'] for x in state['calls']))
                if case == 'fallback': self.assertIn(['terminate', 'owned-pod'], state['calls'])
                receipt = json.loads((self.root / 'generate-receipt/receipt.json').read_text())
                self.assertTrue((self.root / 'generate-receipt/receipt.md').exists())
                if case == 'uncertain': self.assertIn('Uncertain', receipt['custody'])

    def test_existing_receipt_is_preserved(self):
        folder = self.root / 'generate-receipt'
        folder.mkdir()
        original = folder / 'receipt.json'
        original.write_text('prior evidence')
        self.state.write_text(json.dumps(dict(case='success', pods=[], calls=[])))
        result = subprocess.run([sys.executable, str(self.test_script), '--go', '--budget-usd', '3'], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertEqual(2, result.returncode)
        self.assertEqual('prior evidence', original.read_text())
        self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_census_failure_is_not_success(self):
        result, state = self.run_case('success', ['--go', '--budget-usd', '3'], census_fail=True)
        self.assertEqual(1, result.returncode)
        self.assertEqual([], state['pods'])
        self.assertEqual('Uncertain: final census failed', json.loads((self.root / 'generate-receipt/receipt.json').read_text())['custody'])


if __name__ == '__main__': unittest.main()
