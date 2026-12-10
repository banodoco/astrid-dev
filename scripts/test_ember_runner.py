#!/usr/bin/env python3
"""Tests for scripts/ember_runner.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ember_runner  # noqa: E402


class EmberRunnerTests(unittest.TestCase):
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
                proof="Unit tests",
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
                    subprocess.run(
                        ["git", "-C", str(wt), "commit", "-m", "TS-2: registry\n\nProof: tests/test_ts2.py"],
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
                    if cmd[:3] == ["gh", "run", "list"]:
                        head_sha = subprocess.run(
                            ["git", "-C", str(remote_repo), "rev-parse", "refs/heads/task/126/TS-2"],
                            check=True, capture_output=True, text=True,
                        ).stdout.strip()
                        return subprocess.CompletedProcess(
                            cmd, 0,
                            stdout=json.dumps([{"databaseId": 99901, "headSha": head_sha, "status": "completed", "conclusion": "success", "url": "https://github.com/banodoco/astrid-agent/actions/runs/99901"}]),
                            stderr="",
                        )
                    if cmd[:3] == ["gh", "run", "view"]:
                        return subprocess.CompletedProcess(
                            cmd, 0,
                            stdout=json.dumps({"status": "completed", "conclusion": "success", "url": "https://github.com/banodoco/astrid-agent/actions/runs/99901"}),
                            stderr="",
                        )
                    if cmd[:2] == ["gh", "api"]:
                        return subprocess.CompletedProcess(
                            cmd, 0, stdout=".github/workflows/focused-proof.yml\n", stderr=""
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
             mock.patch.object(otto_dev, "_dev_branch_pairs", return_value={}):
            spec = ember_runner.load_card_spec(Path("/nonexistent"), "126", "CT-1", repo_override="astrid-agent",
                                               branch_override="release/17/plan-126")
        self.assertIsInstance(spec.board_number, int)
        self.assertEqual(spec.board_number, 3192)
        self.assertTrue(spec.board_url.endswith("/issues/3192"))


    def test_run_ember_card_posts_blocked_when_the_repo_has_no_proof_workflow(self):
        """A card in a repository without focused-proof.yml posts BLOCKED instead of crashing."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            remote_repo = tmp_path / "remote" / "astrid-dev.git"
            remote_repo.parent.mkdir(parents=True)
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
            subprocess.run(["git", "-C", str(seed), "push", "-u", "origin", "release/17/plan-125"], check=True,
                           capture_output=True)

            base_dir = tmp_path / "base"
            base_dir.mkdir()
            subprocess.run(["git", "clone", str(remote_repo), str(base_dir / "astrid-dev")], check=True,
                           capture_output=True)

            spec = ember_runner.CardSpec(
                plan="125",
                card="RS1.18",
                outcome="Record the stage-1 evidence",
                scope="`plans/125-element-runtime-adapters/inputs.md`",
                proof="test_check_docs.py test_document_structure.py",
                route="N",
                repo="banodoco/astrid-dev",
                plan_branch="release/17/plan-125",
                board_number=3168,
                board_url="https://github.com/banodoco/astrid-dev/issues/3168",
                brief_path="releases/16/briefs/dependable.md",
                lane="dependable",
                orchestrator="dependable-orchestrator",
                run_id="r17-dependable",
            )

            seen = {"gh_calls": []}
            real_run = subprocess.run

            def fake_subprocess_run(cmd, cwd=None, env=None, text=None, capture_output=None, timeout=None, check=False, input=None):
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
                                    "RS1.18: record the stage-1 evidence\n\nProof: test_check_docs.py"],
                                   check=True, capture_output=True)
                    return subprocess.CompletedProcess(
                        cmd, 0, stdout=json.dumps({"type": "step_start", "step": 1}) + "\n", stderr=""
                    )
                seen["gh_calls"].append((cmd, input))
                if cmd[:2] == ["gh", "api"]:
                    # astrid-dev has no .github/workflows/focused-proof.yml.
                    return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="HTTP 404: Not Found")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with mock.patch.dict(os.environ, {"META_API_KEY": "secret-test-key"}), \
                 mock.patch.object(ember_runner, "load_card_spec", return_value=spec), \
                 mock.patch.object(ember_runner.subprocess, "run", side_effect=fake_subprocess_run):
                result = ember_runner.run_ember_card(
                    root=SCRIPTS_DIR.parent,
                    plan="125",
                    card="RS1.18",
                    holder="dependable-RS1.18-e1",
                    max_steps=40,
                    base_dir=base_dir,
                    worktree_dir=tmp_path / "worktrees",
                    cache_dir=tmp_path / "cache",
                    poll_interval=0,
                )

            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("banodoco/astrid-dev has no focused-proof.yml to dispatch", result["reason"])
            self.assertIn("BLOCKED RS1.18", result["post"])
            self.assertIn("task/125/RS1.18", result["post"])
            self.assertNotIn("secret-test-key", result["post"])
            self.assertEqual([c[0][:2] for c in seen["gh_calls"] if c[0][:2] == ["gh", "workflow"]], [])
            comments = [c for c in seen["gh_calls"] if c[0][:3] == ["gh", "issue", "comment"]]
            self.assertEqual(len(comments), 1)
            # The pushed branch is kept, so the worker's work survives the death.
            pushed = real_run(["git", "-C", str(remote_repo), "rev-parse", "refs/heads/task/125/RS1.18"],
                              check=True, capture_output=True, text=True).stdout.strip()
            self.assertEqual(pushed, result["head_sha"])

if __name__ == "__main__":
    unittest.main()
