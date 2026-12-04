"""Continuation closure integration, isolated from live GitHub and native jobs."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import tempfile
import unittest
import sys

import otto_dev as dev

OLD = dev._DEV_38_CONTINUATIONS["38-02"][2]
ROUND_D = "da775a2c5d934f4d3335a445d9f6400e1f2b9763"
FIRST = "b" * 40
HEAD = "c" * 40
MERGE = "d" * 40
TREE = "e" * 40
READY = "https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-1"
PROOF = "https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-2"
REVIEW = "https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-3"
SOURCES = "".join("\nnative-source-sha256: " + path + " " + "a" * 64 for path in (
    "tests/test_process_binding_provider.py", "tests/test_role_custody_authority.py", "tests/test_local_worker_handoff.py"))


def row():
    return SimpleNamespace(task_id="38-02", progress=dev._DEV_38_CONTINUATIONS["38-02"][3] + "; holder: author-a")


class ContinuationCloseTests(unittest.TestCase):
    def test_exact_first_merge_and_invalid_parent_order(self):
        def git(root, *args):
            if args[0] == "rev-list" and "--first-parent" in args:
                return SimpleNamespace(returncode=0, stdout=FIRST + "\n" + HEAD + "\n")
            return SimpleNamespace(returncode=0, stdout=f"{FIRST} {OLD} {ROUND_D}\n")
        with patch.object(dev, "_dev_ancestor", return_value=True), patch.object(dev, "_dev_git", side_effect=git):
            dev._dev_38_first_merge(None, row(), HEAD)
        def wrong(root, *args):
            if "--first-parent" in args:
                return SimpleNamespace(returncode=0, stdout=FIRST + "\n")
            return SimpleNamespace(returncode=0, stdout=f"{FIRST} {ROUND_D} {OLD}\n")
        with patch.object(dev, "_dev_ancestor", return_value=True), patch.object(dev, "_dev_git", side_effect=wrong):
            with self.assertRaisesRegex(ValueError, "first fresh commit"):
                dev._dev_38_first_merge(None, row(), HEAD)
        with patch.object(dev, "_dev_ancestor", return_value=False):
            with self.assertRaisesRegex(ValueError, "old draft"):
                dev._dev_38_first_merge(None, row(), HEAD)

    def test_remote_first_parent_walk_rejects_rebase_or_missing_round_d(self):
        commits = {HEAD: {"sha": HEAD, "parents": [{"sha": FIRST}]},
                   FIRST: {"sha": FIRST, "parents": [{"sha": OLD}, {"sha": ROUND_D}]}}
        def api(method, endpoint):
            return commits.get(endpoint.rsplit("/", 1)[-1], {})
        with patch.object(dev, "_dev_api", side_effect=api):
            dev._dev_38_first_merge_remote(row(), HEAD)
            commits[FIRST]["parents"] = [{"sha": OLD}]
            with self.assertRaisesRegex(ValueError, "first commit"):
                dev._dev_38_first_merge_remote(row(), HEAD)

    def run_close(self, *, progress=None, native_error=None, deleted=True, review_session="reviewer"):
        task = row()
        if progress is not None:
            task.progress = progress
        ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=38, release=17)
        message = SimpleNamespace(run="r17-core", from_session="author-a")
        ready = [None, "banodoco/astrid-runtime", "task/38/38-02", HEAD, "pass", "none"]
        args = SimpleNamespace(card="38-02", ready_proof=READY, merge=MERGE, run=PROOF,
                               review=REVIEW, branch_deleted=deleted, worktree_removed=True)
        review = SimpleNamespace(message_type="ACCEPT", run="r17-core", body=(MERGE + "\nnative-inventory-commit: " + MERGE + "\nnative-inventory: source-reviewed complete macOS collection\nnative-node: tests/test_process_binding_provider.py::test_a" + SOURCES),
                                 from_session=review_session)
        native = SimpleNamespace(verify_native_proof=lambda **kwargs: (_ for _ in ()).throw(native_error) if native_error else None)
        def git(root, *args):
            if args[0] == "show-ref":
                return SimpleNamespace(returncode=1, stdout="")
            return SimpleNamespace(returncode=0, stdout=TREE + "\n")
        with patch.object(dev, "_dev_context", return_value=ctx), \
             patch.object(dev, "_dev_task_row", return_value=task), \
             patch.object(dev, "_dev_check_dependencies"), \
             patch.object(dev, "_dev_board", return_value={"number": 2693}), \
             patch.object(dev, "_dev_worker_ready", return_value=(None, message, ready)), \
             patch.object(dev, "_dev_git_root", return_value=Path("/unused")), \
             patch.object(dev, "_dev_branch", return_value="release/17/plan-38"), \
             patch.object(dev, "_dev_branch_tip", return_value=MERGE), \
             patch.object(dev, "_dev_ancestor", return_value=True), \
             patch.object(dev, "_dev_38_source_evidence"), \
             patch.object(dev, "_dev_38_first_merge"), \
             patch.object(dev, "_dev_run_evidence", return_value=PROOF), \
             patch.object(dev, "_dev_linked_comment", return_value={"body": "record"}), \
             patch.object(dev, "_dev_parse_message", return_value=review), \
             patch.object(dev, "_dev_git", side_effect=git), \
             patch.dict(sys.modules, {"p38_native_proof": native}):
            return dev._dev_close_evidence(None, args)

    def test_close_preserves_history_and_is_idempotent(self):
        _, _, _, progress, closed = self.run_close()
        self.assertTrue(progress.startswith(row().progress + "; [x] merged " + MERGE))
        self.assertIn("branch deleted, worktree removed", closed)
        self.assertEqual(self.run_close(progress=progress)[3], progress)

    def test_wrong_platform_or_missing_cleanup_and_same_author_refuse(self):
        with self.assertRaisesRegex(ValueError, "wrong platform"):
            self.run_close(native_error=ValueError("wrong platform"))
        with self.assertRaisesRegex(ValueError, "confirm --branch-deleted"):
            self.run_close(deleted=False)
        with self.assertRaisesRegex(ValueError, "review evidence must be ACCEPT"):
            self.run_close(review_session="author-a")

    def test_dependency_requires_canonical_closed_record_and_native_proof(self):
        task = row()
        task.progress += "; [x] merged " + MERGE + "; READY-PROOF " + READY + "; proof " + PROOF + "; claims left: none"
        ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=38, release=17)
        ready = SimpleNamespace(run="run", from_session="author-a", body=f"READY-PROOF banodoco/astrid-runtime task/38/38-02 {HEAD} pass claims left: none")
        marker = f"<!-- otto:plan:38:task:38-02:merge:{MERGE} -->"
        closed = f"closed: proof {PROOF} (READY-PROOF {READY}), review {REVIEW}, tree matches, claims left: none, branch deleted, worktree removed"
        merged = SimpleNamespace(run="run", from_role="manager", body=f"MERGED 38-02 {MERGE}\nREADY-PROOF {READY}\n{closed}")
        ref = {"ref": "refs/heads/plan", "object": {"type": "commit", "sha": MERGE}}
        native = SimpleNamespace(verify_native_proof=lambda **kwargs: None)
        with patch.object(dev, "_dev_linked_comment", return_value={"body": "receipt"}), \
             patch.object(dev, "_dev_dependency_message", side_effect=[ready, merged] * 2), \
             patch.object(dev, "_dev_branch", return_value="plan"), \
             patch.object(dev, "_dev_comments", return_value=[{"body": marker}]), \
             patch.object(dev, "_dev_api", return_value=ref), \
             patch.object(dev, "_dev_dependency_ancestor", return_value=True), \
             patch.object(dev, "_dev_run_evidence", return_value=PROOF), \
             patch.object(dev, "_dev_38_main_holder", return_value="author-a"), \
             patch.object(dev, "_dev_38_main_progress", side_effect=[row().progress, task.progress]), \
             patch.object(dev, "_dev_38_source_evidence"), \
             patch.object(dev, "_dev_38_first_merge_remote"), \
             patch.object(dev, "_dev_38_review_remote", return_value=("native-inventory-commit: " + MERGE + "\nnative-inventory: source-reviewed complete macOS collection\nnative-node: tests/test_process_binding_provider.py::test_a" + SOURCES)), \
             patch.dict(sys.modules, {"p38_native_proof": native}):
            with self.assertRaisesRegex(ValueError, "close must first be recorded on main"):
                dev._dev_dependency_merge(ctx, task, {}, "run")
            dev._dev_dependency_merge(ctx, task, {}, "run")

    def test_macos_inventory_must_be_unique_and_bound_to_merge_sha(self):
        task = row()
        prefix = (f"native-inventory-commit: {MERGE}\n"
                  "native-inventory: source-reviewed complete macOS collection\n")
        node = "tests/test_role_custody_authority.py::test_case[before; identity=absent]"
        body = prefix + "native-node: " + node + SOURCES
        self.assertEqual(dev._dev_38_inventory_review(task, body, MERGE)["nodes"], [node])
        for bad in ("", body.replace(MERGE, HEAD), body + "\nnative-node: " + node,
                    body.replace("source-reviewed complete macOS collection", "claimed"),
                    body + "\nnative-inventory-commit: " + MERGE,
                    body + "\nnative-node:", body + "\nnative-source-sha256: broken",
                    body + "\nnative-inventory: bogus"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                dev._dev_38_inventory_review(task, bad, MERGE)

    def test_windows_review_must_explicitly_accept_one_exact_lifetime_node(self):
        task = SimpleNamespace(task_id="38-03")
        node = "tests/test_windows_process_binding.py::test_real_retained_handle_lifetime"
        line = f"retained-handle-lifetime: {node} - ACCEPT new retained-handle lifetime authority"
        self.assertEqual(dev._dev_38_retained_review(task, line), node)
        for body in ("", line + "\n" + line, f"retained-handle-lifetime: {node}"):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "one independent ACCEPT"):
                dev._dev_38_retained_review(task, body)

    def test_close_record_uses_compare_and_publish(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            initial = row().progress
            text = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                    "| --- | --- | --- | --- | --- | --- |\n"
                    f"| 38-02 outcome | S | 38-01 | scope | proof | {initial} |\n")
            target = root / "tasks.md"
            target.write_text(text, encoding="utf-8")
            task = row()
            task.line = 3
            ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=38, release=17,
                                  path=Path("."), tasks=text)
            desired = initial + "; [x] merged " + MERGE + "; READY-PROOF u; proof v; claims left: none"
            with patch.object(dev, "_dev_close_evidence", return_value=(ctx, task, {"number":2693}, desired, "closed")), \
                 patch.object(dev, "_dev_close_role", return_value="manager"), \
                 patch.object(dev, "_dev_post", return_value=None):
                effect, _ = dev._dev_task_close_effects(SimpleNamespace(root=root), SimpleNamespace(merge=MERGE, ready_proof=READY))
                target.write_text(text.replace("author-a", "author-b"), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "expected previous content"):
                    effect.apply()
                self.assertIn("holder: author-b", target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
