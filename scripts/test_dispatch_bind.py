"""Binding a RECONCILE receipt to a separately dispatched, exact-head hosted proof."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import task_dispatch as d
import test_ember_runner

RUN = 99901
SELECTORS = "tests/test_inputs.py"
TRAILER = "tests/test_inputs.py::test_one tests/test_inputs.py::test_two"
CASE_ONE = '<testcase classname="tests.test_inputs" name="test_one" time="0.1"/>'
CASE_TWO = '<testcase classname="tests.test_inputs" name="test_two" time="0.1"/>'
SKIPPED = ('<testcase classname="tests.test_inputs" name="test_two">'
           '<skipped type="pytest.skip"/></testcase>')
XML = f'<testsuites><testsuite name="tests/test_inputs.py" tests="2">{CASE_ONE}{CASE_TWO}</testsuite></testsuites>'
STAMP = "2026-12-15T10:00:00.1234567Z "
LOG = (f"{STAMP}Running {SELECTORS}\n"
       f"{STAMP}PASSED tests/test_inputs.py::test_one\n"
       f"{STAMP}PASSED tests/test_inputs.py::test_two\n"
       f"{STAMP}========== 2 passed in 0.10s ==========\n")
ARTIFACT = dict(id=7, name=f"focused-proof-{RUN}-1", expired=False)
JOB = dict(id=5, name="proof", run_id=RUN, run_attempt=1, head_sha="b" * 40, status="completed",
           conclusion="success")
RUN_INFO = dict(id=RUN, path=".github/workflows/focused-proof.yml", event="workflow_dispatch",
                repository={"full_name": "banodoco/astrid-agent"}, head_branch="task/125/RS1.18",
                head_sha="b" * 40, run_attempt=1, status="completed", conclusion="success",
                inputs={"selectors": SELECTORS})


class BindProofTests(unittest.TestCase):
    def stub(self, obj, name, value=None, **options):
        mock = patch.object(obj, name, return_value=value, **options)
        self.addCleanup(mock.stop)
        return mock.start()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.permit_file = home / "permit"
        s = self.spec = test_ember_runner.EmberRunnerTests()._spec(repo="banodoco/astrid-agent", proof=SELECTORS)
        self.base, self.head = "a" * 40, "b" * 40
        self.key = f"{s.plan}/{s.card}"
        self.holder = f"{s.lane}-{s.plan}-{s.card}-e1"
        self.branch = f"task/{self.key}"
        self.run_url = f"https://github.com/{s.repo}/actions/runs/{RUN}"
        self.comment_url = s.board_url + "#issuecomment-3"
        self.grant = dict(repo=s.repo, paths=["src"], claims_left="none")
        self.permit = dict(session="deploy", brief_sha256=hashlib.sha256(b"").hexdigest(), activation="approved",
                           expires="2099-01-01T00:00:00Z", cards={self.key: self.grant})
        self.permit_file.write_text(json.dumps(self.permit))
        self.args = SimpleNamespace(state_dir=home / "state", execute=None, permit=self.permit_file, plan=None,
                                    lane=None, base_dir=home, limit=1, bind_proof=self.key, run_id=RUN,
                                    holder=self.holder)
        job = d.Job(s, self.holder, "muse", d.runner.DEFAULT_MODEL, None, ("src",))
        # What run_card returns after its selector check refuses the pushed trailer.
        d.record(self.args.state_dir, job, "RECONCILE", reason="Proof trailer differs from the card",
                 base_sha=self.base, head_sha=self.head, worktree=str(home / "worktrees" / self.holder))
        self.receipt = self.args.state_dir / (self.holder + ".json")
        self.original = self.receipt.read_bytes()
        self.row = json.loads(self.original)
        self.binding = d.binding_path(self.args.state_dir, self.holder)
        self.message = f"Update\n\nProof: {TRAILER}\n"
        self.stub(d, "command", side_effect=lambda *a, **k: self.message if a[0] == "git" else "")
        self.remote = self.stub(d, "remote_base", self.base)
        self.stub(d.runner, "load_card_spec", s)
        self.stub(d.runner, "_fetch_origin")
        self.stub(d, "reservation", (SimpleNamespace(workspace=None, number=125), {}))
        self.stub(d.dev, "_dev_dispatcher_plan", True)
        self.stub(d.dev, "_dev_dispatcher", dict(session="deploy"))
        self.task = SimpleNamespace(progress="holder: " + self.holder)
        self.stub(d.dev, "_dev_task_row", self.task)
        self.stub(d.dev, "_dev_board_run", s.run_id)
        self.stub(d.dev, "_dev_done_cards", set())
        self.stub(d.dev, "_dev_role_ids", {s.orchestrator})
        self.stub(d.dev, "_dev_check_dependencies")
        self.comments = [
            dict(id=1, body=f"type: STATUS\n\n<!-- otto:plan:125:task:{s.card}:holder:{self.holder} -->"),
            dict(id=2, body=f"type: ACK\nreply_to: 1\n\nchat: ember:{self.holder}\nbase: {self.base}"),
        ]
        self.stub(d.dev, "_dev_comments", self.comments)
        self.run, self.job = dict(RUN_INFO), dict(JOB)
        self.artifacts, self.xml, self.log = [dict(ARTIFACT)], XML, LOG
        self.api = self.stub(d.runner, "_proof_api", side_effect=self.hosted)
        self.stub(d.runner, "_proof_download", side_effect=self.download)
        self.post = Mock(side_effect=self.comment)
        run = d.runner._run
        self.stub(d.runner, "_run", side_effect=lambda cmd, **kw: (
            run(cmd, **kw) if cmd[0] == "git" else self.post(cmd, **kw)))

    def hosted(self, repo, endpoint, deadline, *, payload=None):
        self.assertEqual(repo, self.spec.repo)
        if endpoint == f"actions/runs/{RUN}":
            return self.run
        if endpoint == f"actions/runs/{RUN}/attempts/1/jobs?per_page=100":
            return {"total_count": 1, "jobs": [self.job]}
        self.assertEqual(endpoint, f"actions/runs/{RUN}/artifacts?per_page=100")
        return {"total_count": len(self.artifacts), "artifacts": self.artifacts}

    def download(self, repo, endpoint, deadline):
        if endpoint == "actions/artifacts/7/zip":
            archive = io.BytesIO()
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("proof-1.xml", self.xml)
            return archive.getvalue()
        self.assertEqual(endpoint, "actions/jobs/5/logs")
        return self.log.encode()

    def comment(self, cmd, input_text, **kwargs):
        self.assertEqual(json.loads(self.binding.read_text())["status"], "PUBLISHING")
        self.assertEqual(cmd[:3], ["gh", "issue", "comment"])
        self.comments.append(dict(id=3, body=input_text))
        return SimpleNamespace(stdout=self.comment_url)

    def record(self):
        return json.loads(self.binding.read_text())

    def refused(self, message):
        """A refusal names its reason and leaves the receipt, the binding and the board as they were."""
        posts, binding = self.post.call_count, self.binding.read_bytes() if self.binding.exists() else None
        with self.assertRaisesRegex((ValueError, d.runner.ProofError), message):
            d.bind_proof(self.args)
        self.assertEqual(self.post.call_count, posts)
        self.assertEqual(self.binding.read_bytes() if self.binding.exists() else None, binding)

    def test_happy_path_binds_publishes_once_and_never_rewrites_the_receipt(self):
        report = d.bind_proof(self.args)
        binding = self.record()
        self.assertEqual(report, dict(holder=self.holder, status="READY-PROOF", run_id=RUN, run_url=self.run_url,
                                      comment=self.comment_url))
        self.assertEqual(binding["receipt_sha256"], hashlib.sha256(self.original).hexdigest())
        self.assertEqual({k: binding[k] for k in ("run_id", "run_url", "run_attempt", "proof_event", "head_sha",
                                                  "base_sha", "holder", "selectors", "branch", "receipt", "workflow")},
                         dict(run_id=RUN, run_url=self.run_url, run_attempt=1, proof_event="workflow_dispatch",
                              head_sha=self.head, base_sha=self.base, holder=self.holder, selectors=SELECTORS,
                              branch=self.branch, receipt=self.holder + ".json",
                              workflow=".github/workflows/focused-proof.yml"))
        self.assertIn("bound_at", binding)
        self.assertEqual(binding["tests"], 2)
        self.post.assert_called_once()
        self.assertIn(f"READY-PROOF {self.spec.repo} {self.branch} {self.head} {SELECTORS} ({self.run_url})",
                      self.comments[-1]["body"])
        self.assertIn(f"from_session: {self.holder}\n", self.comments[-1]["body"])
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.assertEqual(d.receipts(self.args.state_dir), [self.row])
        self.assertEqual(sorted(p.name for p in self.args.state_dir.iterdir()),
                         ["admission.lock", self.holder + ".binding.json", self.holder + ".json",
                          self.holder + ".proof.lock"])

    def test_second_bind_is_refused_by_reading_back_the_original_post(self):
        d.bind_proof(self.args)
        self.refused("already bound and published: " + self.comment_url)
        self.post.assert_called_once()
        self.args.run_id = RUN + 1
        self.refused("another run or receipt state")
        # A receipt edited after the binding leaves a binding of other bytes: nothing reads it as proof.
        d.save(self.receipt, dict(self.row, reason="edited"))
        self.assertEqual(d.bound_row(self.args.state_dir, json.loads(self.receipt.read_bytes())),
                         (json.loads(self.receipt.read_bytes()), None))
        self.assertIsNone(d.read_binding(self.args.state_dir, json.loads(self.receipt.read_bytes())))

    def test_refuses_moved_head_changed_run_wrong_results_or_wrong_holder_without_writes(self):
        def moved(clone, spec, head):
            raise ValueError("remote task head changed during proof")

        def other_file(log):
            return log.replace("tests/test_inputs.py::test_one", "tests/other.py::test_one")

        cases = [
            ("remote task head changed", dict(remote=moved)),
            ("destination moved", dict(remote="c" * 40)),
            ("different proof inputs", dict(run=dict(inputs={"selectors": TRAILER}))),
            ("different proof inputs", dict(run=dict(inputs={"selectors": SELECTORS, "ref": "refs/heads/x"}))),
            ("does not match expected workflow and head", dict(run=dict(event="push"))),
            ("does not match expected workflow and head", dict(run=dict(head_branch="task/125/other"))),
            ("does not match expected workflow and head", dict(run=dict(head_sha="c" * 40))),
            ("does not match expected workflow and head", dict(run=dict(path=".github/workflows/other.yml"))),
            ("does not match expected workflow and head", dict(run=dict(repository={"full_name": "o/r"}))),
            ("changed attempt", dict(run=dict(run_attempt=2))),
            ("hosted proof failure", dict(run=dict(conclusion="failure"))),
            ("hosted proof cancelled", dict(run=dict(conclusion="cancelled"))),
            ("has not completed", dict(run=dict(status="in_progress", conclusion=None))),
            ("mismatched or unsuccessful job", dict(job=dict(conclusion="skipped"))),
            ("mismatched or unsuccessful job", dict(job=dict(head_sha="c" * 40))),
            ("missing the proof job", dict(job=dict(name="unrelated"))),
            ("outside the whole-file selector", dict(log=other_file(LOG), xml=XML.replace("tests.test_inputs", "tests.other"))),
            ("skipped, failed or unreported", dict(xml=XML.replace(CASE_TWO, SKIPPED), log=LOG.replace("2 passed", "1 passed, 1 skipped"))),
            ("skipped, failed or unreported", dict(xml=XML.replace(CASE_ONE, ""))),
            ("not passes only", dict(log=LOG.replace("2 passed in", "2 passed, 3 deselected in"))),
            ("not passes only", dict(log=LOG.replace("2 passed in", "2 passed, 1 skipped in"))),
            ("not passes only", dict(log=LOG.replace("2 passed in", "1 passed, 1 xfailed in"))),
            ("not passes only", dict(log=LOG.replace("========== 2 passed in 0.10s ==========",
                                                     f"===== 1 passed in 0.1s =====\n{STAMP}===== 1 passed in 0.1s ====="))),  # Two runs.
            ("skipped, failed or unreported", dict(log="")),
            ("did not pass the pushed trailer", dict(message="Update\n\nProof: tests/test_inputs.py::test_three\n")),
            ("no unique focused-proof", dict(artifacts=[dict(ARTIFACT, name="other")])),
            ("no unique focused-proof", dict(artifacts=[dict(ARTIFACT, expired=True)])),
        ]
        for message, change in cases:
            with self.subTest(message=message, change=change):
                self.run = dict(RUN_INFO, **change.get("run", {}))
                self.job = dict(JOB, **change.get("job", {}))
                self.artifacts = change.get("artifacts", [dict(ARTIFACT)])
                self.xml = change.get("xml", XML)
                self.log = change.get("log", LOG)
                self.message = change.get("message", f"Update\n\nProof: {TRAILER}\n")
                self.remote.side_effect = None
                self.remote.return_value = self.base
                if "remote" in change:
                    if callable(change["remote"]):
                        self.remote.side_effect = change["remote"]
                    else:
                        self.remote.return_value = change["remote"]
                self.refused(message)
        self.assertFalse(self.binding.exists())
        self.args.holder = "someone-else"
        self.refused("its own --holder")
        self.assertFalse(self.binding.exists())

    def test_refuses_receipt_that_is_not_reconcile_or_disagrees_with_its_grant(self):
        for change, message in ((dict(status="READY-PROOF"), "receipt is READY-PROOF"),
                                (dict(status="BLOCKED"), "receipt is BLOCKED"),
                                (dict(status="PROOF_PENDING"), "receipt is PROOF_PENDING"),
                                (dict(head_sha="short"), "pinned base or selectors"),
                                (dict(paths=["other"]), "pinned base or selectors"),
                                (dict(claims_left="visual"), "pinned base or selectors")):
            with self.subTest(change=change):
                d.save(self.receipt, dict(self.row, **change))
                self.original = self.receipt.read_bytes()
                self.refused(message)
        d.save(self.receipt, self.row)
        self.original = self.receipt.read_bytes()
        for grant, message in ((dict(accept_sha=self.head), "original proof grant"),
                               (dict(base_sha="f" * 40), "pinned base")):
            with self.subTest(grant=grant):
                self.grant.update(grant)
                self.permit_file.write_text(json.dumps(self.permit))
                self.refused(message)
                for key in grant:
                    self.grant.pop(key)
        self.permit_file.write_text(json.dumps(self.permit))
        self.grant.update(integration="clean")  # A clean grant pins nothing.
        d.save(self.receipt, dict(self.row, base_sha="f" * 40))
        with self.assertRaisesRegex(ValueError, "destination moved"):
            d.bind_proof(self.args)
        self.assertFalse(self.binding.exists())

    def test_expired_or_changed_permit_refuses_before_any_read_of_github(self):
        self.permit["expires"] = "2020-01-01T00:00:00Z"
        self.permit_file.write_text(json.dumps(self.permit))
        self.refused("unexpired permission")
        self.api.assert_not_called()

    def test_crash_between_bind_and_publish_posts_once_on_the_rerun(self):
        with patch.object(d.runner, "focus_result", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                d.bind_proof(self.args)
        self.assertEqual(self.record()["status"], "BOUND")
        self.post.assert_not_called()
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.post.assert_called_once()
        self.assertEqual(self.receipt.read_bytes(), self.original)

    def test_crash_after_the_post_reads_back_the_original_without_reposting(self):
        save = d.save

        def interrupted(path, entry):
            if path == self.binding and entry.get("status") == "READY-PROOF":
                raise OSError("disk unavailable")
            save(path, entry)

        with patch.object(d, "save", interrupted):
            with self.assertRaises(OSError):
                d.bind_proof(self.args)
        self.assertEqual(self.record()["status"], "PUBLISHING")
        self.post.assert_called_once()
        report = d.bind_proof(self.args)
        self.assertEqual((report["status"], report["comment"]), ("READY-PROOF", self.comment_url))
        self.post.assert_called_once()
        self.assertEqual(self.receipt.read_bytes(), self.original)
        # A post that never reached the board is uncertain: it is never replayed.
        d.save(self.binding, dict(self.record(), status="PUBLISHING"))
        self.comments.pop()
        with self.assertRaisesRegex(ValueError, "uncertain publication"):
            d.bind_proof(self.args)
        self.post.assert_called_once()

    def test_failed_guard_writes_nothing_and_the_same_bind_still_succeeds_once(self):
        self.task.progress = "[ ] waiting on owner"  # A recorded task hold stops the holder check.
        self.refused("recorded task hold")
        self.assertFalse(self.binding.exists())
        self.task.progress = "holder: " + self.holder
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.post.assert_called_once()

    def test_normal_pass_accepts_the_bound_proof_and_persists_into_the_binding(self):
        d.bind_proof(self.args)
        self.grant.update(integration="clean", accept_sha=self.head)
        self.permit_file.write_text(json.dumps(self.permit))
        report = dict(lane=self.spec.lane, mode="programmatic", session="deploy",
                      brief_sha256=self.permit["brief_sha256"], candidates=[], attention=[], holds=[])
        args = SimpleNamespace(state_dir=self.args.state_dir, execute=self.permit_file, plan=int(self.spec.plan),
                               lane=None, base_dir=self.args.base_dir, limit=3, muse_cli_login=True)
        self.stub(d, "current")
        self.stub(d, "queue", report)
        self.stub(d, "check_upstream")
        self.stub(d.dev, "_dev_worker_ready", (None, SimpleNamespace(from_role="worker", from_session=self.holder),
                  (None, self.spec.repo, self.branch, self.head, f"{SELECTORS} ({self.run_url})", "none")))
        invoke = self.stub(d, "invoke", SimpleNamespace(ok=True))
        self.stub(d, "progress_pr", side_effect=lambda jobs, title, do: do(None, "branch") or "pr")
        green = patch.object(d.runner, "focus_green", wraps=d.runner.focus_green)
        self.green = green.start()
        self.addCleanup(green.stop)
        d.tick(args)
        self.assertEqual(self.record()["status"], "ACCEPTED", self.record().get("reason"))
        self.assertEqual(self.record()["closure_pr"], "pr")
        self.assertEqual(self.receipt.read_bytes(), self.original)
        invoke.assert_called_once()
        self.assertEqual(invoke.call_args.args[2][-2:], ["--ready-proof", self.comment_url])
        # Acceptance revalidated the bound run itself, as the bound workflow_dispatch.
        self.assertEqual(self.green.call_count, 1)
        self.assertEqual(self.green.call_args.kwargs["event"], "workflow_dispatch")
        self.assertEqual(self.green.call_args.kwargs["run_attempt"], 1)
        # A later pass accepts nothing more: the binding is no longer READY-PROOF.
        d.tick(args)
        self.assertEqual(self.green.call_count, 1)
        invoke.assert_called_once()

    def test_reconcile_receipt_without_a_published_valid_binding_is_not_accepted(self):
        binding = dict(self.record() if self.binding.exists() else {}, plan=self.spec.plan, card=self.spec.card,
                       repo=self.spec.repo, head_sha=self.head, base_sha=self.base, holder=self.holder,
                       run_id=RUN, run_url=self.run_url, proof_event="workflow_dispatch", selectors=SELECTORS,
                       receipt_sha256=hashlib.sha256(self.original).hexdigest())
        for change in (None, dict(status="BOUND"), dict(status="PUBLISHING"), dict(status="INTEGRATING"),
                       dict(status="READY-PROOF", comment=None), dict(status="RECONCILE", comment="x"),
                       dict(status="READY-PROOF", comment="x", receipt_sha256="0" * 64),
                       dict(status="READY-PROOF", comment="x", head_sha="c" * 40)):
            with self.subTest(change=change):
                if change is None:
                    self.binding.unlink(missing_ok=True)
                else:
                    d.save(self.binding, dict(binding, **change))
                self.assertEqual(d.bound_row(self.args.state_dir, self.row), (self.row, None))
        d.save(self.binding, dict(binding, status="READY-PROOF", comment="x"))
        row, found = d.bound_row(self.args.state_dir, self.row)
        self.assertEqual((row["status"], row["run_id"], row["run_url"], row["comment"], row["proof_event"],
                          row["selectors"]),
                         ("READY-PROOF", RUN, self.run_url, "x", "workflow_dispatch", SELECTORS))
        self.assertEqual(found["status"], "READY-PROOF")
        self.assertEqual(self.row["status"], "RECONCILE")  # The receipt itself is untouched.

    def test_cli_refuses_incomplete_or_combined_bind_options(self):
        run = self.stub(d, "bind_proof", dict(status="READY-PROOF"))
        complete = ["--bind-proof", self.key, "--run-id", str(RUN), "--holder", self.holder,
                    "--permit", str(self.permit_file)]
        for argv in (complete[:5], complete[:3] + complete[5:], ["--lane", "dependable", "--run-id", str(RUN)],
                     complete + ["--execute", str(self.permit_file)], complete + ["--preflight", str(self.permit_file)],
                     complete + ["--inspect"], complete[:1] + ["--status"] + complete[1:],
                     complete + ["--native-astra", "m"]):
            with self.subTest(argv=argv), patch("sys.argv", ["task_dispatch.py", *argv]):
                with self.assertRaises(SystemExit) as stop:
                    d.main()
                self.assertEqual(stop.exception.code, 2)
        run.assert_not_called()
        with patch("sys.argv", ["task_dispatch.py", *complete]):
            self.assertEqual(d.main(), 0)
        run.assert_called_once()


class TrailerNodeIdTests(unittest.TestCase):
    def test_node_ids_follow_the_workflow_rule(self):
        spaced = "tests/a/test_g.py::test_x[updates6-PreparationError-builder slots {'image': 9}]"
        self.assertEqual(d.trailer_node_ids(f"{TRAILER}\n{spaced}\n"), TRAILER.split() + [spaced])
        self.assertEqual(d.trailer_node_ids("tests/test_inputs.py"), [])
        self.assertEqual(d.trailer_node_ids("tests/test_inputs.py tests/test_inputs.py::test_one\n"),
                         ["tests/test_inputs.py::test_one"])


class ProofResultsTests(unittest.TestCase):
    def test_reads_junit_cases_and_pytest_lines_from_the_proof_job(self):
        import ember_runner
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("proof-1.xml", XML.replace(CASE_TWO, '<testcase classname="tests.test_inputs" name="test_two">'
                                                            '<failure message="assert"/></testcase>'))
            z.writestr("source-binding.json", "{}")
        jobs = {"total_count": 2, "jobs": [dict(id=4, name="setup"), dict(JOB)]}
        artifacts = {"artifacts": [dict(ARTIFACT)]}
        log = (f"{STAMP}PASSED tests/test_inputs.py::test_one\n{STAMP}FAILED tests/test_inputs.py::test_two\n"
               f"{STAMP}========== 1 passed, 1 failed in 0.1s ==========\n").encode()
        with patch.object(ember_runner, "_proof_api", side_effect=[jobs, artifacts]) as api, \
                patch.object(ember_runner, "_proof_download", side_effect=[archive.getvalue(), log]) as download:
            results = ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100)
        self.assertEqual(results, dict(cases=2, unpassed=1, passed=["tests/test_inputs.py::test_one"],
                                      summaries=["1 passed, 1 failed"]))
        self.assertEqual([c.args[1] for c in api.call_args_list],
                         [f"actions/runs/{RUN}/attempts/1/jobs?per_page=100",
                          f"actions/runs/{RUN}/artifacts?per_page=100"])
        self.assertEqual([c.args[1] for c in download.call_args_list], ["actions/artifacts/7/zip", "actions/jobs/5/logs"])
        with patch.object(ember_runner, "_proof_api", side_effect=[jobs, dict(artifacts=[])]), \
                patch.object(ember_runner, "_proof_download"):
            with self.assertRaisesRegex(ember_runner.ProofUnavailable, "no unique focused-proof-99901-1"):
                ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100)
