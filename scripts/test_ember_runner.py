#!/usr/bin/env python3
"""Tests for scripts/ember_runner.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ember_runner  # noqa: E402
from ci_shards import SHARDS  # noqa: E402


class EmberRunnerTests(unittest.TestCase):
    def test_advisory_bounds_board_text_and_preserves_receipt(self):
        names = ["@owner/evil" + chr(96) + "\nBLOCKED"] + [f"unexpected-{i}.py" for i in range(10)]
        review = ember_runner._scope_review(names, [])
        result = ember_runner.note_scope(dict(status="READY-PROOF", post="ready\n"),
                                         "banodoco/astrid-agent", review)
        self.assertEqual(len(result["scope_review"]["unexpected"]), 11)
        self.assertIn("(+3 more)", result["post"])
        self.assertNotIn("@owner", result["post"])
        self.assertNotIn("\nBLOCKED", result["post"])
        self.assertEqual(result["post"].count(chr(96)), 2)

    def test_extract_proof_selectors_prefers_trailer_else_card_proof(self):
        self.assertEqual(
            ember_runner.extract_proof_selectors(
                "TS-2: registry\n\nProof: tests/core/timeline/test_status_vocabulary.py\n",
                "Unit tests",
                "banodoco/astrid-agent",
            ),
            "tests/core/timeline/test_status_vocabulary.py",
        )
        self.assertEqual(
            ember_runner.extract_proof_selectors(
                "CS-6: signals",
                "`test_native_v2_contract.py`, `tests/core/generation/test_catalog_entries_dry_run.py`",
                "banodoco/astrid-agent",
            ),
            "tests/packs/h3_av/test_native_v2_contract.py tests/core/generation/test_catalog_entries_dry_run.py",
        )

    def test_parse_muse_json_steps(self):
        stdout = "\n".join([
            json.dumps({"type": "session_start"}),
            json.dumps({"type": "step_start", "step": 1}),
            json.dumps({"type": "tool_call", "name": "shell"}),
            json.dumps({"type": "model_step", "step": 2}),
            "not json",
        ])
        self.assertEqual(ember_runner.parse_muse_json_steps(stdout), 2)

    def test_run_ember_card_creates_worktree_runs_muse_proves_posts_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            remote_repo = tmp_path / "remote" / "astrid-agent.git"
            remote_repo.parent.mkdir(parents=True)
            subprocess.run(["git", "init", "--bare", str(remote_repo)], check=True, capture_output=True)

            seed = tmp_path / "seed"
            subprocess.run(["git", "clone", str(remote_repo), str(seed)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.name", "Test"], check=True)
            (seed / "README.md").write_text("init\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(seed), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(seed), "commit", "-m", "init"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "checkout", "-b", "release/17/plan-126"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "push", "-u", "origin", "release/17/plan-126"], check=True, capture_output=True)

            base_dir = tmp_path / "base"
            base_dir.mkdir()
            subprocess.run(["git", "clone", str(remote_repo), str(base_dir / "astrid-agent")], check=True, capture_output=True)
            worktree_dir = tmp_path / "worktrees"
            cache_dir = tmp_path / "cache"

            spec = ember_runner.CardSpec(
                plan="126",
                card="TS-2",
                outcome="Status registry",
                scope="`astrid/core/timeline/status_vocabulary.py`",
                proof="Run `python -m pytest -q tests/test_ts2.py`.",
                route="N",
                repo="banodoco/astrid-agent",
                plan_branch="release/17/plan-126",
                board_number=3162,
                board_url="https://github.com/banodoco/astrid-dev/issues/3162",
                brief_path="releases/16/briefs/h3.md",
                lane="h3",
                orchestrator="h3-orchestrator",
                run_id="r17-p126",
            )

            seen = {"muse_cmd": None, "muse_env": None, "prompt": None, "gh_calls": []}
            real_run = subprocess.run

            def fake_subprocess_run(cmd, cwd=None, env=None, text=None, capture_output=None, timeout=None, check=False, input=None):
                if cmd[0] == "git":
                    return real_run(cmd, cwd=cwd, env=env, text=text, capture_output=capture_output,
                                    timeout=timeout, check=check, input=input)
                if cmd[0] == "muse":
                    seen["muse_cmd"] = cmd
                    seen["muse_env"] = env
                    prompt_idx = cmd.index("--prompt-file") + 1
                    seen["prompt"] = Path(cmd[prompt_idx]).read_text(encoding="utf-8")
                    # Simulate worker committing a change in the worktree.
                    wt = Path(cwd)
                    subprocess.run(["git", "-C", str(wt), "config", "user.email", "w@example.com"], check=True)
                    subprocess.run(["git", "-C", str(wt), "config", "user.name", "Worker"], check=True)
                    (wt / "status.py").write_text("x = 1\n", encoding="utf-8")
                    subprocess.run(["git", "-C", str(wt), "add", "status.py"], check=True)
                    trailer = seen["prompt"].split("`Proof: ", 1)[1].split("`", 1)[0]
                    subprocess.run(
                        ["git", "-C", str(wt), "commit", "-m", f"TS-2: registry\n\nProof: {trailer}"],
                        check=True,
                        capture_output=True,
                    )
                    return subprocess.CompletedProcess(
                        cmd, 0,
                        stdout=json.dumps({"type": "step_start", "step": 1}) + "\n",
                        stderr="",
                    )
                if cmd[0] == "gh":
                    seen["gh_calls"].append((cmd, input))
                    self.assertFalse(cmd[2].endswith("/dispatches"))
                    if "/runs?" in cmd[2] or cmd[2].endswith("/actions/runs/99901"):
                        head_sha = subprocess.run(
                            ["git", "-C", str(remote_repo), "rev-parse", "refs/heads/task/126/TS-2"],
                            check=True, capture_output=True, text=True,
                        ).stdout.strip()
                        run = self._push_run(head_sha, "tests/test_ts2.py", head_branch="task/126/TS-2")
                        if "/runs?" in cmd[2]:
                            run = {"total_count": 1, "workflow_runs": [run]}
                        return subprocess.CompletedProcess(cmd, 0, json.dumps(run), "")
                    if cmd[:2] == ["gh", "api"]:
                        return subprocess.CompletedProcess(
                            cmd, 0, stdout=json.dumps({"path": ".github/workflows/focused-proof.yml"}), stderr=""
                        )
                    return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with mock.patch.dict(os.environ, {"META_API_KEY": "secret-test-key"}), \
                 mock.patch.object(ember_runner, "load_card_spec", return_value=spec), \
                 mock.patch.object(ember_runner.subprocess, "run", side_effect=fake_subprocess_run):
                result = ember_runner.run_ember_card(
                    root=SCRIPTS_DIR.parent,
                    plan="126",
                    card="TS-2",
                    holder="h3-TS-2-e1",
                    max_steps=40,
                    base_dir=base_dir,
                    worktree_dir=worktree_dir,
                    cache_dir=cache_dir,
                    poll_interval=0,
                )

            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(result["steps"], 1)
            self.assertEqual(result["run_id"], 99901)
            self.assertIn("--contributor-mode", seen["muse_cmd"])
            idx = seen["muse_cmd"].index("--contributor-mode")
            self.assertEqual(seen["muse_cmd"][idx + 1], "off")
            self.assertIn("muse-ember-1.1", seen["muse_cmd"])
            self.assertEqual(seen["muse_env"]["UV_CACHE_DIR"], str(cache_dir / "uv"))
            self.assertEqual(seen["muse_env"]["pnpm_config_store_dir"], str(cache_dir / "pnpm-store"))
            self.assertNotIn("secret-test-key", result["post"])
            self.assertIn("READY-PROOF banodoco/astrid-agent task/126/TS-2", result["post"])
            self.assertIn("from_session: h3-TS-2-e1", result["post"])
            # Worktree and prompt temp dir must be cleaned up.
            self.assertEqual(list(worktree_dir.iterdir()), [])
            # gh issue comment was called once.
            comment_calls = [c for c in seen["gh_calls"] if c[0][:3] == ["gh", "issue", "comment"]]
            self.assertEqual(len(comment_calls), 1)

    def test_run_card_controller_commits_a_clean_muse_finish_without_a_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            remote_repo = tmp_path / "remote" / "astrid-agent.git"
            remote_repo.parent.mkdir(parents=True)
            subprocess.run(["git", "init", "--bare", str(remote_repo)], check=True, capture_output=True)

            seed = tmp_path / "seed"
            subprocess.run(["git", "clone", str(remote_repo), str(seed)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.name", "Test"], check=True)
            (seed / "README.md").write_text("init\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(seed), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(seed), "commit", "-m", "init"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "checkout", "-b", "release/17/plan-126"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "push", "-u", "origin", "release/17/plan-126"], check=True, capture_output=True)

            base_dir = tmp_path / "base"
            base_dir.mkdir()
            subprocess.run(["git", "clone", str(remote_repo), str(base_dir / "astrid-agent")], check=True, capture_output=True)
            worktree_dir = tmp_path / "worktrees"
            cache_dir = tmp_path / "cache"

            spec = ember_runner.CardSpec(
                plan="126",
                card="TS-2",
                outcome="Status registry",
                scope="`status.py`",
                proof="bash scripts/worker-env/agent-pytest.sh -q tests/test_ts2.py",
                route="N",
                repo="banodoco/astrid-agent",
                plan_branch="release/17/plan-126",
                board_number=3162,
                board_url="https://github.com/banodoco/astrid-dev/issues/3162",
                brief_path="releases/16/briefs/h3.md",
                lane="h3",
                orchestrator="h3-orchestrator",
                run_id="r17-p126",
            )

            seen = {"muse_cmd": None, "muse_env": None, "prompt": None, "gh_calls": []}
            real_run = subprocess.run

            def fake_subprocess_run(cmd, cwd=None, env=None, text=None, capture_output=None, timeout=None, check=False, input=None):
                if cmd[0] == "git":
                    return real_run(cmd, cwd=cwd, env=env, text=text, capture_output=capture_output,
                                    timeout=timeout, check=check, input=input)
                if cmd[0] == "muse":
                    seen["muse_cmd"] = cmd
                    seen["muse_env"] = env
                    prompt_idx = cmd.index("--prompt-file") + 1
                    seen["prompt"] = Path(cmd[prompt_idx]).read_text(encoding="utf-8")
                    # Simulate worker committing a change in the worktree.
                    wt = Path(cwd)
                    subprocess.run(["git", "-C", str(wt), "config", "user.email", "w@example.com"], check=True)
                    subprocess.run(["git", "-C", str(wt), "config", "user.name", "Worker"], check=True)
                    (wt / "status.py").write_text("x = 1\n", encoding="utf-8")  # left uncommitted
                    return subprocess.CompletedProcess(
                        cmd, 0,
                        stdout=json.dumps({"type": "step_start", "step": 1}) + "\n",
                        stderr="",
                    )
                if cmd[0] == "gh":
                    seen["gh_calls"].append((cmd, input))
                    self.assertFalse(cmd[2].endswith("/dispatches"))
                    if "/runs?" in cmd[2] or cmd[2].endswith("/actions/runs/99901"):
                        head_sha = subprocess.run(
                            ["git", "-C", str(remote_repo), "rev-parse", "refs/heads/task/126/TS-2"],
                            check=True, capture_output=True, text=True,
                        ).stdout.strip()
                        run = self._push_run(head_sha, "tests/test_ts2.py", head_branch="task/126/TS-2")
                        if "/runs?" in cmd[2]:
                            run = {"total_count": 1, "workflow_runs": [run]}
                        return subprocess.CompletedProcess(cmd, 0, json.dumps(run), "")
                    if cmd[:2] == ["gh", "api"]:
                        return subprocess.CompletedProcess(
                            cmd, 0, stdout=json.dumps({"path": ".github/workflows/focused-proof.yml"}), stderr=""
                        )
                    return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with mock.patch.dict(os.environ, {"META_API_KEY": "secret-test-key", "GIT_AUTHOR_NAME": "C", "GIT_AUTHOR_EMAIL": "c@example.com", "GIT_COMMITTER_NAME": "C", "GIT_COMMITTER_EMAIL": "c@example.com"}), \
                 mock.patch.object(ember_runner, "load_card_spec", return_value=spec), \
                 mock.patch.object(ember_runner.subprocess, "run", side_effect=fake_subprocess_run):
                result = ember_runner.run_card(
                    root=SCRIPTS_DIR.parent,
                    plan="126",
                    card="TS-2",
                    holder="h3-TS-2-e1",
                    provider="muse",
                    model=ember_runner.DEFAULT_MODEL,
                    allowed_paths=("status.py",),
                    max_steps=40,
                    base_dir=base_dir,
                    worktree_dir=worktree_dir,
                    cache_dir=cache_dir,
                    poll_interval=0,
                )

            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(result["controller_commit"], "controller-committed; worker did not commit")
            self.assertIn("note: controller-committed; worker did not commit", result["post"])
            msg = subprocess.run(["git", "-C", str(remote_repo), "log", "-1", "--format=%B",
                                  "refs/heads/task/126/TS-2"], check=True, capture_output=True, text=True).stdout
            self.assertTrue(msg.startswith("TS-2 (126)"))
            self.assertIn("Proof: tests/test_ts2.py", msg)
            self.assertEqual(result["steps"], 1)
            self.assertEqual(result["run_id"], 99901)
            self.assertIn("--contributor-mode", seen["muse_cmd"])
            idx = seen["muse_cmd"].index("--contributor-mode")
            self.assertEqual(seen["muse_cmd"][idx + 1], "off")
            self.assertIn("muse-ember-1.1", seen["muse_cmd"])
            self.assertEqual(seen["muse_env"]["UV_CACHE_DIR"], str(cache_dir / "uv"))
            self.assertEqual(seen["muse_env"]["pnpm_config_store_dir"], str(cache_dir / "pnpm-store"))
            self.assertNotIn("secret-test-key", result["post"])
            self.assertIn("READY-PROOF banodoco/astrid-agent task/126/TS-2", result["post"])
            self.assertIn("from_session: h3-TS-2-e1", result["post"])
            # Worktree and prompt temp dir must be cleaned up.
            self.assertEqual(list(worktree_dir.iterdir()), [])
            # gh issue comment was called once.
            comment_calls = [c for c in seen["gh_calls"] if c[0][:3] == ["gh", "issue", "comment"]]
            self.assertEqual(len(comment_calls), 1)

    # --- controller commit fallback for Muse workers that finish without committing ---

    def _uncommitted_worktree(self, tmp: Path) -> Path:
        wt = tmp / "wt"
        subprocess.run(["git", "init", "-q", str(wt)], check=True)
        subprocess.run(["git", "-C", str(wt), "config", "user.email", "c@example.com"], check=True)
        subprocess.run(["git", "-C", str(wt), "config", "user.name", "Controller"], check=True)
        (wt / "src").mkdir()
        (wt / "src" / "a.py").write_text("a = 1\n", encoding="utf-8")
        (wt / "other.py").write_text("o = 1\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(wt), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(wt), "commit", "-q", "-m", "base"], check=True)
        return wt

    def _cc_spec(self, proof="bash scripts/worker-env/agent-pytest.sh -q tests/test_a.py"):
        return ember_runner.CardSpec(
            plan="32", card="R1.11", outcome="o", scope="`src/a.py`", proof=proof, route="N",
            repo="banodoco/astrid-agent", plan_branch="release/18/plan-32", board_number=4087,
            board_url="https://github.com/banodoco/astrid-dev/issues/4087",
            brief_path="releases/18/briefs/portable-generation.md", lane="portable-generation",
            orchestrator="portable-generation-orchestrator", run_id="r18")

    def _head(self, wt: Path) -> str:
        return subprocess.run(["git", "-C", str(wt), "rev-parse", "HEAD"], check=True,
                              capture_output=True, text=True).stdout.strip()

    def _dirty(self, wt: Path) -> str:
        return subprocess.run(["git", "-C", str(wt), "status", "--porcelain"], check=True,
                              capture_output=True, text=True).stdout

    def test_controller_commit_commits_in_scope_edits_with_the_card_selectors(self):
        with tempfile.TemporaryDirectory() as tmp:
            wt = self._uncommitted_worktree(Path(tmp))
            base = self._head(wt)
            (wt / "src" / "a.py").write_text("a = 2\n", encoding="utf-8")
            (wt / "src" / "new.py").write_text("n = 1\n", encoding="utf-8")
            self.assertTrue(ember_runner._controller_commit(wt, self._cc_spec(), ("src",)))
            self.assertNotEqual(self._head(wt), base)
            self.assertEqual(self._dirty(wt), "")
            msg = subprocess.run(["git", "-C", str(wt), "log", "-1", "--format=%B"], check=True,
                                 capture_output=True, text=True).stdout
            self.assertTrue(msg.startswith("R1.11 (32)\n"))
            self.assertEqual(msg.strip().splitlines()[-1], "Proof: tests/test_a.py")

    def test_controller_commit_allows_supporting_edits_and_deletions(self):
        for expected in [("src",), ()]:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as tmp:
                wt = self._uncommitted_worktree(Path(tmp))
                (wt / "other.py").unlink()
                (wt / "helper.py").write_text("value = 1")
                self.assertTrue(ember_runner._controller_commit(wt, self._cc_spec(), expected))
                self.assertEqual(self._dirty(wt), "")

    def test_controller_commit_refuses_and_leaves_the_worktree_unchanged(self):
        cases = {
            "credential file": (lambda wt: (wt / ".env").write_text("private"), ("src",), None),
            "no assignment": (lambda wt: (wt / "src" / "a.py").write_text("a = 2\n"), None, None),
            "no card selectors": (lambda wt: (wt / "src" / "a.py").write_text("a = 2\n", encoding="utf-8"),
                                  ("src",), "Unit tests"),
            "no changes": (lambda wt: None, ("src",), None),
        }
        for name, (edit, allowed, proof) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                wt = self._uncommitted_worktree(Path(tmp))
                base = self._head(wt)
                edit(wt)
                before = self._dirty(wt)
                spec = self._cc_spec(proof) if proof else self._cc_spec()
                self.assertFalse(ember_runner._controller_commit(wt, spec, allowed))
                self.assertEqual(self._head(wt), base)
                self.assertEqual(self._dirty(wt), before)
                staged = subprocess.run(["git", "-C", str(wt), "diff", "--cached", "--name-only"],
                                        check=True, capture_output=True, text=True).stdout
                self.assertEqual(staged, "")

    def test_controller_commit_note_marks_the_result_and_the_post(self):
        result = ember_runner._note_controller_commit({"status": "READY-PROOF", "post": "READY-PROOF x\n"})
        self.assertEqual(result["controller_commit"], "controller-committed; worker did not commit")
        self.assertTrue(result["post"].endswith("note: controller-committed; worker did not commit\n"))

    def test_prompt_keeps_marked_integration_runs_for_hosted_proof(self):
        long = self._cc_spec("bash scripts/worker-env/agent-pytest.sh -q tests/test_a.py && "
                          "bash scripts/worker-env/agent-pytest.sh -q -m integration tests/integrations/test_b_cpu.py")
        prompt = ember_runner.build_task_start_message(long, "h-e1", "abc", "task/32/R1.11", "32-x")
        self.assertIn("--collect-only -q", prompt)
        self.assertIn("Commit before you finish", prompt)
        short = ember_runner.build_task_start_message(self._cc_spec(), "h-e1", "abc", "task/32/R1.11", "32-x")
        self.assertNotIn("--collect-only", short)

    def test_prompt_separates_local_commands_from_the_proof_trailer(self):
        for repo, files in (
                ("astrid-runtime", "tests/test_element_preview_tasks.py"),
                ("astrid-agent", "tests/core/pack/test_pack_management.py "
                                 "tests/integrations/test_pack_relationships.py")):
            command = f"python -m pytest -p no:cacheprovider -q {files}"
            spec = self._spec(repo=f"banodoco/{repo}", proof=f"Run `{command}`. Check {files} again.")
            for native in (False, True):
                with self.subTest(repo=repo, native=native):
                    prompt = ember_runner.build_task_start_message(
                        spec, "holder", "abc", "task/125/R1.6", "125-x", native=native)
                    self.assertIn(command, prompt)
                    self.assertIn(f"`Proof: {files}`", prompt)
                    self.assertEqual(prompt.count("Proof:"), 1)
                    self.assertNotIn("echoed", prompt)
                    self.assertIn("pytest node", prompt)

    def test_prompt_distinguishes_app_files_and_missing_selectors(self):
        app = self._spec(repo="banodoco/astrid-app", proof="Run `npx vitest run src/preview.test.tsx`.")
        prompt = ember_runner.build_task_start_message(app, "holder", "abc", "task/1/A", "1-x")
        self.assertIn("`Proof: src/preview.test.tsx`", prompt)
        self.assertNotIn("pytest node", prompt)
        unknown = self._cc_spec("Run the focused tests.")
        prompt = ember_runner.build_task_start_message(unknown, "holder", "abc", "task/1/B", "1-x")
        self.assertIn("`Proof: <selectors>`", prompt)
        self.assertNotIn("echoed", prompt)

    def test_prompt_preserves_an_already_focused_selector(self):
        for selector in ("tests/test_a.py", "tests/test_a.py::TestA::test_one"):
            prompt = ember_runner.build_task_start_message(
                self._cc_spec(selector), "holder", "abc", "task/1/A", "1-x")
            self.assertIn(f"`Proof: {selector}`", prompt)

    def test_native_command_in_trailer_reports_a_safe_actionable_mismatch(self):
        import dataclasses

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root, "astrid-runtime", workflow='on:\n  push:\n    branches: ["task/**"]\n')
            for name, value in (("user.email", "t@example.com"), ("user.name", "Test")):
                subprocess.run(["git", "-C", str(root / "base/astrid-runtime"), "config", name, value],
                               check=True)
            path = "tests/test_element_preview_tasks.py"
            command = f"python -m pytest -p no:cacheprovider -q {path}"
            spec = dataclasses.replace(
                self._spec(repo="banodoco/astrid-runtime", card="R1.6", proof=command), route="X")

            def reply(prompt_file, worktree_path, _deadline):
                self.assertIn(f"`Proof: {path}`", Path(prompt_file).read_text(encoding="utf-8"))
                self.assertIn("Read before work.", Path(prompt_file).read_text(encoding="utf-8"))
                (worktree_path / "inputs.md").write_text("edit\n", encoding="utf-8")
                return f"COMMIT inputs.md\nProof: {command} --token private-value {'x' * 750}\n"

            with mock.patch.object(ember_runner, "load_card_spec", return_value=spec), \
                    mock.patch.object(ember_runner, "pin_notice", return_value="Read before work."):
                result = ember_runner.run_card(
                    root=SCRIPTS_DIR.parent, plan=spec.plan, card=spec.card, holder="test-125-R1.6-1",
                    max_steps=40, provider=ember_runner.PARENT_PROVIDER, model="claude-sonnet-5-5",
                    effort="high", allowed_paths=("inputs.md",), native_handoff=reply,
                    focused_handoff=mock.Mock(side_effect=AssertionError("invalid proof handed off")),
                    base_dir=root / "base", worktree_dir=root / "worktrees", cache_dir=root / "cache",
                    poll_interval=0)
            self.assertEqual(result["status"], "RECONCILE", result)
            self.assertIn(f"expected {path}", result["reason"])
            self.assertIn(f"received {command}", result["reason"])
            self.assertNotIn("private-value", result["reason"])
            self.assertLess(len(result["reason"]), 600)

    def test_native_start_message_farms_work_out_and_the_plain_one_does_not(self):
        """Only a native author, the judge and not the typist, is told to call the unit helper by its
        absolute path — the author's cwd is its task worktree, which may be another repository — and to
        do the work itself rather than stop when that helper is absent."""
        plain = ember_runner.build_task_start_message(self._cc_spec(), "h-e1", "abc", "task/32/R1.11", "32-x")
        native = ember_runner.build_task_start_message(self._cc_spec(), "h-e1", "abc", "task/32/R1.11", "32-x",
                                                       native=True)
        helper = f"`python3 {ember_runner.UNIT_HELPER}`"
        self.assertTrue(ember_runner.UNIT_HELPER.is_absolute(), ember_runner.UNIT_HELPER)
        for phrase in ("judge, not the typist", helper, "route N", "route X",
                       "If that helper is unavailable in this workspace, do the work yourself",
                       "Review each returned diff", "name each helper call in your reply"):
            self.assertIn(phrase, native)
            self.assertNotIn(phrase, plain)
        # One paragraph, whole and last: nothing else in either message names the helper.
        [paragraph] = [line for line in native.splitlines() if "judge, not the typist" in line]
        self.assertTrue(native.endswith(paragraph + "\n"))
        self.assertEqual(native.count("unit_helper"), 1)
        self.assertNotIn("unit_helper", plain)

    def test_load_card_spec_board_number_is_int_not_issue_dict(self):
        import otto_dev
        import otto.config
        row = mock.Mock(outcome="o", scope="s", proof="p", route="N")
        ctx = mock.Mock(lane=None, lane_text="**Lane:** h3\n", release=17, run_id=None, path=Path("plans/126-x"))
        board = {"number": 3192, "title": "board", "state": "open"}
        import records
        with mock.patch.object(otto.config, "load_workspace", return_value=mock.Mock()), \
             mock.patch.object(records, "source_repository", return_value="banodoco/astrid-dev"), \
             mock.patch.object(otto_dev, "_dev_context", return_value=ctx), \
             mock.patch.object(otto_dev, "_dev_task_row", return_value=row), \
             mock.patch.object(otto_dev, "_dev_board", return_value=board), \
             mock.patch.object(otto_dev, "_dev_branch_pairs",
                               return_value={"banodoco/astrid-agent": "release/17/plan-126"}):
            spec = ember_runner.load_card_spec(Path("/nonexistent"), "126", "CT-1", repo_override="astrid-agent",
                                               branch_override="release/17/plan-126")
        self.assertIsInstance(spec.board_number, int)
        self.assertEqual(spec.board_number, 3192)
        self.assertTrue(spec.board_url.endswith("/issues/3192"))


    def test_load_card_spec_accepts_recorded_pack_pr_repository_at_its_pin(self):
        import otto_dev
        import otto.config
        import records
        pin = "1b18a647f70528076156d6b9867d4684bab0e148"
        row = mock.Mock(outcome="Draft legacy recovery", scope="Steerable-Motion transition checklist",
                        proof="p", route="N")
        ctx = mock.Mock(
            lane=None, lane_text="**Lane:** steerable-motion\n", release=18, run_id=None,
            path=Path("plans/141-x"), repository="banodoco/astrid-dev",
            branch_record=("`banodoco/astrid-agent: release/18/plan-141`; "
                           "`banodoco/astrid-dev: release/18/plan-141`, Steerable-Motion by pack PR"),
            inputs=f"[Steerable Motion](https://github.com/banodoco/Steerable-Motion/tree/{pin})", plan="")
        board = {"number": 4870, "title": "board", "state": "open"}
        patches = [
            mock.patch.object(otto.config, "load_workspace", return_value=mock.Mock()),
            mock.patch.object(records, "source_repository", return_value="banodoco/astrid-dev"),
            mock.patch.object(otto_dev, "_dev_context", return_value=ctx),
            mock.patch.object(otto_dev, "_dev_task_row", return_value=row),
            mock.patch.object(otto_dev, "_dev_board", return_value=board),
            mock.patch.object(otto_dev, "_dev_branch_pairs", return_value={
                "banodoco/astrid-agent": "release/18/plan-141",
                "banodoco/astrid-dev": "release/18/plan-141"}),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        spec = ember_runner.load_card_spec(Path("/nonexistent"), "141", "EX-2",
                                           repo_override="banodoco/Steerable-Motion")
        self.assertEqual((spec.repo, spec.plan_branch, spec.pinned_sha, spec.landing),
                         ("banodoco/steerable-motion", pin, pin, "pack-pr"))
        self.assertEqual(spec.task_branch, "task/141/EX-2")
        agent = ember_runner.load_card_spec(Path("/nonexistent"), "141", "EX-2",
                                            repo_override="banodoco/astrid-agent")
        self.assertEqual((agent.repo, agent.plan_branch, agent.pinned_sha, agent.landing),
                         ("banodoco/astrid-agent", "release/18/plan-141", "", ""))
        with self.assertRaisesRegex(ValueError, "target disagrees"):
            ember_runner.load_card_spec(Path("/nonexistent"), "141", "EX-2",
                                        repo_override="banodoco/astrid-app")

    def _seed_remote(self, tmp_path, repo_short="astrid-dev", *, workflow=None):
        """A bare remote carrying the plan branch, plus the base clone the runner reads."""
        remote_repo = tmp_path / "remote" / f"{repo_short}.git"
        remote_repo.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "--bare", str(remote_repo)], check=True, capture_output=True)

        seed = tmp_path / "seed"
        subprocess.run(["git", "clone", str(remote_repo), str(seed)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(seed), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(seed), "config", "user.name", "Test"], check=True)
        (seed / "inputs.md").write_text("record\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(seed), "add", "inputs.md"], check=True)
        subprocess.run(["git", "-C", str(seed), "commit", "-m", "init"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(seed), "checkout", "-b", "release/17/plan-125"], check=True,
                       capture_output=True)
        (seed / "plan.md").write_text("plan\n", encoding="utf-8")
        if workflow is not None:
            path = seed / ".github/workflows/focused-proof.yml"
            path.parent.mkdir(parents=True)
            path.write_text(workflow, encoding="utf-8")
            subprocess.run(["git", "-C", str(seed), "add", str(path)], check=True)
        subprocess.run(["git", "-C", str(seed), "add", "plan.md"], check=True)
        subprocess.run(["git", "-C", str(seed), "commit", "-m", "plan record"], check=True,
                       capture_output=True)
        subprocess.run(["git", "-C", str(seed), "push", "-u", "origin", "release/17/plan-125"], check=True,
                       capture_output=True)
        # main is the records base, and it sits behind the plan branch so the two differ.
        subprocess.run(["git", "-C", str(seed), "push", "origin", "release/17/plan-125~1:refs/heads/main"],
                       check=True, capture_output=True)

        base_dir = tmp_path / "base"
        base_dir.mkdir()
        subprocess.run(["git", "clone", str(remote_repo), str(base_dir / repo_short)], check=True,
                       capture_output=True)
        return remote_repo, base_dir

    def _spec(self, repo="banodoco/astrid-dev", card="RS1.18", proof="test_check_docs.py"):
        return ember_runner.CardSpec(
            plan="125", card=card, outcome="Record the stage-1 evidence",
            scope="`plans/125-element-runtime-adapters/inputs.md`", proof=proof, route="N",
            repo=repo, plan_branch="release/17/plan-125", board_number=3168,
            board_url="https://github.com/banodoco/astrid-dev/issues/3168",
            brief_path="releases/16/briefs/dependable.md", lane="dependable",
            orchestrator="dependable-orchestrator", run_id="r17-dependable")

    def _gh_stub(self, seen, *, pulls, runs, jobs=None, api_404=False):
        """Real fixture git, simulated worker and GitHub."""
        real_run = subprocess.run

        def fake(cmd, cwd=None, env=None, text=None, capture_output=None, timeout=None, check=False,
                 input=None):
            if cmd[0] == "git":
                return real_run(cmd, cwd=cwd, env=env, text=text, capture_output=capture_output,
                                timeout=timeout, check=check, input=input)
            if cmd[0] == "muse":
                wt = Path(cwd)
                subprocess.run(["git", "-C", str(wt), "config", "user.email", "w@example.com"], check=True)
                subprocess.run(["git", "-C", str(wt), "config", "user.name", "Worker"], check=True)
                (wt / "inputs.md").write_text("record, corrected\n", encoding="utf-8")
                subprocess.run(["git", "-C", str(wt), "add", "inputs.md"], check=True)
                subprocess.run(["git", "-C", str(wt), "commit", "-m",
                                f"RS1.18: record the stage-1 evidence\n\nProof: test_check_docs.py"],
                               check=True, capture_output=True)
                seen["head"] = real_run(["git", "-C", str(wt), "rev-parse", "HEAD"], check=True,
                                        text=True, capture_output=True).stdout.strip()
                if pulls:
                    pulls[0] = self._pr(seen["head"], **pulls[0])
                return subprocess.CompletedProcess(
                    cmd, 0, stdout=json.dumps({"type": "step_start", "step": 1}) + "\n", stderr="")
            seen["gh_calls"].append((cmd, input))
            if cmd[:2] == ["gh", "api"]:
                if api_404:
                    return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="HTTP 404: Not Found")
                if "/contents/" in cmd[2]:
                    return subprocess.CompletedProcess(
                        cmd, 0, json.dumps({"path": ".github/workflows/focused-proof.yml"}), "")
                if "/issues/" in cmd[2] and cmd[2].endswith("/comments"):
                    return subprocess.CompletedProcess(cmd, 0, json.dumps({"id": 1}), "")
                if "/pulls/" in cmd[2] and "PATCH" in cmd:
                    # An ephemeral proof draft this run opened, closed on the way out.
                    self.assertIn("state=closed", cmd)
                    return subprocess.CompletedProcess(cmd, 0, json.dumps({"state": "closed"}), "")
                if "/pulls?" in cmd[2]:
                    payload = pulls
                elif cmd[2].endswith("/pulls"):
                    self.assertTrue(json.loads(input)["draft"])
                    pulls.append(self._pr(seen["head"]))
                    payload = pulls[0]
                elif "/runs?" in cmd[2]:
                    payload = {"workflow_runs": [self._records_run(seen["head"], **run) for run in runs]}
                elif cmd[2].endswith("/jobs"):
                    payload = {"jobs": jobs}
                else:
                    self.fail(f"unexpected request {cmd}")
                return subprocess.CompletedProcess(cmd, 0, json.dumps(payload), "")
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

        return fake

    def _run_card(self, spec, tmp_path, fake, **kwargs):
        with mock.patch.dict(os.environ, {"META_API_KEY": "secret-test-key"}), \
             mock.patch.object(ember_runner, "load_card_spec", return_value=spec), \
             mock.patch.object(ember_runner.subprocess, "run", side_effect=fake):
            return ember_runner.run_ember_card(
                root=SCRIPTS_DIR.parent, plan=spec.plan, card=spec.card,
                holder=f"dependable-{spec.card}-e1", max_steps=40, base_dir=tmp_path / "base",
                worktree_dir=tmp_path / "worktrees", cache_dir=tmp_path / "cache",
                poll_interval=0, **kwargs)

    def test_run_ember_card_posts_blocked_when_the_repo_has_no_proof_workflow(self):
        """A card in a repository without focused-proof.yml posts BLOCKED instead of crashing."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            remote_repo, _ = self._seed_remote(tmp_path, repo_short="manual-product")
            spec = self._spec(repo="banodoco/manual-product")
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, pulls=[], runs=[], api_404=True)
            result = self._run_card(spec, tmp_path, fake)

            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("banodoco/manual-product has no focused-proof.yml to dispatch", result["reason"])
            self.assertIn("BLOCKED RS1.18", result["post"])
            self.assertIn("task/125/RS1.18", result["post"])
            self.assertNotIn("secret-test-key", result["post"])
            self.assertEqual([c[0][:2] for c in seen["gh_calls"] if c[0][:2] == ["gh", "workflow"]], [])
            comments = [c for c in seen["gh_calls"] if c[0][:3] == ["gh", "issue", "comment"]]
            self.assertEqual(len(comments), 1)
            # The pushed branch is kept, so the worker's work survives the death.
            pushed = subprocess.run(["git", "-C", str(remote_repo), "rev-parse", "refs/heads/task/125/RS1.18"],
                                    check=True, capture_output=True, text=True).stdout.strip()
            self.assertEqual(pushed, result["head_sha"])

    def _pr(self, sha, **overrides):
        return {"number": 3947, "state": "open", "base": {"ref": "main", "sha": "a" * 40},
                "head": {"repo": {"full_name": "banodoco/astrid-dev"}, "ref": "task/125/RS1.18",
                         "sha": sha}, **overrides}

    def _records_run(self, sha, **overrides):
        return {"id": 4932202, "path": ".github/workflows/docs.yml", "event": "pull_request",
                "head_branch": "task/125/RS1.18", "head_sha": sha, "pull_requests": [self._pr(sha)],
                "status": "completed", "conclusion": "success", "run_attempt": 1, **overrides}

    def _jobs(self):
        return [{"name": name, "status": "completed", "conclusion": "success"}
                for name in ["documentation", *(f"documentation-tests ({i})" for i in range(SHARDS))]]

    def _product_run(self, sha, **overrides):
        return {"id": 99901, "path": ".github/workflows/focused-proof.yml", "event": "workflow_dispatch",
                "repository": {"full_name": "banodoco/astrid-agent"}, "head_branch": "task/125/RS1.18",
                "head_sha": sha, "status": "completed", "conclusion": "success", **overrides}

    def _push_run(self, sha, selectors="tests/test_inputs.py", **overrides):
        return dict(self._product_run(sha, event="push", run_attempt=1, head_commit={
            "id": sha, "message": f"Update\n\nProof: {selectors}"}), **overrides)

    def test_automatic_proof_checks_both_listing_and_pinned_run(self):
        repo, branch, head = "banodoco/astrid-agent", "task/125/RS1.18", "b"*40
        selectors = "tests/test_inputs.py"
        run = self._push_run(head)
        for changes in (dict(id=True), dict(id=0), dict(head_branch="other"), dict(head_sha="stale"),
                        dict(event="workflow_dispatch"), dict(path="other.yml"), dict(inputs={"ref": "main"}),
                        dict(repository={"full_name": "other/repo"}), dict(head_commit=dict(id="wrong")),
                        dict(head_commit=dict(id=head, message="Update\n\nProof: tests/different.py"))):
            bad = dict(run, **changes)
            with self.subTest(changes=changes), mock.patch.object(ember_runner, "_proof_api") as api:
                api.return_value = {"total_count": 1, "workflow_runs": [bad]}
                with self.assertRaises(ember_runner.ProofError):
                    ember_runner.push_focus(repo, branch, head, selectors, 100)
                api.return_value = bad
                with self.assertRaises(ember_runner.ProofError):
                    ember_runner.focus_green(repo, branch, head, selectors, run["id"], 100, run["path"], event="push")

    def test_automatic_proof_requires_unique_listing_and_has_bounded_lag(self):
        repo, branch, head = "banodoco/astrid-agent", "task/125/RS1.18", "b"*40
        args = repo, branch, head, "tests/test_inputs.py", 100
        run = self._push_run(head)
        empty = {"total_count": 0, "workflow_runs": []}
        for count, rows in ((2, [run, dict(run, id=1)]), (2, [run]), (1, []), (True, [run])):
            with self.subTest(count=count), mock.patch.object(ember_runner, "_proof_api",
                    return_value={"total_count": count, "workflow_runs": rows}) as api:
                with self.assertRaises(ember_runner.ProofError):
                    ember_runner.push_focus(*args)
                api.assert_called_once()
        with mock.patch.object(ember_runner, "_proof_api") as api, \
                mock.patch.object(ember_runner.time, "monotonic", return_value=0), \
                mock.patch.object(ember_runner.time, "sleep") as sleep:
            api.side_effect = [empty, empty, {"total_count": 1, "workflow_runs": [run]}]
            self.assertEqual(ember_runner.push_focus(*args), run["id"])
            self.assertEqual(sleep.call_count, 2)
            api.assert_called_with(repo, "actions/workflows/focused-proof.yml/runs?"
                                   f"event=push&branch=task%2F125%2FRS1.18&head_sha={head}", 100)
            api.side_effect = None
            api.return_value = empty
            self.assertIsNone(ember_runner.push_focus(*args, wait=False))
            sleep.reset_mock()
            with self.assertRaisesRegex(ember_runner.ProofError, "no automatic"):
                ember_runner.push_focus(*args)
            self.assertEqual(sleep.call_count, 6)

    def test_push_listing_lag_cannot_extend_the_worker_deadline(self):
        page = json.dumps({"total_count": 0, "workflow_runs": []})
        with mock.patch.object(ember_runner, "_run", return_value=subprocess.CompletedProcess([], 0, page)) as run, \
                mock.patch.object(ember_runner.time, "monotonic", side_effect=[0, 0, 2]), \
                mock.patch.object(ember_runner.time, "sleep") as sleep:
            with self.assertRaisesRegex(ember_runner.ProofError, "timed out"):
                ember_runner.push_focus("banodoco/astrid-agent", "task/125/RS1.18", "b"*40, "tests/test_a.py", 2)
            run.assert_called_once()
            sleep.assert_called_once_with(2)

    def test_push_trailer_must_be_single_and_exact_even_if_card_has_a_fallback(self):
        selectors = "tests/test_a.py tests/test_b.py::test_two"
        trailer = f"Proof: {selectors}"
        ember_runner.check_push_trailer("Update\n\n" + trailer, selectors)
        with self.assertRaises(ember_runner.ProofError) as missing:
            ember_runner.check_push_trailer("Update", selectors)
        self.assertIn(f"expected {selectors}", str(missing.exception))
        self.assertIn("received <missing>", str(missing.exception))
        for suffix in ("", "Proof:", "Proof: tests/test_a.py", trailer + "\nproof: x", trailer + "\n\nbody",
                       trailer + "\n extra.py", trailer + "\n\n" + trailer):
            with self.subTest(suffix=suffix), self.assertRaises(ember_runner.ProofError):
                ember_runner.check_push_trailer("Update\n\n" + suffix, selectors)

    def test_two_proof_trailers_are_refused_before_the_branch_is_pushed(self):
        """A worker commit carrying two `Proof:` trailers is refused locally, before the task branch
        is pushed, so the doomed hosted `Focused proof` run is never started (RM#22/8227279451)."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            remote_repo, _ = self._seed_remote(tmp_path, repo_short="astrid-agent")
            spec = self._spec(repo="banodoco/astrid-agent", proof="tests/test_inputs.py")
            real_run = subprocess.run
            pushes, gh_calls = [], []

            def fake(cmd, cwd=None, env=None, text=None, capture_output=None, timeout=None, check=False,
                     input=None):
                if cmd[0] == "git":
                    if "push" in cmd:
                        pushes.append(cmd)
                    return real_run(cmd, cwd=cwd, env=env, text=text, capture_output=capture_output,
                                    timeout=timeout, check=check, input=input)
                if cmd[0] == "muse":
                    wt = Path(cwd)
                    real_run(["git", "-C", str(wt), "config", "user.email", "w@example.com"], check=True)
                    real_run(["git", "-C", str(wt), "config", "user.name", "Worker"], check=True)
                    (wt / "inputs.md").write_text("record, corrected\n", encoding="utf-8")
                    real_run(["git", "-C", str(wt), "add", "inputs.md"], check=True)
                    real_run(["git", "-C", str(wt), "commit", "-m",
                              "RS1.18: record the stage-1 evidence\n\n"
                              "Proof: tests/test_inputs.py\n"
                              "Proof: tests/test_inputs.py::test_a"],
                             check=True, capture_output=True)
                    return subprocess.CompletedProcess(
                        cmd, 0, stdout=json.dumps({"type": "step_start", "step": 1}) + "\n", stderr="")
                gh_calls.append((cmd, input))
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            result = self._run_card(spec, tmp_path, fake)

            self.assertEqual(result["status"], "BLOCKED", result)
            self.assertIn("received tests/test_inputs.py | tests/test_inputs.py::test_a", result["reason"])
            # No branch was published and no proof run was requested.
            self.assertEqual(pushes, [])
            self.assertEqual([c for c in gh_calls if "/runs?" in c[0][2] or c[0][2].endswith("/dispatches")], [])
            missing = real_run(["git", "-C", str(remote_repo), "rev-parse", "--verify", "--quiet",
                               "refs/heads/task/125/RS1.18"], check=False, capture_output=True)
            self.assertNotEqual(missing.returncode, 0)

    def test_proof_instruction_folds_a_rerun_onto_the_single_trailer_line(self):
        """The worker prompt says to fold a rerun onto the one `Proof:` line, never a second trailer."""
        spec = self._spec(repo="banodoco/astrid-agent", proof="tests/test_inputs.py")
        prompt = ember_runner.build_task_start_message(spec, "holder", "abc", "task/125/R1.6", "125-x")
        self.assertIn("fold its selectors onto this same single line", prompt)
        self.assertIn("a second Proof trailer line", prompt)
        self.assertEqual(prompt.count("Proof:"), 1)

    def test_app_card_does_not_narrow_an_invalid_selector_to_a_valid_file(self):
        repo = "banodoco/astrid-app"
        for invalid in ("nested/src/a.test.ts", "src/a.test.tsx::case", "tests/test_a.py",
                        "config/vite/setup.test.ts:15", "supabase/functions/a.test.ts.snap",
                        "src/a.test.tsx#case", "src/a.test.ts?test=one", "src/a.test.ts(x)",
                        "src/a.test.ts.", "src/a.test.ts;other", "src/a.test.ts/other"):
            with self.subTest(invalid=invalid):
                selectors = ember_runner.extract_proof_selectors("", f"`src/good.test.ts` and `{invalid}`", repo)
                self.assertEqual(selectors, f"src/good.test.ts {invalid}")
                with self.assertRaises(ember_runner.ProofError):
                    ember_runner.check_push_trailer(f"Update\n\nProof: {selectors}", selectors, repo=repo)

    def test_app_card_allows_prose_and_backtick_delimiters(self):
        proof = ("Check `src/view.test.tsx`, (config/vite/setup.test.ts), then "
                 "`npm run test -- supabase/functions/a.test.ts` and src/end.test.ts.")
        self.assertEqual(ember_runner.extract_proof_selectors("", proof, "banodoco/astrid-app"),
                         "src/view.test.tsx config/vite/setup.test.ts supabase/functions/a.test.ts src/end.test.ts")

    def test_app_push_binds_exact_vitest_files_and_unique_run(self):
        repo, branch, head = "banodoco/astrid-app", "task/125/RS1.18", "b"*40
        selectors = "src/editor.test.tsx config/vite/setup.test.ts supabase/functions/a-b/test.test.ts"
        self.assertEqual(ember_runner.extract_proof_selectors("", selectors, repo), selectors)
        run = self._push_run(head, selectors, repository={"full_name": repo})
        with mock.patch.object(ember_runner, "_proof_api") as api:
            api.return_value = {"total_count": 1, "workflow_runs": [run]}
            self.assertEqual(ember_runner.push_focus(repo, branch, head, selectors, 100), run["id"])
            for runs in ([run, dict(run, id=2)], [dict(run, event="workflow_dispatch")],
                         [dict(run, head_branch="other")], [dict(run, head_sha="wrong")],
                         [dict(run, path="other.yml")], [dict(run, head_commit=dict(id=head, message="Update"))]):
                api.return_value = {"total_count": len(runs), "workflow_runs": runs}
                with self.subTest(runs=runs), self.assertRaises(ember_runner.ProofError):
                    ember_runner.push_focus(repo, branch, head, selectors, 100)
            api.return_value = run
            with self.assertRaises(ember_runner.ProofError):
                ember_runner.focus_green(repo, branch, head, "src/editor.test.tsx", run["id"], 100,
                                         run["path"], event="push")
            for invalid in ("tests/test_editor.py", "src/../editor.test.ts", "src/b.test.ts --help",
                            "tests/e2e/editor.spec.ts", "src/editor.test.tsx::case"):
                api.return_value = self._push_run(head, invalid, repository={"full_name": repo})
                with self.subTest(invalid=invalid), self.assertRaises(ember_runner.ProofError):
                    ember_runner.focus_green(repo, branch, head, invalid, run["id"], 100, run["path"], event="push")

    def test_runtime_checks_the_actual_task_trigger_before_starting_an_author(self):
        for workflow in (None, "on:\n  workflow_dispatch:\n", 'on:\n  push:\n    branches: ["main"]\n',
                         'on:\n  push:\n    branches: ["task/**"]\n    paths: ["docs/**"]\n'):
            with self.subTest(workflow=workflow), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self._seed_remote(root, "astrid-runtime", workflow=workflow)
                seen = {"gh_calls": []}
                spec = self._spec(repo="banodoco/astrid-runtime", proof="tests/test_element_preview_tasks.py")
                result = self._run_card(spec, root, self._gh_stub(seen, pulls=[], runs=[]))
                self.assertEqual(result["status"], "BLOCKED")
                self.assertIn("task/**", result["reason"])
                self.assertNotIn("head", seen)
                self.assertFalse(any(cmd[2].endswith("/dispatches") for cmd, _ in seen["gh_calls"]))

    def test_manual_proof_routes_keep_the_dispatch_receipt(self):
        for repo, branch, workflow in (("banodoco/manual-product", "task/126/TS-2", "focused-proof.yml"),
                                       ("banodoco/astrid-runtime", "main", "focused-proof.yml"),
                                       ("banodoco/astrid-runtime", "task/126/TS-2", "custom.yml"),
                                       ("banodoco/astrid-app", "other", "focused-proof.yml"),
                                       ("banodoco/astrid-app", "task/126/TS-2", "custom.yml"),
                                       ("banodoco/astrid-agent", "other", "focused-proof.yml"),
                                       ("banodoco/astrid-agent", "task/126/TS-2", "custom.yml")):
            with self.subTest(repo=repo, branch=branch, workflow=workflow):
                self.assertFalse(ember_runner.automatic_focus(repo, branch, workflow))
                with mock.patch.object(ember_runner, "_proof_api", return_value={"workflow_run_id": 7}) as api:
                    self.assertEqual(ember_runner.dispatch_focus(repo, branch, "tests/test_x.py", 10, workflow), 7)
                    api.assert_called_once_with(repo, f"actions/workflows/{workflow}/dispatches", 10,
                                                payload={"ref": branch, "inputs": {"selectors": "tests/test_x.py"},
                                                         "return_run_details": True})

    def test_product_requires_dispatch_receipt_and_exact_identity(self):
        for changed in [None, {"head_sha": "stale"}, {"inputs": {"selectors": "wrong.py"}},
                        {"event": "push"}, {"head_branch": "main"}, {"id": 12},
                        {"path": "other.yml"}, {"repository": {"full_name": "other/repo"}},
                        {"conclusion": "failure"}, {"status": "in_progress"}]:
            with self.subTest(changed=changed), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self._seed_remote(root, "manual-product")
                seen = {"gh_calls": []}
                fake = self._gh_stub(seen, pulls=[], runs=[])

                def api(repo, endpoint, deadline, **kwargs):
                    if endpoint.endswith("/dispatches"):
                        return {} if changed is None else {"workflow_run_id": 99901}
                    self.assertEqual(endpoint, "actions/runs/99901")
                    return dict(self._product_run(seen["head"], repository={"full_name": repo}), **changed)

                with mock.patch.object(ember_runner, "_proof_api", side_effect=api):
                    result = self._run_card(self._spec(repo="banodoco/manual-product", proof="Unit tests"),
                                            root, fake, timeout_seconds=1)
                self.assertEqual(result["status"], "BLOCKED")
                self.assertTrue(result["reason"])
                self.assertNotIn("READY-PROOF", result["post"])
                self.assertEqual(sum(cmd[1:3] == ["issue", "comment"] for cmd, _ in seen["gh_calls"]), 1)

    def test_product_rejects_trailer_substitution_before_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root, "astrid-runtime", workflow='on:\n  push:\n    branches: ["task/**"]\n')
            seen = {"gh_calls": []}
            spec = self._spec(repo="banodoco/astrid-runtime", proof="tests/test_required.py::test_case")
            result = self._run_card(spec, root, self._gh_stub(seen, pulls=[], runs=[]))
            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("differs from the card", result["reason"])
            self.assertFalse(any(cmd[2].endswith("/dispatches") for cmd, _ in seen["gh_calls"]))

    def test_wrong_records_pr_never_creates_a_replacement_or_polls_actions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root)
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, pulls=[self._pr("old")], runs=[])
            result = self._run_card(self._spec(), root, fake, create_records_pr=True)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("does not match", result["reason"])
            self.assertFalse(any(cmd[2].endswith("/pulls") or "/actions/" in cmd[2]
                                 for cmd, _ in seen["gh_calls"]))

    def test_refresh_retries_only_the_previous_head_of_the_same_draft(self):
        old = self._pr("old", draft=True)
        branch = old["head"]["ref"]
        refresh = ember_runner.RecordsRefresh(old["number"], "old", old["base"]["sha"])
        for pulls in ([], [old, old], [dict(old, number=12)], [dict(old, draft=False)],
                      [dict(old, state="closed")], [self._pr("other", draft=True)],
                      [dict(old, base=dict(old["base"], sha="other"))],
                      [dict(old, base=dict(old["base"], ref="other"))],
                      [dict(old, head=dict(old["head"], ref="other"))],
                      [dict(old, head=dict(old["head"], repo={"full_name": "other/repo"}))]):
            with self.subTest(pulls=pulls), mock.patch.object(ember_runner, "_proof_api", return_value=pulls) as api, \
                    mock.patch.object(ember_runner.time, "sleep") as sleep, self.assertRaises(ember_runner.ProofError):
                ember_runner.find_records_pr(self._spec().repo, branch, "new", 100, refresh=refresh)
            api.assert_called_once()
            sleep.assert_not_called()

    def test_refresh_stops_at_retry_limit_or_original_deadline(self):
        old = self._pr("old", draft=True)
        refresh = ember_runner.RecordsRefresh(old["number"], "old", old["base"]["sha"])
        response = subprocess.CompletedProcess([], 0, stdout=json.dumps([old]))
        for deadline, reads, waits in ((100, 7, [5] * 6), (2, 1, [2])):
            with self.subTest(deadline=deadline), mock.patch.object(ember_runner, "_run", return_value=response) as run, \
                    mock.patch.object(ember_runner.time, "monotonic") as clock, \
                    mock.patch.object(ember_runner.time, "sleep") as sleep:
                clock.return_value = 0

                def advance(seconds):
                    clock.return_value += seconds

                sleep.side_effect = advance
                with self.assertRaises(ember_runner.ProofError):
                    ember_runner.find_records_pr(self._spec().repo, old["head"]["ref"], "new", deadline, refresh=refresh)
                self.assertEqual(run.call_count, reads)
                self.assertEqual(run.call_args_list[0].kwargs["timeout"], min(deadline, 45))
                self.assertEqual(sleep.call_args_list, [mock.call(seconds) for seconds in waits])

    def test_pack_pr_is_found_or_opened_once_as_a_draft(self):
        import dataclasses

        # GitHub spells a repository as its name is cased; the card's repository is casefolded.
        repo, branch, head = "banodoco/steerable-motion", "task/141/EX-8", "c" * 40
        spec = dataclasses.replace(self._spec(), plan="141", card="EX-8", repo=repo, landing="pack-pr")
        pr = {"number": 98, "state": "open", "draft": True, "html_url": "https://github.com/banodoco/Steerable-Motion/pull/98",
              "head": {"repo": {"full_name": "banodoco/Steerable-Motion"}, "ref": branch, "sha": head}}
        # The default branch is read first, so a refusal anywhere below can still name where the PR goes.
        found = lambda r, endpoint, deadline, **kw: {"default_branch": "main"} if endpoint == "" else [pr]
        with mock.patch.object(ember_runner, "_proof_api", side_effect=found) as api:
            self.assertEqual(ember_runner.open_pack_pr(spec, branch, head, 100), pr)
        self.assertEqual(api.call_args_list, [mock.call(repo, "", 100),
                                              mock.call(repo, "pulls?state=open&head=banodoco%3Atask%2F141%2FEX-8", 100)])
        created = []

        def hosted(r, endpoint, deadline, *, payload=None):
            if endpoint == "":
                return {"default_branch": "main"}
            if endpoint == "pulls":
                created.append(payload)
                return pr
            return [pr] if created else []

        with mock.patch.object(ember_runner, "_proof_api", side_effect=hosted):
            self.assertEqual(ember_runner.open_pack_pr(spec, branch, head, 100), pr)
        self.assertEqual(created, [{"head": branch, "base": "main", "draft": True, "title": "EX-8 pack proof",
                                    "body": f"{spec.board_url}\n\nHead: {head}"}])
        # Two open PRs, one at another head, one of another repository or one marked ready for review
        # refuse; one never listed after it opens refuses too.
        def listing(pulls):
            return lambda r, endpoint, deadline, **kw: {"default_branch": "main"} if endpoint == "" else pulls

        for pulls in ([pr, pr], [dict(pr, head=dict(pr["head"], sha="d" * 40))],
                      [dict(pr, head=dict(pr["head"], repo={"full_name": "banodoco/poms_packs"}))],
                      [dict(pr, draft=False)]):
            with self.subTest(pulls=pulls), mock.patch.object(ember_runner, "_proof_api", side_effect=listing(pulls)), \
                    self.assertRaisesRegex(ember_runner.ProofError, "pack PR"):
                ember_runner.open_pack_pr(spec, branch, head, 100)
        never = lambda r, endpoint, deadline, **kw: {"default_branch": "main"} if endpoint == "" else []
        with mock.patch.object(ember_runner, "_proof_api", side_effect=never), \
                self.assertRaisesRegex(ember_runner.ProofError, "not listed"):
            ember_runner.open_pack_pr(spec, branch, head, 100)

    def test_a_pack_pr_github_refuses_to_open_is_named_for_the_lead(self):
        """An App without pull-request write (HTTP 403), or a host whose `gh` shim exits 4: GitHub
        refuses the draft's lookup or creation outright, so none was created here and the refusal
        names where the PR goes. A failure that may have changed something is no such refusal."""
        import dataclasses

        repo, branch, head = "banodoco/steerable-motion", "task/141/EX-12", "c" * 40
        spec = dataclasses.replace(self._spec(), plan="141", card="EX-12", repo=repo, landing="pack-pr")
        refused = ember_runner.ProofRefused("GitHub request refused at pulls: gh exited 1: gh api … (HTTP 403)")
        listing = f"pulls?state=open&head=banodoco%3Atask%2F141%2FEX-12"
        calls = []

        def host(failing, error):
            def api(r, endpoint, deadline, *, payload=None):
                calls.append(endpoint)
                if endpoint == failing:
                    raise error
                return {"default_branch": "main"} if endpoint == "" else []
            return api

        for failing, base in (("", None), (listing, "main"), ("pulls", "main")):
            calls.clear()
            with self.subTest(refused_at=failing), mock.patch.object(ember_runner, "_proof_api", side_effect=host(failing, refused)), \
                    self.assertRaises(ember_runner.PrRefused) as raised:
                ember_runner.open_pack_pr(spec, branch, head, 100)
            self.assertEqual((raised.exception.base, raised.exception.detail), (base, str(refused)))
            self.assertEqual(calls[-1] == "pulls", failing == "pulls", "only a refused creation reaches the POST")
        with mock.patch.object(ember_runner, "_proof_api", side_effect=host("pulls", ember_runner.ProofUnavailable("lost"))), \
                self.assertRaisesRegex(ember_runner.ProofUnavailable, "lost"):
            ember_runner.open_pack_pr(spec, branch, head, 100)

    def test_a_pack_pr_read_has_no_trailing_slash_and_lands_on_the_branch_its_pin_sits_on(self):
        """TOOL-FAULT #7950609266 (22 Dec 2026): `gh api repos/{repo}/` answers 404 for every
        repository, so every pack-PR card stopped at `pr-to-open` before its draft was looked for.
        The repository read carries no trailing slash, and the draft PR goes to the branch its pin
        sits on — Release 18's `release/18/main`, never the repository's frozen legacy `main`."""
        import dataclasses

        repo, branch, pin, head = ("banodoco/steerable-motion", "task/140/SM-17", "c" * 40, "d" * 40)
        spec = dataclasses.replace(self._spec(), plan="140", card="SM-17", repo=repo,
                                   pinned_sha=pin, landing="pack-pr", release="18")
        pr = {"number": 109, "state": "open", "draft": True,
              "html_url": "https://github.com/banodoco/Steerable-Motion/pull/109",
              "head": {"repo": {"full_name": "banodoco/Steerable-Motion"}, "ref": branch, "sha": head}}
        deadline = time.monotonic() + 30
        seen, created = [], []

        def reply(cmd, code=0, stdout="", stderr=""):
            return subprocess.CompletedProcess(cmd, code, stdout, stderr)

        def host(compare="behind", creation=0):
            """`gh` as the fleet host serves it: the repository read, the pin's compare against the
            release branch, the pack-PR listing, the creation, and the `gh pr create` fallback."""
            def run(cmd, **kwargs):
                seen.append(list(cmd))
                if cmd[:2] != ["gh", "api"]:  # The write `gh api` was refused, tried through `gh pr create`.
                    return reply(cmd, 1, "", "gh: Resource not accessible by integration (HTTP 403)")
                self.assertFalse(cmd[2].endswith("/"), f"a repository read has no trailing slash: {cmd[2]}")
                if cmd[2] == f"repos/{repo}":
                    return reply(cmd, 0, json.dumps({"default_branch": "main"}))
                if cmd[2] == f"repos/{repo}/compare/release/18/main...{pin}":
                    return reply(cmd, 0, "{}") if compare == "behind" else reply(cmd, 1, "", compare)
                if cmd[2] == f"repos/{repo}/pulls":
                    if creation:
                        return reply(cmd, creation, "", "gh: Resource not accessible by integration (HTTP 403)")
                    created.append(json.loads(kwargs["input_text"]))
                    return reply(cmd, 0, json.dumps(pr))
                if cmd[2].startswith(f"repos/{repo}/pulls?"):
                    return reply(cmd, 0, json.dumps([pr] if created else []))
                raise AssertionError(cmd[2])
            return run

        with mock.patch.object(ember_runner, "_run", side_effect=host()):
            self.assertEqual(ember_runner.open_pack_pr(spec, branch, head, deadline), pr)
        self.assertEqual(seen[0], ["gh", "api", f"repos/{repo}"])
        self.assertEqual(created, [{"head": branch, "base": "release/18/main", "draft": True,
                                    "title": "SM-17 pack proof",
                                    "body": f"{spec.board_url}\n\nHead: {head}"}])
        # A pin sharing no history with that release branch, and a repository with no such branch,
        # land on the default branch.
        for stderr in (f"gh: No common ancestor between release/18/main and {pin}. (HTTP 404)",
                       "gh: Branch not found (HTTP 404)"):
            created.clear(), seen.clear()
            with self.subTest(compare=stderr), mock.patch.object(
                    ember_runner, "_run", side_effect=host(compare=stderr)):
                ember_runner.open_pack_pr(spec, branch, head, deadline)
            self.assertEqual(created[0]["base"], "main")
        # A card recording no release looks none up.
        created.clear(), seen.clear()
        with mock.patch.object(ember_runner, "_run", side_effect=host()):
            ember_runner.open_pack_pr(dataclasses.replace(spec, release=""), branch, head, deadline)
        self.assertEqual(created[0]["base"], "main")
        self.assertEqual([cmd for cmd in seen if "compare" in cmd[2]], [])
        created.clear(), seen.clear()
        # A creation GitHub refuses names the branch the Lead opens the draft on.
        with mock.patch.object(ember_runner, "_run", side_effect=host(creation=403)), \
                self.assertRaises(ember_runner.PrRefused) as raised:
            ember_runner.open_pack_pr(spec, branch, head, deadline)
        self.assertEqual(raised.exception.base, "release/18/main")
        # The repository's own read names its path, with no trailing slash, when GitHub refuses it.
        with mock.patch.object(ember_runner, "_run", return_value=reply(
                ["gh", "api", f"repos/{repo}"], 1, "", "gh: Not Found (HTTP 404)")), \
                self.assertRaises(ember_runner.ProofRefused) as missing:
            ember_runner._proof_api(repo, "", time.monotonic() + 30)
        self.assertEqual(str(missing.exception), f"GitHub request refused at repos/{repo}: "
                                                 f"gh exited 1: gh api repos/{repo} | stderr: gh: Not Found (HTTP 404)")

    def test_a_failed_gh_call_is_named_with_its_argv_and_stderr_and_without_credentials(self):
        """A recorded reason names the call that failed: its program and exit code, its argv and the
        last lines of its stderr, with tokens and a URL's credentials removed."""
        jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.eyJhIjoiYiJ9"
        text = ember_runner.redact(
            f"-H 'Authorization: token ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ1234' -H 'Authorization: Bearer {jwt}' "
            "https://x-access-token:ghs_ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567@github.com/o/r.git?access_token=abc123 "
            f"-f token=zzzz --token wwww Bearer {jwt} -H 'Authorization: token {'0123456789abcdef' * 3}' "
            "https://github.com/banodoco/astrid-dev.git -f title=Record lane x")
        self.assertNotRegex(text, r"ghp_|ghs_|eyJ|access_token=abc|token=zzzz|wwww|0123456789abcdef")
        self.assertIn("https://github.com/banodoco/astrid-dev.git -f title=Record lane x", text)
        self.assertEqual(text.count("***"), 8)
        # A URL's userinfo goes; the `@` before its host stays.
        self.assertIn("https://***@github.com/o/r.git?access_token=***", text)
        # A signed URL's query credentials (with the rest of the URL after them), a legacy `v1.` token
        # and a token flag at the very start are removed too; `sig` alone names no other field.
        for field in ("sig", "signature", "X-Amz-Signature", "X-Amz-Credential", "credential", "jwt"):
            with self.subTest(field=field):
                self.assertEqual(ember_runner.redact(f"https://h.example/p?{field}=s3cr3t&x=1"),
                                 f"https://h.example/p?{field}=***")
        self.assertEqual(ember_runner.redact("v1." + "0123456789abcdef" * 2 + "01234567"), "***")
        self.assertEqual(ember_runner.redact("--token wwww gh api x"), "--token *** gh api x")
        self.assertEqual(ember_runner.redact("design=x assignment=y"), "design=x assignment=y")
        self.assertEqual(ember_runner.command_failure(
            ["git", "push", "origin", "HEAD:refs/heads/x"], 128, "remote: rejected\nfatal: failed to push\n"),
            "git exited 128: git push origin HEAD:refs/heads/x | stderr: remote: rejected | fatal: failed to push")
        # The last twenty lines of stderr, one line for an argument's line breaks, nothing without stderr.
        self.assertEqual(ember_runner.command_failure(["gh", "api", "x"], 4, "one\ntwo\nthree\nfour\n\n"),
                         "gh exited 4: gh api x | stderr: one | two | three | four")
        self.assertEqual(ember_runner.command_failure(["gh", "api", "x", "-f", "body=a\n\nb"], 4, None),
                         "gh exited 4: gh api x -f 'body=a  b'")
        self.assertEqual(ember_runner.command_failure("gh api x", 1, b"bytes stderr"), "gh exited 1: gh api x | stderr: bytes stderr")
        # The argv and the stderr tail are each bounded, so a reason stays a line a receipt can hold.
        long = ember_runner.command_failure(["gh", "api", "x" * 700], 1, "\n".join("line" for _ in range(50)))
        self.assertEqual(long, f"gh exited 1: gh api {'x' * 592}… | stderr: " + " | ".join(["line"] * 20))

    def test_a_failed_command_carries_the_tail_of_its_stderr_and_no_credential(self):
        """A failed command's reason holds the tail of its stderr, its last 20 lines within 2000
        characters, and a longer tail keeps its end, where a command says why it failed. No credential
        survives in it, from the argv or the stderr: tokens, a URL's userinfo, an `x-access-token:` or
        `Authorization:` header and a token or signed query string are removed."""
        lines = [f"line {n}" for n in range(1, 26)]
        self.assertEqual(ember_runner.command_failure(["git", "fetch", "origin"], 128, "\n".join(lines)),
                         "git exited 128: git fetch origin | stderr: " + " | ".join(lines[5:]))
        wide = " | ".join(f"{n:04d} " + "y" * 190 for n in range(20))
        cut = ember_runner.command_failure(["git", "x"], 1, "\n".join(wide.split(" | ")))
        self.assertEqual(cut, f"git exited 1: git x | stderr: …{wide[-1999:]}")
        text = ember_runner.command_failure(
            ["git", "-C", "/home/u/ember/base/astrid-agent", "fetch", "origin",
             "https://x-access-token:ghs_ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567@github.com/o/r.git?token=abc123"], 128,
            "fatal: unable to access 'https://user:s3cr3t@github.com/o/r.git/': Could not resolve host\n"
            "curl -H 'Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.eyJhIjoiYiJ9' "
            "https://h.example/p?sig=s3cr3t&x=1\n"
            "GITHUB_TOKEN=ghp_ABCDEFGHIJKLMNOPQRSTUVWXYZ1234 remote: denied\n"
            "fatal: Authentication failed")
        self.assertNotRegex(text, r"ghs_|ghp_|eyJ|s3cr3t|abc123|user:|Bearer [A-Za-z0-9]")
        self.assertIn("git exited 128: git -C /home/u/ember/base/astrid-agent fetch origin "
                     "'https://***@github.com/o/r.git?token=***", text)
        self.assertIn(" | stderr: fatal: unable to access 'https://***@github.com/o/r.git/': Could not resolve host"
                      " | curl -H 'Authorization: Bearer *** https://h.example/p?sig=***"
                      " | GITHUB_TOKEN=*** remote: denied | fatal: Authentication failed", text)

    def test_a_missing_or_non_git_base_clone_is_refused_by_its_path_and_base_dir(self):
        """No worker starts from a directory that is missing or is no git repository of its own: the
        refusal names the clone's path and says to pass `--base-dir`. A lane whose supervisor passed
        none stopped at the default directory with no word of the path it looked in (20 Dec 2026)."""
        spec = self._spec(repo="banodoco/astrid-agent")
        hint = "pass --base-dir <directory holding a clone of astrid-agent>"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            _, base_dir = self._seed_remote(tmp_path, "astrid-agent")
            (tmp_path / "empty" / "astrid-agent").mkdir(parents=True)
            (tmp_path / "seed" / "astrid-agent").mkdir()  # Only a directory inside another checkout.
            for name, wrong in (("elsewhere", "not found: {} does not exist"),
                                ("empty", "is not a git repository of its own: {}"),
                                ("seed", "is not a git repository of its own: {}")):
                with self.subTest(base_dir=name), self.assertRaises(ValueError) as raised:
                    ember_runner.run_card(root=SCRIPTS_DIR.parent, plan=spec.plan, card=spec.card,
                                          holder="h3-RS1.18-e1", provider="muse", model=ember_runner.DEFAULT_MODEL,
                                          spec=spec, base_dir=tmp_path / name, worktree_dir=tmp_path / "worktrees")
                self.assertEqual(str(raised.exception), "base clone of banodoco/astrid-agent "
                                 + wrong.format(tmp_path / name / "astrid-agent") + f"; {hint}")
                self.assertFalse((tmp_path / "worktrees").exists(), "no worktree is made for a refused clone")
            # A clone reached through a symlinked directory is still the clone.
            (tmp_path / "linked").mkdir()
            (tmp_path / "linked" / "astrid-agent").symlink_to(base_dir / "astrid-agent")
            self.assertIsNone(ember_runner.check_base_repo(tmp_path / "linked" / "astrid-agent", spec.repo))

    def test_a_failed_runner_git_call_is_named_in_the_blocked_reason(self):
        """A git call of the runner that fails inside a card is named in the BLOCKED reason after its
        stage: its argv and the tail of its stderr, with credentials removed. The worker's own failed
        command stays out of it (`test_dispatch_workers`)."""
        token = "ghs_ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567"
        url = f"https://x-access-token:{token}@github.com/"
        failed = subprocess.CalledProcessError(128, ["git", "-C", "/home/u/ember/base/astrid-agent", "fetch", "origin"],
                                                stderr=f"remote: Invalid username or password. Authentication failed for '{url}'\n"
                                                       f"fatal: Authentication failed for '{url}'\n")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            _, base_dir = self._seed_remote(tmp_path)
            with mock.patch.object(ember_runner, "_fetch_origin", side_effect=failed):
                result = ember_runner.run_card(root=SCRIPTS_DIR.parent, plan="125", card="RS1.18",
                                               holder="h3-RS1.18-e1", provider="muse", model=ember_runner.DEFAULT_MODEL,
                                               spec=self._spec(), base_dir=base_dir, worktree_dir=tmp_path / "worktrees",
                                               cache_dir=tmp_path / "cache", no_post=True)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["reason"],
                             "fetch failed (git exited 128: git -C /home/u/ember/base/astrid-agent fetch origin"
                             " | stderr: remote: Invalid username or password. Authentication failed for"
                             " 'https://***@github.com/' | fatal: Authentication failed for 'https://***@github.com/')")
            self.assertNotIn(token, str(result))
            self.assertEqual(list((tmp_path / "worktrees").iterdir()), [])

    def test_a_stale_local_task_ref_is_reset_before_the_claim_runs(self):
        """A local task branch no worktree holds, and that is not the pushed tip, is debris from a
        runner that died before its own cleanup. `git worktree add -b` refuses that ref forever
        (git exits 255), which wedged the claim terminally: it self-heals, resetting the stale
        branch to the card's start ref (23 Dec 2026)."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            remote_repo, _ = self._seed_remote(tmp_path)
            base = tmp_path / "base" / "astrid-dev"
            stale = subprocess.run(["git", "-C", str(base), "rev-parse", "origin/release/17/plan-125"],
                                   check=True, capture_output=True, text=True).stdout.strip()
            subprocess.run(["git", "-C", str(base), "branch", "task/125/RS1.18", stale],
                           check=True, capture_output=True)
            start = subprocess.run(["git", "-C", str(remote_repo), "rev-parse", "refs/heads/main"],
                                   check=True, capture_output=True, text=True).stdout.strip()
            seen = {"gh_calls": []}
            result = self._run_card(self._spec(), tmp_path,
                                    self._gh_stub(seen, runs=[{"id": 4932202}], jobs=self._jobs(), pulls=[{}]))

            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(result["base_sha"], start, "the stale ref was reset to the card's start ref")
            self.assertNotEqual(result["base_sha"], stale)
            self.assertEqual(list((tmp_path / "worktrees").iterdir()), [])

    def test_a_live_worktree_holding_the_task_branch_is_never_reset(self):
        """The guard is kept: a task branch a live worktree holds is another writer's, so the claim
        refuses it as before instead of resetting it."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self._seed_remote(tmp_path)
            base = tmp_path / "base" / "astrid-dev"
            other = tmp_path / "other-runner-worktree"
            subprocess.run(["git", "-C", str(base), "worktree", "add", "--no-track", "-b", "task/125/RS1.18",
                            str(other), "origin/main"], check=True, capture_output=True)
            held = self._local_task_tip(base)
            seen = {"gh_calls": []}
            result = self._run_card(self._spec(), tmp_path,
                                    self._gh_stub(seen, runs=[{"id": 4932202}], jobs=self._jobs(), pulls=[{}]),
                                    no_post=True)

            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("worktree creation", result["reason"])
            self.assertIn("already exists", result["reason"])
            self.assertEqual(self._local_task_tip(base), held, "the other writer's branch was not reset")

    def test_a_local_task_ref_at_the_pushed_tip_is_reused_not_refused(self):
        """Fault 5 (`RM#22/8176722886`): once WIP-preserve has pushed the task branch, its local ref
        equals `origin/task/…` and `git worktree add -b` died `fatal: a branch named '…' already
        exists`, wedging the retry. Reusing that ref is safe — origin still holds the commit and no
        worktree holds the ref — so the claim resets it to its start ref (a no-op here) and proceeds.

        Before: BLOCKED at `worktree creation`, the local ref untouched. Now: READY-PROOF, the pushed
        tip reused as the base (test changed by `fixes-orchestrator`, 29 Dec 2026, under the run
        contract's changed-assertion rule; the old assertion pinned the fault-5 refusal)."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self._seed_remote(tmp_path)
            base = tmp_path / "base" / "astrid-dev"
            subprocess.run(["git", "-C", str(base), "branch", "task/125/RS1.18", "origin/main"],
                           check=True, capture_output=True)
            subprocess.run(["git", "-C", str(base), "push", "-q", "origin",
                            "refs/heads/task/125/RS1.18:refs/heads/task/125/RS1.18"],
                           check=True, capture_output=True)
            tip = self._local_task_tip(base)
            seen = {"gh_calls": []}
            result = self._run_card(self._spec(), tmp_path,
                                    self._gh_stub(seen, runs=[{"id": 4932202}], jobs=self._jobs(), pulls=[{}]))

            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(result["base_sha"], tip, "the WIP-preserve tip was reused, not refused")
            self.assertEqual(list((tmp_path / "worktrees").iterdir()), [])

    def _local_task_tip(self, base: Path) -> str:
        return subprocess.run(["git", "-C", str(base), "rev-parse", "refs/heads/task/125/RS1.18"],
                              check=True, capture_output=True, text=True).stdout.strip()

    def test_proof_workflow_path_is_a_plain_rest_read_that_names_a_failed_lookup(self):
        """The workflow read is `gh api <endpoint>` with the JSON decoded here, a form a restricted
        `gh` shim serves where it may refuse `--jq`. An absent workflow is None; a lookup that failed
        for any other reason raises, naming the call."""
        endpoint = "repos/banodoco/astrid-agent/contents/.github/workflows/focused-proof.yml"

        def reply(returncode, stdout, stderr=""):
            return subprocess.CompletedProcess(["gh", "api", endpoint], returncode, stdout, stderr)

        for result, expected in ((reply(0, json.dumps({"path": ".github/workflows/focused-proof.yml"})), ".github/workflows/focused-proof.yml"),
                                 (reply(1, "", "gh: Not Found (HTTP 404)"), None),
                                 (reply(1, "", "HTTP 404: Not Found"), None)):
            with self.subTest(stderr=result.stderr), mock.patch.object(ember_runner, "_run", return_value=result) as run:
                self.assertEqual(ember_runner.proof_workflow_path("banodoco/astrid-agent", "focused-proof.yml"), expected)
            self.assertEqual(run.call_args.args[0], ["gh", "api", endpoint])
        for result, kind in ((reply(4, "", "gh: unserved call"), ember_runner.ProofRefused),
                             (reply(1, "", "gh: Resource not accessible by integration (HTTP 403)"), ember_runner.ProofRefused),
                             (reply(1, "", "gh: HTTP 502 (HTTP 502)"), ember_runner.ProofUnavailable)):
            with self.subTest(stderr=result.stderr), mock.patch.object(ember_runner, "_run", return_value=result), \
                    self.assertRaises(kind) as raised:
                ember_runner.proof_workflow_path("banodoco/astrid-agent", "focused-proof.yml")
            self.assertIs(type(raised.exception), kind)
            self.assertIn(f"gh api {endpoint} | stderr: {result.stderr}", str(raised.exception))
        with mock.patch.object(ember_runner, "_run", return_value=reply(0, "not json")), \
                self.assertRaisesRegex(ember_runner.ProofUnavailable, "returned no workflow path"):
            ember_runner.proof_workflow_path("banodoco/astrid-agent", "focused-proof.yml")

    def test_a_refused_gh_api_request_says_so_and_nothing_changed(self):
        """`_proof_api` tells an outright refusal (exit 4, or an HTTP 4xx answer such as an App
        without pull-request write) from a failure that may have changed something, and names the
        call and its stderr in both. A refused creation is then tried once more through `gh pr
        create`: refused there too, the refusal names both calls; any other outcome of that call
        raises as it is and nothing follows it, since a PR may have opened."""
        rest = ["gh", "api", "repos/banodoco/astrid-dev/pulls", "--method", "POST", "--input", "-"]
        payload = {"head": "progress/x", "base": "main", "title": "Record dependable reservations",
                   "body": "records\n\nHead: abc"}
        fallback = ["gh", "pr", "create", "--repo", "banodoco/astrid-dev", "--base", "main", "--head", "progress/x",
                    "--title", "Record dependable reservations", "--body", payload["body"]]
        create = ("gh pr create --repo banodoco/astrid-dev --base main --head progress/x "
                  "--title 'Record dependable reservations' --body 'records  Head: abc'")

        def reply(cmd, returncode, stderr):
            return subprocess.CompletedProcess(cmd, returncode, "", stderr)

        def host(result, after):
            """`_run` with `gh api` answering `result` and the `gh pr create` that follows a refusal
            answering `after`, or raising it; and the commands it saw."""
            seen = []

            def run(cmd, **kwargs):
                seen.append(list(cmd))
                if cmd == fallback:
                    if isinstance(after, Exception):
                        raise after
                    return after
                return result
            return seen, run

        def proof_api():
            return ember_runner._proof_api("banodoco/astrid-dev", "pulls", time.monotonic() + 30, payload=payload)

        for code, stderr, kind in ((4, "gh: unserved call", ember_runner.ProofRefused),
                                   (1, "gh: Resource not accessible by integration (HTTP 403)", ember_runner.ProofRefused),
                                   (1, "gh: HTTP 502: Bad Gateway (HTTP 502)", ember_runner.ProofUnavailable),
                                   (1, "gh: connection reset by peer", ember_runner.ProofUnavailable)):
            seen, run = host(reply(rest, code, stderr), reply(fallback, 4, "gh: GraphQL is unserved"))
            with self.subTest(stderr=stderr), mock.patch.object(ember_runner, "_run", side_effect=run), \
                    self.assertRaises(kind) as raised:
                proof_api()
            self.assertIs(type(raised.exception), kind)
            detail = f"gh exited {code}: gh api repos/banodoco/astrid-dev/pulls --method POST --input - | stderr: {stderr}"
            if kind is ember_runner.ProofRefused:
                # Nothing was created by the refused REST call, so `gh pr create` was tried once.
                self.assertEqual(seen, [rest, fallback])
                self.assertEqual(str(raised.exception), "GitHub request refused at pulls: gh exited 4: "
                                 f"{create} | stderr: gh: GraphQL is unserved (after {detail})")
            else:
                self.assertEqual(seen, [rest], "a failure that may have changed something is not tried again")
                self.assertEqual(str(raised.exception), f"GitHub request failed at pulls: {detail}")
        # The `gh pr create` after a refused REST call may fail the same way: a 5xx answer, a timeout
        # or an answer that is no PR URL may each have opened a PR. Each raises as it is, and nothing
        # follows it.
        for after, message in ((reply(fallback, 1, "gh: HTTP 502: Bad Gateway (HTTP 502)"),
                                "GitHub request failed at pulls: gh exited 1: "
                                f"{create} | stderr: gh: HTTP 502: Bad Gateway (HTTP 502)"),
                               (subprocess.TimeoutExpired(fallback, 30), "hosted proof timed out at pulls"),
                               (reply(fallback, 0, "unexpected output"), "missing or invalid GitHub response at pulls")):
            seen, run = host(reply(rest, 4, "gh: unserved call"), after)
            with self.subTest(fallback=type(after).__name__), mock.patch.object(ember_runner, "_run", side_effect=run), \
                    self.assertRaises(ember_runner.ProofUnavailable) as raised:
                proof_api()
            self.assertIs(type(raised.exception), ember_runner.ProofUnavailable)
            self.assertEqual(str(raised.exception), message)
            self.assertEqual(seen, [rest, fallback])


    def test_proof_api_pulls_falls_back_to_gh_pr_create_on_broker_exit_4(self):
        seen = []

        def fake_run(cmd, check=False, timeout=None, input_text=None):
            seen.append(list(cmd))
            if cmd[:2] == ["gh", "api"]:
                return subprocess.CompletedProcess(cmd, 4, stdout="", stderr="gh: To use GitHub CLI in automation")
            if cmd[:3] == ["gh", "pr", "create"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout="https://github.com/banodoco/Steerable-Motion/pull/104\n", stderr="")
            raise AssertionError(f"unexpected cmd: {cmd}")

        payload = {"head": "task/141/EX-8", "base": "main", "draft": True,
                   "title": "EX-8 pack proof", "body": "board\n\nHead: abc"}
        with mock.patch.object(ember_runner, "_run", side_effect=fake_run):
            opened = ember_runner._proof_api(
                "banodoco/steerable-motion", "pulls", time.monotonic() + 30, payload=payload)
        self.assertEqual(opened, {"number": 104, "html_url": "https://github.com/banodoco/Steerable-Motion/pull/104"})
        self.assertEqual(seen[1][:3], ["gh", "pr", "create"])
        self.assertIn("--draft", seen[1])
        self.assertIn("banodoco/steerable-motion", seen[1])

        def bad_run(cmd, check=False, timeout=None, input_text=None):
            if cmd[:2] == ["gh", "api"]:
                return subprocess.CompletedProcess(cmd, 4, stdout="", stderr="")
            return subprocess.CompletedProcess(cmd, 0, stdout="unexpected output\n", stderr="")

        with mock.patch.object(ember_runner, "_run", side_effect=bad_run), \
                self.assertRaisesRegex(ember_runner.ProofUnavailable, "invalid GitHub response"):
            ember_runner._proof_api("banodoco/steerable-motion", "pulls", time.monotonic() + 30, payload=payload)

    def test_pack_pr_checks_pass_fail_or_stay_pending(self):
        def check(name, status="completed", conclusion="success"):
            return dict(name=name, status=status, conclusion=conclusion)

        def api(runs, workflows):
            def call(_repo, endpoint, _deadline, *, payload=None):
                if endpoint.startswith("commits/"):
                    return {"total_count": len(runs), "check_runs": runs}
                if endpoint.startswith("actions/workflows"):
                    return {"total_count": workflows}
                raise AssertionError(endpoint)

            return call

        repo, head = "banodoco/steerable-motion", "c" * 40
        for runs, expected in (([check("lint"), check("tests", "in_progress", None)], False),
                              ([check("lint"), check("tests", "queued", None)], False), ([], False),
                              ([check("lint")], True), ([check("lint"), check("docs", conclusion="skipped"),
                                                        check("info", conclusion="neutral")], True)):
            with self.subTest(runs=runs), mock.patch.object(
                    ember_runner, "_proof_api", side_effect=api(runs, workflows=3)):
                self.assertEqual(ember_runner.pack_pr_green(repo, 98, head, 100), expected)
        # An empty check list is pending while the repository declares a workflow, and final (green)
        # once it declares none: a workflow-less pack repository (Steerable-Motion, poms_packs) proves
        # on its isolated focus and the PR itself, never on checks that can never appear.
        with mock.patch.object(ember_runner, "_proof_api", side_effect=api([], workflows=1)):
            self.assertFalse(ember_runner.pack_pr_green(repo, 98, head, 100))
        with mock.patch.object(ember_runner, "_proof_api", side_effect=api([], workflows=0)):
            self.assertTrue(ember_runner.pack_pr_green(repo, 98, head, 100))
        for failed in (check("lint", conclusion="failure"), check("build", conclusion="cancelled"),
                       check("e2e", conclusion="timed_out"), check("deploy", conclusion="action_required")):
            with self.subTest(failed=failed), mock.patch.object(
                    ember_runner, "_proof_api", return_value={"total_count": 1, "check_runs": [failed]}), \
                    self.assertRaisesRegex(ember_runner.ProofFailed, f"pack PR #98 check {failed['name']} "):
                ember_runner.pack_pr_green(repo, 98, head, 100)
        with mock.patch.object(ember_runner, "_proof_api", return_value={"total_count": 2, "check_runs": [check("lint")]}), \
                self.assertRaisesRegex(ember_runner.ProofError, "incomplete check list"):
            ember_runner.pack_pr_green(repo, 98, head, 100)

    def test_pack_pr_result_names_the_pr_where_a_run_would_be(self):
        import dataclasses

        spec = dataclasses.replace(self._spec(), repo="banodoco/steerable-motion", landing="pack-pr")
        url = "https://github.com/banodoco/steerable-motion/pull/98"
        ready = ember_runner.pack_pr_result(spec, "dependable-125-RS1.18-e1", "task/125/RS1.18", "a" * 40,
                                            "b" * 40, "tests/test_inputs.py", url)
        self.assertEqual((ready["status"], ready["run_id"], ready["run_url"], ready["selectors"]),
                         ("READY-PROOF", None, url, "tests/test_inputs.py"))
        self.assertIn(f"READY-PROOF banodoco/steerable-motion task/125/RS1.18 {'b' * 40} tests/test_inputs.py "
                      f"(pack PR checks: {url}) claims left: none", ready["post"])
        blocked = ember_runner.pack_pr_result(spec, "dependable-125-RS1.18-e1", "task/125/RS1.18", "a" * 40,
                                              "b" * 40, "tests/test_inputs.py", url, "pack PR #98 check lint failure")
        self.assertEqual((blocked["status"], blocked["reason"]), ("BLOCKED", "pack PR #98 check lint failure"))
        self.assertIn(f"recommendation: inspect {url} before retrying", blocked["post"])

    def test_selector_extraction_preserves_node_and_tsx(self):
        self.assertEqual(ember_runner.extract_proof_selectors(
            "", "`tests/test_one.py::test_two` and `src/file.test.tsx`", "banodoco/astrid-runtime"),
            "tests/test_one.py::test_two src/file.test.tsx")

    def test_selector_extraction_preserves_pack_and_subpack_paths_without_matching_urls(self):
        self.assertEqual(
            ember_runner.extract_proof_selectors(
                "", "`subpacks/context_smashing/tests/test_omni_blend.py`", "banodoco/steerable-motion"),
            "subpacks/context_smashing/tests/test_omni_blend.py",
        )
        self.assertEqual(
            ember_runner.extract_proof_selectors(
                "",
                "From the root run `python -m pytest -q subpacks/context_smashing/tests/test_installed_blend.py::test_mid` "
                "and `subpacks/dials/test_dial_loader.py` (see https://github.com/banodoco/Steerable-Motion/blob/main/tests/test_ignored.py).",
                "banodoco/steerable-motion",
            ),
            "subpacks/context_smashing/tests/test_installed_blend.py::test_mid subpacks/dials/test_dial_loader.py",
        )
        self.assertEqual(
            ember_runner.extract_proof_selectors("", "`scripts/test_ember_runner.py`", "banodoco/astrid-dev"),
            "scripts/test_ember_runner.py",
        )

    def test_proof_selectors_match_accepts_reordered_and_subpack_paths_and_rejects_substitutions(self):
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            (wt / "tests/packs/steerable_motion").mkdir(parents=True)
            (wt / "tests/packs/steerable_motion/test_reference_contract.py").write_text("", encoding="utf-8")
            (wt / "subpacks/context_smashing/tests").mkdir(parents=True)
            (wt / "subpacks/context_smashing/tests/test_omni_blend.py").write_text("", encoding="utf-8")
            (wt / "evil/tests").mkdir(parents=True)
            (wt / "evil/tests/test_omni_blend.py").write_text("", encoding="utf-8")

            scope = "Steerable-Motion `providers/reference_contract.py`, `subpacks/context_smashing` fixtures."
            expected_rs14 = "tests/packs/steerable_motion/test_reference_contract.py tests/test_omni_blend.py"
            actual_rs14 = "subpacks/context_smashing/tests/test_omni_blend.py tests/packs/steerable_motion/test_reference_contract.py"
            self.assertTrue(ember_runner.proof_selectors_match(
                actual_rs14, expected_rs14, repo="banodoco/steerable-motion", scope=scope, worktree=wt))
            self.assertTrue(ember_runner.proof_selectors_match(
                "subpacks/context_smashing/tests/test_omni_blend.py", "tests/test_omni_blend.py",
                repo="banodoco/steerable-motion", scope=scope, worktree=wt))
            # Order-insensitive exact match.
            self.assertTrue(ember_runner.proof_selectors_match(
                "tests/test_b.py tests/test_a.py", "tests/test_a.py tests/test_b.py",
                repo="banodoco/astrid-agent"))

            # Refusals: missing file, unapproved prefix, traversal, truncation, duplicate, drop, substitute, App prefix.
            for actual, expected, repo in (
                ("subpacks/context_smashing/tests/test_missing.py", "tests/test_missing.py", "banodoco/steerable-motion"),
                ("evil/tests/test_omni_blend.py", "tests/test_omni_blend.py", "banodoco/steerable-motion"),
                ("subpacks/../tests/test_omni_blend.py", "tests/test_omni_blend.py", "banodoco/steerable-motion"),
                ("tests/test_installed_blend.py", "subpacks/context_smashing/tests/test_installed_blend.py", "banodoco/steerable-motion"),
                ("tests/packs/steerable_motion/test_reference_contract.py", expected_rs14, "banodoco/steerable-motion"),
                ("tests/test_omni_blend.py tests/test_omni_blend.py", expected_rs14, "banodoco/steerable-motion"),
                ("tests/test_other.py tests/packs/steerable_motion/test_reference_contract.py", expected_rs14, "banodoco/steerable-motion"),
                ("nested/src/a.test.ts", "src/a.test.ts", "banodoco/astrid-app"),
            ):
                with self.subTest(actual=actual, expected=expected, repo=repo):
                    self.assertFalse(ember_runner.proof_selectors_match(
                        actual, expected, repo=repo, scope=scope, worktree=wt))

            # Shadowing: once a root-level `tests/test_omni_blend.py` exists, a subpack copy cannot substitute for it.
            (wt / "tests/test_omni_blend.py").write_text("", encoding="utf-8")
            self.assertFalse(ember_runner.proof_selectors_match(
                actual_rs14, expected_rs14, repo="banodoco/steerable-motion", scope=scope, worktree=wt))

    def test_proof_selectors_match_accepts_node_ids_inside_the_declared_selector(self):
        """#6437 item 2: the generated prompt asks for a `Proof:` trailer; an author that gave node
        ids inside the card's own selector was refused with RECONCILE and lost the run."""
        declared = "tests/core/pack/test_public_capabilities.py"
        node_ids = " ".join(f"{declared}::TestCapabilities::test_{n}" for n in range(1, 6))
        self.assertTrue(ember_runner.proof_selectors_match(node_ids, declared, repo="banodoco/astrid-agent"))
        # One declared file as several node ids, the other echoed on its own.
        two = "tests/test_a.py tests/test_b.py"
        self.assertTrue(ember_runner.proof_selectors_match(
            "tests/test_a.py::TestA::test_one tests/test_a.py::TestA::test_two tests/test_b.py", two,
            repo="banodoco/astrid-agent"))
        # A node id inside a declared file that is spelled repo-rooted on the card.
        self.assertTrue(ember_runner.proof_selectors_match(
            "subpacks/context_smashing/tests/test_omni_blend.py::test_mid", "tests/test_omni_blend.py",
            repo="banodoco/steerable-motion", scope="`subpacks/context_smashing` fixtures."))

    def test_proof_selectors_match_refuses_node_ids_that_leave_the_declared_selectors(self):
        declared = "tests/core/pack/test_public_capabilities.py"
        for actual, expected, repo, scope in (
            (f"tests/core/pack/test_other.py::TestCapabilities::test_one", declared,
             "banodoco/astrid-agent", ""),
            (f"{declared}::TestCapabilities::test_one {declared}::TestCapabilities::test_one", declared,
             "banodoco/astrid-agent", ""),
            ("", declared, "banodoco/astrid-agent", ""),
            ("tests/test_a.py::TestA::test_one", "tests/test_a.py tests/test_b.py", "banodoco/astrid-agent", ""),
            ("evil/tests/test_omni_blend.py::test_mid", "tests/test_omni_blend.py",
             "banodoco/steerable-motion", "`subpacks/context_smashing` fixtures."),
        ):
            with self.subTest(actual=actual, expected=expected):
                self.assertFalse(ember_runner.proof_selectors_match(actual, expected, repo=repo, scope=scope))


    def test_pack_pr_native_handoff_accepts_repo_rooted_subpack_proof_trailer(self):
        import dataclasses

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote, base_sha = self._seed_remote(root, "steerable-motion")
            seed = root / "seed_sm"
            subprocess.run(["git", "clone", str(remote), str(seed)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.name", "Test"], check=True)
            subprocess.run(["git", "-C", str(seed), "checkout", "release/17/plan-125"], check=True, capture_output=True)
            (seed / "tests/packs/steerable_motion").mkdir(parents=True)
            (seed / "tests/packs/steerable_motion/test_reference_contract.py").write_text("def test_ok(): pass\n", encoding="utf-8")
            (seed / "subpacks/context_smashing/tests").mkdir(parents=True)
            (seed / "subpacks/context_smashing/tests/test_omni_blend.py").write_text("def test_blend(): pass\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(seed), "add", "."], check=True)
            subprocess.run(["git", "-C", str(seed), "commit", "-m", "seed pack tests"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(seed), "push", "origin", "release/17/plan-125"], check=True, capture_output=True)
            base_sha = subprocess.run(["git", "-C", str(seed), "rev-parse", "HEAD"], check=True, text=True, capture_output=True).stdout.strip()
            subprocess.run(["git", "-C", str(root / "base/steerable-motion"), "fetch", "origin"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(root / "base/steerable-motion"), "config", "user.email", "t@example.com"], check=True)
            subprocess.run(["git", "-C", str(root / "base/steerable-motion"), "config", "user.name", "Test"], check=True)

            spec = dataclasses.replace(
                self._spec(
                    repo="banodoco/steerable-motion",
                    proof=("From the Steerable-Motion root run `python -m pytest -q "
                           "tests/packs/steerable_motion/test_reference_contract.py`, then from the subpack run "
                           "`python -m pytest -q tests/test_omni_blend.py`."),
                ),
                plan="140",
                card="RS1.4",
                route="X",
                scope="Steerable-Motion `tests/packs/steerable_motion/test_reference_contract.py`, `subpacks/context_smashing`",
                plan_branch=base_sha,
                pinned_sha=base_sha,
                landing="pack-pr",
            )
            trailer = "subpacks/context_smashing/tests/test_omni_blend.py tests/packs/steerable_motion/test_reference_contract.py"
            handed = {}

            def native_reply(_prompt_file, worktree_path, _deadline):
                prompt = Path(_prompt_file).read_text(encoding="utf-8")
                self.assertIn("`Proof: tests/packs/steerable_motion/test_reference_contract.py "
                              "tests/test_omni_blend.py`", prompt)
                self.assertIn("repo-rooted", prompt)
                self.assertNotIn("echoed", prompt)
                self.assertEqual(prompt.count("Proof:"), 1)
                target = worktree_path / "subpacks/context_smashing/tests/test_omni_blend.py"
                target.write_text("def test_blend(): assert True\n", encoding="utf-8")
                return f"COMMIT subpacks/context_smashing/tests/test_omni_blend.py\nProof: {trailer}\n"

            def handoff(base, head, selectors, worktree_path, review):
                handed.update(base=base, head=head, selectors=selectors, worktree=str(worktree_path))
                return dict(status="PROOF_PENDING", base_sha=base, head_sha=head, selectors=selectors)

            with mock.patch.object(ember_runner, "load_card_spec", return_value=spec):
                result = ember_runner.run_card(
                    root=SCRIPTS_DIR.parent, plan=spec.plan, card=spec.card,
                    holder="steerable-motion-140-RS1.4-1", max_steps=40,
                    provider=ember_runner.PARENT_PROVIDER, model="claude-sonnet-5-5", effort="high",
                    allowed_paths=("subpacks/context_smashing", "tests/packs/steerable_motion"),
                    native_handoff=native_reply, focused_handoff=handoff,
                    base_dir=root / "base", worktree_dir=root / "worktrees", cache_dir=root / "cache",
                    poll_interval=0,
                )
            self.assertEqual(result["status"], "PROOF_PENDING", result)
            self.assertEqual(handed["selectors"], trailer)

    def test_records_matrix_needs_complete_distinct_successful_jobs_and_aggregate(self):
        jobs = self._jobs()
        run = self._records_run("head")
        for invalid in [[], jobs[1:], jobs[:-1], jobs + [jobs[-1]], jobs[:-1] + [jobs[1]],
                        jobs + [dict(jobs[1], name="documentation-tests")],
                        [dict(jobs[0], conclusion="failure")] + jobs[1:],
                        [dict(jobs[1], name="documentation-tests", conclusion="skipped")],
                        jobs[:-1] + [dict(jobs[-1], status="queued")],
                        jobs[:-1] + [dict(jobs[-1], conclusion="cancelled")]]:
            with self.subTest(invalid=invalid), self.assertRaises(ember_runner.ProofError):
                ember_runner._check_records_jobs(run, invalid)

    def test_records_draft_requires_opt_in_and_supports_unpartitioned_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root)
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, pulls=[], runs=[{}], jobs=[
                {"name": "documentation-tests", "status": "completed", "conclusion": "success"}])
            result = self._run_card(self._spec(), root, fake, create_records_pr=True)
            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(sum(cmd[2].endswith("/pulls") for cmd, _ in seen["gh_calls"]), 1)

    def test_a_records_draft_github_refuses_to_open_is_named_in_the_block(self):
        """An App without pull-request write, or a `gh` shim that exits 4: the draft this proof would
        open is refused, by the REST call and by the `gh pr create` that follows a refusal. The
        worker's branch is pushed, so the BLOCKED names the PR to open and both refused calls, and
        nothing is closed."""
        refused = "gh: Resource not accessible by integration (HTTP 403)"
        spec = self._spec()
        line = f"PR to open: banodoco/astrid-dev task/{spec.plan}/{spec.card} -> main"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root)
            seen = {"gh_calls": []}
            inner = self._gh_stub(seen, pulls=[], runs=[{}], jobs=[])
            refused_calls = []

            def fake(cmd, **kwargs):
                # An App without pull-request write: refused by REST, then by `gh pr create`.
                if cmd[:2] == ["gh", "api"] and cmd[2].endswith("/pulls") and "POST" in cmd \
                        or cmd[:3] == ["gh", "pr", "create"]:
                    refused_calls.append(cmd)
                    return subprocess.CompletedProcess(cmd, 1, "", refused)
                return inner(cmd, **kwargs)

            result = self._run_card(spec, root, fake, create_records_pr=True)
        self.assertEqual(refused_calls, [
            ["gh", "api", "repos/banodoco/astrid-dev/pulls", "--method", "POST", "--input", "-"],
            ["gh", "pr", "create", "--repo", "banodoco/astrid-dev", "--base", "main", "--head", "task/125/RS1.18",
             "--title", "RS1.18 records proof", "--body", f"{spec.board_url}\n\nHead: {seen['head']}", "--draft"]])
        self.assertEqual((result["status"], result["records_pr"]), ("BLOCKED", None))
        self.assertEqual(result["reason"], line + " (GitHub request refused at pulls: gh exited 1: gh pr create "
                         "--repo banodoco/astrid-dev --base main --head task/125/RS1.18 --title 'RS1.18 records proof' "
                         f"--body '{spec.board_url}  Head: {seen['head']}' --draft | stderr: {refused} "
                         "(after gh exited 1: gh api repos/banodoco/astrid-dev/pulls --method POST --input - "
                         f"| stderr: {refused}))")
        self.assertIn(f"BLOCKED {spec.card} {line}", result["post"])
        self.assertFalse(any("PATCH" in cmd for cmd, _ in seen["gh_calls"]), "nothing was created to close")

    def test_a_records_draft_refused_by_github_reaches_the_board_as_one_blocked_post(self):
        """The refusal is published: one comment goes to the card's board, the BLOCKED naming the PR to
        open and both refused calls, and nothing else is posted."""
        refused = "gh: unserved call"
        spec = self._spec()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root)
            seen = {"gh_calls": []}
            inner = self._gh_stub(seen, pulls=[], runs=[{}], jobs=[])

            def fake(cmd, **kwargs):
                # A `gh` shim that exits 4 on the REST call and on the `gh pr create` that follows.
                if cmd[:2] == ["gh", "api"] and cmd[2].endswith("/pulls") and "POST" in cmd \
                        or cmd[:3] == ["gh", "pr", "create"]:
                    return subprocess.CompletedProcess(cmd, 4, "", refused)
                return inner(cmd, **kwargs)

            result = self._run_card(spec, root, fake, create_records_pr=True)
            create = (f"gh pr create --repo banodoco/astrid-dev --base main --head task/{spec.plan}/{spec.card} "
                      f"--title '{spec.card} records proof' --body '{spec.board_url}  Head: {seen['head']}' --draft")
            line = (f"PR to open: banodoco/astrid-dev task/{spec.plan}/{spec.card} -> main (GitHub request refused at "
                    f"pulls: gh exited 4: {create} | stderr: {refused} "
                    f"(after gh exited 4: gh api repos/banodoco/astrid-dev/pulls --method POST --input - "
                    f"| stderr: {refused}))")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["reason"], line)
        posts = [(cmd, body) for cmd, body in seen["gh_calls"] if cmd[:3] == ["gh", "issue", "comment"]]
        self.assertEqual(posts, [(["gh", "issue", "comment", str(spec.board_number), "--repo", "banodoco/astrid-dev",
                                  "--body-file", "-"], result["post"])])
        self.assertIn(f"BLOCKED {spec.card} {line}", posts[0][1])
        self.assertNotIn("READY-PROOF", posts[0][1])

    def test_ephemeral_records_draft_is_closed_after_the_proof(self):
        """A `records proof` draft the proof itself opens is closed on the way out, pass or fail, so
        a proof run never leaves a zombie draft. The comment names why, then the REST close lands."""
        repo = "banodoco/astrid-dev"
        for jobs, status in ((self._jobs(), "READY-PROOF"),
                             ([{"name": "documentation-tests", "status": "completed",
                                "conclusion": "failure"}], "BLOCKED")):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self._seed_remote(root)
                seen = {"gh_calls": []}
                fake = self._gh_stub(seen, pulls=[], runs=[{}], jobs=jobs)
                result = self._run_card(self._spec(), root, fake, create_records_pr=True)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["records_pr"], 3947)
                calls = [cmd for cmd, _ in seen["gh_calls"] if cmd[:2] == ["gh", "api"]]
                self.assertEqual([c for c in calls if c[2].endswith("/pulls")],
                                 [["gh", "api", f"repos/{repo}/pulls", "--method", "POST", "--input", "-"]])
                self.assertEqual([c for c in calls if c[2].endswith("/comments")],
                                 [["gh", "api", f"repos/{repo}/issues/3947/comments",
                                   "--method", "POST", "--input", "-"]])
                self.assertEqual([c for c in calls if "PATCH" in c],
                                 [["gh", "api", f"repos/{repo}/pulls/3947",
                                   "--method", "PATCH", "-f", "state=closed"]])

    def test_a_pre_existing_records_pr_is_never_closed(self):
        """The proof only ever verifies a PR it found; it closes only a draft it opened itself."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_remote(root)
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, pulls=[{}], runs=[{}], jobs=self._jobs())
            result = self._run_card(self._spec(), root, fake)
            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(result["records_pr"], 3947)
            calls = [cmd for cmd, _ in seen["gh_calls"] if cmd[:2] == ["gh", "api"]]
            self.assertFalse(any(c[2].endswith("/pulls") or "PATCH" in c
                                 or c[2].endswith("/comments") for c in calls))

    def test_records_draft_cleanup_can_be_declined_without_touching_the_proof(self):
        spec = self._spec()
        branch, head, base = spec.task_branch, "b" * 40, "a" * 40
        run, jobs = self._records_run(head), self._jobs()
        opened = self._pr(head)
        calls = [[], {"number": 77}, [opened], {"workflow_runs": [run]},
                 {"total_count": len(jobs), "jobs": jobs}, [opened]]
        with mock.patch.object(ember_runner, "_proof_api", side_effect=calls), \
                mock.patch.object(ember_runner, "close_ephemeral_pr") as close:
            result = ember_runner.prove_on_records_pr(
                spec, "dependable-125-RS1.18-e1", branch, head, "test_check_docs.py", no_post=True,
                poll_interval=0, deadline=time.monotonic() + 30, steps=2, base_sha=base, start_time=0.0,
                create_records_pr=True, close_created_pr=False)
        self.assertEqual(result["status"], "READY-PROOF")
        self.assertEqual(result["records_pr"], 3947)
        close.assert_not_called()

    def test_run_ember_card_proves_on_the_records_pr_for_astrid_dev(self):
        """An astrid-dev card dispatches no workflow: its proof is its records PR's shards."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self._seed_remote(tmp_path)
            runs = [{"id": 4932201}, {"id": 4932202}, {"id": 4932203, "head_sha": "old"},
                    {"id": 4932204, "pull_requests": [{"number": 12}]}]
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, runs=runs, jobs=self._jobs(), pulls=[{}])
            result = self._run_card(self._spec(), tmp_path, fake)

            self.assertEqual(result["status"], "READY-PROOF")
            self.assertEqual(result["records_pr"], 3947)
            self.assertEqual(result["run_ids"], [4932202])
            main_sha = subprocess.run(
                ["git", "-C", str(tmp_path / "remote" / "astrid-dev.git"), "rev-parse", "refs/heads/main"],
                check=True, capture_output=True, text=True).stdout.strip()
            self.assertEqual(result["base_sha"], main_sha, "a records card starts at main, not the plan branch")
            self.assertEqual([c[0][:2] for c in seen["gh_calls"] if c[0][:2] == ["gh", "workflow"]], [])
            self.assertIn("records PR #3947", result["post"])
            self.assertIn("run 4932202", result["post"])
            self.assertIn("test_check_docs.py", result["post"])
            self.assertNotIn("secret-test-key", result["post"])

    def test_run_ember_card_blocks_when_a_records_pr_shard_fails(self):
        """A red documentation-tests shard is never a proof success."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self._seed_remote(tmp_path)
            jobs = self._jobs()
            jobs[-1]["conclusion"] = "failure"
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, runs=[{"id": 4932201}, {"id": 4932202}], jobs=jobs, pulls=[{}])
            result = self._run_card(self._spec(), tmp_path, fake)

            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("not green", result["reason"])
            self.assertIn("run 4932202 documentation-tests failure", result["reason"])
            self.assertIn("BLOCKED RS1.18", result["post"])
            self.assertNotIn("READY-PROOF", result["post"])
            self.assertEqual([c[0][:2] for c in seen["gh_calls"] if c[0][:2] == ["gh", "workflow"]], [])

    def test_run_ember_card_blocks_when_no_records_pr_exists(self):
        """With no records PR the card has no venue, so it blocks rather than claiming proof."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self._seed_remote(tmp_path)
            seen = {"gh_calls": []}
            fake = self._gh_stub(seen, runs=[], pulls=[])
            result = self._run_card(self._spec(), tmp_path, fake, timeout_seconds=30)

            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("no records PR", result["reason"])
            self.assertFalse(any(cmd[2].endswith("/pulls") for cmd, _ in seen["gh_calls"]))
            self.assertNotIn("READY-PROOF", result["post"])
            self.assertEqual([c[0][:2] for c in seen["gh_calls"] if c[0][:2] == ["gh", "workflow"]], [])

