"""Binding a RECONCILE receipt to a separately dispatched, exact-head hosted proof."""
import contextlib
import fcntl
import hashlib
import io
import json
import re
import tempfile
import unittest
import zipfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import task_dispatch as d
import authority_fixture
import test_ember_runner

RUN = 99901
SELECTORS = "tests/test_inputs.py"
TRAILER = "tests/test_inputs.py::test_one tests/test_inputs.py::test_two"
# What GitHub Actions run 49552227367 recorded for its `focused-proof.py` step, pytest's `-rA`
# summary and the artifact's source-binding.json.
HOSTED = Path(__file__).parent / "fixtures" / "focused-proof-log"
HOSTED_SELECTORS = "tests/packs/runpod/test_deferred_reset.py"
HOSTED_HEAD = "6c53a816d4fac2f27aa23de33964bd11d862556f"
CASE_ONE = '<testcase classname="tests.test_inputs" name="test_one" time="0.1"/>'
CASE_TWO = '<testcase classname="tests.test_inputs" name="test_two" time="0.1"/>'
SKIPPED = ('<testcase classname="tests.test_inputs" name="test_two">'
           '<skipped type="pytest.skip"/></testcase>')
XML = f'<testsuites><testsuite name="tests/test_inputs.py" tests="2">{CASE_ONE}{CASE_TWO}</testsuite></testsuites>'
STAMP = "2026-12-15T10:00:00.1234567Z "
INVOCATION = f"{STAMP}##[group]Run python -m pytest {SELECTORS} --junitxml=proof.xml\n"
LOG = (f"{STAMP}Running {SELECTORS}\n"
       f"{INVOCATION}"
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
# Agent PR #792: the `proof` job runs as `proof (main)` and `proof (remote)`; the remote part runs
# only the own-job file's selectors, and a part with none passes without running anything.
OWN_FILE = "tests/integrations/test_remote_machine_cpu.py"
PARTED_JOBS = ("proof (main)", "proof (remote)")

# astrid-runtime and astrid-app ship the stock `focused-proof.yml` (astrid-dev#6494): its proof step
# declares `PROOF_SELECTORS` and `REPORT_DIR` alone — no `PROOF_DESELECT`, no `FOCUSED_AGENT_SHA` —
# and its artifact holds `*.xml` only, so the run records no agent head of its own and the run
# object's own, already-matched head is the only head.
STOCK_SELECTORS = "tests/test_element_preview_tasks.py"
STOCK_NODES = ("tests/test_element_preview_tasks.py::test_alpha",
               "tests/test_element_preview_tasks.py::test_beta")


def stock_step(selectors):
    """The stock workflow's `focused-proof.py` step, as its `env:` records it: `PROOF_SELECTORS` and
    `REPORT_DIR`, with the runner's own PATH variables, and nothing else."""
    return (f"{STAMP}##[group]Run python3 .github/focused-proof.py\n"
            f"{STAMP}python3 .github/focused-proof.py\n"
            f"{STAMP}shell: /usr/bin/bash -e {{0}}\n"
            f"{STAMP}env:\n"
            f"{STAMP}  ASTRID_CHECKOUT: /home/runner/work/astrid-runtime/astrid-runtime/../astrid-agent\n"
            f"{STAMP}  PROOF_SELECTORS: {selectors}\n"
            f"{STAMP}  REPORT_DIR: /home/runner/work/_temp/focused-proof\n"
            f"{STAMP}##[endgroup]\n")


def stock_log(selectors, nodes):
    """The stock proof job log: its step, the `Running <selector>` line, one PASSED line per node,
    then pytest's final counts — what astrid-runtime run 52304849041 recorded."""
    return (stock_step(selectors) + f"{STAMP}Running {selectors}\n"
            + "".join(f"{STAMP}PASSED {node}\n" for node in nodes)
            + f"{STAMP}========== {len(nodes)} passed in 5.07s ==========\n")


def junit(nodes):
    cases = "".join(f'<testcase classname="{node.split("::")[0][:-3].replace("/", ".")}" '
                    f'name="{node.split("::")[-1]}" time="0.1"/>' for node in nodes)
    return f'<testsuites><testsuite name="pytest" tests="{len(nodes)}">{cases}</testsuite></testsuites>'


def part_step(part, selectors, head):
    """The `focused-proof.py` step of one part's job log, as that workflow's `env:` records it."""
    return (f"{STAMP}##[group]Run python3 .github/focused-proof.py\n{STAMP}python3 .github/focused-proof.py\n"
            f"{STAMP}env:\n  FOCUSED_PART: {part}\n  PROOF_SELECTORS: {selectors}\n  PROOF_DESELECT: \n"
            f"  FOCUSED_AGENT_SHA: {head}\n{STAMP}##[endgroup]\n")


def part_log(part, selectors, head, runs):
    """One part's job log: its step, a pytest run per selector it ran (`(selector, node ids)`), or the
    workflow's line that it has nothing to run, then the upload step."""
    body = "".join(f"{STAMP}Running {selector}\n" + "".join(f"{STAMP}PASSED {node}\n" for node in nodes)
                   + f"{STAMP}========== {len(nodes)} passed in 1.00s ==========\n" for selector, nodes in runs)
    idle = f"{STAMP}focused proof: no selector for part {part!r}; nothing to run\n" if not runs else ""
    return part_step(part, selectors, head) + idle + body + f"{STAMP}##[group]Run actions/upload-artifact@v4\n"


def artifact(nodes, binding):
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as z:
        if nodes:
            z.writestr("proof-1.xml", junit(nodes))
        z.writestr("reports/source-binding.json", json.dumps(binding))
    return archive.getvalue()


class BindProofTests(unittest.TestCase):
    def stub(self, obj, name, value=None, **options):
        mock = patch.object(obj, name, return_value=value, **options)
        self.addCleanup(mock.stop)
        return mock.start()

    def setUp(self):
        self.live = authority_fixture.install(self, None)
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
        self.live.source = self.permit_file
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
        # An empty brief contents read (plain REST) whose hash is the permit's.
        self.stub(d, "command", side_effect=lambda *a, **k: (
            self.message if a[0] == "git" else json.dumps({"content": ""})))
        self.remote = self.stub(d, "remote_base", self.base)
        self.stub(d, "require_destination_reached")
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
        # The artifact's `source-binding.json`: it names this head but no selectors, so the logged
        # pytest command alone names them while the binding proves which head was tested.
        self.source_binding = dict(head_sha=self.head)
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
                if self.source_binding is not None:
                    z.writestr("reports/source-binding.json", json.dumps(self.source_binding))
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

    def proof_of(self, node_ids, selectors):
        """The log and JUnit report of a proof run of exactly these node ids, run as `selectors`."""
        cases = []
        for node in node_ids:
            path, *names = node.split("::")
            classname = ".".join([path[:-3].replace("/", ".")] + names[:-1])
            cases.append(f'<testcase classname="{classname}" name="{names[-1]}" time="0.1"/>')
        xml = f'<testsuites><testsuite name="pytest" tests="{len(node_ids)}">{"".join(cases)}</testsuite></testsuites>'
        log = (f"{STAMP}##[group]Run python -m pytest {selectors} --junitxml=proof.xml\n"
               + "".join(f"{STAMP}PASSED {node}\n" for node in node_ids)
               + f"{STAMP}========== {len(node_ids)} passed in 135.66s (0:02:15) ==========\n")
        self.xml, self.log = xml, log
        self.source_binding = dict(head_sha=self.head, selectors=selectors.split())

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

    ACTIONS = ["claim", "reserve", "spawn", "relay", "push", "pr", "proof", "reap"]

    def test_binding_publishes_one_proof_post_only_while_proof_is_permitted(self):
        self.permit["actions"] = [a for a in self.ACTIONS if a != "proof"]
        self.permit_file.write_text(json.dumps(self.permit))
        self.refused("does not permit proof")      # zero posts, no binding, the receipt as it was
        self.assertFalse(self.binding.exists())
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.permit["actions"] = self.ACTIONS
        self.permit_file.write_text(json.dumps(self.permit))
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.post.assert_called_once()             # exactly one proof post

    def parted(self, selectors, *, jobs=PARTED_JOBS, artifacts=None, remote_job=None, remote_runs=None,
               main_log=None, remote_log=None, remote_head=None):
        """Serve a two-part proof (Agent PR #792) of `selectors`: the `main` job runs every selector that
        is not the own-job file's and `remote` the rest, each from its own artifact and log."""
        head = self.head
        own = [s for s in selectors.split() if s.split("::")[0] == OWN_FILE]
        rest = [s for s in selectors.split() if s.split("::")[0] != OWN_FILE]
        remote_runs = [(s, [s]) for s in own] if remote_runs is None else remote_runs
        main_runs = [(s, [s]) for s in rest]
        main_log = part_log("main", selectors, head, main_runs) if main_log is None else main_log
        remote_log = part_log("remote", selectors, head, remote_runs) if remote_log is None else remote_log
        served = [dict(JOB, id=5 + n, name=name) for n, name in enumerate(jobs)]
        if remote_job:
            next(j for j in served if j["name"] == "proof (remote)").update(remote_job)
        artifacts = artifacts or [dict(id=7, name=f"focused-proof-main-{RUN}-1", expired=False),
                                  dict(id=8, name=f"focused-proof-remote-{RUN}-1", expired=False)]
        archives = {7: artifact([n for _, nodes in main_runs for n in nodes], dict(head_sha=head)),
                    8: artifact([n for _, nodes in remote_runs for n in nodes], dict(head_sha=remote_head or head))}
        logs = {5: main_log, 6: remote_log}

        def api(repo, endpoint, deadline, **kwargs):
            if endpoint == f"actions/runs/{RUN}":
                return dict(RUN_INFO, inputs={"selectors": selectors})
            if endpoint == f"actions/runs/{RUN}/attempts/1/jobs?per_page=100":
                return {"total_count": len(served), "jobs": served}
            return {"total_count": len(artifacts), "artifacts": artifacts}

        def download(repo, endpoint, deadline):
            if endpoint.startswith("actions/artifacts/"):
                return archives[int(endpoint.split("/")[2])]
            return logs[int(endpoint.split("/")[2])].encode()

        self.api.side_effect = api
        self.stub(d.runner, "_proof_download", side_effect=download)
        self.spec = replace(self.spec, proof=selectors)
        d.runner.load_card_spec.return_value = self.spec
        self.message = f"Update\n\nProof: {selectors}\n"

    def test_two_part_proof_binds_when_each_part_proves_its_share(self):
        own, other = f"{OWN_FILE}::test_cpu", "tests/test_inputs.py::test_one"
        # The own-job file comes first in the trailer: the union keeps the run's recorded order.
        self.parted(f"{own} {other}")
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.assertEqual((self.record()["selectors"], self.record()["tests"]), (f"{own} {other}", 2))
        self.post.assert_called_once()
        # A part with no selector of its own passes without running anything; the other part is the proof.
        self.args.state_dir.joinpath(self.holder + ".binding.json").unlink()
        self.post.reset_mock(side_effect=True)
        self.post.side_effect = self.comment
        self.comments.pop()
        self.parted(TRAILER)
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.assertEqual((self.record()["selectors"], self.record()["tests"]), (TRAILER, 2))
        self.post.assert_called_once()

    def test_two_part_proof_refuses_a_mixed_partial_or_unproven_shape(self):
        own = f"{OWN_FILE}::test_cpu"
        selectors = f"{own} tests/test_inputs.py::test_one"
        head = self.head
        outside = "tests/test_other.py::test_x"
        lost = part_log("remote", selectors, head, [(own, [own])]).replace(
            f"{STAMP}========== 1 passed in 1.00s ==========\n", "")
        for message, change in (
                ("mixed or partial proof job set", dict(jobs=("proof (main)",))),
                ("mixed or partial proof job set", dict(jobs=("proof (main)", "proof (other)"))),
                ("mixed or partial proof job set", dict(jobs=("proof", *PARTED_JOBS))),
                ("mixed or partial proof job set", dict(jobs=("proof (main)", "proof (remote)", "proof (remote)"))),
                ("mismatched or unsuccessful job", dict(remote_job=dict(conclusion="failure"))),
                ("mismatched or unsuccessful job", dict(remote_job=dict(status="in_progress"))),
                ("mismatched or unsuccessful job", dict(remote_job=dict(head_sha="c" * 40))),
                ("no unique focused-proof-main-", dict(artifacts=[
                    dict(id=8, name=f"focused-proof-remote-{RUN}-1", expired=False)])),
                ("no unique focused-proof-remote-", dict(artifacts=[
                    dict(id=7, name=f"focused-proof-main-{RUN}-1", expired=False),
                    dict(id=8, name=f"focused-proof-remote-{RUN}-1", expired=False),
                    dict(id=9, name=f"focused-proof-remote-{RUN}-1", expired=False)])),
                ("names agent head", dict(remote_head="c" * 40)),
                # The remote job's pytest process was lost mid-file (astrid-dev#4565): no summary line.
                ("but its log shows 0 pytest summaries", dict(remote_log=lost)),
                ("not its own share", dict(remote_log=part_log("remote", selectors, head, [(outside, [outside])]))),
                ("does not record this job's part", dict(
                    remote_log=part_log("main", selectors, head, [(own, [own])]))),
                ("nothing to run but printed", dict(remote_log=part_step("remote", selectors, head)
                    + f"{STAMP}focused proof: no selector for part 'remote'; nothing to run\n"
                    + f"{STAMP}Running {own}\n")),
                # The remote part ran nothing although the trailer names its file: the union's counts fall short.
                ("not passes only", dict(remote_runs=[], remote_log=part_log("remote", selectors, head, []))),
                # The main part ran the remote part's own-job selector: the parts are not the #792 split.
                ("not its own share", dict(main_log=part_log("main", selectors, head, [(own, [own])]))),
                # A part whose log records no focused-proof step proves nothing on its own.
                ("exactly one focused-proof step", dict(
                    remote_log=f"{STAMP}##[group]Run actions/upload-artifact@v4\n")),
                # The unparted artifact beside the parted pair is a mixed shape.
                ("unexpected proof artifact", dict(artifacts=[
                    dict(id=7, name=f"focused-proof-main-{RUN}-1", expired=False),
                    dict(id=8, name=f"focused-proof-remote-{RUN}-1", expired=False),
                    dict(id=9, name=f"focused-proof-{RUN}-1", expired=False)])),
        ):
            with self.subTest(message=message, change=change):
                self.parted(selectors, **change)
                self.refused(message)
        self.assertFalse(self.binding.exists())
        self.post.assert_not_called()

    def test_second_bind_is_refused_by_reading_back_the_original_post(self):
        d.bind_proof(self.args)
        self.refused("already bound and published: " + self.comment_url)
        self.post.assert_called_once()
        self.args.run_id = RUN + 1
        self.refused("another run or receipt state")
        # A malformed sidecar, not a JSON object naming its status, is refused by name, never raised on.
        self.args.run_id = RUN
        original = self.binding.read_bytes()
        for content in ("[]", json.dumps({k: v for k, v in self.record().items() if k != "status"})):
            self.binding.write_text(content)
            self.refused("is malformed")
        self.binding.write_bytes(original)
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

    def test_a_stopped_lane_refuses_before_any_read_of_github(self):
        self.live.failure = d.AuthorityRefused("stop", "a RULING stops this lane")
        self.refused("stops this lane")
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
        self.stub(d, "progress_pr", side_effect=lambda jobs, title, do, state_dir: do(None, "branch") or "pr")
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
        complete = ["--bind-proof", self.key, "--run-id", str(RUN), "--holder", self.holder]
        for argv in (complete[:4], complete[:2] + complete[4:], ["--lane", "dependable", "--run-id", str(RUN)],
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

    def test_cli_bind_exits_nonzero_when_a_lock_is_busy(self):
        complete = ["task_dispatch.py", "--bind-proof", self.key, "--run-id", str(RUN), "--holder", self.holder,
                    "--state-dir", str(self.args.state_dir),
                    "--base-dir", str(self.args.base_dir)]
        deferred = {"deferred": "admission busy, retry next pass"}
        for lock_name in ("admission.lock", self.holder + ".proof.lock"):
            with self.subTest(lock=lock_name), (self.args.state_dir / lock_name).open("a") as held:
                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
                out = io.StringIO()
                with patch("sys.argv", complete), contextlib.redirect_stdout(out):
                    self.assertEqual(d.main(), 2)
                self.assertEqual(json.loads(out.getvalue()), deferred)
                self.assertFalse(self.binding.exists())
        with patch("sys.argv", complete), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(d.main(), 0)
        self.assertEqual(self.record()["status"], "READY-PROOF")

    def test_bind_refuses_another_dispatcher_session(self):
        dispatcher = d.dev._dev_dispatcher
        for other in (dict(session="other"), None):
            with self.subTest(dispatcher=other):
                dispatcher.return_value = other
                self.refused("wrong dispatcher")
                self.assertFalse(self.binding.exists())
        self.post.assert_not_called()
        dispatcher.return_value = dict(session="deploy")
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")

    def test_refuses_a_run_that_does_not_prove_the_cards_selector(self):
        """The run object omits `inputs`: a proof of other node ids or of a class is refused."""
        self.run.pop("inputs")
        eleven = [f"tests/test_inputs.py::test_{n}" for n in range(11)]
        grouped = ["tests/test_inputs.py::TestInputs::test_one", "tests/test_inputs.py::TestInputs::test_two"]
        for node_ids, selectors in ((eleven, " ".join(eleven)), (grouped, "tests/test_inputs.py::TestInputs")):
            with self.subTest(selectors=selectors):
                self.proof_of(node_ids, selectors)
                self.message = f"Update\n\nProof: {' '.join(node_ids)}\n"
                self.refused("proof selector is not proven")
                self.assertFalse(self.binding.exists())
        # Nothing in the proof names its selectors: the run object alone cannot. The binding
        # still names the head, so only the selectors are missing.
        self.xml, self.log, self.source_binding = XML, LOG.replace(INVOCATION, ""), dict(head_sha=self.head)
        self.message = f"Update\n\nProof: {TRAILER}\n"
        self.refused("proof selector is not proven")
        # A record naming another head is refused outright.
        self.source_binding = dict(sha="c" * 40, selectors=SELECTORS)
        self.refused("names agent head")
        # Results that look right do not outweigh a record naming other selectors.
        self.source_binding = dict(head_sha=self.head, selectors=TRAILER.split())
        self.refused("proof selector is not proven")
        self.assertFalse(self.binding.exists())
        self.post.assert_not_called()

    def test_artifact_source_binding_proves_the_whole_file_selector(self):
        self.run.pop("inputs")
        self.source_binding = dict(head_sha=self.head, selectors=SELECTORS)
        self.log = LOG.replace(INVOCATION, "")  # No command line: only the artifact names the selectors.
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.assertEqual(self.record()["selectors"], SELECTORS)

    def focused_run(self, step=None):
        """The hosted proof as run 49552227367 recorded it, for this attempt's head: a job log of
        the `focused-proof.py` step then pytest's summary, and an artifact whose `source-binding.json`
        names the head under `checkouts.agent` and has no selectors key. The JUnit report holds the
        summary's PASSED cases."""
        step = (HOSTED / "step.txt").read_text() if step is None else step
        step = step.replace(HOSTED_HEAD, self.head)
        summary = (HOSTED / "summary.txt").read_text()
        passed = re.findall(r"PASSED (\S+)", summary)
        cases = "".join(f'<testcase classname="{node.split("::")[0][:-3].replace("/", ".")}" '
                        f'name="{node.split("::")[1]}" time="1.0"/>' for node in passed)
        self.xml = f'<testsuites><testsuite name="pytest" tests="{len(passed)}">{cases}</testsuite></testsuites>'
        self.log = step + summary
        binding = (HOSTED / "source-binding.json").read_text().replace(HOSTED_HEAD, self.head)
        self.source_binding = json.loads(binding)
        self.spec = replace(self.spec, proof=HOSTED_SELECTORS)
        d.runner.load_card_spec.return_value = self.spec
        self.message = f"Update\n\nProof: {HOSTED_SELECTORS}\n"
        self.run.pop("inputs", None)

    def test_hosted_focused_proof_step_proves_the_whole_file_selector(self):
        self.focused_run()
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.assertEqual((self.record()["selectors"], self.record()["tests"]), (HOSTED_SELECTORS, 11))
        self.post.assert_called_once()

    def test_focused_proof_step_that_did_not_run_the_whole_selector_is_refused(self):
        step = (HOSTED / "step.txt").read_text()
        other = "tests/packs/runpod/test_other.py"
        for changed, reason in (
                (step.replace("PROOF_DESELECT: ", f"PROOF_DESELECT: {HOSTED_SELECTORS}::test_x"), "deselected"),
                (step.replace("PROOF_DESELECT: ", "PROOF_DESELECT: -k not_slow"), "deselected"),
                (step.replace(f"Running {HOSTED_SELECTORS}", f"Running {other}"),
                 f"not 'Running {HOSTED_SELECTORS}'"),
                (step.replace("  PROOF_SELECTORS: ", f"  PROOF_SELECTORS: {other}\n  PROOF_SELECTORS: "),
                 "more than once"),
                (step.replace("  PROOF_DESELECT: \n", ""), "one PROOF_DESELECT"),
                (step.replace("##[endgroup]\n", ""), "never closes"),
        ):
            with self.subTest(reason=reason):
                self.focused_run(step=changed)
                self.refused(reason)
        # A step header alone, or a `Running` line alone, proves nothing.
        self.focused_run(step=step.replace("  PROOF_SELECTORS: " + HOSTED_SELECTORS + "\n", ""))
        self.refused("not proven")
        # The artifact's record names another agent head than the receipt's.
        for agent in (dict(head="c" * 40), dict(expected="c" * 40), dict(head="c" * 40, expected="c" * 40)):
            with self.subTest(agent=agent):
                self.focused_run()
                self.source_binding["checkouts"]["agent"].update(agent)
                self.refused("names agent head")
        # A record and a step that name different selectors disagree.
        self.focused_run()
        self.source_binding["selectors"] = other
        self.refused("disagree")
        self.assertFalse(self.binding.exists())
        self.post.assert_not_called()

    def test_command_line_proves_the_whole_file_selector(self):
        self.run.pop("inputs")
        # Only the logged command names the selectors; the binding names the head it tested.
        self.source_binding = dict(head_sha=self.head)
        self.log = LOG.replace(INVOCATION, f"{STAMP}python3 -m pytest -q {SELECTORS} --junitxml=proof.xml\n")
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")

    def test_focused_proof_without_a_matching_head_record_is_refused(self):
        # A different FOCUSED_AGENT_SHA and no source-binding proves some other head was tested.
        self.focused_run()
        self.source_binding = None
        self.log = self.log.replace(f"FOCUSED_AGENT_SHA: {self.head}", f"FOCUSED_AGENT_SHA: {'c' * 40}")
        self.refused("the proof records no agent head")
        # No FOCUSED_AGENT_SHA and no source-binding records no head at all.
        self.focused_run()
        self.source_binding = None
        self.log = "\n".join(line for line in self.log.splitlines() if "FOCUSED_AGENT_SHA:" not in line) + "\n"
        self.refused("the proof records no agent head")
        self.assertFalse(self.binding.exists())
        # The step's own FOCUSED_AGENT_SHA naming this head proves it without a source-binding.
        self.focused_run()
        self.source_binding = None
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.assertEqual(self.record()["selectors"], HOSTED_SELECTORS)

    def stock_runtime_run(self, repo="banodoco/astrid-runtime", selectors=STOCK_SELECTORS, nodes=STOCK_NODES):
        """Rebind this attempt's receipt to `repo`'s stock `focused-proof.yml` run of `selectors`
        (astrid-dev#6494): the proof step declares `PROOF_SELECTORS` and `REPORT_DIR` alone, the
        artifact holds `*.xml` only, and the run names no agent head of its own."""
        self.spec = replace(self.spec, repo=repo, proof=selectors)
        d.runner.load_card_spec.return_value = self.spec
        self.grant = dict(repo=repo, paths=["src"], claims_left="none")
        self.permit["cards"] = {self.key: self.grant}
        self.permit_file.write_text(json.dumps(self.permit))
        job = d.Job(self.spec, self.holder, "muse", d.runner.DEFAULT_MODEL, None, ("src",))
        d.record(self.args.state_dir, job, "RECONCILE", reason="Proof trailer differs from the card",
                 base_sha=self.base, head_sha=self.head,
                 worktree=str(self.args.base_dir / "worktrees" / self.holder))
        self.original, self.row = self.receipt.read_bytes(), json.loads(self.receipt.read_bytes())
        self.run = dict(RUN_INFO, repository={"full_name": repo})
        self.run.pop("inputs", None)
        self.artifacts, self.source_binding = [dict(ARTIFACT)], None
        self.xml, self.log = junit(list(nodes)), stock_log(selectors, nodes)
        self.message = f"Update\n\nProof: {' '.join(nodes)}\n"

    def test_stock_runtime_proof_without_a_deselect_or_head_record_binds(self):
        """The stock workflow records no `PROOF_DESELECT` and no `FOCUSED_AGENT_SHA`
        (astrid-dev#6494); the proof still binds, on the run object's own head and the selectors it
        proved, so every astrid-runtime card can bind again with zero workflow edits."""
        self.stock_runtime_run()
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        self.assertEqual((self.record()["repo"], self.record()["selectors"], self.record()["tests"]),
                         ("banodoco/astrid-runtime", STOCK_SELECTORS, len(STOCK_NODES)))
        self.post.assert_called_once()

    def test_stock_runtime_proof_still_refuses_a_deselection_duplicate_or_other_selector(self):
        for mutate, message in (
                # A stock run that starts deselecting is not tolerated: the empty-deselect rule holds.
                (lambda log: log.replace("  REPORT_DIR:", "  PROOF_DESELECT: -k not_slow\n  REPORT_DIR:"),
                 "deselected"),
                (lambda log: log.replace(f"  PROOF_SELECTORS: {STOCK_SELECTORS}",
                                         f"  PROOF_SELECTORS: tests/test_other.py\n"
                                         f"  PROOF_SELECTORS: {STOCK_SELECTORS}"),
                 "more than once"),
                (lambda log: log.replace(f"Running {STOCK_SELECTORS}", "Running tests/test_other.py"),
                 f"not 'Running {STOCK_SELECTORS}'"),
        ):
            with self.subTest(message=message):
                self.stock_runtime_run()
                self.log = mutate(self.log)
                self.refused(message)
        self.assertFalse(self.binding.exists())
        self.post.assert_not_called()

    def test_summaries_may_count_warnings_and_a_clock_but_nothing_else(self):
        self.log = LOG.replace("2 passed in 0.10s", "2 passed, 2 warnings in 135.66s (0:02:15)")
        self.assertEqual(d.bind_proof(self.args)["status"], "READY-PROOF")
        results = dict(cases=2, unpassed=0, passed=TRAILER.split())
        detail = dict(cases=[("tests.test_inputs", "test_one"), ("tests.test_inputs", "test_two")])
        for summary in ("2 passed, 1 warning", "2 passed"):
            with self.subTest(summary=summary):
                d.check_proof_results(dict(results, summaries=[summary]), SELECTORS, TRAILER.split(), detail)
        for summary in ("2 passed, 1 skipped", "1 passed, 1 xfailed", "2 passed, 3 deselected",
                        "1 passed, 1 error", "2 warnings", "2 passed, 1 failed", "0 passed, 2 warnings"):
            with self.subTest(summary=summary), self.assertRaisesRegex(ValueError, "not passes only"):
                d.check_proof_results(dict(results, summaries=[summary]), SELECTORS, TRAILER.split(), detail)

    def test_junit_report_not_printed_output_decides_what_passed(self):
        """Under `-rA`, output a test prints is logged like pytest's own PASSED lines."""
        other = '<testcase classname="tests.test_inputs" name="test_other" time="0.1"/>'
        forged = (f"{STAMP}PASSED tests/test_inputs.py::test_one\n"
                  f"{STAMP}PASSED tests/test_inputs.py::test_two\n"  # Printed by test_one's captured output.
                  f"{STAMP}========== 2 passed in 0.10s ==========\n")
        self.xml, self.log = XML.replace(CASE_TWO, other), forged
        self.refused("proof report lacks the pushed trailer's tests/test_inputs.py::test_two")
        self.message = f"Update\n\nProof: tests/test_inputs.py::test_one\n"
        self.refused("cases outside the selectors or the log's PASSED lines: tests/test_inputs.py::test_other")
        self.assertFalse(self.binding.exists())
        ids = d.junit_node_ids([("tests.test_inputs", "test_one"), ("tests.test_inputs.TestInputs", "test_two"),
                                ("tests.other", "test_x")], "tests/test_inputs.py tests/test_inputs.py::TestInputs")
        self.assertEqual(ids, ["tests/test_inputs.py::test_one", "tests/test_inputs.py::TestInputs::test_two", None])
        detail = dict(cases=[("tests.test_inputs", "test_one"), ("tests.test_inputs", "test_two")])
        d.check_proof_results(dict(cases=2, unpassed=0, passed=TRAILER.split(), summaries=["2 passed"]), SELECTORS,
                              TRAILER.split(), detail)

    def test_bound_proof_finishes_integration_after_the_base_moves(self):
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
        self.stub(d, "clean_forward", ("d" * 40, None))
        self.stub(d.runner, "push_focus", 11)
        green = self.stub(d.runner, "focus_green", True)
        self.stub(d.runner, "dispatch_focus")
        invoke = self.stub(d, "invoke", SimpleNamespace(ok=True))
        self.stub(d, "progress_pr", side_effect=lambda jobs, title, do, state_dir: do(None, "branch") or "pr")
        self.remote.return_value = "c" * 40
        d.tick(args)
        binding = self.record()
        self.assertEqual({k: binding[k] for k in ("status", "forward_sha", "forward_base", "forward_event")},
                         dict(status="PROVING", forward_sha="d" * 40, forward_base="c" * 40, forward_event="push"))
        self.assertIsNone(binding["forward_run"])
        self.assertEqual(d.receipts(self.args.state_dir), [self.row])
        # The next pass reads PROVING and its merge back from the binding and finishes.
        d.tick(args)
        self.assertEqual((self.record()["status"], self.record()["forward_run"], self.record()["closure_pr"]),
                         ("ACCEPTED", 11, "pr"), self.record().get("reason"))
        invoke.assert_called_once()
        self.assertEqual(invoke.call_args.args[2][-4:], ["--forward-merge", "d" * 40, "--forward-run", "11"])
        self.assertEqual(green.call_args.kwargs["event"], "push")
        self.assertEqual(self.receipt.read_bytes(), self.original)
        self.assertEqual(d.bound_row(self.args.state_dir, self.row), (self.row, None))  # ACCEPTED binds no more

    def test_bound_row_reads_back_the_binding_integration_fields(self):
        updated = "2099-01-01T00:00:00+00:00"
        for status in ("READY-PROOF", "INTEGRATING", "PROVING"):
            binding = dict(status=status, comment="x", run_id=RUN, run_url=self.run_url, holder=self.holder,
                           proof_event="workflow_dispatch", selectors=SELECTORS, plan=self.spec.plan,
                           card=self.spec.card, repo=self.spec.repo, head_sha=self.head, base_sha=self.base,
                           receipt_sha256=hashlib.sha256(self.original).hexdigest(), forward_sha="d" * 40,
                           updated=updated)
            with self.subTest(status=status):
                d.save(self.binding, binding)
                row, found = d.bound_row(self.args.state_dir, self.row)
                self.assertEqual((row["status"], row["forward_sha"], row["updated"], row["comment"]),
                                 (status, "d" * 40, updated, "x"))
                self.assertEqual(found["status"], status)
                self.assertEqual(self.row["status"], "RECONCILE")  # The receipt itself is untouched.
        d.save(self.binding, dict(binding, status="ACCEPTED"))
        self.assertEqual(d.bound_row(self.args.state_dir, self.row), (self.row, None))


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
        # The workflow colours its final counts; the lines are matched without ANSI escapes.
        log = (f"{STAMP}PASSED tests/test_inputs.py::test_one\n{STAMP}FAILED tests/test_inputs.py::test_two\n"
               f"{STAMP}\x1b[32m========== 1 passed, 1 failed in 0.1s ==========\x1b[0m\n").encode()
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

    def test_two_part_proof_is_read_per_part_and_united(self):
        import ember_runner
        own, other = f"{OWN_FILE}::test_cpu", "tests/test_inputs.py::test_one"
        selectors = f"{other} {own}"
        jobs = [dict(JOB, id=5, name="proof (main)"), dict(JOB, id=6, name="proof (remote)")]
        artifacts = [dict(id=7, name=f"focused-proof-main-{RUN}-1", expired=False),
                      dict(id=8, name=f"focused-proof-remote-{RUN}-1", expired=False)]
        downloads = [artifact([other], dict(head_sha="b" * 40)),
                     part_log("main", selectors, "b" * 40, [(other, [other])]).encode(),
                     artifact([own], dict(head_sha="b" * 40)),
                     part_log("remote", selectors, "b" * 40, [(own, [own])]).encode()]
        detail = {}
        with patch.object(ember_runner, "_proof_api", side_effect=[{"jobs": jobs}, {"artifacts": artifacts}]), \
                patch.object(ember_runner, "_proof_download", side_effect=downloads) as download:
            results = ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100, detail=detail)
        self.assertEqual(results, dict(cases=2, unpassed=0, passed=[other, own],
                                      summaries=["1 passed", "1 passed"]))
        self.assertEqual([c.args[1] for c in download.call_args_list],
                         ["actions/artifacts/7/zip", "actions/jobs/5/logs",
                          "actions/artifacts/8/zip", "actions/jobs/6/logs"])
        self.assertEqual([piece["focused"] for piece in detail["parts"]], [[[other]], [[own]]])
        self.assertEqual((detail["focused_order"], detail["source_binding"]),
                         ([other, own], None))
        # The union is in the run's recorded order, each part's binding naming the head.
        self.assertEqual(ember_runner.proven_selectors(detail, "b" * 40), selectors)
        with self.assertRaisesRegex(ember_runner.ProofError, "names agent head"):
            ember_runner.proven_selectors(detail, "c" * 40)
        # A selector both parts record is refused: the parts must divide the proof between them.
        detail["parts"][1]["focused"] = [[other]]
        with self.assertRaisesRegex(ember_runner.ProofError, "parts both ran tests/test_inputs.py::test_one"):
            ember_runner.proven_selectors(detail, "b" * 40)
        # A part whose log says it has nothing to run while it printed a selector proves nothing.
        idle = f"{STAMP}focused proof: no selector for part 'remote'; nothing to run\n"
        forged = part_step("remote", selectors, "b" * 40) + idle + f"{STAMP}Running {own}\n"
        with patch.object(ember_runner, "_proof_api", side_effect=[{"jobs": jobs}, {"artifacts": artifacts}]), \
                patch.object(ember_runner, "_proof_download", side_effect=[
                    downloads[0], downloads[1], downloads[2], forged.encode()]), \
                self.assertRaisesRegex(ember_runner.ProofError, "nothing to run"):
            ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100)
        # A missing or duplicated part artifact, like the single job's, is an unreadable proof.
        with patch.object(ember_runner, "_proof_api", side_effect=[{"jobs": jobs}, {"artifacts": artifacts[1:]}]), \
                patch.object(ember_runner, "_proof_download"), \
                self.assertRaisesRegex(ember_runner.ProofUnavailable, "no unique focused-proof-main-"):
            ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100)

    def test_two_part_proof_refuses_wrong_part_failed_part_and_mixed_artifacts(self):
        import ember_runner
        own, other = f"{OWN_FILE}::test_cpu", "tests/test_inputs.py::test_one"
        selectors, head = f"{other} {own}", "b" * 40
        jobs = [dict(JOB, id=5, name="proof (main)"), dict(JOB, id=6, name="proof (remote)")]
        artifacts = [dict(id=7, name=f"focused-proof-main-{RUN}-1", expired=False),
                     dict(id=8, name=f"focused-proof-remote-{RUN}-1", expired=False)]
        main_log = part_log("main", selectors, head, [(other, [other])])
        remote_log = part_log("remote", selectors, head, [(own, [own])])
        downloads = [artifact([other], dict(head_sha=head)), main_log.encode(),
                     artifact([own], dict(head_sha=head)), remote_log.encode()]

        def read(jobs_, artifacts_, downloads_):
            with patch.object(ember_runner, "_proof_api",
                              side_effect=[{"jobs": jobs_}, {"artifacts": artifacts_}]), \
                    patch.object(ember_runner, "_proof_download", side_effect=downloads_):
                return ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100)

        # Each part runs only its own share of the #792 split.
        for message, main_, remote_ in (
                ("not its own share", part_log("main", selectors, head, [(own, [own])]), remote_log),
                ("not its own share", main_log, part_log("remote", selectors, head, [(other, [other])]))):
            with self.subTest(message=message, main=main_, remote=remote_), \
                    self.assertRaisesRegex(ember_runner.ProofError, message):
                read(jobs, artifacts, [downloads[0], main_.encode(), downloads[2], remote_.encode()])
        # A part not completed/success is refused by proof_results itself, not only by focus_green.
        failed = [jobs[0], dict(jobs[1], status="in_progress", conclusion=None)]
        with self.assertRaisesRegex(ember_runner.ProofError, "mismatched or unsuccessful job"):
            with patch.object(ember_runner, "_proof_api", side_effect=[{"jobs": failed}]):
                ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100)
        # An artifact of the other naming shape (or of an unknown part) beside the pair is mixed.
        for extra in (f"focused-proof-{RUN}-1", f"focused-proof-other-{RUN}-1"):
            with self.subTest(extra=extra), self.assertRaisesRegex(ember_runner.ProofError,
                                                                  "unexpected proof artifact"):
                read(jobs, artifacts + [dict(id=9, name=extra, expired=False)], downloads)
        # A parted artifact beside the single job's artifact is mixed for the old shape too.
        with self.assertRaisesRegex(ember_runner.ProofError, "unexpected proof artifact"):
            read([JOB], [ARTIFACT, dict(id=9, name=f"focused-proof-main-{RUN}-1", expired=False)], [])
        # The two-part detail must hold both parts; one part alone is not the proof.
        piece = dict(source_binding=dict(sha=head), commands=[[other]], focused=[[other]],
                     focused_agent_shas=[head])
        for parts in ([piece], [], [piece, piece, piece]):
            with self.subTest(parts=len(parts)), self.assertRaisesRegex(ember_runner.ProofError,
                                                                        "not the two parts"):
                ember_runner.proven_selectors(dict(parts=parts), head)

    def test_focus_green_accepts_either_proof_shape_and_refuses_a_mixed_one(self):
        import ember_runner
        head, selectors = "b" * 40, "tests/test_inputs.py"
        info = dict(id=RUN, path=".github/workflows/focused-proof.yml", event="push",
                    repository={"full_name": "banodoco/astrid-agent"}, head_branch="task/125/RS1.18",
                    head_sha=head, run_attempt=1, status="completed", conclusion="success",
                    head_commit=dict(id=head, message=f"Update\n\nProof: {selectors}\n"))
        for names, green in ((["proof"], True), (list(PARTED_JOBS), True),
                             (["proof (main)"], False), (["proof (remote)"], False),
                             (["proof", *PARTED_JOBS], False), (["proof (main)", "proof (other)"], False),
                             (["proof (main)", "proof (main)", "proof (remote)"], False)):
            with self.subTest(names=names):
                jobs = [dict(name=name, run_id=RUN, head_sha=head, run_attempt=1, status="completed",
                             conclusion="success") for name in names]
                with patch.object(ember_runner, "_proof_api",
                                  side_effect=[info, {"total_count": len(jobs), "jobs": jobs}]):
                    if green:
                        self.assertTrue(ember_runner.focus_green(
                            "banodoco/astrid-agent", "task/125/RS1.18", head, selectors, RUN, 100,
                            ".github/workflows/focused-proof.yml", event="push", run_attempt=1))
                    else:
                        with self.assertRaisesRegex(ember_runner.ProofError, "mixed or partial proof job set"):
                            ember_runner.focus_green("banodoco/astrid-agent", "task/125/RS1.18", head, selectors,
                                                     RUN, 100, ".github/workflows/focused-proof.yml",
                                                     event="push", run_attempt=1)

    def test_command_lines_and_source_binding_record_the_selectors(self):
        import ember_runner
        log = (f"{STAMP}##[group]Run python -m pytest tests/a.py::test_x --junitxml=r.xml\n"
               f"{STAMP}shell: bash --noprofile --norc -e -o pipefail tests/a.py\n"
               f"{STAMP}/usr/bin/env python3 -m pytest -q tests/a.py tests/b.py -p no:cacheprovider\n"
               f"{STAMP}Running tests/a.py\n"
               f"{STAMP}PASSED tests/a.py\n")
        self.assertEqual(ember_runner.pytest_selectors(log),
                         [["tests/a.py::test_x"], ["tests/a.py", "tests/b.py"]])
        self.assertEqual(ember_runner.pytest_selectors(""), [])
        head = "b" * 40
        # Each source proves alone; the record need not name the selectors for the log to.
        self.assertEqual(ember_runner.proven_selectors(dict(source_binding=dict(sha=head, selectors=["tests/a.py"]),
                                                           commands=[["tests/a.py"]]), head), "tests/a.py")
        # A record for another head is refused outright; one that is not an object proves no
        # selectors, so the command proves them and the focused step proves the head.
        with self.assertRaisesRegex(ember_runner.ProofError, "names agent head"):
            ember_runner.proven_selectors(dict(source_binding=dict(head_sha="c" * 40, selectors="x"),
                                               commands=[["tests/b.py"]]), head)
        self.assertEqual(ember_runner.proven_selectors(
            dict(source_binding=[head], commands=[["tests/b.py"]], focused=[["tests/b.py"]],
                 focused_agent_shas=[head]), head), "tests/b.py")
        # Sources that record different selectors disagree.
        for detail in (dict(source_binding=dict(sha=head, selectors="tests/a.py"), commands=[["tests/b.py"]]),
                       dict(commands=[["tests/b.py"]], focused=[["tests/a.py"]], focused_agent_shas=[head])):
            with self.subTest(detail=detail), self.assertRaisesRegex(ember_runner.ProofError, "disagree"):
                ember_runner.proven_selectors(detail, head)
        # No source records selectors, but the binding names the head: nothing is proven.
        self.assertIsNone(ember_runner.proven_selectors(dict(source_binding=dict(sha=head), commands=[]), head))
        # Pytest commands alone prove no head, and neither does a focused step with no (or a
        # different) FOCUSED_AGENT_SHA when the binding names none.
        for detail in (dict(source_binding=None, commands=[["tests/b.py"]]),
                       dict(source_binding=dict(selectors=["tests/b.py"]), commands=[["tests/b.py"]]),
                       dict(source_binding=None, commands=[], focused=[["tests/b.py"]]),
                       dict(source_binding=None, commands=[], focused=[["tests/b.py"]],
                            focused_agent_shas=[None]),
                       dict(source_binding=None, commands=[], focused=[["tests/b.py"]],
                            focused_agent_shas=["c" * 40]),
                       dict(source_binding=dict(sha=head), commands=[], focused=[["tests/b.py"]],
                            focused_agent_shas=["c" * 40])):
            with self.subTest(detail=detail), self.assertRaisesRegex(ember_runner.ProofError,
                                                                     "the proof records no agent head"):
                ember_runner.proven_selectors(detail, head)
        # A focused step naming this head proves it, with or without a binding naming it too.
        self.assertEqual(ember_runner.proven_selectors(
            dict(source_binding=None, commands=[], focused=[["tests/b.py"]], focused_agent_shas=[head]),
            head), "tests/b.py")
        self.assertEqual(ember_runner.proven_selectors(
            dict(source_binding=dict(sha=head), commands=[["tests/b.py"]]), head), "tests/b.py")

    def test_hosted_focused_proof_log_is_read_as_recorded(self):
        """The real job log names its selectors in the `focused-proof.py` step's env, colours the
        command, and ends in pytest's unbordered final counts."""
        import ember_runner
        step, summary = (HOSTED / "step.txt").read_text(), (HOSTED / "summary.txt").read_text()
        # Setup lines from the same real log: they end in " in <path>" but are not pytest counts.
        noise = ("2026-12-15T13:33:57.6351736Z Initialized empty Git repository in /home/runner/work/a/.git/\n"
                 "2026-12-15T13:34:32.5664938Z added 282 packages, and audited 283 packages in 8s\n"
                 "2026-12-15T13:35:52.5959312Z for name, relative in pairs\n")
        step = noise + step
        self.assertEqual(ember_runner.focused_selectors(step), ([[HOSTED_SELECTORS]], [HOSTED_HEAD]))
        self.assertEqual(ember_runner.focused_selectors(summary), (None, []))
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("reports/junit.xml", XML)
            z.writestr("reports/source-binding.json", (HOSTED / "source-binding.json").read_text())
        with patch.object(ember_runner, "_proof_api", side_effect=[{"jobs": [JOB]}, {"artifacts": [ARTIFACT]}]), \
                patch.object(ember_runner, "_proof_download", side_effect=[archive.getvalue(),
                                                                         (step + summary).encode()]):
            detail = {}
            results = ember_runner.proof_results("banodoco/astrid-agent", RUN, 1, 100, detail=detail)
        self.assertEqual(results["summaries"], ["11 passed, 1 warning"])
        self.assertEqual(len(results["passed"]), 11)
        self.assertEqual((detail["commands"], detail["focused"]), ([], [[HOSTED_SELECTORS]]))
        self.assertEqual(detail["focused_agent_shas"], [HOSTED_HEAD])
        self.assertEqual(ember_runner.proven_selectors(detail, HOSTED_HEAD), HOSTED_SELECTORS)
        # The step's FOCUSED_AGENT_SHA alone proves the same head without the source-binding.
        self.assertEqual(ember_runner.proven_selectors(dict(detail, source_binding=None), HOSTED_HEAD),
                         HOSTED_SELECTORS)
        with self.assertRaisesRegex(ember_runner.ProofError, "the proof records no agent head"):
            ember_runner.proven_selectors(dict(detail, source_binding=None, focused_agent_shas=[None]),
                                          HOSTED_HEAD)

    def test_stock_focused_proof_step_records_no_deselect_and_no_head(self):
        """astrid-runtime and astrid-app keep the stock `focused-proof.yml` (astrid-dev#6494): the
        step declares `PROOF_SELECTORS` and `REPORT_DIR` alone, so it records no deselect and no
        head, and the run object's own head is the proof's. The bound Agent shape keeps its rule."""
        import ember_runner
        head = "b" * 40
        log = stock_step(STOCK_SELECTORS) + f"{STAMP}Running {STOCK_SELECTORS}\n"
        self.assertEqual(ember_runner.focused_selectors(log), ([[STOCK_SELECTORS]], [None]))
        detail = dict(commands=[], focused=[[STOCK_SELECTORS]], focused_agent_shas=[None],
                      focused_deselect=[None], source_binding=None)
        self.assertEqual(ember_runner.proven_selectors(detail, head), STOCK_SELECTORS)
        # The stock step cannot hide a deselection: a non-empty PROOF_DESELECT is still refused.
        with self.assertRaisesRegex(ember_runner.ProofError, "deselected"):
            ember_runner.focused_selectors(stock_step(STOCK_SELECTORS).replace(
                "  REPORT_DIR:", "  PROOF_DESELECT: -k not_slow\n  REPORT_DIR:"))
        # A step that declares FOCUSED_AGENT_SHA but no PROOF_DESELECT is the bound shape missing
        # its deselect, refused; and a pre-#6494 detail (no `focused_deselect`) keeps the head rule.
        with self.assertRaisesRegex(ember_runner.ProofError, "one PROOF_DESELECT"):
            ember_runner.focused_selectors(stock_step(STOCK_SELECTORS).replace(
                "  REPORT_DIR:", f"  FOCUSED_AGENT_SHA: {head}\n  REPORT_DIR:"))
        with self.assertRaisesRegex(ember_runner.ProofError, "the proof records no agent head"):
            ember_runner.proven_selectors(dict(commands=[], focused=[[STOCK_SELECTORS]],
                                               focused_agent_shas=[None]), head)
