"""Offline coverage for the development release selector and Codex bootstrap."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ENV = Path(__file__).resolve().parents[1] / "env"
spec = importlib.util.spec_from_file_location("releases", ENV / "dev/releases.py")
cloud = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cloud)

HEADS = {
    "astrid-app": "a" * 40,
    "astrid-agent": "b" * 40,
    "astrid-runtime": "c" * 40,
    "VibeComfy": "d" * 40,
}
PINS = {"astrid-runtime": HEADS["astrid-runtime"], "VibeComfy": HEADS["VibeComfy"]}
DEV_SHA = "e" * 40
MIXED_STATES = {
    16: "active",
    17: "active",
    18: "paused",
    19: "final",
    20: "unopened or unrecognized",
    21: "paused",
}


class AstridCloudTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "releases"
        self.root.mkdir()

    def _make_current(self):
        old = self.root / "r7-older"
        old.mkdir()
        (old / "snapshot.json").write_text("{}\n")
        (self.root / "current").symlink_to(old.name)
        return old

    def _run(self, argv, states=None, fake_runner=None):
        self.out = io.StringIO()
        self.err = io.StringIO()
        self.branches = []
        self.checkouts = []
        catalog_states = dict(MIXED_STATES if states is None else states)

        def fake_resolve(repo, branch):
            self.branches.append(branch)
            return HEADS[repo]

        def fake_checkout(repo, branch, expected, folder):
            self.checkouts.append((repo, branch, expected))
            (folder / repo).mkdir(parents=True, exist_ok=True)

        patches = {
            "ROOT": self.root,
            "catalog": lambda: (DEV_SHA, catalog_states),
            "resolve": fake_resolve,
            "agent_pins": lambda *args: PINS,
            "checkout": fake_checkout,
        }
        if fake_runner is not None:
            patches["subprocess"] = mock.Mock(run=fake_runner)
        with (
            mock.patch.dict(cloud.__dict__, patches),
            mock.patch.object(sys, "argv", ["astrid-cloud", *argv]),
            contextlib.redirect_stdout(self.out),
            contextlib.redirect_stderr(self.err),
        ):
            cloud.main()

    def test_classify_mixed_release_pages(self):
        cases = [
            ("final", "**State:** final\n**Opened:** 2024-01-01\n"),
            ("paused", "**State:** active\n**Opened:** 2024-01-01\n**Paused:** yes\n"),
            ("active", "**State:** draft\n**Opened:** 2024-01-01\n"),
            ("active", "**State:** frozen\n**Opened:** 2024-01-01\n"),
            ("unopened or unrecognized", "**State:** draft\n"),
            ("unopened or unrecognized", "**State:** unknown\n**Opened:** 2024-01-01\n"),
        ]
        for expected, page in cases:
            with self.subTest(expected=expected, page=page):
                self.assertEqual(cloud.classify(page), expected)

    def test_active_resolution_skips_paused_final_and_unopened(self):
        self._run(["resolve", "--json"])
        data = json.loads(self.out.getvalue())
        self.assertEqual(data["release"], 17)
        self.assertEqual(data["branch"], "release/17/main")
        self.assertEqual(data["state"], "active")
        self.assertFalse(data["paused"])
        self.assertEqual(data["astrid_dev_main"], DEV_SHA)
        self.assertEqual(data["development_heads"], HEADS)
        self.assertEqual(data["agent_pins"], PINS)
        self.assertEqual(data["different_from_pin"], [])
        self.assertEqual(set(self.branches), {"release/17/main"})

    def test_no_eligible_active_release(self):
        states = {18: "paused", 19: "final", 20: "unopened or unrecognized"}
        with self.assertRaises(SystemExit) as caught:
            self._run(["resolve", "--json"], states)
        self.assertIn("No opened, unpaused release found", str(caught.exception))
        self.assertEqual(self.branches, [])

    def test_json_resolve_explicit_18_preserves_current(self):
        old = self._make_current()
        self._run(["resolve", "--release", "18", "--json"])
        data = json.loads(self.out.getvalue())
        self.assertEqual(data["release"], 18)
        self.assertEqual(data["branch"], "release/18/main")
        self.assertEqual(data["state"], "paused")
        self.assertTrue(data["paused"])
        current = self.root / "current"
        self.assertTrue(current.is_symlink())
        self.assertEqual(current.readlink(), Path(old.name))
        self.assertEqual(current.resolve(), old.resolve())
        self.assertEqual(self.checkouts, [])
        self.assertEqual(set(self.branches), {"release/18/main"})
        self.assertFalse(any(p.name.startswith("r18-") for p in self.root.iterdir()))

    def test_active_switch_selects_highest_active_and_links_current(self):
        self._run(["active"])
        current = self.root / "current"
        folder = current.resolve()
        self.assertTrue(folder.name.startswith("r17-"))
        self.assertEqual(current.readlink(), Path(folder.name))
        data = json.loads((folder / "snapshot.json").read_text())
        self.assertEqual(
            data,
            {
                "branch": "release/17/main",
                "state_at_selection": "active",
                "astrid-dev_main": DEV_SHA,
                "development_heads": HEADS,
                "agent_pins": PINS,
            },
        )
        self.assertCountEqual([repo for repo, _branch, _expected in self.checkouts], HEADS)
        for repo, branch, expected in self.checkouts:
            self.assertEqual((branch, expected), ("release/17/main", HEADS[repo]))

    def test_setup_failure_preserves_previous_symlink(self):
        old = self._make_current()

        failing_runner = mock.Mock(side_effect=subprocess.CalledProcessError(3, "setup-source.sh"))
        with self.assertRaises(subprocess.CalledProcessError):
            self._run(["18", "--setup"], fake_runner=failing_runner)
        current = self.root / "current"
        self.assertEqual(current.readlink(), Path(old.name))
        self.assertEqual(current.resolve(), old.resolve())
        failing_runner.assert_called_once()
        call_args, call_kwargs = failing_runner.call_args
        command = call_args[0]
        self.assertTrue(call_kwargs.get("check"))
        self.assertTrue(str(command[1]).endswith("setup-source.sh"))
        self.assertTrue(Path(command[2]).name.startswith("r18-"))
        self.assertCountEqual([repo for repo, _branch, _expected in self.checkouts], HEADS)

    def test_invalid_input_rejected_by_argparse(self):
        bad_argv = [
            ["resolve", "--release", "0", "--json"],
            ["resolve", "--release", "abc", "--json"],
            ["resolve", "--release", "01", "--json"],
            ["resolve", "--release", "18", "--setup"],
            ["active", "--json"],
            ["18", "--release", "18"],
            ["bogus"],
        ]
        for argv in bad_argv:
            with self.subTest(argv=argv):
                with self.assertRaises(SystemExit) as caught:
                    self._run(argv)
                self.assertEqual(caught.exception.code, 2)
                self.assertEqual(self.branches, [])

    def test_branch_mismatch_preserves_existing_checkout(self):
        folder = self.root / "r18-check"
        repo_dir = folder / "astrid-app"
        repo_dir.mkdir(parents=True)
        (repo_dir / "keep.txt").write_text("keep\n")
        expected = HEADS["astrid-app"]

        def fake_git(*args):
            if "get-url" in args:
                return cloud.url("astrid-app")
            if args[-2:] == ("rev-parse", "HEAD"):
                return expected
            if args[-2:] == ("branch", "--show-current"):
                return "release/999/main"
            raise AssertionError(f"unexpected git args: {args!r}")

        with (
            mock.patch.dict(cloud.__dict__, {"git": fake_git}),
            self.assertRaises(SystemExit) as caught,
        ):
            cloud.checkout("astrid-app", "release/18/main", expected, folder)
        self.assertIn("branch, remote or commit changed", str(caught.exception))
        self.assertEqual((repo_dir / "keep.txt").read_text(), "keep\n")

    def test_interrupted_clone_does_not_block_retry(self):
        def fail_clone(*args):
            Path(args[-1]).mkdir()
            raise subprocess.CalledProcessError(1, "git clone")

        with (
            mock.patch.object(cloud, "git", fail_clone),
            self.assertRaises(subprocess.CalledProcessError),
        ):
            cloud.checkout("astrid-agent", "release/17/main", HEADS["astrid-agent"], self.root)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_refusing_to_clobber_foreign_current(self):
        foreign = self.root / "current"
        foreign.write_text("mine\n")
        with self.assertRaises(SystemExit) as caught:
            self._run(["18"])
        self.assertIn("is not a symlink. Refusing to replace it", str(caught.exception))
        self.assertTrue(foreign.is_file())
        self.assertFalse(foreign.is_symlink())
        self.assertEqual(foreign.read_text(), "mine\n")
        self.assertEqual(self.checkouts, [])

    def test_bootstrap_preserves_existing_command_and_records_failure(self):
        home = self.root / "home"
        command = home / ".local/bin/astrid-cloud"
        command.parent.mkdir(parents=True)
        command.write_text("custom")
        installer = self.root / "astrid-dev/env/codex/install.sh"
        installer.parent.mkdir(parents=True)
        shutil.copyfile(ENV / "codex/install.sh", installer)
        result = subprocess.run(
            ["bash", installer],
            env={"PATH": os.environ["PATH"], "HOME": str(home), "ASTRID_WORKSPACE": str(self.root)},
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Existing unrelated", result.stderr)
        self.assertEqual(command.read_text(), "custom")
        receipt = (self.root / ".astrid-cloud-setup").read_text()
        self.assertTrue(receipt.startswith("failed "))
        self.assertIn("stage=bootstrap", receipt)


if __name__ == "__main__":
    unittest.main()