class EmberRunnerCloudTests(unittest.TestCase):
    """Claude Code cloud sessions refuse `gh issue comment` (porcelain) and shallow-clone the base repos."""

    SPEC = type("Spec", (), {"board_number": 3162, "board_url": "https://github.com/banodoco/astrid-dev/issues/3162"})()

    def test_post_falls_back_to_the_rest_comments_endpoint_when_issue_comment_is_refused(self):
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd)
            if cmd[:3] == ["gh", "issue", "comment"]:
                raise subprocess.CalledProcessError(1, cmd, stderr="refused")
            self.assertEqual(cmd[:4], ["gh", "api", "--method", "POST"])
            self.assertIn("repos/banodoco/astrid-dev/issues/3162/comments", cmd)
            self.assertEqual(json.loads(kwargs["input_text"]), {"body": "READY-PROOF ok"})
            return subprocess.CompletedProcess(cmd, 0, stdout=self.SPEC.board_url + "#issuecomment-99\n", stderr="")

        with mock.patch.object(ember_runner, "_run", side_effect=fake_run):
            result = ember_runner.publish_result(self.SPEC, {"post": "READY-PROOF ok"}, False, None)
        self.assertNotIn("post_failed", result)
        self.assertEqual(result["comment"], self.SPEC.board_url + "#issuecomment-99")
        self.assertEqual(len(calls), 2)

    def setUp(self):
        self._unposted = tempfile.TemporaryDirectory()
        self.addCleanup(self._unposted.cleanup)
        patcher = mock.patch.object(ember_runner, "UNPOSTED_DIR", Path(self._unposted.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    POST = ("run: release-17\nmessage_id: h3-TS-1-e1-abcd1234\nfrom: worker\nfrom_session: h3-TS-1-e1\n"
            "to: orchestrator\nto_session: h3-orchestrator\ntype: READY-PROOF\nreply_to: none\n\nREADY-PROOF x\n")

    def test_a_failed_post_is_saved_holder_signed_for_repost(self):
        def refuse(cmd, **kwargs):
            raise subprocess.CalledProcessError(1, cmd, stderr="refused")

        with mock.patch.object(ember_runner, "_run", side_effect=refuse):
            result = ember_runner.publish_result(self.SPEC, {"post": self.POST}, False, None)
        saved = json.loads(Path(result["post_file"]).read_text())
        self.assertEqual(Path(result["post_file"]).name, "h3-TS-1-e1-abcd1234.json")
        self.assertEqual((saved["board_number"], saved["post"]), (3162, self.POST))

    def test_repost_posts_once_and_never_duplicates(self):
        def refuse(cmd, **kwargs):
            raise subprocess.CalledProcessError(1, cmd, stderr="refused")

        with mock.patch.object(ember_runner, "_run", side_effect=refuse):
            path = Path(ember_runner.publish_result(self.SPEC, {"post": self.POST}, False, None)["post_file"])
        posted = []

        def board(cmd, **kwargs):
            if "--paginate" in cmd:
                self.assertIn("message_id: h3-TS-1-e1-abcd1234\\n", cmd[-1])
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            posted.append(json.loads(kwargs["input_text"])["body"])
            return subprocess.CompletedProcess(cmd, 0, stdout=self.SPEC.board_url + "#issuecomment-7\n", stderr="")

        with mock.patch.object(ember_runner, "_run", side_effect=board):
            code, message = ember_runner.repost(path)
        self.assertEqual((code, posted), (0, [self.POST]))
        self.assertIn("#issuecomment-7", message)
        self.assertFalse(path.exists())
        self.assertTrue(path.with_suffix(".posted.json").exists())

    def test_repost_finds_an_already_delivered_post_and_does_not_post_again(self):
        path = ember_runner.save_unposted(self.SPEC, self.POST)

        def board(cmd, **kwargs):
            self.assertIn("--paginate", cmd)
            return subprocess.CompletedProcess(cmd, 0, stdout=self.SPEC.board_url + "#issuecomment-5\n", stderr="")

        with mock.patch.object(ember_runner, "_run", side_effect=board) as run:
            code, message = ember_runner.repost(path)
        self.assertEqual(code, 0)
        self.assertIn("already posted", message)
        run.assert_called_once()

    def test_repost_refuses_an_unsigned_body(self):
        path = ember_runner.save_unposted(self.SPEC, "READY-PROOF with no header\n")
        with mock.patch.object(ember_runner, "_run") as run:
            code, _ = ember_runner.repost(path)
        self.assertEqual(code, 2)
        run.assert_not_called()

    def test_main_routes_the_repost_subcommand(self):
        with mock.patch.object(ember_runner, "repost", return_value=(0, "posted: x")) as rp, \
                mock.patch.object(sys, "stdout"):
            self.assertEqual(ember_runner.main(["repost", "/tmp/x.json"]), 0)
        rp.assert_called_once_with(Path("/tmp/x.json"))

    def test_post_failed_only_when_both_routes_fail_and_a_timeout_never_retries(self):
        def refuse(cmd, **kwargs):
            raise subprocess.CalledProcessError(1, cmd, stderr="refused")

        with mock.patch.object(ember_runner, "_run", side_effect=refuse) as run:
            result = ember_runner.publish_result(self.SPEC, {"post": "x"}, False, None)
        self.assertTrue(result["post_failed"])
        self.assertEqual(run.call_count, 2)
        with mock.patch.object(ember_runner, "_run", side_effect=subprocess.TimeoutExpired("gh", 30)) as run:
            result = ember_runner.publish_result(self.SPEC, {"post": "x"}, False, None)
        self.assertTrue(result["post_failed"])
        run.assert_called_once()

    def test_fetch_origin_fetches_the_plan_branch_with_an_explicit_refspec(self):
        seen = []

        def fake_run(cmd, **kwargs):
            seen.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, stdout="/tmp/common.git\n", stderr="")

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(ember_runner, "_run", side_effect=fake_run):
            common = Path(tmp)
            fake_run_out = subprocess.CompletedProcess([], 0, stdout=str(common) + "\n", stderr="")

            def routed(cmd, **kwargs):
                if "--git-common-dir" in cmd:
                    return fake_run_out
                seen.append(cmd)
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with mock.patch.object(ember_runner, "_run", side_effect=routed):
                ember_runner._fetch_origin(["git", "-C", "/base"], ember_runner.time.monotonic() + 60,
                                           "release/17/plan-126")
        self.assertIn(["git", "-C", "/base", "fetch", "origin"], seen)
        self.assertIn(["git", "-C", "/base", "fetch", "origin",
                       "+refs/heads/release/17/plan-126:refs/remotes/origin/release/17/plan-126"], seen)

    def test_records_fetch_does_not_require_a_plan_branch_but_product_does(self):
        from types import SimpleNamespace

        with mock.patch.object(ember_runner, "_fetch_origin") as fetch:
            dev = SimpleNamespace(repo="banodoco/astrid-dev", plan_branch="release/18/plan-142")
            ember_runner._fetch_card_origin(["git", "-C", "/base"], 123, dev)
            fetch.assert_called_once_with(["git", "-C", "/base"], 123, "")
            fetch.reset_mock()
            agent = SimpleNamespace(repo="banodoco/astrid-agent", plan_branch="release/18/plan-142")
            ember_runner._fetch_card_origin(["git", "-C", "/base"], 123, agent)
            fetch.assert_called_once_with(["git", "-C", "/base"], 123, "release/18/plan-142")

    def test_a_green_proof_with_only_a_failed_post_exits_zero_and_says_so(self):
        for status, post_failed, code in (("READY-PROOF", True, 0), ("READY-PROOF", False, 0), ("BLOCKED", False, 1)):
            with mock.patch.object(ember_runner, "run_ember_card",
                                   return_value={"status": status, "post_failed": post_failed}), \
                    mock.patch.object(sys, "stdout"), mock.patch.object(sys, "stderr") as err:
                self.assertEqual(ember_runner.main(["126", "TS-1", "--holder", "h3-TS-1-e1"]), code)
            if post_failed:
                self.assertTrue(err.write.called)


class CommitRequestedFilesTests(unittest.TestCase):
    """A native relay worker wraps its `COMMIT`/`Proof:` block in prose; the parse must not abort on
    that prose, and must not invent a commit when no `COMMIT` line is present (RM#22/8179184238)."""

    def _worktree(self, tmp):
        wt = Path(tmp) / "wt"
        subprocess.run(["git", "init", "-q", str(wt)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(wt), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(wt), "config", "user.name", "Test"], check=True)
        (wt / "keeping.py").write_text("keep = 1\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(wt), "add", "keeping.py"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(wt), "commit", "-qm", "init"], check=True, capture_output=True)
        return wt

    def _spec(self):
        return ember_runner.CardSpec(
            plan="30", card="LA-7", outcome="App-half update log", scope="`changed.py`",
            proof="npx vitest run changed.test.ts", route="N", repo="banodoco/astrid-app",
            plan_branch="release/19/plan-30", board_number=4930,
            board_url="https://github.com/banodoco/astrid-dev/issues/4930",
            brief_path="releases/18/briefs/fixes.md", lane="fixes",
            orchestrator="fixes-orchestrator", run_id="r19-p30")

    def _count(self, wt):
        return subprocess.run(["git", "-C", str(wt), "rev-list", "--count", "HEAD"],
                              check=True, capture_output=True, text=True).stdout.strip()

    def test_prose_around_the_block_is_skipped_not_fatal(self):
        with tempfile.TemporaryDirectory() as tmp:
            wt = self._worktree(tmp)
            (wt / "changed.py").write_text("x = 1\n", encoding="utf-8")
            response = Path(tmp) / "answer.txt"
            response.write_text("I updated the file as asked.\n\nCOMMIT changed.py\nProof: changed.test.ts\n",
                                encoding="utf-8")
            before = self._count(wt)
            ember_runner._commit_requested_files(wt, response, self._spec(), ("changed.py",))
            self.assertEqual(self._count(wt), str(int(before) + 1))
            files = subprocess.run(["git", "-C", str(wt), "show", "--name-only", "--format=", "HEAD"],
                                   check=True, capture_output=True, text=True).stdout.split()
            self.assertEqual(files, ["changed.py"])
            self.assertIn("Proof: changed.test.ts",
                          subprocess.run(["git", "-C", str(wt), "log", "-1", "--format=%B", "HEAD"],
                                         check=True, capture_output=True, text=True).stdout)

    def test_prose_without_a_commit_line_commits_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            wt = self._worktree(tmp)
            (wt / "changed.py").write_text("x = 1\n", encoding="utf-8")
            response = Path(tmp) / "answer.txt"
            response.write_text("I could not finish this.\n\nProof: changed.test.ts\n", encoding="utf-8")
            before = self._count(wt)
            ember_runner._commit_requested_files(wt, response, self._spec(), ("changed.py",))
            self.assertEqual(self._count(wt), before)  # the caller's _controller_commit owns the tree

    def test_an_unsafe_path_in_the_block_still_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            wt = self._worktree(tmp)
            response = Path(tmp) / "answer.txt"
            response.write_text("COMMIT ../escape.py\nProof: changed.test.ts\n", encoding="utf-8")
            before = self._count(wt)
            ember_runner._commit_requested_files(wt, response, self._spec(), ("changed.py",))
            self.assertEqual(self._count(wt), before)


if __name__ == "__main__":
    unittest.main()
