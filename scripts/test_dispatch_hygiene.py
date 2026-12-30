"""Offline fixture tests for dry-run retired-attempt inspection."""
from dataclasses import replace
import os
from pathlib import Path
import tempfile
import time
import unittest

import dispatch_hygiene as hygiene


class PruneInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.name = "worker-prompt-123"
        self.path = self.root / self.name
        self.path.mkdir()
        (self.path / "start.txt").write_text("abc")
        self.evidence = hygiene.Evidence(
            attempt="attempt-1", owner="controller-1", artifact=self.name,
            reference="retirement-record-1", state="retired", retained=False,
            shared=False, ownership_verified=True)
        # ctime cannot be backdated; a later inspection clock makes both ages old.
        self.now = time.time() + hygiene.MIN_AGE_SECONDS + 30

    def inspect(self, **overrides):
        args = dict(root=self.root, name=self.name, kind="prompt",
                    evidence=self.evidence, attempt="attempt-1",
                    owner="controller-1", uid=os.getuid(), now=self.now)
        args.update(overrides)
        return hygiene.inspect_prune(**args)

    def test_prune_reports_one_scoped_snapshot_without_mutation(self):
        result = self.inspect()
        self.assertTrue(result.eligible, result.reason)
        self.assertEqual((result.bytes, result.entries), (3, 2))
        self.assertEqual((self.path / "start.txt").read_text(), "abc")
        self.assertIn("no deletion authority", result.reason)

    def test_prune_live_retained_unknown_shared_or_mismatched_refused(self):
        for changes in (dict(state="running"), dict(state="unknown"),
                        dict(retained=True), dict(retained=None),
                        dict(shared=True), dict(shared=None),
                        dict(ownership_verified=False), dict(reference=""),
                        dict(attempt="other"), dict(owner="other"),
                        dict(artifact="other")):
            with self.subTest(changes=changes):
                self.assertFalse(self.inspect(evidence=replace(self.evidence, **changes)).eligible)
        self.assertFalse(self.inspect(evidence=None).eligible)
        self.assertFalse(self.inspect(attempt="other").eligible)
        self.assertFalse(self.inspect(owner="other").eligible)

    def test_prune_rejects_bad_names_roots_and_kinds(self):
        for name in ("", ".", "..", "../worker-prompt-123", "worker-prompt-a/b",
                     "worker-prompt-..\\x"):
            with self.subTest(name=name):
                self.assertFalse(self.inspect(name=name,
                    evidence=replace(self.evidence, artifact=name)).eligible)
        self.assertFalse(self.inspect(root=Path("relative")).eligible)
        self.assertFalse(self.inspect(kind="unknown").eligible)
        self.assertFalse(self.inspect(kind="env").eligible)
        self.assertFalse(self.inspect(uid=os.getuid() + 1).eligible)

    def test_prune_rejects_symlink_in_target_child_or_ancestor(self):
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "sentinel").write_text("keep")
        (self.path / "link").symlink_to(outside, target_is_directory=True)
        self.assertFalse(self.inspect().eligible)
        (self.path / "link").unlink()
        alias = self.root / "worker-prompt-link"
        alias.symlink_to(self.path, target_is_directory=True)
        self.assertFalse(self.inspect(name=alias.name,
            evidence=replace(self.evidence, artifact=alias.name)).eligible)
        linked_root = self.root / "linked"
        linked_root.symlink_to(self.root, target_is_directory=True)
        self.assertFalse(self.inspect(root=linked_root).eligible)
        self.assertEqual((outside / "sentinel").read_text(), "keep")

    def test_prune_rejects_exclusions_hardlinks_and_special_files(self):
        excluded = self.path / ".git"
        excluded.mkdir()
        self.assertFalse(self.inspect().eligible)
        excluded.rmdir()
        os.link(self.path / "start.txt", self.path / "duplicate")
        self.assertFalse(self.inspect().eligible)
        (self.path / "duplicate").unlink()
        os.mkfifo(self.path / "pipe")
        self.assertFalse(self.inspect().eligible)

    def test_prune_age_and_resource_bounds(self):
        self.assertFalse(self.inspect(now=time.time()).eligible)
        self.assertFalse(self.inspect(now=float("nan")).eligible)
        self.assertFalse(self.inspect(min_age_seconds=0).eligible)
        self.assertFalse(self.inspect(max_bytes=2).eligible)
        self.assertFalse(self.inspect(max_bytes=hygiene.MAX_BYTES + 1).eligible)
        self.assertFalse(self.inspect(max_entries=1).eligible)
        self.assertFalse(self.inspect(max_entries=0).eligible)
        self.assertTrue(self.inspect(max_bytes=3, max_entries=2).eligible)

    def test_prune_each_entry_must_be_old(self):
        # The target can appear old while a child remains too recent.
        child = self.path / "recent"
        child.write_text("x")
        old = self.now - hygiene.MIN_AGE_SECONDS - 1
        os.utime(self.path, (old, old))
        os.utime(child, (self.now, self.now))
        self.assertFalse(self.inspect().eligible)

    def test_prune_env_and_home_shapes_require_individual_evidence(self):
        env = self.root / "attempt.env"
        env.write_text("private")
        env_evidence = replace(self.evidence, artifact=env.name)
        result = self.inspect(name=env.name, kind="env", evidence=env_evidence)
        self.assertTrue(result.eligible, result.reason)
        home = self.root / "worker-home-abc"
        home.mkdir()
        result = self.inspect(name=home.name, kind="home",
                              evidence=replace(self.evidence, artifact=home.name))
        self.assertTrue(result.eligible, result.reason)
        self.assertFalse(self.inspect(name=home.name, kind="home").eligible)
        self.assertEqual(env.read_text(), "private")


if __name__ == "__main__":
    unittest.main()
