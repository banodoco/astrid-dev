"""Offline native-job proof checks for the two Plan 38 continuations."""
import copy
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from p38_native_proof import ANCHOR_TIME, ANCHOR_URL, FILES, verify_native_proof

SHA = "a" * 40
RETAINED = "tests/test_windows_process_binding.py::test_windows_native_retained_handle_lifetime"
RUN = "https://github.com/banodoco/astrid-runtime/actions/runs/99/job/777"


def timestamp(second, text):
    return f"2026-12-04T10:40:{second:02d}.0012345Z {text}\n"


class NativeProofTests(unittest.TestCase):
    def setUp(self):
        self.card = "38-02"
        self.anchor = {"id": 7409002271, "issue_url": "https://api.github.com/repos/banodoco/astrid-dev/issues/2696",
                       "user": {"login": "AstridPseudon"}, "created_at": ANCHOR_TIME,
                       "body": "with the owner's go: Push and hosted-CI hold lifted"}
        self.run = {"id": 99, "status": "completed", "conclusion": "failure", "head_sha": SHA,
                    "run_attempt": 1, "created_at": "2026-12-04T10:39:00Z",
                    "run_started_at": "2026-12-04T10:39:00Z"}
        self.job = {"id": 777, "run_id": 99, "run_attempt": 1, "head_sha": SHA,
                    "status": "completed", "conclusion": "success", "started_at": "2026-12-04T10:39:01Z",
                    "completed_at": "2026-12-04T10:40:07Z",
                    "runner_group_name": "GitHub Actions", "runner_name": "GitHub Actions 1000004315", "labels": ["macos-latest"], "name": "native-proof",
                    "steps": [{"status": "completed", "conclusion": "success",
                               "started_at": "2026-12-04T10:39:59Z", "completed_at": "2026-12-04T10:40:05Z"}]}
        self.image = "macos-26-arm64 20261123.0526.1"
        self.os = "macOS 26.7.2"
        self.retained = None
        self.extra_output = []
        self.extra_receipt = ""
        self.command_override = None
        self.checkout = SHA
        self.log_override = None
        self.call_counts = {}
        self.reread_mutation = None

    def as_windows(self):
        self.card = "38-03"
        self.job["labels"] = ["windows-latest"]
        self.image = "windows-2025-vs2026 20261123.321.1"
        self.os = "Microsoft Windows Server 2025 10.0.26100"
        self.retained = RETAINED

    def receipt(self):
        selectors = list(FILES[self.card]) + ([self.retained] if self.retained else [])
        result = (f"job-order: {ANCHOR_URL}\njob-order-created-at: {ANCHOR_TIME}\njob: {RUN}\n"
                  f"job-name: native-proof\nrunner-image: {self.image}\nrunner-os: {self.os}\n"
                  f"commit: {SHA}\nresult: PASS\nselectors: {' '.join(selectors)}\n")
        if self.retained:
            result += f"retained-handle: {self.retained}\n"
        return result + ('' if 'claims left:' in self.extra_receipt else 'claims left: none\n') + self.extra_receipt

    def log(self):
        if self.log_override is not None:
            return self.log_override
        selectors = list(FILES[self.card]) + ([self.retained] if self.retained else [])
        image, version = self.image.split()
        os_name, os_version = self.os.rsplit(" ", 1)
        command = self.command_override or ('python -m pytest -q -rA -m "" ' + ' '.join(selectors))
        git = ('[command]"C:\\Program Files\\Git\\bin\\git.exe" log -1 --format=%H'
               if self.card == "38-03" else '[command]/usr/local/bin/git log -1 --format=%H')
        shell = ('''shell: C:\\Program Files\\PowerShell\\7\\pwsh.EXE -command ". '{0}'"'''
                 if self.card == "38-03" else 'shell: /bin/bash -e {0}')
        output = ["##[group]Runner Image Provisioner", "Hosted Compute Agent", "##[endgroup]",
                  "##[group]Operating System", os_name, os_version, "##[endgroup]",
                  "##[group]Runner Image", "Image: " + image, "Version: " + version,
                  "##[endgroup]", "Complete job name: native-proof", git, self.checkout,
                  "##[group]Run " + command, command, shell, "##[endgroup]"]
        lines = "\ufeff" + "".join(timestamp(0, text) for text in output)
        for selector in selectors:
            node = selector if "::" in selector else selector + "::test_selected"
            lines += timestamp(1, "PASSED " + node)
        lines += ''.join(timestamp(1, text) for text in self.extra_output)
        skipped = sum(int(text.split(']')[0].split('[')[1]) for text in self.extra_output if text.startswith("SKIPPED ["))
        suffix = f", {skipped} skipped" if skipped else ""
        lines += timestamp(2, f"{len(selectors)} passed{suffix} in 0.02s")
        lines += timestamp(6, "##[group]Run echo done")
        return lines

    def api(self, method, path):
        self.assertEqual(method, "GET")
        self.call_counts[path] = self.call_counts.get(path, 0) + 1
        if path.endswith("/7409002271"):
            return copy.deepcopy(self.anchor)
        if path.endswith("/runs/99"):
            result = copy.deepcopy(self.run)
            if self.reread_mutation and self.call_counts[path] > 1:
                self.reread_mutation(result)
            return result
        if path.endswith("/jobs/777"):
            return copy.deepcopy(self.job)
        raise AssertionError(path)

    def verify(self, receipt=None):
        body = receipt or self.receipt()
        claims = next(line.removeprefix("claims left: ") for line in body.splitlines() if line.startswith("claims left: "))
        return verify_native_proof(card=self.card, sha=SHA, receipt=body, claims=claims,
                                   api=self.api, read_log=lambda repo, job: self.log())

    def test_default_plaintext_log_fetch_and_fail_closed_errors(self):
        expected = ["gh", "api", "--hostname", "github.com", "--method", "GET",
                    "/repos/banodoco/astrid-runtime/actions/jobs/777/logs"]
        with patch("subprocess.run", return_value=SimpleNamespace(returncode=0, stdout=self.log())) as run:
            self.assertEqual(verify_native_proof(card=self.card, sha=SHA, receipt=self.receipt(),
                                                 claims="none", api=self.api), RUN)
            run.assert_called_once_with(expected, capture_output=True, encoding="utf-8", timeout=60, check=False)
        for failure in (SimpleNamespace(returncode=1, stdout=""), subprocess.TimeoutExpired("gh", 60)):
            with self.subTest(failure=failure):
                kwargs = ({"side_effect": failure} if isinstance(failure, Exception)
                          else {"return_value": failure})
                with patch("subprocess.run", **kwargs), self.assertRaisesRegex(ValueError, "log unavailable"):
                    verify_native_proof(card=self.card, sha=SHA, receipt=self.receipt(), claims="none", api=self.api)

    def test_receipt_claims_must_equal_worker_and_closure_claims(self):
        with self.assertRaisesRegex(ValueError, "claims must match"):
            verify_native_proof(card=self.card, sha=SHA, receipt=self.receipt(),
                                claims="native witness open", api=self.api,
                                read_log=lambda repo, job: self.log())

    def test_exact_macos_and_windows_same_job(self):
        self.assertEqual(self.verify(), RUN)
        self.as_windows()
        self.call_counts.clear()
        self.assertEqual(self.verify(), RUN)

    def test_required_selectors_may_run_in_two_steps_of_the_same_job(self):
        first = list(FILES[self.card][:1])
        second = list(FILES[self.card][1:])
        existing = self.log().splitlines(keepends=True)
        start = next(i for i, line in enumerate(existing) if "##[group]Run python -m pytest" in line)
        prefix = "".join(existing[:start])
        def step(at, selectors):
            command = 'python -m pytest -q -rA -m "" ' + ' '.join(selectors)
            result = ''.join(timestamp(at, text) for text in (
                '##[group]Run ' + command, command, 'shell: /bin/bash -e {0}', '##[endgroup]'))
            result += ''.join(timestamp(at + 1, 'PASSED ' + path + '::test_selected') for path in selectors)
            result += timestamp(at + 2, f'{len(selectors)} passed in 0.02s')
            return result
        self.log_override = prefix + step(0, first) + step(10, second) + timestamp(16, '##[group]Run echo done')
        self.job["completed_at"] = "2026-12-04T10:40:16Z"
        self.job["steps"].append({"status": "completed", "conclusion": "success",
                                  "started_at": "2026-12-04T10:40:09Z", "completed_at": "2026-12-04T10:40:15Z"})
        self.assertEqual(self.verify(), RUN)

    def test_passing_output_from_later_unrelated_step_cannot_fill_missing_selector(self):
        missing = FILES[self.card][-1]
        self.command_override = 'python -m pytest -q -rA -m "" ' + ' '.join(FILES[self.card][:-1])
        self.log_override = self.log() + timestamp(7, 'PASSED ' + missing + '::test_selected')
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_or_duplicate_anchor_refused(self):
        for change in ("wrong", ANCHOR_URL + "\njob-order: " + ANCHOR_URL):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.verify(self.receipt().replace(ANCHOR_URL, change))
        self.anchor["created_at"] = "2026-12-04T10:38:42Z"
        with self.assertRaisesRegex(ValueError, "attestation"):
            self.verify()

    def test_pre_order_run_and_job_refused(self):
        for target, key in ((self.run, "created_at"), (self.run, "run_started_at"), (self.job, "started_at")):
            original = target[key]
            target[key] = ANCHOR_TIME
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify()
            target[key] = original

    def test_wrong_platform_or_self_hosted_refused(self):
        for labels in (["ubuntu-latest"], ["self-hosted", "macos-latest"]):
            self.job["labels"] = labels
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                self.verify()
        self.job["labels"] = ["macos-latest"]
        self.job["runner_group_name"] = "self-hosted group"
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_image_os_and_job_name_refused(self):
        for key in ("runner-image", "runner-os", "job-name"):
            body = self.receipt()
            line = next(line for line in body.splitlines() if line.startswith(key + ":"))
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify(body.replace(line, key + ": forged"))

    def test_wrong_sha_checkout_attempt_or_job_refused(self):
        cases = [(self.run, "head_sha", "b" * 40), (self.job, "head_sha", "b" * 40),
                 (self.job, "run_attempt", 2), (self.job, "run_id", 98), (self.job, "conclusion", "failure")]
        for target, key, wrong in cases:
            old = target[key]; target[key] = wrong
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify()
            target[key] = old
        self.checkout = "b" * 40
        with self.assertRaisesRegex(ValueError, "native job"):
            self.verify()

    def test_missing_selector_or_result_refused(self):
        self.command_override = 'python -m pytest -q -rA -m "" ' + ' '.join(FILES[self.card][:2])
        with self.assertRaisesRegex(ValueError, "native job"):
            self.verify()
        self.command_override = None
        self.log_override = self.log().replace("3 passed in 0.02s", "0 passed in 0.02s")
        with self.assertRaises(ValueError):
            self.verify()

    def test_file_node_narrowing_cannot_stand_in_for_the_required_file(self):
        selectors = [path + "::test_selected" for path in FILES[self.card]]
        self.command_override = 'python -m pytest -q -rA -m "" ' + ' '.join(selectors)
        with self.assertRaisesRegex(ValueError, 'without node narrowing'):
            self.verify()

    def test_shell_composition_and_extra_script_refused(self):
        self.command_override = 'python -m pytest -q -rA -m "" ' + ' '.join(FILES[self.card]) + ' || true'
        with self.assertRaises(ValueError):
            self.verify()
        self.command_override = None
        self.log_override = self.log().replace('shell: /bin/bash -e {0}', 'echo ignored\nshell: /bin/bash -e {0}')
        with self.assertRaises(ValueError):
            self.verify()

    def test_windows_needs_explicit_executed_retained_handle(self):
        self.as_windows()
        body = self.receipt().replace('retained-handle: ' + RETAINED, 'retained-handle: missing')
        with self.assertRaises(ValueError):
            self.verify(body)
        self.log_override = self.log().replace('PASSED ' + RETAINED, 'SKIPPED ' + RETAINED)
        with self.assertRaises(ValueError):
            self.verify()

    def test_unavailable_skip_requires_truthful_claim(self):
        skip = 'SKIPPED [1] tests/test_local_worker_handoff.py:42: native facility unavailable'
        self.extra_output = [skip]
        with self.assertRaisesRegex(ValueError, 'unqualified-native'):
            self.verify()
        self.extra_receipt = f'unqualified-native: {skip}\nclaims left: {skip}\n'
        self.call_counts.clear()
        self.assertEqual(self.verify(), RUN)

    def test_run_change_during_read_refused(self):
        self.reread_mutation = lambda run: run.update(run_attempt=2)
        with self.assertRaisesRegex(ValueError, 'changed while proof was read'):
            self.verify()


if __name__ == '__main__':
    unittest.main()
