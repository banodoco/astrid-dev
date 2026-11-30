"""Offline tests for the read-only/cleanup RunPod qualification helper."""
import json
import hashlib
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('runpod_check.py')
SECRET = 'offline-secret-91f2'
# Receipt fixtures use a runtime-built canary so they exercise redaction without
# persisting the credential-shaped value supplied to the provider subprocesses.
CANARY_A = ''.join(('fixture', '-', 'private-value'))
CANARY_B = ''.join(('host', '-', 'fixture-value'))
HOST_KEY = 'rpa_' + 'H' * 32
HELPER_KEY = 'rpa_' + 'K' * 32
LEASE_ID = 'b' * 32
TASK_ID = '05ce5f2f02b2402e88896985077c9cc6'
PROJECT_ID = 'c' * 32
PROVIDER_ENV = ('runpod_api_base_url', 'runpod_endpoint_base_url', 'http_proxy', 'https_proxy',
                'all_proxy', 'no_proxy', 'requests_ca_bundle', 'curl_ca_bundle', 'ssl_cert_file',
                'ssl_cert_dir', 'node_extra_ca_certs', 'sslkeylogfile')
PLATFORM_CA = '/root/.ccr/ca-bundle.crt'
PLATFORM_PROXY = 'http://127.0.0.1:3128'
PLATFORM_TRANSPORT = dict(QUALIFIER_APPROVED_ROUTE=PLATFORM_PROXY, HTTPS_PROXY=PLATFORM_PROXY, NO_PROXY='localhost,127.0.0.1', SSL_CERT_FILE=PLATFORM_CA,
                          REQUESTS_CA_BUNDLE=PLATFORM_CA, NODE_EXTRA_CA_CERTS=PLATFORM_CA)

FAKE_AGENT_HOST = '''\
from contextlib import nullcontext
import os
from pathlib import Path
import socket
import sys
from types import SimpleNamespace

def reject_network(*args, **kwargs):
    raise AssertionError("qualification test attempted network access")

socket.socket.connect = reject_network
socket.socket.connect_ex = reject_network
host_key = os.environ["FAKE_HOST_KEY"]
helper_key = os.environ["RUNPOD_API_KEY"]
lease_id = os.environ["FAKE_LEASE_ID"]

def projects(argv):
    from astrid.core.cli.domain_product import run_product_family
    from astrid.sdk.contracts import DomainResult

    def current():
        return DomainResult.success({
            "project": {"project_id": os.environ["FAKE_PROJECT_ID"], "slug": "fixture", "name": host_key},
            "selection": {"ref": "fixture", "scope": "workspace"},
        })

    return run_product_family("projects", argv, client=SimpleNamespace(projects=SimpleNamespace(current=current)))

def machines(argv):
    from astrid.core import machines_cli
    from astrid.core.execution import machine_run

    capability = "runpod.release"
    row = {"id": "pod-1", "lease": lease_id, "kind": "runpod", "live": True,
           "state": "idle", "hourly_usd": 0.75, "release_at": 1800000600.0,
           "release_capability_id": capability}
    ended = {"id": "old-pod", "lease": lease_id, "live": False, "state": "ended",
             "release_reason": host_key + " " + helper_key}
    machines_cli._leases = lambda: [ended, row] if os.environ.get("FAKE_LIVE") or argv[0:1] in (["release"], ["claim"]) else [ended]
    machines_cli._assert_release_storage_reserve = lambda: None

    def describe(**kwargs):
        return {"waiting_policy": {"preferences": {
            "provider_account_ref": "account-a", "gpu_types": ["NVIDIA GeForce RTX 4090"],
            "image": "worker@sha256:" + "a" * 64, "credential_ref": "env:RUNPOD_FIXTURE",
            "volume": {"id": "volume-a", "name": "fixture", "size_gb": 1,
                       "mount_path": "/workspace"},
            "idle_timeout_seconds": 1800, "budget_cap_usd": 1,
        }}}

    def claim(**kwargs):
        consent = kwargs["consent"]
        assert consent.max_usd == 1 and consent.max_hourly_usd == 1
        assert consent.idle_seconds == 1800 and not consent.wait_for_capacity
        return SimpleNamespace(ok=True, raw_result={"result": {
            "payload": {"target_operation": {"pod_id": row["id"]}},
        }})

    def release_direct(machine_id, operation_id):
        assert (machine_id, operation_id) == (row["id"], lease_id)
        row.update(state="ended", live=False, release_at=None)
        return Path("/receipts") / host_key

    machine_run.resolve_machine = lambda kind: SimpleNamespace(
        release_after_storage_refusal=release_direct)
    refused = SimpleNamespace(ok=False, capability_id=capability, raw_result={"task": {
        "capability_id": capability, "state": "queued", "waiting_reason": "insufficient_storage",
    }})
    return machines_cli.main(argv, describe=describe, claim=claim, release=lambda: refused)

def generation(argv):
    from astrid.core.generation import cli, defaults, entries, placement, listing, settings
    from astrid.core.generation.backends.base import GenerationResult
    from astrid.sdk import generation as generation_sdk

    def image(**kwargs):
        assert kwargs["entry"] == "z-image"
        assert kwargs["mode"] == "t2i" and kwargs["placement"] == "runpod"
        diagnostic = "provider diagnostic " + host_key + " " + helper_key
        if os.environ.get("FAKE_GENERATION_FAILURE"):
            raise RuntimeError(diagnostic)
        print(diagnostic, file=sys.stderr)
        if kwargs["dry_run"]:
            return {
                "status": "ready",
                "entry": {"id": "z-image", "model": "z-image", "kind": "image", "mode": "t2i",
                          "effective_values": {"prompt": kwargs["prompt"], "private": diagnostic},
                          "rejected_inputs": [], "requirements": {"gpu": "fixture"}},
                "target": {"placement": "runpod", "engine": "comfyui",
                           "state": "pending_host_readiness", "private": diagnostic},
            }
        return GenerationResult(task_id="05ce5f2f02b2402e88896985077c9cc6", image_paths=[Path.cwd() / "image.png"],
                                logs=[{"message": diagnostic}])

    entries._EntryDiscovery = lambda: SimpleNamespace(
        resolve_entry_inputs=lambda selector, values, **kwargs: ({"mode": "t2i", "source": "workflow"}, values),
        find_entry=lambda selector: None)
    placement._runpod_leases = lambda *args: []
    generation_sdk.offline_request_preflight = lambda *args, **kwargs: None
    generation_sdk._require_claimed_machine = lambda *args: None
    cli._open_client = nullcontext
    settings.read_snapshot = lambda client: SimpleNamespace(content={}, label="fixture", source="fixture", version=1)
    defaults.pack_candidates = lambda registry: [defaults.Candidate("pack", "z-image", "image", "t2i", 1)]
    defaults.known_entries = lambda registry: [{"pack": "pack", "entry": "z-image", "kind": "image", "modes": {"t2i"}}]
    ready = os.environ.get("FAKE_DEFAULTS_READY", "1") == "1"
    listing.generation_rows = lambda: [
        {"id": "z-image", "kind": "image", "mode": "t2i", "ready": ready, "reason": "fixture"},
    ]
    def select_target(client):
        if "FAKE_DEFAULTS_READY" not in os.environ:
            raise ValueError(host_key + " " + helper_key)
        return SimpleNamespace(record=None, source="fixture")
    listing.target_selection = select_target
    cli._generate_facade = lambda: SimpleNamespace(image=image, defaults=defaults.listing)
    return cli.main(argv)

group, *args = sys.argv[1:]
raise SystemExit({"projects": projects, "machines": machines, "generate": generation}[group](args))
'''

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

