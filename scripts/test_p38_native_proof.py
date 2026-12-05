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
PREFIX = ("python -m pytest -p pytest_timeout -o addopts= -o 'python_files=test_*.py' "
          "-o 'python_classes=Test*' -o 'python_functions=test_*' -o timeout=600 -q -rA -m \"\" ")
ENV = ["env:", "  PYTEST_ADDOPTS:", "  PYTEST_PLUGINS:", "  PYTEST_DISABLE_PLUGIN_AUTOLOAD: 1",
       "  PYTHONPATH:", "  PYTHONHOME:", "  PYTHONUSERBASE:", "  PYTHONOPTIMIZE:",
       "  PYTHONNOUSERSITE: 1", "  COVERAGE_PROCESS_START:", "  LD_PRELOAD:",
       "  DYLD_INSERT_LIBRARIES:", "  BASH_ENV:", "  ENV:"]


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
                                   api=self.api, read_log=lambda repo, job: self.log(),
                                   approved_retained=self.approved_retained)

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
            command = PREFIX + ' '.join(selectors)
            result = ''.join(timestamp(at, text) for text in (
                '##[group]Run ' + command, command, 'shell: /bin/bash -e {0}', *ENV, '##[endgroup]'))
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
        with self.assertRaisesRegex(ValueError, "native job"):
            self.verify()

    def test_missing_selector_or_result_refused(self):
        self.command_override = PREFIX + ' '.join(FILES[self.card][:2])
        with self.assertRaisesRegex(ValueError, "native job"):
            self.verify()
        self.command_override = None
        self.log_override = self.log().replace("3 passed in 0.02s", "0 passed in 0.02s")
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
        self.log_override = self.log().replace('3 passed in 0.02s', '3 passed, 1 deselected in 0.02s')
        with self.assertRaises(ValueError):
            self.verify()
        self.log_override = None
        skip = 'SKIPPED [1] tests/test_local_worker_handoff.py:42: unavailable'
        self.extra_output = [skip, skip]
        self.extra_receipt = f'unqualified-native: {skip}\nclaims left: {skip}\n'
        with self.assertRaisesRegex(ValueError, 'authoritative supported disposition'):
            self.verify()

    def test_deselected_attempt_cannot_be_hidden_by_later_valid_step(self):
        first = self.log().replace('3 passed in 0.02s', '3 passed, 1 deselected in 0.02s')
        command = PREFIX + ' '.join(FILES[self.card])
        second = ''.join(timestamp(10, text) for text in (
            '##[group]Run ' + command, command, 'shell: /bin/bash -e {0}', *ENV, '##[endgroup]'))
        second += ''.join(timestamp(11, 'PASSED ' + path + '::test_selected') for path in FILES[self.card])
        second += timestamp(12, '3 passed in 0.02s')
        self.log_override = first + second + timestamp(16, '##[group]Run echo done')
        self.job["completed_at"] = "2026-12-04T10:40:16Z"
        self.job["steps"].append({"status": "completed", "conclusion": "success",
                                  "started_at": "2026-12-04T10:40:09Z", "completed_at": "2026-12-04T10:40:15Z"})
        with self.assertRaisesRegex(ValueError, 'authoritative supported disposition'):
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
        with self.assertRaisesRegex(ValueError, 'authoritative supported disposition'):
            self.verify()
        self.extra_receipt = f'unqualified-native: {skip}\nclaims left: {skip}\n'
        self.call_counts.clear()
        with self.assertRaisesRegex(ValueError, 'authoritative supported disposition'):
            self.verify()

    def test_run_change_during_read_refused(self):
        self.reread_mutation = lambda run: run.update(run_attempt=2)
        with self.assertRaisesRegex(ValueError, 'changed while proof was read'):
            self.verify()


