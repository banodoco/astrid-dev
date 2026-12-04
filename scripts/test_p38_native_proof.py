"""Offline native-job proof checks for the two Plan 38 continuations."""
import copy
import subprocess
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from p38_native_proof import ANCHOR_TIME, ANCHOR_URL, FILES, _LINUX_ONLY, _LINUX_SKIP_REASON, verify_native_proof

SHA = "a" * 40
RETAINED = "tests/test_windows_process_binding.py::test_windows_native_retained_handle_lifetime"
RUN = "https://github.com/banodoco/astrid-runtime/actions/runs/99/job/777"
PREFIX = ("python -m pytest -p pytest_timeout -o addopts= -o 'python_files=test_*.py' "
          "-o 'python_classes=Test*' -o 'python_functions=test_*' -o timeout=600 -v -rA -m \"\" ")
ENV = ["env:", "  PYTEST_ADDOPTS:", "  PYTEST_PLUGINS:", "  PYTEST_DISABLE_PLUGIN_AUTOLOAD: 1",
       "  PYTHONPATH:", "  PYTHONHOME:", "  PYTHONUSERBASE:", "  PYTHONOPTIMIZE:",
       "  PYTHONNOUSERSITE: 1", "  COVERAGE_PROCESS_START:", "  LD_PRELOAD:",
       "  DYLD_INSERT_LIBRARIES:", "  BASH_ENV:", "  ENV:"]


def timestamp(second, text):
    return f"2026-12-04T10:40:{second:02d}.0012345Z {text}\n"


