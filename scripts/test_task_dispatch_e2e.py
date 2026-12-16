"""Offline dispatch from a claimed card through a real push and hosted proof."""
import json
import os
import subprocess
import sys
import tempfile
import time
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
            if args[:2] == ("gh", "api") and args[2].endswith("/pulls") and "POST" in args:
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
            dispatch.claim([job], fixture.DISPATCHER, home / "state")
            pr, = prs
            fields = dict(a.split("=", 1) for a in pr if a.split("=", 1)[0] in {"base", "head", "title"})
            branch = fields["head"]
            self.assertEqual(fields["base"], "main")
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

    def test_a_waiting_on_progress_cell_keeps_a_card_out_of_handoffs(self):
        # A Lead ruling that holds a card is recorded in its row as `[ ] waiting on …`; the preview
        # then lists it under attention, never as a handoff.
        from test_dev_transitions import DevWorkflowTransitionsTests

        fixture = DevWorkflowTransitionsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        with mock.patch.object(dispatch, "ROOT", fixture.root):
            fixture.define()
            fixture.lane(plans=f"{fixture.plan}. At most 3 open writers and 1 new starts per tick.\n"
                         "- **Programmatic dispatch:** on\n- **Ember:** on")
            fixture.accepted("plan-claim", fixture.plan, "--session", fixture.ORCHESTRATOR)
            args = SimpleNamespace(plan=int(fixture.plan))
            before = dispatch.queue(args)
            self.assertEqual([h["task"] for h in before["preview"]["handoffs"]], [f"{fixture.plan}/D-1"])
            tasks = fixture.tasks.read_text(encoding="utf-8")
            row = "| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |"
            self.assertIn(row, tasks)
            fixture.tasks.write_text(tasks.replace(row, row.replace(
                "| [ ] |", "| [ ] waiting on the Lead: RULING 7700000001 holds D-1 |")), encoding="utf-8")
            after = dispatch.queue(args)
        self.assertEqual((after["candidates"], after["preview"]["handoffs"]), ([], []))
        self.assertIn(f"WAITING [{fixture.plan}] D-1 on the Lead: RULING 7700000001 holds D-1", after["attention"])

    def outside_lane(self):
        """A lane-less scratch plan (its manager's Run start) that lane `dp` dispatches: dp's brief
        lists it on its Dispatcher line only. Returns (fixture, queue args, D-1 row)."""
        from test_dev_transitions import DevWorkflowTransitionsTests
        from test_lane_briefs import brief

        fixture = DevWorkflowTransitionsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        root = mock.patch.object(dispatch, "ROOT", fixture.root)
        root.start()
        self.addCleanup(root.stop)
        fixture.define()
        fixture.accepted("plan-claim", fixture.plan, "--session", fixture.LEAD, "--manager", fixture.MANAGER)
        text = brief("dp", releases="17", state="running", go="Given on 6 Dec 2026 by the owner",
                     option="chatgpt").replace("## Standing rulings", (
            f"- **Dispatcher:** `{fixture.DISPATCHER}`. Plans: {fixture.plan}. At most 3 open writers and "
            "1 new starts per tick.\n- **Programmatic dispatch:** on\n- **Ember:** on\n\n## Standing rulings"), 1)
        briefs = fixture.releases / "17" / "briefs"
        briefs.mkdir(parents=True, exist_ok=True)
        (briefs / "dp.md").write_text(text, encoding="utf-8")
        ctx = dispatch.context(fixture.plan)
        self.assertIsNone(ctx.lane)
        self.assertEqual(dispatch.plan_dispatcher(ctx)["session"], fixture.DISPATCHER)
        row = "| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |"
        self.assertIn(row, fixture.tasks.read_text(encoding="utf-8"))
        return fixture, SimpleNamespace(lane="dp", plan=None), row

    def progress(self, fixture, row, cell):
        tasks = fixture.tasks.read_text(encoding="utf-8")
        current = next(line for line in tasks.splitlines() if line.startswith("| D-1 "))
        fixture.tasks.write_text(tasks.replace(current, row.replace("| [ ] |", f"| {cell} |")), encoding="utf-8")

    def test_carried_holds_on_a_lane_less_plan_stay_held_in_another_lanes_pass(self):
        fixture, args, row = self.outside_lane()
        plan = fixture.plan
        admitted = dispatch.queue(args)
        self.assertEqual(admitted["candidates"], [(plan, "D-1", "EMBER")])
        carried = "Release 18 (Lead, 6 Dec 2026; continue fresh) — "
        same = "Release 17 (Lead, 6 Dec 2026; continue fresh) — "
        for cell, waiting in (
                (carried + "[ ] waiting on Agent #784 (CR-3d) landing on release/18/main; $0 CPU-only",
                 f"WAITING [{plan}] D-1 on Release 18"),
                (carried + "[ ] blocked: needs the owner's machine; $0 CPU-only",
                 f"WAITING [{plan}] D-1 on Release 18"),
                (same + "[ ] waiting on Agent #784 (CR-3d) landing on release/17/main; $0 CPU-only",
                 f"WAITING [{plan}] D-1 on Agent #784 (CR-3d) landing on release/17/main"),
                (same + "[ ] blocked: needs the owner's machine; $0 CPU-only",
                 f"WAITING [{plan}] D-1 blocked: needs the owner's machine")):
            with self.subTest(cell=cell):
                self.progress(fixture, row, cell)
                report = dispatch.queue(args)
                self.assertEqual((report["candidates"], report["preview"]["handoffs"]), ([], []))
                self.assertIn(waiting, report["attention"])

    def test_carried_open_card_follows_task_ready_for_its_release(self):
        # "Release 18 (…) — [ ] not started" carries the card out of a Release 17 plan: task ready
        # lists it WAITING on Release 18 and the dispatcher, which reads the same lines, admits
        # nothing. The same marker naming the plan's own release is open and is admitted.
        fixture, args, row = self.outside_lane()
        plan = fixture.plan
        self.progress(fixture, row, "Release 18 (Lead, 6 Dec 2026; continue fresh) — [ ] not started; $0 CPU-only")
        report = dispatch.queue(args)
        self.assertEqual((report["candidates"], report["preview"]["handoffs"]), ([], []))
        self.assertIn(f"WAITING [{plan}] D-1 on Release 18", report["attention"])
        self.progress(fixture, row, "Release 17 (Lead, 6 Dec 2026; continue fresh) — [ ] not started; $0 CPU-only")
        self.assertEqual(dispatch.queue(args)["candidates"], [(plan, "D-1", "EMBER")])

    def test_muse(self):
        self.dispatch("muse", "muse-ember-1.1", None)

    def test_codex(self):
        self.dispatch("codex", "gpt-6-astra", "high")

    def test_success_for_wrong_head_stops_without_posting(self):
        self.dispatch("codex", "gpt-6-astra", "high", stale=True)

    def test_native_parent_handoff_to_proof_without_codex_cli(self):
        self.dispatch("codex", "gpt-6.3-astra", "xhigh", native=True)

    def test_permitted_retry_continues_the_preserved_branch(self):
        self.dispatch("codex", "gpt-6-astra", "high", retry="preserved")

    def test_native_retry_continues_the_preserved_branch(self):
        self.dispatch("codex", "gpt-6.3-astra", "xhigh", native=True, retry="preserved")

    def test_retry_refuses_a_preserved_branch_that_moved(self):
        self.dispatch("codex", "gpt-6-astra", "high", retry="moved")

    def test_direct_release_main_card_branches_from_release_main_and_proves_without_merging(self):
        self.dispatch("codex", "gpt-6-astra", "high", direct=True)

    def dispatch(self, provider, model, effort, *, stale=False, native=False, retry=None, direct=False):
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
        if direct:
            # Plan 124's shape: no plan branch; cards land by their own PR on release/17/main,
            # which here is ahead of an unrelated plan branch.
            seed = root / "seed"
            subprocess.run(["git", "-C", seed, "fetch", "-q", "origin"], check=True)
            subprocess.run(["git", "-C", seed, "checkout", "-q", "-B", "release-main", "origin/main"], check=True)
            (seed / "release.md").write_text("release main\n")
            subprocess.run(["git", "-C", seed, "add", "release.md"], check=True)
            subprocess.run(["git", "-C", seed, "commit", "-qm", "release main"], check=True)
            subprocess.run(["git", "-C", seed, "push", "-q", "origin", "HEAD:refs/heads/release/17/main"], check=True)
            plan_tip = subprocess.check_output(["git", "-C", str(remote), "rev-parse", spec.plan_branch],
                                               text=True).strip()
            spec = replace(spec, plan="124", plan_branch="release/17/main")
            self.assertTrue(dispatch.direct_main(spec))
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
        worker_start = start
        if retry:
            # A released earlier attempt left its pushed tip on the task branch.
            seed = root / "seed"
            for tip in ("preserved", "moved")[:1 + (retry == "moved")]:
                subprocess.run(["git", "-C", seed, "checkout", "-q", "-B", "prior", start], check=True)
                (seed / "inputs.md").write_text(tip)
                subprocess.run(["git", "-C", seed, "-c", "user.name=Prior", "-c", "user.email=p@example.invalid",
                                "commit", "-qam", f"{tip} attempt\n\nProof: tests/test_inputs.py"], check=True)
                if tip == "preserved":
                    preserved = subprocess.check_output(["git", "-C", seed, "rev-parse", "HEAD"], text=True).strip()
                subprocess.run(["git", "-C", seed, "push", "-qf", "origin", f"HEAD:refs/heads/{branch}"], check=True)
            moved = git("rev-parse", branch)
            job = replace(job, holder="dependable-RS1.18-w2", expected_base=start,
                          retry_tip=preserved, fork_base=start)
            worker_start = preserved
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
                self.assertEqual((running["status"], running["base_sha"]), ("RUNNING", worker_start))
                return real_run([str(root / cmd[0]), *cmd[1:]], **kwargs)
            if cmd[:3] == ["gh", "issue", "comment"]:
                self.assertEqual(cmd[3], str(spec.board_number))
                comments.append(kwargs["input"])
                reply = spec.board_url + "#issuecomment-99"
            elif cmd[:3] == ["gh", "api", api + "contents/" + workflow]:
                reply = workflow
            elif (cmd[2].startswith(api + "actions/workflows/focused-proof.yml/runs?")
                  or cmd[2] == api + "actions/runs/45"):
                head = git("rev-parse", branch)
                proof = fixture._push_run(head, id=45, head_branch=branch)
                if "/runs?" in cmd[2]:
                    proofs.append(head)
                    reply = json.dumps({"total_count": 1, "workflow_runs": [proof]})
                else:
                    reply = json.dumps(dict(proof, head_sha=start) if stale else proof)
            elif cmd[:3] == ["gh", "api", api + "actions/runs/45/attempts/1/jobs?per_page=100"]:
                reply = json.dumps({"total_count": 1, "jobs": [dict(
                    run_id=45, head_sha=git("rev-parse", branch), run_attempt=1,
                    name="proof", status="completed", conclusion="success")]})
            else:
                self.fail(f"unexpected command: {cmd}")
            return subprocess.CompletedProcess(cmd, 0, stdout=reply, stderr="")

        def parent(_):
            # Only the dispatcher's own poll reaches here, never a subprocess wait: patching
            # time.sleep process-wide let a git child's reap run this before the prompt existed
            # (CI: RECONCILE instead of READY-PROOF under load).
            waiting, = dispatch.waiting_native(dispatch.receipts(state))
            self.assertEqual(waiting["holder"], job.holder)
            self.assertTrue((root / "ack").exists())
            request = dispatch.relay(state, job.holder, "author")
            self.assertIn("Leave edits uncommitted", request["instructions"])
            self.assertEqual(request["base_sha"], worker_start)
            (Path(request["worktree"]) / "inputs.md").write_text(provider)
            dispatch.relay(state, job.holder, "author", "COMMIT inputs.md\nProof: tests/test_inputs.py")

        # The dispatcher module gets its own clock: the real monotonic time and a sleep that acts as
        # the supervising parent. The time module that subprocess uses to reap children is untouched.
        pause = mock.Mock(side_effect=parent if native else None)
        with mock.patch.object(subprocess, "run", run), \
                mock.patch.object(dispatch, "time", SimpleNamespace(monotonic=time.monotonic, sleep=pause)), \
                mock.patch.object(dispatch, "repository_identity", return_value=spec.repo), \
                mock.patch.object(dispatch, "_origin_identity", return_value=spec.repo), \
                mock.patch.object(dispatch, "check_holder"), \
                mock.patch.object(dispatch, "acknowledge", side_effect=lambda *_: (root / "ack").touch()) as ack:
            result = dispatch.run_one(job, state, base)

        if retry == "moved":
            # Never start on, or push over, a tip the permit did not name.
            self.assertEqual(result["status"], "BLOCKED", result)
            self.assertIn("preserved task branch moved", result["reason"])
            ack.assert_not_called()
            self.assertEqual(git("rev-parse", branch), moved)
            self.assertEqual(proofs, [])
            return
        status = "RECONCILE" if stale else "READY-PROOF"
        self.assertEqual(result["status"], status, result)
        # One poll: the parent takes and answers the handoff while the dispatcher waits once.
        self.assertEqual(pause.call_count, 1 if native else 0)
        ack.assert_called_once_with(job, worker_start)
        self.assertEqual(git("rev-parse", branch + "^"), worker_start)
        self.assertEqual(git("show", branch + ":inputs.md"), provider)
        self.assertEqual(proofs, [git("rev-parse", branch)])
        saved, = dispatch.receipts(state)
        head = git("rev-parse", branch)
        self.assertEqual(saved["proof_event"], "push")
        self.assertEqual((saved["status"], saved["head_sha"], saved["run_id"]), (status, head, 45))
        if retry:
            # The board ACK names the preserved tip; proof compares the destination with the fork.
            self.assertEqual((saved["holder"], saved["worker_base"], saved["retry_tip"], saved["base_sha"]),
                             ("dependable-RS1.18-w2", preserved, preserved, start))
        if direct:
            # Started on the release main tip, proved on the task branch, merged nowhere.
            self.assertEqual(branch, "task/124/RS1.18")
            self.assertEqual(git("rev-parse", "release/17/main"), start)
            self.assertEqual(git("rev-parse", "release/17/plan-125"), plan_tip)
            self.assertEqual(git("show", start + ":release.md"), "release main")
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
