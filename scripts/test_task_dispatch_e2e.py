"""Offline dispatch from a claimed card through a real push and hosted proof."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import task_dispatch as dispatch
import authority_fixture
import otto_dev
import test_ember_runner


class DispatchIntegrationTests(unittest.TestCase):
    def test_claim_posts_the_board_reservation_and_next_pass_sees_it_before_merge(self):
        """A claim publishes the plan board's own RESERVATION post and nothing else (TD-5b/HB-9): no
        `progress/<lane>-<hex>` branch is pushed and no `gh pr create` runs, yet the next pass reads
        that board post and holds the card before anything lands on main."""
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
        calls = []

        def local_command(*args, cwd=fixture.root):
            calls.append(list(args))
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
            calls.clear()
            dispatch.claim([job], fixture.DISPATCHER, home / "state")
            # The claim runs `task-claim` in one throwaway local clone — carrying ROOT's own origin
            # URL onto it — and stops there: no `gh` call, no branch and no push reaches the records
            # remote, which still holds main alone.
            self.assertEqual([argv[:2] for argv in calls],
                             [["git", "clone"], ["git", "config"], ["git", "remote"]], calls)
            self.assertEqual(
                fixture.git("-C", str(remote), "for-each-ref", "--format=%(refname:short)"), "main")
            # The claim's record is the plan board's own RESERVATION post, naming the holder the
            # next pass reads (the post is a formatted board message, so match its body line).
            posts = fixture.state()["comments"][str(spec.board_number)]
            self.assertTrue(
                any(f"RESERVATION D-1 holder: {job.holder}" in post["body"] for post in posts))
            self.assertNotIn(job.holder, fixture.tasks.read_text())
            # The next pass reads that board post and holds the card: no double-admit.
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
                reply = json.dumps({"path": workflow})  # A plain REST read; the runner decodes it.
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
            dispatch.relay(state, job.holder, "author", "COMMIT inputs.md\nProof: tests/test_inputs.py",
                           attempt=request["native_attempt"])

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


class TwoRepositoryTests(unittest.TestCase):
    """A card whose scope spans Agent and App: one holder, one worker and worktree per repository,
    one receipt and one READY-PROOF that `task accept` reads with --also-ready-proof."""

    PROOF = ("astrid-agent `tests/test_inputs.py`; "
             "astrid-app `src/tools/video-editor/data/shotCompositionProjection.test.ts`; joined hosted proof")
    BRANCH = "task/125/RS1.18"

    def test_one_holder_writes_both_repositories_in_turn_and_publishes_once(self):
        self.dispatch_two()

    def test_one_failed_proof_blocks_the_card_once(self):
        self.dispatch_two(failed="astrid-app")

    def test_a_proof_still_running_in_another_repository_publishes_nothing_until_green(self):
        self.dispatch_two(pending="astrid-app")

    def test_a_green_proof_that_outlasts_the_first_repositorys_window_publishes_once(self):
        # The second worker and its proof outlast the first repository's 210-minute proof window.
        self.dispatch_two(hours=4)

    def test_revocation_between_repositories_never_starts_the_second_worker(self):
        self.dispatch_two(withdraw="revoke")

    def test_generation_transfer_between_repositories_never_starts_the_second_worker(self):
        self.dispatch_two(withdraw="transfer")

    def dispatch_two(self, failed=None, pending=None, hours=0, withdraw=None):
        phase = ["run"]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        env = mock.patch.dict(os.environ, {"PATH": os.environ["PATH"], "HOME": str(root),
                                           "GIT_ALLOW_PROTOCOL": "file"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        fixture = test_ember_runner.EmberRunnerTests()
        base, remotes, specs = root / "base", {}, {}
        for name in ("astrid-agent", "astrid-app"):
            remote, seeded = fixture._seed_remote(root / name, name)
            (base / name).parent.mkdir(parents=True, exist_ok=True)
            (seeded / name).rename(base / name)
            remotes[name] = remote
            specs[name] = replace(fixture._spec(
                repo=f"banodoco/{name}", proof=dispatch.repository_proof(self.PROOF, f"banodoco/{name}")),
                scope="`inputs.md`", route="X", claims_left="joined proof")
        agent, app = specs["astrid-agent"], specs["astrid-app"]
        permit = dict(session="deploy", brief_sha256=hashlib.sha256(b"").hexdigest(), activation="approved",
                      expires="2099-01-01T00:00:00Z", astra="gpt-6-astra", cards={"125/RS1.18": dict(
                          repo=agent.repo, paths=["inputs.md"], claims_left="joined proof",
                          also={"astrid-app": {"paths": ["inputs.md"]}})})
        holder = "dependable-125-RS1.18-e1"
        state = root / "state"
        now = [datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)]
        args = SimpleNamespace(state_dir=state, base_dir=base, execute=root / "permit")
        dispatch.save(args.execute, permit)
        live = authority_fixture.install(self, args.execute)

        def job_for(spec):
            return dispatch.Job(spec, holder, "codex", "gpt-6-astra", "high", ("inputs.md",),
                                authority=dispatch.proof_authority(permit, spec))

        job = replace(job_for(agent), also=(job_for(app),))
        branch, ids = self.BRANCH, {agent.repo: 45, app.repo: 46}
        repos = {name: f"banodoco/{name}" for name in remotes}
        prompts, comments = [], []
        # The dispatcher's clock: the second repository's worker takes `hours` hours.
        clock = SimpleNamespace(now=lambda tz: now[0], fromisoformat=datetime.fromisoformat)

        def git(name, *args):
            return subprocess.check_output(["git", "-C", str(remotes[name]), *args], text=True).strip()

        cli = root / "codex"
        cli.write_text("""#!/bin/sh