class MacProofSourceTests(unittest.TestCase):
    def setUp(self):
        import base64
        import hashlib
        import p38_native_proof as proof
        self.proof = proof
        self.repo = proof.REPO
        self.source, self.event, self.agent = "a"*40, "b"*40, "c"*40
        self.source_tree, self.event_tree, self.agent_tree = "d"*40, "e"*40, "f"*40
        self.branch = "proof/38/02-macos-card-fixture"
        self.run = {"head_sha": self.event, "head_branch": self.branch, "event": "push",
                    "run_attempt": 1, "conclusion": "success", "path": proof._MACOS_WORKFLOW,
                    "repository": {"full_name": self.repo}, "head_repository": {"full_name": self.repo},
                    "head_commit": {"id": self.event, "tree_id": self.event_tree}}
        self.receipt = "event-commit: " + self.event + "\n"
        self.values = {}
        def blob(raw):
            oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            self.values[f"/repos/{self.repo}/git/blobs/{oid}"] = {
                "sha": oid, "size": len(raw), "encoding": "base64",
                "content": base64.b64encode(raw).decode()}
            return oid
        self.blob = blob
        old = [b"proof/38/02-macos-card-v2", b"e040fb405e311aef07e0a6a7ec3c0b7a89aa69fe",
               b"0012d05bff55ddb9466b4e2f0155dc9843c209d3", b"0e1543e0da2215db9cb3320cfd1083174c3c62a9",
               b"f5744c903c3d681518510204d8e2e3e96825144d"]
        template = b"\n".join([old[0]]*3 + old[1:]) + b"\n"
        normalized = b"\n".join([self.branch.encode()]*3 +
            [s.encode() for s in (self.source, self.source_tree, self.agent, self.agent_tree)]) + b"\n"
        self.template_oid = blob(template)
        self.workflow_oid = blob(normalized)
        self.addCleanup(patch.stopall)
        patch.object(proof, "_MACOS_TEMPLATE_BLOB", self.template_oid).start()
        patch.object(proof, "_MACOS_TEMPLATE_SHA256", hashlib.sha256(template).hexdigest()).start()
        for repo, oid, tree, parents in ((self.repo, self.source, self.source_tree, []),
            (self.repo, self.event, self.event_tree, [{"sha": self.source}]),
            ("banodoco/astrid-agent", self.agent, self.agent_tree, [])):
            self.values[f"/repos/{repo}/git/commits/{oid}"] = {"sha": oid, "tree": {"sha": tree}, "parents": parents}
        pin = blob((self.agent + "\n").encode())
        def entry(path, oid, mode="100644", kind="blob"):
            return {"path": path, "sha": oid, "mode": mode, "type": kind}
        source_entries = [entry("tests/astrid-agent.pin", pin), entry("runtime/example.py", "1"*40)]
        self.source_doc = {"sha": self.source_tree, "truncated": False, "tree": copy.deepcopy(source_entries)}
        self.event_doc = {"sha": self.event_tree, "truncated": False, "tree": copy.deepcopy(source_entries) +
                          [entry(proof._MACOS_WORKFLOW, self.workflow_oid)]}
        for doc in (self.source_doc, self.event_doc):
            self.values[f"/repos/{self.repo}/git/trees/{doc['sha']}?recursive=1"] = doc

    def api(self, method, path):
        self.assertEqual(method, "GET")
        self.assertIn(path, self.values)
        return copy.deepcopy(self.values[path])

    def verify(self):
        return self.proof._macos_proof_source(self.api, self.run, self.source, self.receipt)

    def test_exact_source_and_event_with_trusted_workflow(self):
        self.assertEqual(self.verify(), {"source": self.source, "source_tree": self.source_tree,
            "event": self.event, "branch": self.branch, "agent": self.agent, "agent_tree": self.agent_tree})

    def test_parent_must_be_only_exact_source(self):
        doc = self.values[f"/repos/{self.repo}/git/commits/{self.event}"]
        for parents in ([{"sha": "0"*40}], [{"sha": self.source}, {"sha": "0"*40}], []):
            with self.subTest(parents=parents):
                doc["parents"] = parents
                with self.assertRaisesRegex(ValueError, "single source parent"):
                    self.verify()

    def test_extra_or_changed_source_and_pin_and_modes_are_refused(self):
        original = copy.deepcopy(self.event_doc["tree"])
        for mutation in (lambda rows: rows.append({"path": "tests/added.py", "sha": "2"*40, "mode": "100644", "type": "blob"}),
                         lambda rows: rows[0].update(sha="2"*40),
                         lambda rows: rows[1].update(sha="2"*40),
                         lambda rows: rows[1].update(mode="100755"),
                         lambda rows: rows.append(copy.deepcopy(rows[1]))):
            self.event_doc["tree"] = copy.deepcopy(original)
            mutation(self.event_doc["tree"])
            with self.assertRaises(ValueError):
                self.verify()

    def test_arbitrary_workflow_cannot_self_attest(self):
        self.event_doc["tree"][-1]["sha"] = self.blob(b"echo forged checkout and passes")
        with self.assertRaisesRegex(ValueError, "trusted exact template"):
            self.verify()

    def test_trust_root_digest_and_truncated_trees_refused(self):
        with patch.object(self.proof, "_MACOS_TEMPLATE_SHA256", "0"*64):
            with self.assertRaisesRegex(ValueError, "trusted proof template differs"):
                self.verify()
        self.event_doc["truncated"] = True
        with self.assertRaisesRegex(ValueError, "complete Git tree"):
            self.verify()

    def test_run_metadata_not_caller_label(self):
        for key, wrong in (("head_branch", "main"), ("event", "workflow_dispatch"),
                           ("run_attempt", 2), ("conclusion", "failure"), ("path", "other.yml"),
                           ("head_repository", {"full_name": "other/repo"})):
            original = self.run[key]
            self.run[key] = wrong
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.verify()
            self.run[key] = original
        self.receipt = "event-commit: " + self.source
        with self.assertRaises(ValueError):
            self.verify()