INTERCEPT_PROVIDER_HTTP = '''\
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import platform
import runpy
import socket
import ssl
import sys

def reject_network(*args, **kwargs):
    raise AssertionError("qualification test attempted network access")

socket.socket.connect = reject_network
socket.socket.connect_ex = reject_network

locked_versions = {
    'httpx': '0.28.1',
    'requests': '2.34.2',
    'urllib3': '2.7.0',
    'runpod': '1.10.1' if sys.platform == 'darwin' and platform.machine() == 'x86_64' else '1.12.0',
}
try:
    installed_versions = {name: version(name) for name in locked_versions}
    from runpod_lifecycle import api
    from runpod.api import graphql
    import httpx
    import requests
    import urllib3
except (ModuleNotFoundError, PackageNotFoundError):
    sys.exit(77)
if (installed_versions != locked_versions or httpx.__version__ != locked_versions['httpx']
        or requests.__version__ != locked_versions['requests'] or urllib3.__version__ != locked_versions['urllib3']):
    raise RuntimeError('locked transport versions differ')

create_default_context = ssl.create_default_context

def offline_context(*args, **kwargs):
    # The intercepted HTTPX client still constructs an SSL context. Use the
    # default test host trust store if the platform bundle is unavailable.
    if kwargs.get('cafile') == '/root/.ccr/ca-bundle.crt' and not Path(kwargs['cafile']).is_file():
        del kwargs['cafile']
    return create_default_context(*args, **kwargs)

ssl.create_default_context = offline_context

def record(request):
    with Path(os.environ["STATE"]).open("a") as calls:
        calls.write(request.method + " " + str(request.url) + "\\n")
    if request.headers.get("Authorization") != "Bearer " + os.environ["RUNPOD_API_KEY"]:
        raise RuntimeError("bearer header mismatch")

def send_graphql(self, request, **kwargs):
    record(request)
    response = requests.Response()
    response.status_code = 200
    response._content = json.dumps({"data": {"myself": {"pods": []}}}).encode()
    return response

def send_rest(self, request, **kwargs):
    record(request)
    return httpx.Response(404)

requests.Session.send = send_graphql
httpx.Client.send = send_rest
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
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
        self.env = {name: value for name, value in os.environ.items()
                    if name.lower() not in PROVIDER_ENV and not name.lower().endswith('_proxy')}
        paths = [str(self.root), str(SCRIPT.resolve().parents[3] / 'astrid-agent'), *filter(None, os.environ.get('PYTHONPATH', '').split(os.pathsep))]
        self.env.update(PYTHONPATH=os.pathsep.join(paths), STATE=str(self.state), RUNPOD_API_KEY=SECRET,
                        PYTHONDONTWRITEBYTECODE='1', QUALIFIER_APPROVED_ROUTE='DIRECT',
                        SSL_CERT_FILE=PLATFORM_CA, REQUESTS_CA_BUNDLE=PLATFORM_CA,
                        QUALIFIER_APPROVED_CA_SHA256=hashlib.sha256(Path(PLATFORM_CA).read_bytes()).hexdigest())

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

    def invoke_runbook_pipeline(self, command, *, failure=False, live=False,
                                expected_project=PROJECT_ID, defaults_ready=None):
        agent = SCRIPT.resolve().parents[3] / 'astrid-agent'
        if not agent.is_dir():
            self.skipTest('Agent CLI check skipped: sibling astrid-agent checkout unavailable')
        fixture = self.root / 'bin' / 'fake-astrid'
        fixture.parent.mkdir(exist_ok=True)
        fixture.write_text(f'#!{sys.executable}\n' + FAKE_AGENT_HOST)
        fixture.chmod(0o700)
        requirements = self.root / 'requirements.json'
        requirements.write_text(json.dumps({'gpu': 'fixture'}))
        command = command.replace("'<absolute UTC deadline>'", "'2099-01-01T00:00:00Z'")
        command = command.replace("'<exact machine.id>'", "'pod-1'")
        command = command.replace("'<expected project id>'", f"'{expected_project}'")
        source_paths = [agent]
        lifecycle = agent.parent / 'runpod-lifecycle-pinned' / 'src'
        if lifecycle.is_dir():
            source_paths.append(lifecycle)
        env = {
            'PATH': os.defpath, 'HOME': str(self.root), 'PYTHONDONTWRITEBYTECODE': '1',
            'PYTHONPATH': os.pathsep.join(map(str, source_paths)),
            'ASTRID_BIN': str(fixture), 'ASTRID_PYTHON': sys.executable,
            'EVIDENCE': str(self.root), 'HELPER_SCRIPT': str(SCRIPT.resolve()),
            'EXPECTED_REQUIREMENTS': str(requirements),
            'RUNPOD_API_KEY': HELPER_KEY, 'FAKE_HOST_KEY': HOST_KEY, 'FAKE_LEASE_ID': LEASE_ID,
            'FAKE_PROJECT_ID': PROJECT_ID,
        }
        if failure:
            env['FAKE_GENERATION_FAILURE'] = '1'
        if live:
            env['FAKE_LIVE'] = '1'
        if defaults_ready is not None:
            env['FAKE_DEFAULTS_READY'] = str(int(defaults_ready))
        result = subprocess.run(
            ['bash', '-c', command + '\nprintf "PIPESTATUS %s %s\\n" "${PIPESTATUS[@]}"'],
            cwd=self.root, env=env, capture_output=True, text=True, check=True, timeout=30,
        )
        output, statuses = result.stdout.rsplit('PIPESTATUS ', 1)
        for secret in (HELPER_KEY, HOST_KEY):
            self.assertNotIn(secret, output + result.stderr)
        return output, tuple(map(int, statuses.split()))

    def runbook_command(self, fragment):
        lines = SCRIPT.with_name('generate_runpod.md').read_text().splitlines()
        return next(line.strip() for line in lines
                    if line.lstrip().startswith('"$ASTRID_BIN" ') and fragment in line)

    def read_first_capture(self, filename, output):
        saved = (self.root / filename).read_text()
        for secret in (HELPER_KEY, HOST_KEY):
            self.assertNotIn(secret, saved)
        self.assertEqual(json.loads(output), json.loads(saved))
        return json.loads(saved)

    def test_runbook_pipelines_keep_real_agent_claim_and_release_json(self):
        for kind, expected_state in (('claim', 'idle'), ('release', 'ended')):
            with self.subTest(kind=kind):
                command = self.runbook_command(f'/{kind}.json"')
                output, statuses = self.invoke_runbook_pipeline(command)
                self.assertEqual((0, 0), statuses)
                payload = self.read_first_capture(f'{kind}.json', output)
                self.assertTrue(payload['ok'])
                self.assertEqual('pod-1', payload['machine']['id'])
                self.assertEqual(LEASE_ID, payload['machine']['lease'])
                self.assertEqual(expected_state, payload['machine']['state'])

    def test_runbook_generates_safe_evidence_and_preserves_success_output(self):
        (self.root / 'image.png').write_bytes(b'fake image bytes')
        for preflight in (True, False):
            for failure in (False, True):
                with self.subTest(preflight=preflight, failure=failure):
                    name = 'generation-preflight.json' if preflight else 'generation.json'
                    command = self.runbook_command(f'/{name}"')
                    output, statuses = self.invoke_runbook_pipeline(command, failure=failure)
                    self.assertEqual((2 if failure else 0, 0), statuses)
                    payload = self.read_first_capture(name, output)
                    if failure:
                        self.assertNotIn('image_paths', payload)
                        if preflight:
                            self.assertEqual('blocked', payload['status'])
                        else:
                            self.assertIsNotNone(payload['error'])
                    elif preflight:
                        self.assertEqual('ready', payload['status'])
                        self.assertEqual(dict.fromkeys(
                            ('entry', 'prompt', 'rejected_inputs_empty', 'target', 'requirements_match'), True),
                            payload['checks'])
                        destination = self.root / 'preflight-receipt'
                        receipt_run = self.invoke_receipt(self.root, destination, attested=False)
                        self.assertEqual(0, receipt_run.returncode, receipt_run.stderr)
                        receipt = json.loads((destination / 'receipt.json').read_text())
                        self.assertEqual(payload['checks'], receipt['generation_preflight']['checks'])
                    else:
                        self.assertIsNone(payload['error'])
                        self.assertEqual(TASK_ID, payload['task_id'])
                        self.assertEqual([str(self.root / 'outputs' / TASK_ID / 'image.png')], payload['image_paths'])
                        self.assertEqual(b'fake image bytes', Path(payload['image_paths'][0]).read_bytes())
                    (self.root / name).unlink()

    def test_help_projections_use_real_agent_parsers(self):
        for kind in ('claim', 'release', 'generation'):
            output, statuses = self.invoke_runbook_pipeline(self.runbook_command('help-' + kind + '.json'))
            self.assertEqual((0, 0), statuses)
            self.assertTrue(self.read_first_capture('help-' + kind + '.json', output)['flags_present'])

    def test_current_project_matches_only_the_real_agent_project_id(self):
        command = self.runbook_command('/project.json"')
        for expected, matches in ((PROJECT_ID, True), ('fixture', False), ('d' * 32, False)):
            with self.subTest(expected=expected):
                output, statuses = self.invoke_runbook_pipeline(command, expected_project=expected)
                self.assertEqual((0, 0), statuses)
                payload = self.read_first_capture('project.json', output)
                self.assertEqual({'diagnostic': 'FREE_TEXT_OMITTED', 'ok': True, 'project_matches': matches},
                                 payload)
                (self.root / 'project.json').unlink()

    def test_generation_rejects_unbound_paths_and_invalid_task(self):
        image = self.root / 'image.png'
        image.write_bytes(b'image')
        for task, path in ((TASK_ID, str(image)), ('task-1', str(image))):
            output = self.root / 'bad.json'
            result = subprocess.run([sys.executable, str(SCRIPT), 'capture', 'generation', '--output', str(output)],
                                    input=json.dumps({'task_id': task, 'image_paths': [path], 'error': None}),
                                    cwd=self.root, env=self.env, capture_output=True, text=True)
            self.assertEqual(0, result.returncode)
            payload = json.loads(result.stdout)
            self.assertNotIn('image_paths', payload)
            if task == 'task-1':
                self.assertNotIn('task_id', payload)
            output.unlink()

    def test_real_inventory_and_defaults_first_output_is_projected(self):
        for filename, fragment, live in (("machines-before.json", "machines-before.json", False),
                                          ("machines-after.json", "machines-after.json", True),
                                          ("defaults.json", "defaults.json", False)):
            with self.subTest(filename=filename):
                command = self.runbook_command(fragment)
                output, statuses = self.invoke_runbook_pipeline(command, live=live)
                self.assertEqual((0, 0), statuses)
                payload = self.read_first_capture(filename, output)
                if filename.startswith("machines"):
                    self.assertEqual(int(live), payload['live_count'])
                    if live:
                        self.assertEqual('pod-1', payload['live'][0]['id'])
                        self.assertEqual(LEASE_ID, payload['live'][0]['lease'])
                else:
                    self.assertTrue(payload['image_t2i'][0]['z_image_offered'])
                    self.assertIsNone(payload['image_t2i'][0]['ready'])
                    self.assertFalse(payload['placement_resolved'])

    def test_real_defaults_keep_boolean_readiness_for_resolved_placement(self):
        command = self.runbook_command('defaults.json')
        for ready in (True, False):
            with self.subTest(ready=ready):
                output, statuses = self.invoke_runbook_pipeline(command, defaults_ready=ready)
                self.assertEqual((0, 0), statuses)
                payload = self.read_first_capture('defaults.json', output)
                self.assertIs(payload['image_t2i'][0]['ready'], ready)
                self.assertTrue(payload['placement_resolved'])
                (self.root / 'defaults.json').unlink()

    def test_frozen_requirements_match_real_offline_agent_dry_run(self):
        agent = SCRIPT.resolve().parents[3] / 'astrid-agent'
        env = {'PATH': os.defpath, 'HOME': str(self.root), 'XDG_CONFIG_HOME': str(self.root),
               'XDG_DATA_HOME': str(self.root), 'XDG_CACHE_HOME': str(self.root), 'TMPDIR': '/tmp',
               'PYTHONDONTWRITEBYTECODE': '1',
               'PYTHONPATH': str(agent) + os.pathsep + os.environ.get('PYTHONPATH', '')}
        probe = subprocess.run([sys.executable, '-c', 'import vibecomfy'], env=env, capture_output=True)
        if probe.returncode:
            self.skipTest('Frozen requirements check skipped: pinned VibeComfy unavailable')
        expected = self.root / 'frozen-requirements.json'
        result = subprocess.run([sys.executable, str(SCRIPT), 'frozen-requirements', '--output', str(expected)],
                                cwd=self.root, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(0, result.returncode, result.stderr)
        code = """import socket
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(OSError('offline'))
socket.socket.connect_ex = socket.socket.connect
from astrid.core.generation.cli import main
raise SystemExit(main(['image', 'A small red lighthouse on a rocky coast at sunrise.', '--entry', 'z-image', '--mode', 't2i', '--placement', 'runpod', '--dry-run', '--json']))
"""
        dry = subprocess.run([sys.executable, '-c', code], cwd=self.root, env=env,
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(0, dry.returncode, dry.stderr)
        actual = json.loads(dry.stdout)
        self.assertEqual('ready', actual['status'])
        self.assertEqual(json.loads(expected.read_text()), actual['entry']['requirements'])
        self.assertTrue(actual['entry']['requirements'])

    def test_default_commands_are_dry_run(self):
        for args in (('census',), ('absent', 'pod-1'), ('terminate', 'pod-1', '--yes')):
            with self.subTest(args=args):
                self.write_state(pods=['pod-1'])
                result = self.invoke(*args)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_census_preserves_provider_provisioning_states(self):
        self.write_state(pods=[{'id': 'pod-1', 'desiredStatus': 'PROVISIONING'},
                               {'id': 'pod-2', 'desiredStatus': 'STARTING'}])
        result = self.invoke('census', '--go')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(
            [{'id': 'pod-1', 'desiredStatus': 'PROVISIONING'},
             {'id': 'pod-2', 'desiredStatus': 'STARTING'}],
            json.loads(result.stdout)['pods'],
        )

    def test_go_census_redacts_provider_logs_and_warns_partial(self):
        (self.root / 'sitecustomize.py').write_text("import logging, os\nlogging.basicConfig(filename=os.environ['LOGFILE'], level=logging.DEBUG)\n")
        self.env['LOGFILE'] = str(self.root / 'provider.log')
        self.write_state(pods=[{'id': 'pod-1', 'name': 'qualification ' + CANARY_A,
                               'desiredStatus': 'RUNNING', 'costPerHr': 0.74,
                               'env': {'sample': CANARY_B}}])
        result = self.invoke('census', '--go')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertNotIn(CANARY_A, result.stdout + result.stderr)
        self.assertNotIn(CANARY_B, result.stdout + result.stderr)
        self.assertIn('partial', (result.stdout + result.stderr).lower())
        self.assertEqual([{'id': 'pod-1', 'desiredStatus': 'RUNNING', 'costPerHr': 0.74}],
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
        host_key = CANARY_B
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

    def test_capture_checks_effective_setup_credential_reference(self):
        cases = (({}, True), ({'credential_ref': ''}, False),
                 ({'credential_ref': 'env:RUNPOD_API_KEY'}, True),
                 ({'credential_ref': 'env:ALTERNATE_FIXTURE_KEY'}, False))
        for index, (preferences, matches) in enumerate(cases):
            with self.subTest(preferences=preferences):
                path = self.root / f'setup-{index}.json'
                payload = {'preferences': preferences,
                           'runtime_user_app_state': {'data_root': '/runtime', 'realm': 'realm-1'}}
                result = subprocess.run([sys.executable, str(SCRIPT), 'capture', 'setup',
                                         '--output', str(path), '--expect-data-root', '/runtime',
                                         '--expect-realm', 'realm-1'], input=json.dumps(payload),
                                        capture_output=True, text=True, env=self.env)
                self.assertEqual(0, result.returncode, result.stderr)
                expected = {'data_root_matches': True, 'realm_matches': True,
                            'credential_ref_matches': matches, 'policy_valid': False,
                            'claim_cap_within_saved_ceiling': False, 'diagnostic': 'FREE_TEXT_OMITTED'}
                self.assertEqual(expected, json.loads(path.read_text()))
                self.assertEqual(expected, json.loads(result.stdout))

    def test_saved_policy_uses_real_agent_validation_and_formatter(self):
        base = {'provider_account_ref': 'account-a', 'gpu_types': ['GPU'],
                'image': 'worker@sha256:' + 'a' * 64, 'budget_cap_usd': 1}
        cases = [({}, False, False), (dict(base), True, True),
                 (dict(base, credential_ref=''), False, False),
                 (dict(base, credential_ref='env:RUNPOD_API_KEY'), True, True),
                 (dict(base, budget_cap_usd=0.25), True, False),
                 (dict(base, unsupported='hidden-by-formatter'), False, False)]
        runner = r"""
import json, os, runpy, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(AssertionError('socket used'))
socket.socket.connect_ex = socket.socket.connect
from astrid.core.generation import settings
from astrid.core.machines_cli import _setup_show
settings.machine_policy = lambda *a, **k: json.loads(os.environ['TEST_POLICY'])
if os.environ['TEST_KIND'] == 'formatter':
 _setup_show(as_json=True, location=lambda: {'data_root': '/runtime', 'realm': 'realm-1'})
else:
 sys.argv = [os.environ['TEST_SCRIPT'], 'saved-policy']
 runpy.run_path(os.environ['TEST_SCRIPT'], run_name='__main__')
"""
        for index, (policy, valid, sufficient) in enumerate(cases):
            with self.subTest(policy=policy):
                env = dict(self.env, TEST_POLICY=json.dumps(policy), TEST_SCRIPT=str(SCRIPT.resolve()), TEST_KIND='policy')
                env['PYTHONPATH'] = str(SCRIPT.resolve().parents[3] / 'runpod-lifecycle-pinned' / 'src') + os.pathsep + env['PYTHONPATH']
                result = subprocess.run([sys.executable, '-c', runner], env=env, capture_output=True, text=True)
                self.assertEqual(0 if valid and sufficient else 2, result.returncode, result.stderr)
                self.assertEqual({'policy_valid': valid, 'claim_cap_within_saved_ceiling': sufficient}, json.loads(result.stdout))
                env['TEST_KIND'] = 'formatter'
                formatted = subprocess.run([sys.executable, '-c', runner], env=env, capture_output=True, text=True)
                self.assertEqual(0, formatted.returncode, formatted.stderr)
                capture = subprocess.run([sys.executable, str(SCRIPT), 'capture', 'setup', '--output',
                    str(self.root / f'formatted-{index}.json'), '--expect-data-root', '/runtime', '--expect-realm', 'realm-1'],
                    input=formatted.stdout, env=env, capture_output=True, text=True)
                self.assertEqual(0, capture.returncode, capture.stderr)
                projected = json.loads(capture.stdout)
                self.assertEqual(policy.get('credential_ref') in (None, 'env:RUNPOD_API_KEY'), projected['credential_ref_matches'])

    def test_optimized_transport_child_rejects_mismatched_versions(self):
        code = "import importlib.metadata; importlib.metadata.version = lambda name: 'wrong'; exec(" + repr(INTERCEPT_PROVIDER_HTTP) + ")"
        env = dict(self.env, PYTHONOPTIMIZE='1')
        result = subprocess.run([sys.executable, '-c', code, str(SCRIPT.resolve())],
                                cwd=self.root, env=env, capture_output=True, text=True)
        self.assertNotEqual(0, result.returncode)
        self.assertIn('locked transport versions differ', result.stderr)
        self.assertFalse(self.state.exists())

    def test_locked_clients_use_approved_bundle_without_sockets(self):
        import httpx
        import requests
        import ssl
        from unittest.mock import patch
        calls = []
        real_context = ssl.create_default_context
        def context(*args, **kwargs):
            calls.append(kwargs.get('cafile'))
            return real_context(*args, **kwargs)
        with patch.dict(os.environ, self.env, clear=True), patch.object(ssl, 'create_default_context', side_effect=context):
            with patch('socket.socket.connect', side_effect=AssertionError('socket used')):
                settings = requests.Session().merge_environment_settings('https://api.runpod.io/graphql', {}, None, None, None)
                with httpx.Client(trust_env=True):
                    pass
        self.assertEqual(PLATFORM_CA, settings['verify'])
        self.assertIn(PLATFORM_CA, calls)

    def test_ca_gate_rejects_missing_bundle_and_wrong_hash_before_transport(self):
        self.write_state()
        for change in ({'SSL_CERT_FILE': ''}, {'REQUESTS_CA_BUNDLE': ''},
                       {'QUALIFIER_APPROVED_CA_SHA256': '0' * 64}):
            with self.subTest(change=change):
                old = self.env.copy()
                self.env.update(change)
                result = self.invoke('census', '--go')
                self.env = old
                self.assertEqual(2, result.returncode)
                self.assertEqual('UNAPPROVED_PROVIDER_ENDPOINT\n', result.stderr)
                self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_capture_rejects_credentials_and_invalid_operation_ids(self):
        identities = {'id': HOST_KEY, 'lease': HELPER_KEY, 'operation_id': 'lease-1'}
        for kind in ('claim', 'release'):
            with self.subTest(kind=kind):
                path = self.root / (kind + '.json')
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), 'capture', kind, '--output', str(path)],
                    input=json.dumps({'ok': True, 'machine': identities}), env=self.env,
                    capture_output=True, text=True, timeout=30,
                )
                saved = path.read_text()
                for secret in (HOST_KEY, HELPER_KEY, 'lease-1'):
                    self.assertNotIn(secret, saved + result.stdout + result.stderr)
                self.assertFalse(set(identities) & set(json.loads(saved).get('machine', {})))

    def test_go_without_key_never_calls_provider(self):
        self.write_state(pods=[])
        result = self.invoke('census', '--go', with_key=False)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_platform_transport_allows_live_actions(self):
        self.env.update(PLATFORM_TRANSPORT)
        for action, calls in (
            (('census',), [['census']]),
            (('absent', 'pod-1'), [['census']]),
            (('terminate', 'pod-1', '--yes'), [['terminate', 'pod-1'], ['census']]),
        ):
            with self.subTest(action=action):
                self.write_state()
                result = self.invoke(*action, '--go')
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual(calls, json.loads(self.state.read_text())['calls'])

    def test_census_receipt_records_only_approved_transport_details(self):
        self.env.update(PLATFORM_TRANSPORT, NO_PROXY=f'localhost,{SECRET}.invalid')
        self.write_state()
        census = self.invoke('census', '--go')
        self.assertEqual(0, census.returncode, census.stderr)
        expected = {
            'https_proxy': PLATFORM_PROXY,
            'ca_variables': ['SSL_CERT_FILE', 'REQUESTS_CA_BUNDLE', 'NODE_EXTRA_CA_CERTS'],
            'no_proxy_other_hosts': True,
        }
        self.assertEqual(expected, json.loads(census.stdout)['transport'])
        (self.root / 'census-before.json').write_text(census.stdout)
        destination = self.root / 'receipt'
        receipt = self.invoke_receipt(self.root, destination, attested=False)
        self.assertEqual(0, receipt.returncode, receipt.stderr)
        saved = (destination / 'receipt.json').read_text()
        self.assertNotIn(SECRET, saved)
        self.assertEqual(expected, json.loads(saved)['census_before_transport'])

    def test_unapproved_settings_cannot_override_platform_transport(self):
        self.env.update(PLATFORM_TRANSPORT)
        for name, value in (
            ('HTTPS_PROXY', 'http://localhost:3128'),
            ('HTTPS_PROXY', 'https://127.0.0.1:3128'),
            ('HTTPS_PROXY', 'http://127.0.0.1'),
            ('HTTPS_PROXY', 'http://127.0.0.1:0'),
            ('HTTPS_PROXY', 'http://127.0.0.1:65536'),
            ('HTTPS_PROXY', f'http://{SECRET}@127.0.0.1:3128'),
            ('HTTPS_PROXY', 'http://127.0.0.1:3128/other'),
            ('HTTPS_PROXY', 'http://127.0.0.1:3128?other'),
            ('HTTPS_PROXY', 'http://127.0.0.1:3128#other'),
            ('HTTP_PROXY', PLATFORM_PROXY),
            ('http_proxy', PLATFORM_PROXY),
            ('https_proxy', PLATFORM_PROXY),
            ('https_proxy', ''),
            ('hTtPs_PrOxY', 'http://127.0.0.1:4128'),
            ('NO_PROXY', 'localhost,*'),
            ('ALL_PROXY', PLATFORM_PROXY),
            ('all_proxy', PLATFORM_PROXY),
            ('NO_PROXY', 'api.runpod.io'),
            ('NO_PROXY', 'api.runpod.ai'),
            ('NO_PROXY', 'other.runpod.io'),
            ('NO_PROXY', 'other.runpod.ai'),
            ('NO_PROXY', 'example-443.proxy.runpod.net'),
            ('no_proxy', 'api.runpod.ai'),
            ('NO_PROXY', '*'),
            ('SSL_CERT_FILE', '/root/.ccr/./ca-bundle.crt'),
            ('REQUESTS_CA_BUNDLE', '/root/.ccr/./ca-bundle.crt'),
            ('NODE_EXTRA_CA_CERTS', '/root/.ccr/./ca-bundle.crt'),
            ('CURL_CA_BUNDLE', PLATFORM_CA),
            ('SSL_CERT_DIR', '/root/.ccr'),
        ):
            with self.subTest(name=name, value=value):
                self.write_state()
                self.env[name] = value
                try:
                    result = self.invoke('terminate', 'pod-1', '--yes', '--go')
                finally:
                    self.env.pop(name)
                    self.env.update(PLATFORM_TRANSPORT)
                self.assertEqual(2, result.returncode)
                self.assertEqual('', result.stdout)
                self.assertEqual('UNAPPROVED_PROVIDER_ENDPOINT\n', result.stderr)
                self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_locked_clients_effective_routing_without_sockets(self):
        import runpy
        import socket
        from unittest.mock import patch
        import requests
        import httpx
        from httpx._utils import URLPattern
        checks = runpy.run_path(str(SCRIPT))
        url = 'https://api.runpod.io/graphql'
        scenarios = (
            ({'HTTPS_PROXY': PLATFORM_PROXY}, PLATFORM_PROXY, PLATFORM_PROXY, True),
            ({}, None, None, True),
            ({'HTTPS_PROXY': PLATFORM_PROXY, 'https://api.runpod.io_proxy': 'http://127.0.0.1:4128'}, 'http://127.0.0.1:4128', PLATFORM_PROXY, False),
            ({'HTTPS_PROXY': PLATFORM_PROXY, 'hTtPs_PrOxY': 'http://127.0.0.1:4128'}, 'http://127.0.0.1:4128', 'http://127.0.0.1:4128', False),
            ({'HTTPS_PROXY': PLATFORM_PROXY, 'https_proxy': ''}, None, None, False),
            ({'HTTPS_PROXY': PLATFORM_PROXY, 'NO_PROXY': 'localhost,*'}, PLATFORM_PROXY, None, False),
            ({'ALL_PROXY': PLATFORM_PROXY}, PLATFORM_PROXY, PLATFORM_PROXY, False),
        )
        with patch.object(socket.socket, 'connect', side_effect=AssertionError('socket used')):
            for environment, requests_expected, httpx_expected, allowed in scenarios:
                with self.subTest(environment=environment), patch.dict(os.environ, environment, clear=True):
                    proxies = requests.Session().merge_environment_settings(url, {}, None, None, None)['proxies']
                    selected = requests.utils.select_proxy(url, proxies)
                    with httpx.Client(verify=False) as client:
                        patterns = client._get_proxy_map(None, allow_env_proxies=True)
                        selected_httpx = next((str(proxy.url).rstrip('/') if proxy else None
                            for pattern, proxy in sorted((URLPattern(k), v) for k, v in patterns.items())
                            if pattern.matches(httpx.URL(url))), None)
                    self.assertEqual(requests_expected, selected)
                    self.assertEqual(httpx_expected, selected_httpx)
                    route = 'DIRECT' if not environment else PLATFORM_PROXY
                    self.assertEqual(allowed, checks['approved_provider_environment'](environment, route))

    def test_runbook_host_probe_checks_installed_layout_and_effective_environment(self):
        text = SCRIPT.with_name('generate_runpod.md').read_text()
        block = text.split('"$ASTRID_PYTHON" -I -c ', 1)[1].split('\n   ```', 1)[0]
        command = shlex.split(block.replace('\\\n', ''))
        data_root = self.root / 'data'
        support = data_root / 'runtime'
        support.mkdir(parents=True)
        state = dict(support_root=str(support), runtime_instance_id='instance', endpoint='endpoint',
                     executor_id='actor', pid=123, process_birth_id='birth')
        ready = dict(state, status='ready', ready_capabilities=['runpod.claim'])
        (support / 'generic-host.json').write_text(json.dumps(state))
        (support / 'generic-host.ready.json').write_text(json.dumps(ready))
        record = self.root / 'version.json'
        shell = {'$ASTRID_VERSION_RECORD': str(record), '$EXPECTED_PACK_HOST_SUPPORT_ROOT': str(support),
                 '$EXPECTED_RUNTIME_INSTANCE': 'instance', '$EXPECTED_RUNTIME_ENDPOINT': 'endpoint'}
        args = [shell[variable] for variable in command[1:-1]]
        runner = r'''