set -eu
test "$1" = exec
test -f "${0%/*}/ack"
echo "written in $(basename "$(git rev-parse --show-toplevel)")" > inputs.md
git -c user.email=worker@example.invalid -c user.name=Worker commit -qm "Update inputs

Proof: $(cat "${0%/*}/proof")" -- inputs.md
""")
        cli.chmod(0o700)
        real_run = subprocess.run

        def run(cmd, **kwargs):
            if cmd[0] == "git":
                return real_run(cmd, **kwargs)
            if cmd[0] == "codex":
                repo = repos[Path(kwargs["cwd"]).name.rsplit("-", 1)[0]]
                row = dispatch.holder_row(state, job)
                if repo == app.repo:
                    # The second worker starts only once the first repository awaits its proof.
                    self.assertEqual((row["status"], row["proof_state"]), ("PROOF_PENDING", "success"))
                    git("astrid-agent", "rev-parse", branch)
                    now[0] += timedelta(hours=hours)
                spec = app if repo == app.repo else agent
                (root / "proof").write_text(dispatch.runner.extract_proof_selectors("", spec.proof, repo))
                prompts.append(kwargs["input"])
                return real_run([str(cli), *cmd[1:]], **kwargs)
            if cmd[:3] == ["gh", "issue", "comment"]:
                self.assertEqual(dispatch.holder_row(state, job)["status"], "PUBLISHING")
                comments.append(kwargs["input"])
                reply = agent.board_url + "#issuecomment-99"
            else:
                name = cmd[2].split("/")[2]
                repo, run_id, spec = repos[name], ids[repos[name]], specs[name]
                head = git(name, "rev-parse", branch)
                selectors = dispatch.runner.extract_proof_selectors("", spec.proof, repo)
                # Both stock workflows start proof on the task branch push.
                proof = dict(fixture._push_run(head, selectors, id=run_id, head_branch=branch),
                             repository={"full_name": repo},
                             conclusion="failure" if failed == name else "success")
                if pending == name and phase[0] == "run":
                    proof.update(status="in_progress", conclusion=None)
                if "/contents/" in cmd[2]:
                    reply = json.dumps({"path": ".github/workflows/focused-proof.yml"})
                elif cmd[2].endswith("/dispatches"):
                    self.fail(f"unexpected duplicate proof dispatch for {repo}")
                elif "/runs?" in cmd[2]:
                    self.assertIn("event=push", cmd[2])
                    reply = json.dumps({"total_count": 1, "workflow_runs": [proof]})
                elif cmd[2].endswith(f"/runs/{run_id}"):
                    reply = json.dumps(proof)
                else:
                    self.assertTrue(cmd[2].endswith(f"/runs/{run_id}/attempts/1/jobs?per_page=100"), cmd)
                    reply = json.dumps({"total_count": 1, "jobs": [dict(
                        run_id=run_id, head_sha=head, run_attempt=1, name="proof", status="completed",
                        conclusion="failure" if failed == name else "success")]})
            return subprocess.CompletedProcess(cmd, 0, stdout=reply, stderr="")

        identity = lambda clone: repos[Path(clone).name]

        original_prior = dispatch.prior_work

        def between_workers(*args):
            if withdraw:
                self.assertEqual(dispatch.holder_row(state, job)["proof_state"], "success")
                live.failure = (dispatch.AuthorityRefused("generation", "generation 1 is superseded by the assigned generation 2")
                                if withdraw == "transfer" else
                                dispatch.AuthorityRefused("stop", "a RULING stops this lane"))
            return original_prior(*args)
        with mock.patch.object(subprocess, "run", run), \
                mock.patch.object(dispatch, "time", SimpleNamespace(monotonic=time.monotonic,
                                                                     sleep=lambda s: None)), \
                mock.patch.object(dispatch, "datetime", clock), \
                mock.patch.object(dispatch, "repository_identity", side_effect=identity), \
                mock.patch.object(dispatch, "_origin_identity",
                                  side_effect=lambda url: repos[Path(url).name[:-4]]), \
                mock.patch.object(dispatch, "check_holder"), mock.patch.object(dispatch, "rest", return_value={"content": ""}), \
                mock.patch.object(dispatch, "prior_work", side_effect=between_workers), \
                mock.patch.object(dispatch, "card_specs", side_effect=lambda *a, **k: [
                    replace(s, claims_left="joined proof") for s in (agent, app)]), \
                mock.patch.object(dispatch, "acknowledge",
                                  side_effect=lambda *_: (root / "ack").touch()) as ack:
            result = dispatch.run_one(job, state, base, authorize=lambda: dispatch.check_live(args, permit, agent))
            row = dispatch.holder_row(state, job)
            app_row = row["also"][app.repo]
            if withdraw:
                self.assertEqual((row["status"], app_row["status"]), ("RECONCILE", "RECONCILE"))
                self.assertIn("superseded" if withdraw == "transfer" else "stops this lane", result["reason"])
                self.assertEqual((row["run_id"], row["head_sha"]), (45, git("astrid-agent", "rev-parse", branch)))
                self.assertEqual(len(prompts), 1)
                self.assertIn(agent.repo, prompts[0])
                self.assertEqual(git("astrid-app", "branch", "--list", branch), "")
                self.assertEqual(comments, [])
                ack.assert_called_once()
                return
            self.assertEqual((row["proof_event"], app_row["proof_event"]), ("push", "push"))
            self.assertEqual((result["status"], result["proof_state"], row["run_id"]),
                             ("PROOF_PENDING", "success", 45))
            self.assertEqual([(r["repo"], r["status"], r.get("proof_state"), r["run_id"])
                              for r in dispatch.attempt_rows(row)],
                             [(agent.repo, "PROOF_PENDING", "success", 45),
                              (app.repo, "BLOCKED" if failed else "PROOF_PENDING",
                               "failure" if failed else "active" if pending else "success", 46)])
            # Nothing is published before every repository's proof has settled, and the holder
            # acknowledged one start: the first worker ran, then the second.
            self.assertEqual(comments, [])
            ack.assert_called_once()
            self.assertEqual([p.split("Repository: ")[1].split()[0].rstrip(".") for p in prompts],
                             [agent.repo, app.repo])
            self.assertIn(f"- {agent.repo} {branch} at {row['head_sha']}", prompts[1])
            for name in repos:
                self.assertTrue(git(name, "show", f"{branch}:inputs.md").startswith(f"written in {name}"))
            self.assertEqual(list((state / "worktrees").iterdir()), [])
            phase[0] = "resume"
            final = dispatch.resume_proof(args, permit, holder)
            self.assertEqual(len(dispatch.receipts(state)), 1)
            self.assertEqual(len(comments), 1)
        if failed:
            # One BLOCKED for the card names the repository whose proof failed.
            self.assertEqual(final["status"], "BLOCKED")
            self.assertIn("type: BLOCKED", comments[0])
            self.assertIn(f"verify proof for {app.repo} {branch} at {app_row['head_sha']}", comments[0])
            return
        self.assertEqual(final["status"], "READY-PROOF")
        self.assertIn("type: READY-PROOF", comments[0])
        for subject, run_id in ((row, 45), (app_row, 46)):
            self.assertIn(f"- {subject['repo']} {branch} {subject['head_sha']} {subject['selectors']} "
                          f"(https://github.com/{subject['repo']}/actions/runs/{run_id})", comments[0])
        self.assertIn("claims left: joined proof", comments[0])
        # Otto's accept reads each repository's proof from that one comment.
        text = comments[0].split("\n\n", 1)[1]
        for skipped, subject in (((), row), ((agent.repo,), app_row)):
            found = otto_dev._DEV_READY_PROOF.search(otto_dev._dev_ready_bulleted(text, skipped))
            self.assertEqual((found[1], found[2], found[3]), (subject["repo"], branch, subject["head_sha"]))
            self.assertIn(subject["selectors"], found[4])
            self.assertEqual(found[5], "joined proof")

    def test_a_claimed_holder_that_never_started_is_admitted_and_runs_under_its_reservation(self):
        """Timeline Fit SWN-5b (16 Dec): claimed by hand, HELD and `unstarted`, admitted nowhere."""
        from test_dev_transitions import DevWorkflowTransitionsTests

        fixture = DevWorkflowTransitionsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        home = fixture.root.parent
        remote = home / "records.git"
        env = {
            "GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.{remote}.pushInsteadOf",
            "GIT_CONFIG_VALUE_0": f"https://github.com/{fixture.REPOSITORY}.git",
            "GIT_AUTHOR_NAME": "Test", "GIT_COMMITTER_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        prs = []
        command = dispatch.command

        def local_command(*args, cwd=fixture.root):
            if args[:2] == ("gh", "api") and args[2].endswith("/pulls") and "POST" in args:
                prs.append(args)
                return "https://example.invalid/pull/42"
            return command(*args, cwd=cwd)

        with mock.patch.dict(os.environ, env), mock.patch.object(dispatch, "ROOT", fixture.root), \
                mock.patch.object(dispatch, "command", local_command):
            fixture.define()
            fixture.lane(plans=f"{fixture.plan}. At most 3 open writers and 1 new starts per tick.\n"
                         "- **Programmatic dispatch:** on\n- **Ember:** on")
            fixture.accepted("plan-claim", fixture.plan, "--session", fixture.ORCHESTRATOR)
            # The orchestrator claims D-1 by hand under the holder an Ember start takes, and lands the record.
            claimed = fixture.invoke("task-claim", fixture.plan, "D-1", "--session", fixture.DISPATCHER,
                                     "--holder", "dp-D-1-e1")
            self.assertTrue(claimed.ok, claimed.render())
            fixture.git("add", "-A")
            fixture.git("commit", "-qm", "Record D-1 reservation")
            fixture.git("clone", "--bare", "--local", ".", str(remote))
            key, state = f"{fixture.plan}/D-1", home / "state"
            brief = (fixture.releases / "17" / "briefs" / "dp.md").read_text(encoding="utf-8")
            permit = dict(session=fixture.DISPATCHER, brief_sha256=hashlib.sha256(brief.encode()).hexdigest(),
                          activation="approved", expires="2099-01-01T00:00:00Z", astra="gpt-6.3-astra",
                          cards={key: dict(paths=["demo.py"], claims_left="none", holder="dp-D-1-e1")})
            args = SimpleNamespace(plan=int(fixture.plan), state_dir=state)
            held = f"HELD [{fixture.plan}] D-1 by dp-D-1-e1 chat: none base: none state: unstarted act-on: "
            preview = dispatch.queue(args)
            self.assertIn(held, "\n".join(preview["lines"]))
            self.assertEqual(preview["candidates"], [])  # the preview names no holder: nothing to admit
            granted = dispatch.queue(args, permit)
            self.assertEqual(granted["candidates"], [(fixture.plan, "D-1", "EMBER")])
            permit["cards"][key]["holder"] = "dp-D-1-e9"
            self.assertEqual(dispatch.queue(args, permit)["candidates"], [])
            permit["cards"][key]["holder"] = "dp-D-1-e1"
            # The pass claims nothing for it: it verifies the reservation and acknowledges the base.
            spec = dispatch.runner.load_card_spec(fixture.root, fixture.plan, "D-1")
            job = dispatch.Job(spec, "dp-D-1-e1", "muse", dispatch.runner.DEFAULT_MODEL, None, ("demo.py",),
                               reserved=True)
            # `tick` records CLAIMED after claim(), for a reserved start as for a fresh one.
            self.assertIsNone(dispatch.claim([job], fixture.DISPATCHER, state))
            self.assertEqual(prs, [])
            self.assertEqual([(r["holder"], r["status"]) for r in dispatch.receipts(state)], [("dp-D-1-e1", "CLAIMING")])
            sha = fixture.git("rev-parse", "main")
            dispatch.acknowledge(job, sha)
            comments = fixture.state()["comments"][str(spec.board_number)]
            self.assertIn("type: ACK", comments[-1]["body"])
            self.assertIn(f"chat: ember:dp-D-1-e1\nbase: {sha}", comments[-1]["body"])
            # Once its start is acknowledged the same grant admits nothing: a worker never starts twice.
            started = f"HELD [{fixture.plan}] D-1 by dp-D-1-e1 chat: "
            self.assertIn(started + f"ember:dp-D-1-e1 base: {sha} state: active", "\n".join(
                dispatch.queue(args)["lines"]))
            self.assertEqual(dispatch.queue(args, permit)["candidates"], [])



class GuardedBatchClaimTests(unittest.TestCase):
    """A batch of three cards is applied through the real Otto apply boundary on a scratch board. A refusal that
    lands after planning is judged where the reservation is written, for that card alone."""

    def setUp(self):
        from test_dev_transitions import DevWorkflowTransitionsTests

        self.fixture = fixture = DevWorkflowTransitionsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        self.home = fixture.root.parent
        remote = self.home / "records.git"
        env = {
            "GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.{remote}.pushInsteadOf",
            "GIT_CONFIG_VALUE_0": f"https://github.com/{fixture.REPOSITORY}.git",
            "GIT_AUTHOR_NAME": "Test", "GIT_COMMITTER_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_EMAIL": "test@example.invalid",
        }
        command = dispatch.command
        patches = (mock.patch.dict(os.environ, env), mock.patch.object(dispatch, "ROOT", fixture.root),
                   mock.patch.object(dispatch, "command", lambda *args, cwd=fixture.root: command(*args, cwd=cwd)))
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        fixture.define()
        fixture.tasks.write_text(fixture.tasks.read_text().replace(
            "| R Review rounds",
            "| D-2 Second demo | N | — | demo2.py | python3 -m unittest test_demo | [ ] |\n"
            "| D-3 Third demo | N | — | demo3.py | python3 -m unittest test_demo | [ ] |\n| R Review rounds"))
        fixture.lane(plans=f"{fixture.plan}. At most 3 open writers and 3 new starts per tick.\n"
                     "- **Programmatic dispatch:** on\n- **Ember:** on")
        fixture.accepted("plan-claim", fixture.plan, "--session", fixture.ORCHESTRATOR)
        fixture.git("add", "-A")
        fixture.git("commit", "-qm", "Activate lane")
        fixture.git("clone", "--bare", "--local", ".", str(remote))
        self.state = self.home / "state"
        self.jobs = [dispatch.Job(dispatch.runner.load_card_spec(fixture.root, fixture.plan, card), f"dp-{card}-e1", "muse",
                                  dispatch.runner.DEFAULT_MODEL, None, (f"demo{'' if card == 'D-1' else card[-1]}.py",))
                     for card in ("D-1", "D-2", "D-3")]

    def reservations(self):
        board = self.fixture.state()["comments"][str(self.jobs[0].spec.board_number)]
        return sorted(job.spec.card for job in self.jobs
                      if sum(f"RESERVATION {job.spec.card} holder: {job.holder}" in post["body"] for post in board) == 1)

    def run_claim(self, check):
        """`check(card, call)` is the live check: `call` counts that card's checks, the entry one first."""
        calls = {}

        def authorize(job):
            card = job.spec.card
            calls[card] = calls.get(card, 0) + 1
            return check(card, calls[card])

        outcome = {"tracked": False, "touched": [], "refused": []}
        try:
            dispatch.claim(self.jobs, self.fixture.DISPATCHER, self.state, outcome=outcome, authorize=authorize)
            raised = None
        except ValueError as exc:
            raised = exc
        return outcome, calls, raised

    def statuses(self):
        return {row["card"]: row["status"] for row in dispatch.receipts(self.state)}

    def test_an_authorized_batch_posts_each_reservation_once(self):
        outcome, calls, raised = self.run_claim(lambda card, call: None)
        self.assertIsNone(raised)
        self.assertEqual((self.reservations(), outcome["refused"]), (["D-1", "D-2", "D-3"], []))
        self.assertEqual(calls, {"D-1": 2, "D-2": 2, "D-3": 2})  # at the entry and again at the write
        self.assertEqual(self.statuses(), {"D-1": "CLAIMING", "D-2": "CLAIMING", "D-3": "CLAIMING"})

    def test_a_withdrawal_after_planning_stops_that_write_and_only_that_write(self):
        def check(card, call):
            if card == "D-2" and call == 2:  # the second check of D-2 is the guard at its own apply
                raise dispatch.PlanRefused("approval", "the single-use approval 9300 for 164/D-2 is withdrawn")

        outcome, calls, raised = self.run_claim(check)
        self.assertIsNone(raised)
        self.assertEqual(self.reservations(), ["D-1", "D-3"])  # zero D-2 post; A and C once each
        self.assertEqual([(job.spec.card, exc.code) for job, exc in outcome["refused"]], [("D-2", "approval")])
        self.assertEqual(self.statuses(), {"D-1": "CLAIMING", "D-3": "CLAIMING"})  # no spurious RECONCILE, no D-2 receipt
        self.assertNotIn(self.jobs[1], outcome["touched"])

    def test_a_plan_stop_before_the_write_drops_the_job_without_stranding_its_siblings(self):
        def check(card, call):
            if card == "D-2":
                raise dispatch.PlanRefused("stop", "a RULING stops plan 164 of this lane")

        outcome, calls, raised = self.run_claim(check)
        self.assertIsNone(raised)
        self.assertEqual((self.reservations(), calls["D-2"]), (["D-1", "D-3"], 1))
        self.assertEqual(self.statuses(), {"D-1": "CLAIMING", "D-3": "CLAIMING"})

    def test_a_lane_wide_stop_after_planning_still_stops_every_remaining_write(self):
        def check(card, call):
            if card == "D-2" and call == 2:
                raise dispatch.AuthorityRefused("stop", "a RULING stops this lane at epoch 1")

        outcome, calls, raised = self.run_claim(check)
        self.assertIsInstance(raised, ValueError)
        self.assertEqual(self.reservations(), ["D-1"])  # D-1 was claimed before the stop; D-2 and D-3 never post
        self.assertEqual(calls.get("D-3", 0), 0)
        self.assertEqual(outcome["refused"], [])

if __name__ == "__main__":
    unittest.main()
