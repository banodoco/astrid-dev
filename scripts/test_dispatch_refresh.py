"""One real Git author, a racing destination and simulated hosted proof."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_dispatch as d
import test_ember_runner


class DispatchRefreshTests(unittest.TestCase):
    def exercise(self, *, during_edit=False, during_proof=False, conflict=False, records=False,
                 red=False, integrate=True, lag=False, original_pr_base=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        env = mock.patch.dict(os.environ, {"GIT_ALLOW_PROTOCOL": "file", "HOME": str(home),
                                          "PATH": os.environ["PATH"]}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        fixture = test_ember_runner.EmberRunnerTests()
        repo = "astrid-dev" if records else "astrid-agent"
        remote, base = fixture._seed_remote(home, repo)
        spec = fixture._spec(repo=f"banodoco/{repo}", proof="tests/test_inputs.py")
        branch = f"task/{spec.plan}/{spec.card}"
        dest = "main" if records else spec.plan_branch
        real = subprocess.run

        def git(*args, cwd=remote):
            return real(["git", "-C", str(cwd), *args], capture_output=True,
                        text=True, check=True).stdout.strip()

        start = git("rev-parse", dest)
        job = d.Job(spec, "author", "muse", d.runner.DEFAULT_MODEL, None, ("inputs.md",),
                    expected_base=start, integrate=integrate)
        git("config", "user.name", "Author", cwd=base / repo)
        git("config", "user.email", "test@example.org", cwd=base / repo)
        seed = home / "seed"
        git("switch", "--detach", start, cwd=seed)
        workers, proofs, posts, drafts = [], [], [], []
        pushes, stale = [], []

        def advance():
            file = "inputs.md" if conflict else "sibling.md"
            (seed / file).write_text(f"sibling {len(proofs)}\n")
            git("add", file, cwd=seed)
            git("commit", "-qm", "Concurrent landing", cwd=seed)
            git("push", "origin", f"HEAD:refs/heads/{dest}", cwd=seed)

        def run(cmd, **kwargs):
            if cmd[0] == "git":
                if "push" in cmd:
                    pushes.append(cmd)
                return real(cmd, **kwargs)
            if cmd[0] == "muse":
                wt = Path(kwargs["cwd"])
                (wt / "inputs.md").write_text("authored\n")
                git("commit", "-qm", "Update\n\nProof: tests/test_inputs.py", "--", "inputs.md", cwd=wt)
                workers.append(git("rev-parse", "HEAD", cwd=wt))
                if during_edit:
                    advance()
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            if cmd[:3] == ["gh", "issue", "comment"]:
                posts.append(kwargs["input"])
                return subprocess.CompletedProcess(cmd, 0, stdout=spec.board_url + "#issuecomment-7")
            self.fail(f"unexpected command {cmd[0]}")

        def api(repo, endpoint, deadline, *, payload=None):
            head = git("rev-parse", branch)
            self.assertFalse(endpoint.endswith("/dispatches"))
            if endpoint.endswith("/attempts/1/jobs?per_page=100"):
                return dict(total_count=1, jobs=[dict(name="proof", head_sha=proofs[-1], run_id=len(proofs),
                                                      run_attempt=1, status="completed", conclusion="success")])
            if not records:
                self.assertIsNone(payload)
                if "/runs?" in endpoint:
                    proofs.append(head)
                    if during_proof and len(proofs) == 1:
                        advance()
                else:
                    self.assertEqual(endpoint, f"actions/runs/{len(proofs)}")
                failed = red and head != workers[0]
                message = git("show", "-s", "--format=%B", head)
                self.assertEqual(message.split("\n\n")[-1], "Proof: " + spec.proof)
                run = fixture._push_run(head, id=len(proofs), head_commit={"id": head, "message": message},
                                        conclusion="failure" if failed else "success")
                return {"total_count": 1, "workflow_runs": [run]} if "/runs?" in endpoint else run
            # The PR and hosted run can retain the original base even after main advances.
            pr_base = start if original_pr_base else git("rev-parse", dest)
            pr = fixture._pr(head, base={"ref": dest, "sha": pr_base}, draft=True)
            if endpoint.startswith("pulls?"):
                if lag and head != workers[0] and len(stale) < 2:
                    stale.append(head)
                    pr["head"]["sha"] = workers[0]
                return [pr] if drafts else []
            if endpoint == "pulls":
                drafts.append(payload)
                return pr
            if "/runs?" in endpoint:
                proofs.append(head)
                return {"workflow_runs": [fixture._records_run(head, pull_requests=[pr])]}
            if endpoint.endswith("/jobs"):
                if during_proof and len(proofs) == 1:
                    advance()
                return {"jobs": fixture._jobs()}
            self.fail(f"unexpected endpoint {endpoint}")

        with mock.patch.object(d, "check_holder"), mock.patch.object(d, "acknowledge"), \
                mock.patch.object(d, "free_window"), mock.patch.object(d, "repository_identity", return_value=spec.repo), \
                mock.patch.object(d, "_origin_identity", return_value=spec.repo), \
                mock.patch.object(d.runner, "proof_workflow_path", return_value=".github/workflows/focused-proof.yml"), \
                mock.patch.object(d.runner, "_proof_api", side_effect=api), mock.patch.object(subprocess, "run", run):
            result = d.run_one(job, home / "state", base, muse_cli_login=True)
        self.assertEqual(len(workers), 1, result)
        if lag:
            self.assertEqual(len(pushes), 2)  # Worker push and one refresh.
            self.assertEqual(len(stale), 2)
        self.assertEqual(result["status"], d.receipts(home / "state")[0]["status"])
        if conflict or not integrate or (during_edit and during_proof):
            self.assertEqual(result["status"], "RECONCILE", result)
            self.assertEqual(posts, [])
            self.assertEqual(len(proofs), int(during_proof))
            if integrate:
                self.assertEqual(result["worker_sha"], workers[0])
                self.assertEqual(result["head_sha"], git("rev-parse", branch))
                self.assertIn("conflict" if conflict else "twice", result["reason"])
            return

        self.assertEqual(result["status"], "BLOCKED" if red else "READY-PROOF", result)
        tip = git("rev-parse", branch)
        dest_tip = git("rev-parse", dest)
        if original_pr_base:
            self.assertNotEqual(start, dest_tip)
        self.assertEqual(git("show", "-s", "--format=%P", tip), f"{dest_tip} {workers[0]}")
        self.assertEqual(git("diff", "--name-only", dest_tip, tip), "inputs.md")
        self.assertEqual(git("show", tip + ":inputs.md"), "authored")
        self.assertEqual(proofs, [workers[0], tip] if during_proof else [tip])
        self.assertEqual((result["worker_sha"], result["head_sha"], result["base_sha"]),
                         (workers[0], tip, dest_tip))
        self.assertEqual(len(posts), 1)
        self.assertIn(tip, posts[0])
        self.assertIn("type: " + result["status"], posts[0])
        self.assertEqual(list((home / "state" / "worktrees").iterdir()), [])
        if records:
            self.assertEqual(len(drafts), 1)
            self.assertTrue(drafts[0]["draft"])
            self.assertEqual(drafts[0]["base"], "main")
            self.assertEqual(result["records_pr"], 3947)
        else:
            self.assertEqual(result["run_id"], len(proofs))

    def test_move_during_edit_proves_only_the_combined_tree(self):
        self.exercise(during_edit=True)

    def test_move_during_proof_discards_obsolete_green_and_proves_again(self):
        self.exercise(during_proof=True)

    def test_record_progress_on_main_refreshes_draft_without_landing(self):
        self.exercise(records=True, during_edit=True)

    def test_record_progress_during_docs_proof_reuses_the_same_draft(self):
        self.exercise(records=True, during_proof=True)

    def _exercise_delayed_draft(self, *, original_pr_base=False):
        # A Git subprocess can also sleep while waiting for exit. Only replace
        # the runner's clock so that those waits stay real and uncounted.
        with mock.patch.object(d.runner, "time", wraps=d.runner.time) as clock:
            clock.sleep = mock.Mock()
            self.exercise(records=True, during_proof=True, lag=True, original_pr_base=original_pr_base)
        self.assertEqual(clock.sleep.call_args_list, [mock.call(5), mock.call(5)])

    def test_records_refresh_waits_for_the_same_draft_to_show_the_new_head(self):
        self._exercise_delayed_draft()

    def test_records_refresh_keeps_the_pr_base_when_main_advances(self):
        self._exercise_delayed_draft(original_pr_base=True)

    def test_conflict_requires_orchestrator(self):
        self.exercise(during_edit=True, conflict=True)

    def test_a_second_move_does_not_loop(self):
        self.exercise(during_edit=True, during_proof=True)

    def test_red_integration_cannot_post_ready(self):
        self.exercise(during_proof=True, red=True)

    def test_without_opt_in_still_holds(self):
        self.exercise(during_edit=True, integrate=False)
