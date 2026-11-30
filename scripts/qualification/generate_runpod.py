#!/usr/bin/env python3
"""One guarded RunPod qualification; dry run is the default."""
import argparse
import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import logging
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys


PLAN = """Offline plan: census the account; refuse any existing pod; claim once with
paid consent and bounded limits; generate one image; release the exact returned
machine ID; census, terminate that ID only if still present, and verify again.
No network or files are touched by this dry run. See generate_runpod.md.
"""


def positive(value):
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError('must be a positive finite number')
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError('must be a positive finite number')
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--go', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    parser.add_argument('--budget-usd', type=positive)
    parser.add_argument('--max-usd', type=positive, default=3.0)
    parser.add_argument('--max-hourly-usd', type=positive, default=1.0)
    parser.add_argument('--gpu', default='NVIDIA GeForce RTX 4090')
    parser.add_argument('--entry', default='z-image')
    parser.add_argument('--prompt', default='A small red lighthouse on a rocky coast at sunrise.')
    parser.add_argument('--receipt-dir', type=Path, default=Path('generate-receipt'))
    args = parser.parse_args(argv)
    if not args.go:
        print(PLAN)
        return 0
    # SAFETY HOLD: remove only after all R16-Q-27 blockers are resolved.
    print('Refused: R16-Q-27 safety hold; paid execution is disabled.', file=sys.stderr)
    return 2

    key = os.environ.get('RUNPOD_API_KEY', '')
    if not key or args.budget_usd is None or args.max_usd > args.budget_usd:
        print('Refused: --go requires RUNPOD_API_KEY and a positive --budget-usd at least --max-usd.', file=sys.stderr)
        return 2
    # User-controlled values must not accidentally carry the credential into argv or paths.
    if any(key in str(value) for value in (args.gpu, args.entry, args.prompt, args.receipt_dir)):
        print('Refused: a parameter contains the credential.', file=sys.stderr)
        return 2

    def clean(value):
        if isinstance(value, str):
            return value.replace(key, '[REDACTED]')
        if isinstance(value, list):
            return [clean(v) for v in value]
        if isinstance(value, dict):
            return {str(k).replace(key, '[REDACTED]'): clean(v) for k, v in value.items()}
        return value

    receipt = {'status': 'started', 'frozen_shas_schema_manifest': 'Pending owner verification',
               'authorization_owner': 'Pending owner record', 'budget_usd': args.budget_usd,
               'balance_before': 'Owner console record required; lifecycle has no balance API',
               'balance_after_measured_spend_remaining_cap': 'Pending owner console record',
               'credential_access': 'Key supplied in environment; access pending census',
               'census_before': 'Not obtained', 'census_after': 'Not obtained',
               'entry': args.entry, 'gpu': args.gpu, 'commands': [], 'job': 'Not run',
               'output_digest_and_judgment': 'Pending inspection', 'first_failure': None,
               'release': 'Not attempted', 'fallback_termination': 'Not attempted',
               'custody': 'No claim attempted', 'agent_cost_record': 'Not available'}

    def write_receipt():
        safe = clean(receipt)
        args.receipt_dir.mkdir(parents=True, exist_ok=True)
        (args.receipt_dir / 'receipt.json').write_text(json.dumps(safe, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        rows = [('# Qualification receipt\n\n| Field | Value |\n| --- | --- |\n')]
        fields = [('Frozen SHAs, schema digest, manifest digest', 'frozen_shas_schema_manifest'),
                  ('Run owner, authorization link, spend ceiling, balance before', None),
                  ('Credential and account access check (no secrets)', 'credential_access'),
                  ('Full pod census before', 'census_before'), ('Chosen entry, GPU, the exact command', None),
                  ('Job id, output URI and digest; output opened and judged usable', None),
                  ('First failure reason, if any; receipt path and cleanup', None),
                  ('Stop and terminate acknowledgements; full pod census after', None),
                  ('Balance after, measured spend, remaining cap', 'balance_after_measured_spend_remaining_cap')]
        values = [safe['frozen_shas_schema_manifest'], {'authorization': safe['authorization_owner'], 'budget_usd': safe['budget_usd'], 'balance': safe['balance_before']}, safe['credential_access'], safe['census_before'], {'entry': safe['entry'], 'gpu': safe['gpu'], 'commands': safe['commands']}, {'job': safe['job'], 'output': safe['output_digest_and_judgment']}, {'failure': safe['first_failure'], 'receipt': str(args.receipt_dir), 'custody': safe['custody']}, {'release': safe['release'], 'fallback': safe['fallback_termination'], 'census': safe['census_after'], 'agent_cost_record': safe['agent_cost_record']}, safe['balance_after_measured_spend_remaining_cap']]
        for (label, _), value in zip(fields, values):
            rows.append('| ' + label + ' | ' + json.dumps(clean(value), ensure_ascii=True).replace('|', '\\|') + ' |\n')
        (args.receipt_dir / 'receipt.md').write_text(''.join(rows), encoding='utf-8')

    def failure(message):
        if receipt['first_failure'] is None:
            receipt['first_failure'] = clean(message)

    def child(command):
        if any(key in part for part in command):
            raise ValueError('credential found in command argument')
        receipt['commands'].append(command)
        timeout = 1800 if command[1:3] == ['machines', 'claim'] else 120 if command[1:3] == ['machines', 'release'] else 2700
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False, timeout=timeout)
        try:
            payload = json.loads(result.stdout)
            if not isinstance(payload, dict):
                raise ValueError('JSON result is not an object')
        except (ValueError, json.JSONDecodeError):
            payload = {'error': 'Invalid or missing JSON from Agent'}
        return result.returncode, payload

    # Pinned package is imported only for an explicitly authorized run.
    @contextlib.contextmanager
    def dependency_boundary():
        # Suppress even handlers installed before this module was imported.
        previous = logging.root.manager.disable
        logging.disable(logging.CRITICAL)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                yield
        finally:
            logging.disable(previous)

    def census():
        with dependency_boundary():
            from runpod_lifecycle import api
            pods = api.list_pods(key)
        if not isinstance(pods, list):
            raise ValueError('Malformed account census')
        ids = []
        for pod in pods:
            if not isinstance(pod, dict) or not isinstance(pod.get('id'), str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', pod['id']):
                raise ValueError('Malformed pod identity in census')
            ids.append(pod['id'])
        if len(set(ids)) != len(ids):
            raise ValueError('Duplicate pod identity in census')
        return ids

    def terminate(pod_id):
        with dependency_boundary():
            from runpod_lifecycle import api
            api.terminate_pod(pod_id, key)

    reserved = False
    try:
        args.receipt_dir.mkdir(parents=True, exist_ok=True)
        with (args.receipt_dir / 'receipt.json').open('x', encoding='utf-8') as marker:
            marker.write('{}\n')
        reserved = True
        write_receipt()  # reserve a fresh receipt before any network or claim
        before = census()
        receipt['census_before'] = before
        receipt['credential_access'] = 'Account census succeeded'
    except Exception as exc:
        failure('PREFLIGHT_FAILED')
        receipt['status'] = 'refused'
        try:
            if reserved:
                write_receipt()
        except Exception:
            pass
        print('Refused: PREFLIGHT_FAILED', file=sys.stderr)
        return 2
    if before:
        receipt['status'] = 'refused: account contains pods'
        failure('Account contains foreign pods; no claim attempted')
        write_receipt()
        print('Refused: account contains pods; none touched.', file=sys.stderr)
        return 2

    def interrupted(_signum, _frame):
        raise KeyboardInterrupt('termination signal')

    signal.signal(signal.SIGTERM, interrupted)
    machine_id = None
    observed_owned = False
    claim_started = False
    result_ok = False
    cleanup_ok = False
    try:
        deadline = (datetime.now(timezone.utc) + timedelta(minutes=60)).isoformat().replace('+00:00', 'Z')
        claim = ['astrid', 'machines', 'claim', '--gpu', args.gpu, '--max-usd', str(args.max_usd), '--max-hourly-usd', str(args.max_hourly_usd), '--deadline', deadline, '--for', '30m', '--no-wait-for-capacity', '--consent', 'paid', '--json']
        receipt['custody'] = 'Claim about to start; interrupted outcome may be uncertain'
        write_receipt()
        claim_started = True
        rc, payload = child(claim)
        candidate = payload.get('machine', {}).get('id') if isinstance(payload.get('machine'), dict) else None
        if rc != 0 or payload.get('ok') is not True or not isinstance(candidate, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', candidate) or key in candidate:
            receipt['custody'] = 'Uncertain: claim did not return a confirmed owned ID; do not retry'
            failure('CLAIM_FAILED_OR_INVALID')
        else:
            machine_id = candidate
            receipt['custody'] = 'Claim returned owned machine ' + machine_id
            receipt['agent_cost_record'] = {k: payload['machine'].get(k) for k in ('id', 'cost_usd', 'hourly_usd', 'state', 'release_at')}
            write_receipt()  # persist custody before any further operation
            observed = census()
            if machine_id not in observed or any(pod != machine_id for pod in observed):
                raise RuntimeError('Claimed ID not uniquely present in authorized account census')
            observed_owned = True
            command = ['astrid', 'generate', 'image', args.prompt, '--entry', args.entry, '--mode', 't2i', '--placement', 'runpod', '--json']
            rc, job = child(command)
            receipt['job'] = {'task_id': job.get('task_id')}
            if (rc != 0 or 'error' not in job or job['error'] is not None
                    or not isinstance(job.get('task_id'), str) or not job['task_id']
                    or not isinstance(job.get('image_paths'), list)
                    or not all(isinstance(path, str) for path in job['image_paths'])):
                failure('GENERATION_FAILED_OR_INVALID')
            else:
                digests = {}
                for path in job.get('image_paths', []):
                    if isinstance(path, str) and Path(path).is_file():
                        data = Path(path).read_bytes()
                        if data:
                            digests[path] = hashlib.sha256(data).hexdigest()
                receipt['output_digest_and_judgment'] = {'sha256': digests, 'judgment': 'Pending human inspection'}
                result_ok = bool(digests)
                if not result_ok:
                    failure('Generation returned no readable nonempty image')
    except BaseException as exc:
        failure('EXECUTION_INTERRUPTED_OR_FAILED')
        if machine_id is None and claim_started:
            receipt['custody'] = 'Uncertain: claim did not return a confirmed owned ID; do not retry'
    finally:
        # Once cleanup begins, repeated terminal signals must not interrupt it.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        if machine_id and observed_owned:
            try:
                rc, release = child(['astrid', 'machines', 'release', machine_id, '--json'])
                receipt['release'] = {'exit': rc, 'ok': release.get('ok'), 'machine': {k: release.get('machine', {}).get(k) for k in ('id', 'state')} if isinstance(release.get('machine'), dict) else None}
                if isinstance(release.get('machine'), dict):
                    receipt['agent_cost_record'] = {k: release['machine'].get(k) for k in ('id', 'cost_usd', 'hourly_usd', 'state', 'release_at')}
                if (rc != 0 or release.get('ok') is not True
                        or not isinstance(release.get('machine'), dict)
                        or release['machine'].get('id') != machine_id
                        or release['machine'].get('state') != 'ended'):
                    failure('Agent release failed or was unconfirmed')
            except BaseException as exc:
                failure('RELEASE_FAILED')
                receipt['release'] = 'RELEASE_FAILED'
        # A census failure or omission must not prevent exact-ID termination.
        # Do not act on an ID whose ownership was never observed.
        if machine_id and observed_owned:
            try:
                terminate(machine_id)
                receipt['fallback_termination'] = 'Termination attempted for ' + machine_id
            except BaseException:
                receipt['fallback_termination'] = 'TERMINATION_UNCERTAIN'
                failure('TERMINATION_UNCERTAIN')
        try:
            after = census()
            receipt['census_after'] = after
            if after:
                failure('Account census after cleanup is not empty; custody requires investigation')
            if machine_id and observed_owned and machine_id not in after and not after:
                receipt['custody'] = 'Owned ID absent from final census'
                cleanup_ok = True
            elif not machine_id or not observed_owned:
                receipt['custody'] = 'Uncertain: claimed ID was not verified in this account; investigate before retry'
                failure('Claim custody is uncertain even if census is empty; investigate before retry')
        except BaseException as exc:
            failure('FINAL_CENSUS_FAILED')
            receipt['custody'] = 'Uncertain: final census failed'
        receipt['status'] = 'completed; output requires human inspection' if result_ok and cleanup_ok and not receipt['first_failure'] else 'failed or uncertain'
        try:
            write_receipt()
        except BaseException as exc:
            print(clean('Receipt write failed: ' + str(exc)), file=sys.stderr)
            return 1
    print(clean('Status: ' + receipt['status'] + '; receipt: ' + str(args.receipt_dir)))
    return 0 if result_ok and cleanup_ok and not receipt['first_failure'] else 1


if __name__ == '__main__':
    sys.exit(main())
