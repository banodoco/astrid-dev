"""Offline dispatch from a claimed card through a real push and hosted proof."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import task_dispatch as dispatch
import test_ember_runner


class DispatchIntegrationTests(unittest.TestCase):
    def test_claim_pushes_progress_and_next_pass_sees_board_before_merge(self):
        from test_dev_transitions import DevWorkflowTransitionsTests

        fixture = DevWorkflowTransitionsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()  # Scratch planning repository and file-backed gh board.
        home = fixture.root.parent
        remote = home / "records.git"
        env = {
            "GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.{remote}.pushInsteadOf",
            "GIT_CONFIG_VALUE_0": f"https://github.com/{fixture.REPOSITORY}.git",
            "GIT_AUTHOR_NAME": "Test", "GIT_COMMITTER_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        command = dispatch.command
        prs = []

        def local_command(*args, cwd=fixture.root):
            if args[:3] == ("gh", "pr", "create"):
                prs.append(args)
                return "https://example.invalid/pull/42"
            return command(*args, cwd=cwd)

        with mock.patch.dict(os.environ, env), mock.patch.object(dispatch, "ROOT", fixture.root), \
                mock.patch.object(dispatch, "command", local_command):
            fixture.define()
            fixture.lane(plans=f"{fixture.plan}. At most 3 open writers and 1 new starts per tick.\n- **Programmatic dispatch:** on\n- **Ember:** on")
            fixture.accepted("plan-claim", fixture.plan, "--session", fixture.ORCHESTRATOR)
            fixture.git("add", "-A")
            fixture.git("commit", "-qm", "Activate lane")
            fixture.git("clone", "--bare", "--local", ".", str(remote))
            args = SimpleNamespace(plan=int(fixture.plan))
            self.assertEqual(dispatch.queue(args)["candidates"], [(fixture.plan, "D-1", "EMBER")])
            spec = dispatch.runner.load_card_spec(fixture.root, fixture.plan, "D-1")
            job = dispatch.Job(spec, "dp-D-1-e1", "muse", dispatch.runner.DEFAULT_MODEL, None, ("demo.py",))
            dispatch.claim([job], fixture.DEPLOYER, home / "state")
            pr, = prs
            branch = pr[pr.index("--head") + 1]
            self.assertEqual(pr[pr.index("--base") + 1], "main")
            path = fixture.tasks.relative_to(fixture.root).as_posix()
            self.assertEqual(fixture.git("-C", str(remote), "diff", "--name-only", "main", branch), path)
            self.assertIn(job.holder, fixture.git("-C", str(remote), "show", f"{branch}:{path}"))
            self.assertNotIn(job.holder, fixture.tasks.read_text())
            after = dispatch.queue(args)
            self.assertEqual(after["candidates"], [])
            self.assertIn(f"HELD [{fixture.plan}] D-1 by {job.holder}", "\n".join(after["lines"]))
            sha = fixture.git("rev-parse", "main")
            dispatch.acknowledge(job, sha)
            ack = fixture.state()["comments"][str(spec.board_number)][-1]["body"]
            self.assertIn("type: ACK", ack)
            self.assertIn(f"base: {sha}", ack)

    def test_muse(self):
        self.dispatch("muse", "muse-ember-1.1", None)

    def test_codex(self):
        self.dispatch("codex", "gpt-6-astra", "high")

    def test_success_for_wrong_head_stops_without_posting(self):
        self.dispatch("codex", "gpt-6-astra", "high", stale=True)

    def test_native_parent_handoff_to_proof_without_codex_cli(self):
        self.dispatch("codex", "gpt-6.3-astra", "xhigh", native=True)

    def dispatch(self, provider, model, effort, *, stale=False, native=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()  # /var is a symlink on macOS, as seen by the worker.
        env = mock.patch.dict(os.environ, {
            "PATH": os.environ["PATH"], "HOME": str(root), "META_API_KEY": "fixture",
            "GIT_ALLOW_PROTOCOL": "file",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)
        fixture = test_ember_runner.EmberRunnerTests()
        remote, base = fixture._seed_remote(root, "astrid-agent")
        spec = replace(fixture._spec(repo="banodoco/astrid-agent", proof="tests/test_inputs.py"),
                       scope="`inputs.md`", route="N" if provider == "muse" else "X")
        job = dispatch.Job(spec, "dependable-RS1.18-w1", provider, model, effort, ("inputs.md",))
        if native:
            job = replace(job, spec=replace(spec, route="S"), native=True)
            for key, value in (("user.name", "Author"), ("user.email", "test@example.invalid")):
                subprocess.run(["git", "-C", base / "astrid-agent", "config", key, value], check=True)
        branch = f"task/{spec.plan}/{spec.card}"
        state = root / "state"

        def git(*args):
            return subprocess.check_output(["git", "-C", str(remote), *args], text=True).strip()

        start = git("rev-parse", spec.plan_branch)
        # Both CLIs must run in a checkout after its starting SHA was acknowledged.
        for name in ("muse", "codex"):
            cli = root / name
            cli.write_text("""#!/bin/sh