class MacProofAccountingTests(unittest.TestCase):
    def setUp(self):
        import json
        import p38_native_proof as proof
        self.proof = proof
        self.source = {"event": "b"*40, "branch": "proof/38/02-macos-card-fixture", "source": "a"*40,
                       "source_tree": "c"*40, "agent": "d"*40, "agent_tree": "e"*40}
        self.job = {"name": "macos-card"}
        self.passed = [path + "::TestOwner::test_case[1]" for path in FILES["38-02"]]
        self.skips = sorted(proof._MACOS_OS_SKIPS)
        self.collected = self.passed + self.skips
        self.claims = "Linux-only: " + " ".join(self.skips)
        self.receipt = "os-skips: " + " ".join(self.skips)
        self.digest = "a"*64
        self.artifacts = {"total_count": 1, "artifacts": [{"name": "p38-02-macos-card-99-1",
            "expired": False, "id": 1, "size_in_bytes": 100, "digest": "sha256:" + self.digest}]}
        s = self.source
        self.outputs = {
            "Verify proof-only commit and detach exact Runtime": [
                "workflow-event-head=" + s["event"], "Runtime: " + s["source"],
                "Runtime tree: " + s["source_tree"], "Agent pin: " + s["agent"]],
            "Verify genuine proof-ref creation event": json.dumps({"event": "push", "repository": proof.REPO,
                "ref": "refs/heads/" + s["branch"], "created": True, "deleted": False,
                "after": s["event"], "before": "0"*40}, indent=2).splitlines(),
            "Checkout exact recorded Agent": ["Agent: " + s["agent"], "Agent tree: " + s["agent_tree"]],
            "Install same editable source pair as CI unit": ["pip check exit=0 tee exit=0"],
            "Verify exact nodeid accounting before card tests": [
                "ACCOUNTING SELFTEST: class + parameter ids, skip not credited, duplicate and missing node negatives PASS"],
            "Collect exact card files (all marks)": self.collected + ["6 tests collected in 0.1s", "collection pytest exit=0 tee exit=0"],
            "Run exact card files serially (all marks)": ["PASSED " + node for node in self.passed] +
                ["SKIPPED [1] " + node.split("::")[0] + ":1: " + proof._MACOS_SKIP_REASON for node in self.skips] +
                ["====== 3 passed, 3 skipped in 0.1s ======", "card pytest exit=0 tee exit=0"],
        }
        per_file = {path: {"collected": 4 if i == 0 else 1, "reported": 4 if i == 0 else 1,
                          "outcomes": {"passed": 1, **({"skipped": 3} if i == 0 else {})}}
                    for i, path in enumerate(FILES["38-02"])}
        empty = {"missing": [], "unexpected": [], "duplicate_expected": [], "duplicate_actual": []}
        self.summary = ["Collection exit: 0 pytest exit: 0",
            "Exact nodeid counts: " + repr({"passed": 3, "skipped": 3}) + " per file: " + repr(per_file),
            "Nodeid comparisons: " + repr({key: empty for key in ("execution_collection", "started",
                "finished", "setup", "teardown", "call")}),
            "JUnit: " + repr({"testcases": 6, "case_tags": {"skipped": 3},
                "suites": [{"tests": "6", "errors": "0", "failures": "0", "skipped": "3"}]})]
        for node in self.skips:
            reports = [{"nodeid": node, "when": "setup", "outcome": "skipped", "wasxfail": None,
                        "detail": proof._MACOS_SKIP_REASON},
                       {"nodeid": node, "when": "teardown", "outcome": "passed", "wasxfail": None}]
            self.summary.append("NOT A PASS: " + node + " skipped " + repr(reports))
        self.summary.append("All collected nodes accounted for; skipped nodes still require applicability disposition.")
        self.outputs["Account for exact collection, report nodeids and raw JUnit"] = self.summary
        self.lines = [(None, "SHA256 digest of uploaded artifact zip is " + self.digest)]

    def verify(self):
        with patch.object(self.proof, "_macos_step_output", side_effect=lambda lines, job, name, *a, **k: self.outputs[name]), \
             patch.object(self.proof, "_successful_step"):
            return self.proof._macos_proof_nodes(self.lines, self.job, self.source, self.receipt,
                self.claims, lambda method, path: self.artifacts, 99)

    def test_class_parameter_nodeids_and_only_declared_skips(self):
        self.assertEqual(self.verify(), (set(self.passed), set(FILES["38-02"])))

    def test_missing_duplicate_pass_and_extra_collection_rejected(self):
        name = "Run exact card files serially (all marks)"
        original = self.outputs[name][:]
        for rows in (original[1:], original + [original[0]], original + ["PASSED tests/not-selected.py::test_spoof"]):
            self.outputs[name] = rows
            with self.assertRaises(ValueError):
                self.verify()
        self.outputs[name] = original
        self.outputs["Collect exact card files (all marks)"].append(self.passed[0])
        with self.assertRaises(ValueError):
            self.verify()

    def test_unapproved_or_credited_skip_and_skip_receipt_refused(self):
        original = self.summary[:]
        for replacement in ("unexpected test skip", "xfail", "passed"):
            self.summary[:] = [line.replace(self.proof._MACOS_SKIP_REASON, replacement)
                               for line in original]
            with self.assertRaises(ValueError):
                self.verify()
        self.summary[:] = original
        self.receipt = "os-skips: " + " ".join(self.skips[:-1])
        with self.assertRaises(ValueError):
            self.verify()
        self.receipt = "os-skips: " + " ".join(self.skips)
        self.claims = "none"
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_checkout_event_and_artifact_are_refused(self):
        for name, i in (("Verify proof-only commit and detach exact Runtime", 1),
                        ("Checkout exact recorded Agent", 0), ("Verify genuine proof-ref creation event", 0)):
            old = self.outputs[name][i]
            self.outputs[name][i] = "forged"
            with self.assertRaises(ValueError):
                self.verify()
            self.outputs[name][i] = old
        self.artifacts["artifacts"][0]["digest"] = "sha256:" + "b"*64
        with self.assertRaises(ValueError):
            self.verify()

    def test_failed_or_incomplete_accounting_and_junit_refused(self):
        for i, replacement in ((0, "Collection exit: 0 pytest exit: 1"), (1, "Exact nodeid counts: {}"),
                               (2, "Nodeid comparisons: {}"), (3, "JUnit: {'testcases': 5}")):
            old = self.summary[i]
            self.summary[i] = replacement
            with self.assertRaises(ValueError):
                self.verify()
            self.summary[i] = old

    def test_displayed_script_output_not_credited(self):
        from datetime import datetime, timezone
        from p38_native_proof import _macos_step_output, _parse_lines
        step = {"name": "selected", "status": "completed", "conclusion": "success",
                "started_at": "2026-12-04T10:40:00Z", "completed_at": "2026-12-04T10:40:02Z"}
        job = {"steps": [step], "started_at": step["started_at"], "completed_at": step["completed_at"]}
        body = ["##[group]Run script", "echo selected-signature", "Runtime: forged",
                "shell: /bin/bash -e {0}", "env:", "##[endgroup]"]
        log = "".join(timestamp(0, line) for line in body) + timestamp(1, "Runtime: real")
        self.assertEqual(_macos_step_output(_parse_lines(log), job, "selected", "selected-signature"),
                         ["Runtime: real"])
        step["conclusion"] = "failure"
        with self.assertRaises(ValueError):
            _macos_step_output(_parse_lines(log), job, "selected", "selected-signature")


if __name__ == '__main__':
    unittest.main()