import os, pathlib, socket, sys, types
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(AssertionError('socket used'))
socket.socket.connect_ex = socket.socket.connect
module = types.ModuleType('astrid.sdk.host_bootstrap')
module.PACK_HOST_ACTOR = 'actor'
module._host_birth_identity = lambda pid: 'birth'
sys.modules['astrid'] = types.ModuleType('astrid')
sys.modules['astrid.sdk'] = types.ModuleType('astrid.sdk')
sys.modules['astrid.sdk.host_bootstrap'] = module
orig_bytes = pathlib.Path.read_bytes
def read_bytes(path):
 if str(path) == '/proc/123/environ': return os.environ['TEST_HOST'].encode().replace(b'|', b'\x00')
 if str(path) == '/proc/123/root/root/.ccr/ca-bundle.crt': return orig_bytes(pathlib.Path('/root/.ccr/ca-bundle.crt'))
 return orig_bytes(path)
pathlib.Path.read_bytes = read_bytes
exec(os.environ['TEST_PROBE'])
'''
        host = 'HTTPS_PROXY=' + PLATFORM_PROXY + '|SSL_CERT_FILE=' + PLATFORM_CA + '|REQUESTS_CA_BUNDLE=' + PLATFORM_CA
        cases = (({}, {}, host, 'PROVIDER_ENDPOINT_OK', 0),
                 ({}, {}, 'HTTPS_PROXY=' + PLATFORM_PROXY, 'PROVIDER_ENDPOINT_FAILED', 2),
                 ({}, {'SSLKEYLOGFILE': '/tmp/keylog'}, host, 'SSLKEYLOGFILE_FORBIDDEN', 2),
                 ({'SSLKEYLOGFILE': '/tmp/keylog'}, {'SSLKEYLOGFILE': ''}, host, 'SSLKEYLOGFILE_FORBIDDEN', 2),
                 ({}, {}, host + '|SSLKEYLOGFILE=/tmp/keylog', 'SSLKEYLOGFILE_FORBIDDEN', 2),
                 ({}, {}, host + '|hTtPs_PrOxY=http://127.0.0.1:4128', 'PROVIDER_ENDPOINT_FAILED', 2),
                 ({}, {}, host + '|https://api.runpod.io_proxy=http://127.0.0.1:4128', 'PROVIDER_ENDPOINT_FAILED', 2))
        for inherited, overlay, host_env, diagnostic, code in cases:
            with self.subTest(inherited=inherited, overlay=overlay, host=host_env):
                record.write_text(json.dumps({'env': overlay}))
                env = dict(self.env, **inherited, HELPER_SCRIPT=str(SCRIPT.resolve()), TEST_PROBE=command[0],
                           TEST_HOST=host_env,
                           QUALIFIER_APPROVED_ROUTE=PLATFORM_PROXY, HTTPS_PROXY=PLATFORM_PROXY)
                result = subprocess.run([sys.executable, '-c', runner, *args], env=env, cwd=self.root,
                                        capture_output=True, text=True)
                self.assertEqual(code, result.returncode, result.stderr)
                self.assertEqual(diagnostic + '\n', result.stdout)

    def test_keylog_and_ambiguous_routes_never_call_transport(self):
        for overrides, diagnostic in (({'SSLKEYLOGFILE': '/tmp/forbidden'}, 'SSLKEYLOGFILE_FORBIDDEN'),
                                      ({'QUALIFIER_APPROVED_ROUTE': PLATFORM_PROXY, 'HTTPS_PROXY': PLATFORM_PROXY, 'https_proxy': ''}, 'UNAPPROVED_PROVIDER_ENDPOINT'),
                                      ({'QUALIFIER_APPROVED_ROUTE': PLATFORM_PROXY, 'HTTPS_PROXY': PLATFORM_PROXY, 'hTtPs_PrOxY': 'http://127.0.0.1:4128'}, 'UNAPPROVED_PROVIDER_ENDPOINT'),
                                      ({'QUALIFIER_APPROVED_ROUTE': PLATFORM_PROXY, 'HTTPS_PROXY': PLATFORM_PROXY, 'NO_PROXY': 'localhost,*'}, 'UNAPPROVED_PROVIDER_ENDPOINT'),
                                      ({'QUALIFIER_APPROVED_ROUTE': PLATFORM_PROXY, 'ALL_PROXY': PLATFORM_PROXY}, 'UNAPPROVED_PROVIDER_ENDPOINT'),
                                      ({'QUALIFIER_APPROVED_ROUTE': PLATFORM_PROXY}, 'UNAPPROVED_PROVIDER_ENDPOINT')):
            with self.subTest(overrides=overrides):
                self.write_state()
                self.env.update(overrides)
                result = self.invoke('census', '--go')
                self.assertEqual(2, result.returncode)
                self.assertEqual(diagnostic + '\n', result.stderr)
                self.assertEqual([], json.loads(self.state.read_text())['calls'])
                for name in overrides: self.env.pop(name, None)
                self.env['QUALIFIER_APPROVED_ROUTE'] = 'DIRECT'

    def test_direct_census_rejects_bypassed_proxy_credentials_before_transport(self):
        self.write_state()
        self.env.update(HTTPS_PROXY=f'http://{SECRET}@127.0.0.1:3128', NO_PROXY='io,ai,net')
        result = self.invoke('census', '--go')
        self.assertEqual(2, result.returncode)
        self.assertEqual('', result.stdout)
        self.assertEqual('UNAPPROVED_PROVIDER_ENDPOINT\n', result.stderr)
        self.assertEqual([], json.loads(self.state.read_text())['calls'])

    def test_direct_census_accepts_empty_proxy_aliases(self):
        self.write_state()
        self.env.update(HTTPS_PROXY='', https_proxy='', NO_PROXY='')
        result = self.invoke('census', '--go')
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual({'https_proxy': None, 'ca_variables': ['SSL_CERT_FILE', 'REQUESTS_CA_BUNDLE'], 'no_proxy_other_hosts': False},
                         json.loads(result.stdout)['transport'])
        self.assertEqual([['census']], json.loads(self.state.read_text())['calls'])

    def test_live_override_rejection_uses_fixed_diagnostic_before_provider_transports(self):
        lifecycle = SCRIPT.resolve().parents[3] / 'runpod-lifecycle-pinned' / 'src'
        paths = [str(lifecycle), *filter(None, os.environ.get('PYTHONPATH', '').split(os.pathsep))]
        env = dict(self.env, PYTHONPATH=os.pathsep.join(paths))
        # Keep the fake lifecycle installed by setUp out of sys.path for this test.
        transport_cwd = self.root / 'transport'
        transport_cwd.mkdir()

        command = [sys.executable, '-c', INTERCEPT_PROVIDER_HTTP, str(SCRIPT)]
        actions = (('census',), ('absent', 'pod-1'), ('terminate', 'pod-1', '--yes'))
        canonical = dict(env, RUNPOD_API_BASE_URL='https://api.runpod.io',
                         RUNPOD_ENDPOINT_BASE_URL='https://api.runpod.ai/v2')
        for transport in ({}, PLATFORM_TRANSPORT):
            result = subprocess.run([*command, *actions[-1], '--go'], cwd=transport_cwd,
                                    env=dict(canonical, **transport), capture_output=True, text=True, timeout=30)
            if result.returncode == 77:
                self.skipTest('Real provider transport check skipped: pinned lifecycle or locked client dependencies unavailable')
            self.assertEqual(0, result.returncode, result.stderr)
            with self.subTest(platform_transport=bool(transport)):
                self.assertEqual(
                    ['DELETE https://api.runpod.io/v2/pods/pod-1', 'POST https://api.runpod.io/graphql'],
                    self.state.read_text().splitlines(),
                )
                self.state.unlink()

        for name in (n for n in PROVIDER_ENV if n != 'sslkeylogfile'):
            variables = (name.upper(),) if name.startswith('runpod_') else (name, name.upper())
            for variable in variables:
                value = (f'{SECRET}.invalid,.runpod.io' if variable == 'NO_PROXY'
                         else f'https://{SECRET}.invalid')
                for action in actions:
                    with self.subTest(variable=variable, action=action):
                        overridden = dict(env, **{variable: value})
                        result = subprocess.run([*command, *action, '--go'], cwd=transport_cwd,
                                                env=overridden, capture_output=True, text=True, timeout=30)
                        self.assertEqual(2, result.returncode)
                        self.assertEqual('', result.stdout)
                        self.assertEqual('UNAPPROVED_PROVIDER_ENDPOINT\n', result.stderr)
                        self.assertFalse(self.state.exists())

    def test_receipt_filters_redacts_and_requires_new_output_directory(self):
        self.env['RUNPOD_API_KEY'] = CANARY_A
        input_dir = self.root / 'inputs'
        input_dir.mkdir()
        fixed = ('metadata.json', 'claim.json', 'generation.json', 'release.json',
                 'census-before.json', 'census-after-1.json')
        for name in fixed:
            (input_dir / name).write_text(json.dumps({'status': 'ok', 'message': 'safe'}))
        for name in ('census-before.json', 'census-after-1.json'):
            (input_dir / name).write_text(json.dumps({'pods': []}))
        (input_dir / 'metadata.json').write_text(json.dumps({'notes': 'key=' + CANARY_A}))
        # Unknown files and free-form secret fields must never enter the receipt.
        (input_dir / 'unlisted.json').write_text(json.dumps({'leak': CANARY_A}))
        (input_dir / 'generation.json').write_text(json.dumps({'task_id': 'task-1', 'logs': CANARY_A,
                                                                'image_paths': ['/tmp/result.png']}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(input_dir, output)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertTrue(output.is_dir())
        rendered = '\n'.join(p.read_text() for p in output.rglob('*') if p.is_file())
        self.assertNotIn(CANARY_A, rendered)
        self.assertNotIn('unlisted', rendered)
        self.assertIn('/tmp/result.png', rendered)
        existing = self.invoke_receipt(input_dir, output)
        self.assertNotEqual(0, existing.returncode)
        self.assertNotIn(CANARY_A, existing.stdout + existing.stderr)

    def test_receipt_preserves_claim_limits_and_blocked_generation(self):
        source = self.root / 'evidence'
        source.mkdir()
        policy = {'max_usd': 1, 'max_hourly_usd': 1, 'retention_seconds': 1800,
                  'capacity_timeout_seconds': None, 'wait_for_capacity': False,
                  'deadline': '2026-11-30T18:00:00Z'}
        (source / 'claim.json').write_text(json.dumps({
            'ok': True,
            'machine': {'id': 'pod-1', 'state': 'idle', 'lease': 'lease-1'},
            'policy': {**policy, 'preferences': {'credential_ref': CANARY_A}},
        }))
        issue = {'code': 'generation_route_unqualified', 'severity': 'error',
                 'message': 'Generation route is unavailable'}
        (source / 'generation.json').write_text(json.dumps({
            'status': 'blocked', 'task_id': 'task-1',
            'entry': {'id': 'z-image'}, 'target': None, 'fixes': [],
            'issues': [{**issue, 'details': {'private': CANARY_A}}],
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
        self.assertNotIn(CANARY_A, rendered)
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
                          'generation': 'invalid', 'generation_preflight': 'missing', 'release': 'invalid',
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
        host_key = CANARY_B
        (source / 'claim.json').write_text(json.dumps({
            'ok': False, 'error': 'failure ' + host_key + ' ' + CANARY_A}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output, attested=False)
        self.assertEqual(0, result.returncode, result.stderr)
        for name in ('receipt.json', 'receipt.md'):
            rendered = (output / name).read_text()
            self.assertNotIn(CANARY_A, rendered)
            self.assertNotIn(host_key, rendered)
        payload = json.loads((output / 'receipt.json').read_text())
        self.assertEqual('restricted', payload['redaction_context'])
        self.assertEqual(False, payload['claim']['ok'])

    def test_restricted_handoff_distinguishes_open_and_closed(self):
        source = self.root / 'handoff-input'
        source.mkdir()
        host_key = CANARY_B
        (source / 'claim.json').write_text(json.dumps({'ok': False, 'error': CANARY_A + host_key}))
        outputs = []
        for disposition in ('OPEN', 'CLOSED', 'invalid', None):
            (source / 'metadata.json').write_text(json.dumps({
                'disposition': disposition, 'owner_ref': 'owner-12',
                'next_check_utc': '2026-11-30T18:00:00Z', 'notes': CANARY_A + host_key}))
            dest = self.root / ('handoff-' + str(disposition))
            self.assertEqual(0, self.invoke_receipt(source, dest, attested=False).returncode)
            for name in ('receipt.json', 'receipt.md'):
                rendered = (dest / name).read_text()
                self.assertNotIn(CANARY_A, rendered)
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
        (source / 'metadata.json').write_text(json.dumps({'notes': CANARY_A}))
        (source / 'generation.json').write_text(json.dumps(
            {'error': None, 'task_id': CANARY_A, 'image_paths': ['/tmp/' + CANARY_A + '.png']}))
        output = self.root / 'receipt'
        result = self.invoke_receipt(source, output, with_key=False)
        self.assertEqual(0, result.returncode, result.stderr)
        for name in ('receipt.json', 'receipt.md'):
            self.assertNotIn(CANARY_A, (output / name).read_text())
        payload = json.loads((output / 'receipt.json').read_text())
        self.assertEqual('restricted', payload['redaction_context'])
        self.assertEqual('recorded', payload['steps']['generation'])


if __name__ == '__main__':
    unittest.main()