set -eu
test "$1" = exec
test -f "${0%/*}/ack"
echo "${0##*/}" > inputs.md
git -c user.email=worker@example.invalid -c user.name=Worker commit -qm 'Update inputs

Proof: tests/test_inputs.py' -- inputs.md
""")
            cli.chmod(0o700)

        comments, proofs = [], []
        workflow = ".github/workflows/focused-proof.yml"
        api = f"repos/{spec.repo}/"
        real_run = subprocess.run

        def run(cmd, **kwargs):
            if cmd[0] == "git":
                return real_run(cmd, **kwargs)
            if cmd[0] in ("muse", "codex"):
                self.assertFalse(native)
                self.assertTrue(Path(kwargs["cwd"]).is_relative_to(root))
                running, = dispatch.receipts(state)
                self.assertEqual((running["status"], running["base_sha"]), ("RUNNING", start))
                return real_run([str(root / cmd[0]), *cmd[1:]], **kwargs)
            if cmd[:3] == ["gh", "issue", "comment"]:
                self.assertEqual(cmd[3], str(spec.board_number))
                comments.append(kwargs["input"])
                reply = spec.board_url + "#issuecomment-99"
            elif cmd[:3] == ["gh", "api", api + "contents/" + workflow]:
                reply = workflow
            elif cmd[:3] == ["gh", "api", api + "actions/workflows/focused-proof.yml/dispatches"]:
                proofs.append(json.loads(kwargs["input"]))
                reply = '{"workflow_run_id": 45}'
            elif cmd[:3] == ["gh", "api", api + "actions/runs/45"]:
                reply = json.dumps({
                    "id": 45, "repository": {"full_name": spec.repo}, "path": workflow,
                    "event": "workflow_dispatch", "head_branch": branch,
                    "head_sha": start if stale else git("rev-parse", branch),
                    "status": "completed", "conclusion": "success", "run_attempt": 1,
                })
            elif cmd[:3] == ["gh", "api", api + "actions/runs/45/attempts/1/jobs?per_page=100"]:
                reply = json.dumps({"total_count": 1, "jobs": [dict(
                    run_id=45, head_sha=git("rev-parse", branch), run_attempt=1,
                    name="proof", status="completed", conclusion="success")]})
            else:
                self.fail(f"unexpected command: {cmd}")
            return subprocess.CompletedProcess(cmd, 0, stdout=reply, stderr="")

        def parent(_):
            self.assertTrue((root / "ack").exists())
            request = dispatch.relay(state, job.holder, "author")
            self.assertIn("Leave edits uncommitted", request["instructions"])
            self.assertEqual(request["base_sha"], start)
            (Path(request["worktree"]) / "inputs.md").write_text(provider)
            dispatch.relay(state, job.holder, "author", "COMMIT inputs.md\nProof: tests/test_inputs.py")

        with mock.patch.object(subprocess, "run", run), \
                mock.patch.object(dispatch.time, "sleep", side_effect=parent if native else None), \
                mock.patch.object(dispatch, "repository_identity", return_value=spec.repo), \
                mock.patch.object(dispatch, "_origin_identity", return_value=spec.repo), \
                mock.patch.object(dispatch, "check_holder"), \
                mock.patch.object(dispatch, "acknowledge", side_effect=lambda *_: (root / "ack").touch()) as ack:
            result = dispatch.run_one(job, state, base)

        status = "RECONCILE" if stale else "READY-PROOF"
        self.assertEqual(result["status"], status, result)
        ack.assert_called_once_with(job, start)
        self.assertEqual(git("rev-parse", branch + "^"), start)
        self.assertEqual(git("show", branch + ":inputs.md"), provider)
        self.assertEqual(proofs, [{"ref": branch, "inputs": {"selectors": spec.proof},
                                   "return_run_details": True}])
        saved, = dispatch.receipts(state)
        head = git("rev-parse", branch)
        self.assertEqual((saved["status"], saved["head_sha"], saved["run_id"]), (status, head, 45))
        if stale:
            self.assertEqual(comments, [])
            self.assertIn("does not match", saved["reason"])
        else:
            self.assertEqual(len(comments), 1)
            self.assertIn(f"type: {status}", comments[0])
            self.assertIn(head, comments[0])
        self.assertEqual(list((state / "worktrees").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
