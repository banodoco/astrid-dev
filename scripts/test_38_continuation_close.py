"""Plan 38 continuation cards close through the generic task close; only their
history-preserving Progress record differs. Isolated from live GitHub."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import tempfile
import unittest

import otto_dev as dev

HEAD = "c" * 40
MERGE = "d" * 40
READY = "https://github.com/banodoco/astrid-dev/issues/2693#issuecomment-1"
PROOF = "https://github.com/banodoco/astrid-runtime/actions/runs/2"


def row(holder="author-a"):
    progress = dev._DEV_38_CONTINUATIONS["38-02"][3] + (f"; holder: {holder}" if holder else "")
    return SimpleNamespace(task_id="38-02", progress=progress)


def context():
    return SimpleNamespace(repository="banodoco/astrid-dev", number=38, release=17,
                           fields={"Status": "active"})


class ContinuationCloseTests(unittest.TestCase):
    def run_close(self, task):
        args = SimpleNamespace(card="38-02", ready_proof=READY, merge=MERGE, run=PROOF,
                               claims_left="Windows native run not proved", session=None)
        with patch.object(dev, "_dev_context", return_value=context()), \
             patch.object(dev, "_dev_task_row", return_value=task), \
             patch.object(dev, "_dev_merge_repository",
                          return_value=("banodoco/astrid-runtime", "release/17/plan-38")), \
             patch.object(dev, "_dev_remote_tip", side_effect=lambda repo, name: MERGE
                          if name == "release/17/plan-38" else None), \
             patch.object(dev, "_dev_issue_comment", return_value=({"body": f"READY-PROOF {HEAD}"}, READY)), \
             patch.object(dev, "_dev_dependency_ancestor", return_value=True), \
             patch.object(dev, "_dev_close_run", return_value=PROOF), \
             patch.object(dev, "_dev_close_session", return_value="manager-38"), \
             patch.object(dev, "_dev_board", return_value={"number": 2693}):
            return dev._dev_close_evidence(None, args)

    def test_close_preserves_history_without_native_proof_and_is_idempotent(self):
        _, _, _, progress, closed = self.run_close(row())
        self.assertTrue(progress.startswith(row().progress + "; [x] merged " + MERGE))
        self.assertIn("claims left: Windows native run not proved", progress)
        self.assertTrue(closed.endswith("branch deleted"), closed)
        self.assertEqual(self.run_close(SimpleNamespace(task_id="38-02", progress=progress))[3], progress)

    def test_unheld_continuation_cannot_record_a_close(self):
        with self.assertRaisesRegex(ValueError, "continuation has no holder"):
            self.run_close(row(holder=None))

    def test_dependency_reads_the_closed_continuation_without_native_proof(self):
        task = row()
        task.progress += f"; [x] merged {MERGE}; READY-PROOF {READY}; proof {PROOF}; claims left: none"
        ctx = context()
        marker = f"<!-- otto:plan:38:task:38-02:merge:{MERGE} -->"
        for closed in (f"closed: proof {PROOF} (READY-PROOF {READY}), review not recorded, tree matches, "
                       "claims left: none, branch deleted, worktree removed",
                       f"closed: proof {PROOF} (READY-PROOF {READY}), review not recorded, "
                       "claims left: none, branch deleted"):
            merged = SimpleNamespace(run="run", from_role="manager",
                                     body=f"MERGED 38-02 {MERGE}\nREADY-PROOF {READY}\n{closed}")
            with patch.object(dev, "_dev_comments", return_value=[{"body": marker}]), \
                 patch.object(dev, "_dev_dependency_message", return_value=merged), \
                 patch.object(dev, "_dev_merge_repository",
                              return_value=("banodoco/astrid-runtime", "release/17/plan-38")), \
                 patch.object(dev, "_dev_remote_tip", return_value=MERGE), \
                 patch.object(dev, "_dev_dependency_ancestor", return_value=True), \
                 patch.object(dev, "_dev_close_run", return_value=PROOF):
                dev._dev_dependency_merge(ctx, task, {}, "run")
                with patch.object(dev, "_dev_dependency_ancestor", return_value=False), \
                     self.assertRaisesRegex(ValueError, "not on the recorded plan branch"):
                    dev._dev_dependency_merge(ctx, task, {}, "run")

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
                 patch.object(dev, "_dev_post", return_value=None), \
                 patch.object(dev, "_dev_merged_post", return_value=None):
                effect, _ = dev._dev_task_close_effects(SimpleNamespace(root=root), SimpleNamespace(merge=MERGE, ready_proof=READY))
                target.write_text(text.replace("author-a", "author-b"), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "expected previous content"):
                    effect.apply()
                self.assertIn("holder: author-b", target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