class NativeProofTests(unittest.TestCase):
    def setUp(self):
        import p38_native_proof
        self._route_guard = p38_native_proof._require_verified_macos_evidence_route
        route = patch("p38_native_proof._require_verified_macos_evidence_route")
        route.start()
        self.addCleanup(route.stop)
        self._source_checker = p38_native_proof._verify_linux_only_source
        self._inventory_source_checker = p38_native_proof._verify_inventory_sources
        inventory_source = patch("p38_native_proof._verify_inventory_sources")
        inventory_source.start()
        self.addCleanup(inventory_source.stop)
        source = patch("p38_native_proof._verify_linux_only_source")
        source.start()
        self.addCleanup(source.stop)
        self.card = "38-02"
        self.approved_inventory = {"nodes": [path + "::test_selected" for path in FILES["38-02"]] + list(_LINUX_ONLY),
                                   "source_hashes": {path: "a" * 64 for path in FILES["38-02"]}}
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
        self.approved_retained = None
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
        self.approved_retained = RETAINED
        self.approved_inventory = None

    def receipt(self):
        selectors = list(FILES[self.card]) + ([self.retained] if self.retained else [])
        result = (f"job-order: {ANCHOR_URL}\njob-order-created-at: {ANCHOR_TIME}\njob: {RUN}\n"
                  f"job-name: native-proof\nrunner-image: {self.image}\nrunner-os: {self.os}\n"
                  f"commit: {SHA}\nresult: PASS\nselectors: {' '.join(selectors)}\n")
        if self.retained:
            result += f"retained-handle: {self.retained}\n"
        if self.card == "38-02":
            result += "".join(f"linux-only: {node}\n" for node in _LINUX_ONLY)
        return result + ('' if 'claims left:' in self.extra_receipt else 'claims left: none\n') + self.extra_receipt

    def log(self):
        if self.log_override is not None:
            return self.log_override
        selectors = list(FILES[self.card]) + ([self.retained] if self.retained else [])
        image, version = self.image.split()
        os_name, os_version = self.os.rsplit(" ", 1)
        command = self.command_override or (PREFIX + ' '.join(selectors))
        git = ('[command]"C:\\Program Files\\Git\\bin\\git.exe" log -1 --format=%H'
               if self.card == "38-03" else '[command]/usr/local/bin/git log -1 --format=%H')
        shell = ('''shell: C:\\Program Files\\PowerShell\\7\\pwsh.EXE -command ". '{0}'"'''
                 if self.card == "38-03" else 'shell: /bin/bash -e {0}')
        output = ["##[group]Runner Image Provisioner", "Hosted Compute Agent", "##[endgroup]",
                  "##[group]Operating System", os_name, os_version, "##[endgroup]",
                  "##[group]Runner Image", "Image: " + image, "Version: " + version,
                  "##[endgroup]", "Complete job name: native-proof", git, self.checkout,
                  "##[group]Run " + command, command, shell, *ENV, "##[endgroup]"]
        lines = "\ufeff" + "".join(timestamp(0, text) for text in output)
        nodes = [selector if "::" in selector else selector + "::test_selected" for selector in selectors]
        if self.card == "38-02":
            lines += timestamp(1, f"collected {len(nodes) + 3} items")
            lines += ''.join(timestamp(1, node + " PASSED [ 50%]") for node in nodes)
            lines += ''.join(timestamp(1, node + " SKIPPED (Linux only) [ 60%]") for node in _LINUX_ONLY)
        lines += ''.join(timestamp(1, "PASSED " + node) for node in nodes)
        if self.card == "38-02":
            lines += ''.join(timestamp(1, f"SKIPPED [1] {FILES[self.card][0]}:{line}: {_LINUX_SKIP_REASON}") for line in _LINUX_ONLY.values())
        lines += ''.join(timestamp(1, text) for text in self.extra_output)
        skipped = sum(int(text.split(']')[0].split('[')[1]) for text in self.extra_output if text.startswith("SKIPPED ["))
        skipped += 3 if self.card == "38-02" else 0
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
                                   api=self.api, read_log=lambda repo, job: self.log(),
                                   approved_retained=self.approved_retained, approved_inventory=self.approved_inventory)

    def test_default_plaintext_log_fetch_and_fail_closed_errors(self):
        expected = ["gh", "api", "--hostname", "github.com", "--method", "GET",
                    "/repos/banodoco/astrid-runtime/actions/jobs/777/logs"]
        with patch("subprocess.run", return_value=SimpleNamespace(returncode=0, stdout=self.log())) as run:
            self.assertEqual(verify_native_proof(card=self.card, sha=SHA, receipt=self.receipt(),
                                                 claims="none", api=self.api, approved_inventory=self.approved_inventory), RUN)
            run.assert_called_once_with(expected, capture_output=True, encoding="utf-8", timeout=60, check=False)
        for failure in (SimpleNamespace(returncode=1, stdout=""), subprocess.TimeoutExpired("gh", 60)):
            with self.subTest(failure=failure):
                kwargs = ({"side_effect": failure} if isinstance(failure, Exception)
                          else {"return_value": failure})
                with patch("subprocess.run", **kwargs), self.assertRaisesRegex(ValueError, "log unavailable"):
                    verify_native_proof(card=self.card, sha=SHA, receipt=self.receipt(), claims="none", api=self.api, approved_inventory=self.approved_inventory)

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
            command = PREFIX + ' '.join(selectors)
            result = ''.join(timestamp(at, text) for text in (
                '##[group]Run ' + command, command, 'shell: /bin/bash -e {0}', *ENV, '##[endgroup]'))
            nodes = [path + '::test_selected' for path in selectors]
            result += timestamp(at + 1, f"collected {len(nodes) + (3 if FILES[self.card][0] in selectors else 0)} items")
            result += ''.join(timestamp(at + 1, node + ' PASSED [ 50%]') for node in nodes)
            if FILES[self.card][0] in selectors:
                result += ''.join(timestamp(at + 1, node + ' SKIPPED (Linux only) [ 60%]') for node in _LINUX_ONLY)
            result += ''.join(timestamp(at + 1, 'PASSED ' + node) for node in nodes)
            if FILES[self.card][0] in selectors:
                result += ''.join(timestamp(at + 1, f'SKIPPED [1] {FILES[self.card][0]}:{line}: {_LINUX_SKIP_REASON}') for line in _LINUX_ONLY.values())
            suffix = ', 3 skipped' if FILES[self.card][0] in selectors else ''
            result += timestamp(at + 2, f'{len(selectors)} passed{suffix} in 0.02s')
            return result
        self.log_override = prefix + step(0, first) + step(10, second) + timestamp(16, '##[group]Run echo done')
        self.job["completed_at"] = "2026-12-04T10:40:16Z"
        self.job["steps"].append({"status": "completed", "conclusion": "success",
                                  "started_at": "2026-12-04T10:40:09Z", "completed_at": "2026-12-04T10:40:15Z"})
        self.assertEqual(self.verify(), RUN)

    def test_passing_output_from_later_unrelated_step_cannot_fill_missing_selector(self):
        missing = FILES[self.card][-1]
        self.command_override = PREFIX + ' '.join(FILES[self.card][:-1])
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
        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_selector_or_result_refused(self):
        self.command_override = PREFIX + ' '.join(FILES[self.card][:2])
        with self.assertRaises(ValueError):
            self.verify()
        self.command_override = None
        self.log_override = self.log().replace("3 passed, 3 skipped in 0.02s", "0 passed, 3 skipped in 0.02s")
        with self.assertRaises(ValueError):
            self.verify()

    def test_file_node_narrowing_cannot_stand_in_for_the_required_file(self):
        selectors = [path + "::test_selected" for path in FILES[self.card]]
        self.command_override = PREFIX + ' '.join(selectors)
        with self.assertRaisesRegex(ValueError, 'native job'):
            self.verify()

    def test_shell_composition_and_extra_script_refused(self):
        self.command_override = PREFIX + ' '.join(FILES[self.card]) + ' || true'
        with self.assertRaises(ValueError):
            self.verify()
        self.command_override = None
        self.log_override = self.log().replace('shell: /bin/bash -e {0}', 'echo ignored\nshell: /bin/bash -e {0}')
        with self.assertRaises(ValueError):
            self.verify()

    def test_inherited_or_ambiguous_test_environment_fails_closed(self):
        base = self.log()
        for old, new in (
            ("  PYTEST_ADDOPTS:", "  PYTEST_ADDOPTS: -k selected"),
            ("  PYTEST_PLUGINS:", "  PYTEST_PLUGINS: injected_plugin"),
            ("  PYTEST_DISABLE_PLUGIN_AUTOLOAD: 1", "  PYTEST_DISABLE_PLUGIN_AUTOLOAD: 0"),
            ("  PYTHONPATH:", "  PYTHONPATH: /tmp/shadow"),
            ("  PYTHONHOME:", "  PYTHONHOME: /tmp/custom"),
            ("  PYTHONUSERBASE:", "  PYTHONUSERBASE: /tmp/site"),
            ("  PYTHONOPTIMIZE:", "  PYTHONOPTIMIZE: 1"),
            ("  PYTHONNOUSERSITE: 1", "  PYTHONNOUSERSITE: 0"),
            ("  COVERAGE_PROCESS_START:", "  COVERAGE_PROCESS_START: /tmp/sitecustomize"),
            ("  BASH_ENV:", "  BASH_ENV: /tmp/bootstrap"),
            ("  LD_PRELOAD:", "  LD_PRELOAD: /tmp/inject.dylib"),
            ("  PYTEST_ADDOPTS:", "  PYTEST_ADDOPTS: \n2026-12-04T10:40:00.0012345Z   PYTEST_ADDOPTS: -k injected"),
            ("  PYTEST_PLUGINS:", "  PYTEST_PLUGINS: \n2026-12-04T10:40:00.0012345Z   COVERAGE_RCFILE: /tmp/coveragerc"),
        ):
            with self.subTest(env=old, replacement=new):
                self.log_override = base.replace(old, new, 1)
                with self.assertRaises(ValueError):
                    self.verify()
        self.log_override = ''.join(line for line in base.splitlines(keepends=True)
                                    if '  PYTEST_ADDOPTS:' not in line)
        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_or_narrowed_pytest_configuration_fails(self):
        for original in ("-o addopts= ", "-o 'python_files=test_*.py' ",
                         "-o 'python_classes=Test*' ", "-o 'python_functions=test_*' ",
                         "-o timeout=600 ", "-p pytest_timeout "):
            with self.subTest(removed=original):
                self.command_override = PREFIX.replace(original, '') + ' '.join(FILES[self.card])
                with self.assertRaises(ValueError):
                    self.verify()
        self.command_override = (PREFIX.replace('-o addopts=', "-o 'addopts=-k selected'")
                                 + ' '.join(FILES[self.card]))
        with self.assertRaises(ValueError):
            self.verify()

    def test_extra_or_traversal_selector_fails(self):
        for extra in ('tests/extra.py', 'tests/../test_windows_escape.py'):
            with self.subTest(extra=extra):
                self.command_override = PREFIX + ' '.join(FILES[self.card]) + ' ' + extra
                with self.assertRaises(ValueError):
                    self.verify()

    def test_deselection_and_duplicate_skips_fail_even_if_disclosed(self):
        self.log_override = self.log().replace('3 passed, 3 skipped in 0.02s', '3 passed, 3 skipped, 1 deselected in 0.02s')
        with self.assertRaises(ValueError):
            self.verify()
        self.log_override = None
        skip = 'SKIPPED [1] tests/test_local_worker_handoff.py:42: unavailable'
        self.extra_output = [skip, skip]
        self.extra_receipt = f'unqualified-native: {skip}\nclaims left: {skip}\n'
        with self.assertRaises(ValueError):
            self.verify()

    def test_deselected_attempt_cannot_be_hidden_by_later_valid_step(self):
        first = self.log().replace('3 passed, 3 skipped in 0.02s', '3 passed, 3 skipped, 1 deselected in 0.02s')
        command = PREFIX + ' '.join(FILES[self.card])
        second = ''.join(timestamp(10, text) for text in (
            '##[group]Run ' + command, command, 'shell: /bin/bash -e {0}', *ENV, '##[endgroup]'))
        second += ''.join(timestamp(11, 'PASSED ' + path + '::test_selected') for path in FILES[self.card])
        second += timestamp(12, '3 passed in 0.02s')
        self.log_override = first + second + timestamp(16, '##[group]Run echo done')
        self.job["completed_at"] = "2026-12-04T10:40:16Z"
        self.job["steps"].append({"status": "completed", "conclusion": "success",
                                  "started_at": "2026-12-04T10:40:09Z", "completed_at": "2026-12-04T10:40:15Z"})
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrapped_pytest_cannot_hide_behind_direct_proof(self):
        self.command_override = 'env PYTEST_ADDOPTS=bad ' + PREFIX + ' '.join(FILES[self.card])
        with self.assertRaisesRegex(ValueError, 'not canonical'):
            self.verify()

    def test_windows_needs_explicit_executed_retained_handle(self):
        self.as_windows()
        body = self.receipt().replace('retained-handle: ' + RETAINED, 'retained-handle: missing')
        with self.assertRaises(ValueError):
            self.verify(body)
        self.log_override = self.log().replace('PASSED ' + RETAINED, 'SKIPPED ' + RETAINED)
        with self.assertRaises(ValueError):
            self.verify()

    def test_windows_rejects_missing_or_different_independently_approved_node(self):
        self.as_windows()
        self.approved_retained = None
        with self.assertRaisesRegex(ValueError, "independent exact-tree approval"):
            self.verify()
        # The alternate looks like a valid Windows retained-handle test and is
        # both selected and reported PASS, but was not the independently reviewed node.
        self.approved_retained = RETAINED
        self.retained = "tests/test_windows_process_binding.py::test_windows_native_retained_handle_other"
        with self.assertRaisesRegex(ValueError, "independent exact-tree approval"):
            self.verify()

    def test_macos_rejects_stray_windows_approval(self):
        self.approved_retained = RETAINED
        with self.assertRaisesRegex(ValueError, "only to 38-03"):
            self.verify()

    def test_unavailable_skip_requires_truthful_claim(self):
        skip = 'SKIPPED [1] tests/test_local_worker_handoff.py:42: native facility unavailable'
        self.extra_output = [skip]
        with self.assertRaises(ValueError):
            self.verify()
        self.extra_receipt = f'unqualified-native: {skip}\nclaims left: {skip}\n'
        self.call_counts.clear()
        with self.assertRaises(ValueError):
            self.verify()

    def test_macos_three_linux_only_nodes_are_explicit_and_never_credited(self):
        self.assertEqual(self.verify(), RUN)
        for node in _LINUX_ONLY:
            with self.subTest(node=node):
                with self.assertRaisesRegex(ValueError, "receipt must record"):
                    self.verify(self.receipt().replace(f"linux-only: {node}\n", ""))
        with self.assertRaisesRegex(ValueError, "receipt must record"):
            self.verify(self.receipt() + f"linux-only: {next(iter(_LINUX_ONLY))}\n")
        node = next(iter(_LINUX_ONLY))
        self.log_override = self.log().replace(node + " SKIPPED", node + " PASSED", 1)
        with self.assertRaises(ValueError):
            self.verify()

    def test_macos_rejects_wrong_skip_reason_or_location_and_extra_nodes(self):
        original = self.log()
        for altered in (
            original.replace("[declared:linux-tree-custody]", "[declared:other]", 1),
            original.replace(f"{FILES['38-02'][0]}:35:", f"{FILES['38-02'][0]}:36:", 1),
            original.replace("collected 6 items", "collected 7 items", 1),
            original.replace("3 passed, 3 skipped", "4 passed, 3 skipped", 1),
            original.replace("3 passed, 3 skipped", "3 passed, 2 skipped", 1),
            original.replace("3 passed, 3 skipped", "3 passed, 3 skipped, 1 deselected", 1),
            original.replace("PASSED " + FILES['38-02'][1] + "::test_selected", "PASSED " + FILES['38-02'][0] + "::test_selected", 1),
            original.replace("::test_linux_observation_token_details_and_identity_parity SKIPPED", "::test_other SKIPPED", 1),
            original.replace("SKIPPED [1] " + FILES['38-02'][0] + ":35:", "SKIPPED [2] " + FILES['38-02'][0] + ":35:", 1),
        ):
            with self.subTest(change=altered[-150:]):
                self.assertNotEqual(altered, original)
                self.log_override = altered
                with self.assertRaises(ValueError):
                    self.verify()
        self.log_override = None

    def test_macos_rejects_nonverbose_or_cancelled_verbosity(self):
        for flags in ("", "-v -q"):
            self.command_override = PREFIX.replace("-v", flags) + ' '.join(FILES[self.card])
            with self.subTest(flags=flags), self.assertRaisesRegex(ValueError, "verbose"):
                self.verify()

    def test_source_applicability_fetch_is_exact_and_fail_closed(self):
        import base64
        import hashlib
        import p38_native_proof as native
        values = {"tests/test_process_binding_provider.py": b"reviewed provider", "tests/lanes.py": b"reviewed registry"}
        hashes = {path: hashlib.sha256(data).hexdigest() for path, data in values.items()}
        calls = []
        def api(method, endpoint):
            calls.append((method, endpoint))
            path = endpoint.split('/contents/', 1)[1].split('?', 1)[0]
            return {"path": path, "encoding": "base64", "content": base64.b64encode(values[path]).decode()}
        # Undo the fixture's mock locally to test the real, read-only source check.
        with patch.object(native, "_LINUX_ONLY_SOURCE", hashes):
            native._verify_linux_only_source = self._source_checker
            native._verify_linux_only_source(SHA, api)
            self.assertEqual(len(calls), 2)
            self.assertTrue(all(endpoint.endswith('?ref=' + SHA) for _, endpoint in calls))
            values['tests/lanes.py'] = b'changed registry'
            with self.assertRaisesRegex(ValueError, "differs"):
                native._verify_linux_only_source(SHA, api)

    def test_live_macos_route_is_unconditionally_closed(self):
        # All parser fixtures below are offline only; even valid-looking
        # inventory and logs cannot enable the production transition today.
        with patch("p38_native_proof._require_verified_macos_evidence_route", self._route_guard):
            with self.assertRaisesRegex(ValueError, "reviewer assignment and execution-time source provenance"):
                self.verify()
            self.assertEqual(self.call_counts, {})

    def test_exact_inventory_rejects_consistently_omitted_or_extra_node(self):
        expected = list(self.approved_inventory["nodes"])
        self.approved_inventory["nodes"] = expected + [FILES[self.card][1] + "::test_real_additional"]
        with self.assertRaisesRegex(ValueError, "source-reviewed exact-SHA inventory"):
            self.verify()
        self.approved_inventory["nodes"] = expected[:-1]
        with self.assertRaisesRegex(ValueError, "source-reviewed exact-SHA inventory"):
            self.verify()
        self.approved_inventory["nodes"] = expected + [expected[0]]
        with self.assertRaisesRegex(ValueError, "source-reviewed exact-SHA inventory"):
            self.verify()
        self.approved_inventory = None
        with self.assertRaisesRegex(ValueError, "source-reviewed exact-SHA inventory"):
            self.verify()

    def test_macos_parametrized_node_with_spaces_is_preserved(self):
        old = FILES[self.card][1] + "::test_selected"
        node = (FILES[self.card][1] + "::test_retained_binding_diagnostics_preserve_refusal"
                "[before-absent-stage=retained_child.before; identity=absent; mismatched_fields=none]")
        self.log_override = self.log().replace(old, node)
        self.approved_inventory["nodes"] = [node if item == old else item for item in self.approved_inventory["nodes"]]
        self.assertEqual(self.verify(), RUN)
        self.approved_inventory["nodes"] = [old if item == node else item for item in self.approved_inventory["nodes"]]
        with self.assertRaisesRegex(ValueError, "source-reviewed exact-SHA inventory"):
            self.verify()

    def test_inventory_source_hashes_are_read_at_exact_tested_commit(self):
        import base64
        import hashlib
        sources = {path: path.encode() for path in FILES["38-02"]}
        hashes = {path: hashlib.sha256(data).hexdigest() for path, data in sources.items()}
        endpoints = []
        def api(method, endpoint):
            endpoints.append(endpoint)
            path = endpoint.split('/contents/', 1)[1].split('?', 1)[0]
            return {"path": path, "encoding": "base64", "content": base64.b64encode(sources[path]).decode()}
        self._inventory_source_checker(SHA, api, hashes)
        self.assertEqual(len(endpoints), 3)
        self.assertTrue(all(endpoint.endswith('?ref=' + SHA) for endpoint in endpoints))
        sources[FILES["38-02"][1]] = b"changed"
        with self.assertRaisesRegex(ValueError, "differs"):
            self._inventory_source_checker(SHA, api, hashes)
        with self.assertRaisesRegex(ValueError, "all three"):
            self._inventory_source_checker(SHA, api, {})

    def test_run_change_during_read_refused(self):
        self.reread_mutation = lambda run: run.update(run_attempt=2)
        with self.assertRaisesRegex(ValueError, 'changed while proof was read'):
            self.verify()


if __name__ == '__main__':
    unittest.main()
