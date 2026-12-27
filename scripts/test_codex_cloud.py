"""Offline coverage for the development release selector and setup profiles."""

import contextlib
import fcntl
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

    def _run(self, argv, states=None, fake_runner=None, pins=None):
        self.out = io.StringIO()
        self.err = io.StringIO()
        self.branches = []
        self.checkouts = []
        self.checkout_pins = {}
        catalog_states = dict(MIXED_STATES if states is None else states)
        resolved_pins = dict(PINS if pins is None else pins)

        def fake_resolve(repo, branch):
            self.branches.append(branch)
            return HEADS[repo]

        def fake_checkout(repo, branch, expected, folder, pin=None):
            self.checkouts.append((repo, branch, expected))
            self.checkout_pins[repo] = pin
            (folder / repo).mkdir(parents=True, exist_ok=True)

        patches = {
            "ROOT": self.root,
            "catalog": lambda: (DEV_SHA, catalog_states),
            "resolve": fake_resolve,
            "agent_pins": lambda *args: dict(resolved_pins),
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
                "plan": None,
                "repository_branches": dict.fromkeys(HEADS, "release/17/main"),
                "state_at_selection": "active",
                "astrid-dev_main": DEV_SHA,
                "development_heads": HEADS,
                "agent_pins": PINS,
                "lock_pins": {},
            },
        )
        self.assertCountEqual([repo for repo, _branch, _expected in self.checkouts], HEADS)
        for repo, branch, expected in self.checkouts:
            self.assertEqual((branch, expected), ("release/17/main", HEADS[repo]))
            self.assertIsNone(self.checkout_pins[repo])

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

    def test_plan_resolve_repository_branches(self):
        branches = {
            "astrid-app": "release/17/main",
            "astrid-agent": "release/17/plan-63",
            "astrid-runtime": "release/17/main",
            "VibeComfy": "release/17/main",
        }
        with mock.patch.object(
            cloud, "plan_branches", return_value={"astrid-agent": "release/17/plan-63"}
        ) as plan_branches:
            self._run(["resolve", "--release", "17", "--plan", "63", "--json"])
        plan_branches.assert_called_once()
        data = json.loads(self.out.getvalue())
        self.assertEqual(data["repository_branches"], branches)
        self.assertEqual(data["development_heads"], HEADS)
        self.assertEqual(set(self.branches), set(branches.values()))

    def test_plan_switch_uses_repository_branches(self):
        branches = {
            "astrid-app": "release/17/main",
            "astrid-agent": "release/17/plan-63",
            "astrid-runtime": "release/17/main",
            "VibeComfy": "release/17/main",
        }
        with mock.patch.object(
            cloud, "plan_branches", return_value={"astrid-agent": "release/17/plan-63"}
        ):
            self._run(["17", "--plan", "63"])
        folder = (self.root / "current").resolve()
        self.assertTrue(folder.name.startswith("r17-"))
        data = json.loads((folder / "snapshot.json").read_text())
        self.assertEqual(data["repository_branches"], branches)
        self.assertCountEqual([repo for repo, _branch, _expected in self.checkouts], HEADS)
        for repo, branch, expected in self.checkouts:
            self.assertEqual((branch, expected), (branches[repo], HEADS[repo]))

    def test_branch_override_changes_key_for_same_sha(self):
        self._run(["17"])
        original = (self.root / "current").resolve()
        plain = json.loads((original / "snapshot.json").read_text())
        self._run(["17", "--branch", "astrid-app=topic", "--branch", "astrid-agent=topic"])
        data = json.loads(((self.root / "current").resolve() / "snapshot.json").read_text())
        self.assertNotEqual(original, (self.root / "current").resolve())
        self.assertEqual(data["development_heads"], plain["development_heads"])
        self.assertEqual(
            {
                repo
                for repo in HEADS
                if data["repository_branches"][repo] != plain["repository_branches"][repo]
            },
            {"astrid-app", "astrid-agent"},
        )
        self.assertEqual(data["repository_branches"]["astrid-app"], "topic")

    def test_wrong_expect_rejected_without_moving_current(self):
        old = self._make_current()
        wrong = "f" * 40
        with self.assertRaises(SystemExit):
            self._run(["17", "--expect", f"astrid-app={wrong}"])
        current = self.root / "current"
        self.assertEqual(current.readlink(), Path(old.name))
        self.assertEqual(current.resolve(), old.resolve())

    def test_plan_table_respects_padded_number_and_dev_branch(self):
        page = """# Release 17
## Included plans
- [Plan 09](../plans/09-example/plan.md) — example

## Branches
| Repository | Branch | Role | Cut at | State |
| --- | --- | --- | --- | --- |
| astrid-agent | `release/17/plan-09` | plan 09 | not yet cut | open |
| astrid-dev | `release/17/plan-09` | plan 09 | not yet cut | open |
| astrid-runtime | `release/17/plan-90` | plan 90 | not yet cut | open |
"""
        with mock.patch.object(cloud, "git", return_value=page):
            self.assertEqual(
                cloud.plan_branches(DEV_SHA, 17, 9),
                {"astrid-dev": "release/17/plan-09", "astrid-agent": "release/17/plan-09"},
            )
        for bad in (
            page.replace("| open |", "| merged |"),
            page.replace("/17/", "/18/"),
            page.replace("[Plan 09]", "[Plan 90]"),
            page + page.splitlines()[7],
        ):
            with mock.patch.object(cloud, "git", return_value=bad), self.assertRaises(SystemExit):
                cloud.plan_branches(DEV_SHA, 17, 9)

    def test_wrong_release_and_ambiguous_targets_are_refused(self):
        for args in (
            ["active", "--plan", "63"],
            ["17", "--plan", "63", "--branch", "astrid-dev=topic"],
            ["17", "--branch", "astrid-app=release/18/main"],
            ["17", "--branch", "astrid-app=a", "--branch", "astrid-app=b"],
            ["17", "--branch", "../other=topic"],
        ):
            with self.subTest(args=args), self.assertRaises(SystemExit):
                self._run(args)
            self.assertFalse(self.checkouts)

    def test_missing_remote_branch_cannot_fall_back(self):
        with (
            mock.patch.object(cloud, "git", return_value=""),
            self.assertRaisesRegex(SystemExit, "Missing remote branch"),
        ):
            cloud.resolve("astrid-agent", "topic")

    def test_status_detects_wrong_branch_at_same_commit(self):
        self._run(["17"])
        folder = (self.root / "current").resolve()

        def fake_git(*args):
            repo = args[1].name
            if "branch" in args:
                return "topic" if repo == "astrid-agent" else "release/17/main"
            if "rev-parse" in args:
                return HEADS[repo]
            if "status" in args:
                return ""
            return cloud.url(repo)

        with (
            mock.patch.object(cloud, "git", fake_git),
            contextlib.redirect_stdout(self.out),
            self.assertRaisesRegex(SystemExit, "astrid-agent"),
        ):
            cloud.local_status(folder)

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

    def test_profile_previews_have_no_side_effects(self):
        for profile, tools, skill_root, receipt in (
            ("linux", "none", ".agents", "linux"),
            ("claude", "claude omp muse", ".claude", "claude"),
            ("codex", "codex omp muse", ".agents", "cloud"),
        ):
            with self.subTest(profile=profile):
                workspace = self.root / profile
                installer = workspace / "astrid-dev/env/install.sh"
                shutil.copytree(ENV, installer.parent)
                home = workspace / "home"
                result = subprocess.run(
                    ["bash", installer, "--profile", profile, "--dry-run", "17", "--plan", "63"],
                    env={"PATH": os.environ["PATH"], "HOME": str(home)},
                    capture_output=True,
                    check=True,
                    text=True,
                )
                self.assertIn(f"Tools {tools}\n", result.stdout)
                self.assertIn(f"Skills {home}/{skill_root}/skills", result.stdout)
                self.assertIn(f"Receipt {workspace}/.astrid-{receipt}-setup", result.stdout)
                self.assertIn("env/dev-setup.sh 17 --plan 63", result.stdout)
                self.assertEqual(list(workspace.iterdir()), [workspace / "astrid-dev"])

    def test_profile_rejects_unknown_host_before_installation(self):
        result = subprocess.run(
            ["bash", ENV / "install.sh", "--profile", "unknown", "--dry-run"],
            env={"PATH": os.environ["PATH"], "HOME": str(self.root)},
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown profile", result.stderr)

    # `python3 -m venv` needs the distribution's python3-venv package, which a
    # fresh Ubuntu 24.04 image does not install, so it exits 1. These stand-ins
    # reproduce that host: a python3 whose `venv` fails and a uv that writes the
    # environment the way the real one does.
    UBUNTU_PYTHON3 = "#!/bin/sh\nexit 1\n"
    DISTRO_PYTHON3 = (
        "#!/bin/sh\n"
        'if [ "$1" = -m ] && [ "$2" = venv ]; then\n'
        "  for dir; do :; done\n"
        '  mkdir -p "$dir/bin"\n'
        '  : > "$dir/bin/python3"\n'
        "fi\n"
    )
    FAKE_UV = (
        "#!/bin/sh\n"
        "for dir; do :; done\n"
        'mkdir -p "$dir/bin"\n'
        'printf "#!/bin/sh\\nexit 0\\n" > "$dir/bin/python3"\n'
        'chmod +x "$dir/bin/python3"\n'
        ': > "$dir/bin/activate"\n'
    )

    def _setup_venv(self, tools, target):
        bin = self.root / "bin"
        bin.mkdir(exist_ok=True)
        for name, body in tools.items():
            (bin / name).write_text(body)
            (bin / name).chmod(0o755)
        helper = ENV / "dev/venv.sh"
        script = f'source "{helper}"\nensure_python_venv "{target}"\n'
        return subprocess.run(
            ["bash", "-c", script],
            env={"PATH": f"{bin}:/usr/bin:/bin", "HOME": str(self.root)},
            capture_output=True,
            text=True,
        )

    def test_venv_setup_survives_a_host_without_python3_venv(self):
        """A fresh Ubuntu 24.04 host has no python3-venv, so `python3 -m venv`
        exits 1; setup must still build the environment, using uv."""
        target = self.root / "otto-pinned"
        result = self._setup_venv({"python3": self.UBUNTU_PYTHON3, "uv": self.FAKE_UV}, target)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "bin/python3").is_file())
        self.assertTrue((target / "bin/activate").is_file())

    def test_venv_setup_falls_back_to_the_distribution_python(self):
        """A host with no uv and a usable python3-venv still builds the venv."""
        target = self.root / "otto-pinned"
        result = self._setup_venv({"python3": self.DISTRO_PYTHON3}, target)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((target / "bin/python3").is_file())

    def test_venv_setup_reports_a_host_it_cannot_use(self):
        """With neither uv nor python3-venv the failure names the fix."""
        target = self.root / "otto-pinned"
        result = self._setup_venv({"python3": self.UBUNTU_PYTHON3}, target)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("python3-venv", result.stderr)

    def test_installed_cli_uses_saved_physical_path(self):
        selected = self._make_current()
        base = self.root / "installed"
        base.mkdir()
        (base / "workspace").write_text(str(self.root.parent))
        (base / "releases").write_text(str(self.root))
        shutil.copyfile(ENV / "dev/astrid-env", base / "astrid-env")
        result = subprocess.run(
            ["bash", base / "astrid-env", "path"],
            env={"PATH": os.environ["PATH"]},
            capture_output=True,
            check=True,
            text=True,
        )
        self.assertEqual(Path(result.stdout.strip()), selected.resolve())

    def _hook_fixture(self):
        checkout = self.root / "astrid-dev"
        shutil.copytree(ENV, checkout / "env")
        self.hook = checkout / "env/codex/install.sh"
        self.home = self.root / "home"
        self.home.mkdir()
        self.history = self.root / ".astrid-cloud-hook.history"
        self.receipt = self.root / ".astrid-cloud-setup"
        self.hook_env = {"PATH": os.environ["PATH"], "HOME": str(self.home)}
        subprocess.run(["git", "init", "-q", checkout], check=True)
        subprocess.run(
            ["git", "-C", checkout, "-c", "user.name=Test", "-c", "user.email=test@example.com",
             "commit", "-qm", "fixture", "--allow-empty"], check=True,
        )
        self.revision = subprocess.check_output(
            ["git", "-C", checkout, "rev-parse", "HEAD"], text=True
        ).strip()

    def _hook_run(self, *args):
        return subprocess.run(
            ["bash", self.hook, *args], env=self.hook_env, capture_output=True, text=True,
        )

    def test_modal_catalog_is_complete_private_and_repeatable(self):
        self._hook_fixture()
        target = self.root / "modal-omp/models.yml"
        command = [sys.executable, self.hook.with_name("modal_catalog.py"), self.root]
        self.assertEqual(self._hook_run("--dry-run").returncode, 0)
        self.assertFalse(target.exists())
        subprocess.run(command, env=self.hook_env, check=True)
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        data = json.loads(target.read_text())
        providers = data["providers"]
        self.assertEqual({key: [m["id"] for m in val["models"]] for key, val in providers.items()}, {
            "modal": ["zai-org/GLM-5.4"],
            "modal-kimi": ["moonshotai/Kimi-K3.1-Pro"],
            "modal-deepseek-nf": ["deepseek-ai/DeepSeek-V4.1-1216"],
            "modal-qwen4": ["Qwen/Qwen4-35B-A3B"],
        })
        for entry in providers.values():
            self.assertEqual(entry["apiKey"], "MODAL_PROXY_TOKEN")
            self.assertTrue(entry["baseUrl"].endswith(".modal.direct/v1"))
        providers["other"] = {"models": []}
        old = json.loads(json.dumps(data))
        old["providers"]["modal-qwen-vl"] = {"models": [{"id": "Qwen/Qwen3.8-Max-VL-Thinking"}]}
        old["providers"]["modal-qwen4"]["baseUrl"] = "https://old.invalid"
        target.write_text(json.dumps(old))
        self.hook_env["MODAL_PROXY_TOKEN"] = "test-value-only"
        for _ in range(2):
            subprocess.run(command, env=self.hook_env, check=True)
            self.assertEqual(json.loads(target.read_text()), data)
        self.assertNotIn("test-value-only", target.read_text())

    def test_managed_omp_refreshes_restored_cloud_catalog_and_respects_isolation(self):
        self._hook_fixture()
        share = self.home / ".local/share/astrid-env"
        codex = share / "codex"
        codex.mkdir(parents=True)
        for name in ("modal_catalog.py", "modal-models.json"):
            shutil.copyfile(ENV / "codex" / name, codex / name)
        (codex / "workspace").write_text(str(self.root) + "\n")
        bun = share / "tools/omp/node_modules/@oven/bun-linux-x64/bin/bun"
        bun.parent.mkdir(parents=True)
        bun.write_text('#!/bin/bash\necho "${PI_CODING_AGENT_DIR:-unset}"\n')
        bun.chmod(0o755)
        launcher = self.home / ".local/bin/omp"
        launcher.parent.mkdir(parents=True)
        launcher.write_text(
            '#!/usr/bin/env bash\n'
            'root="$(dirname -- "$(readlink -f -- "$0")")/../share/astrid-env/tools/omp/node_modules"\n'
            'exec "$root/@oven/bun-linux-x64/bin/bun" "$root/.bin/omp" "$@"\n'
        )
        launcher.chmod(0o755)
        command = ["bash", ENV / "dev/install-tools.sh", "omp"]
        subprocess.run(command, env=self.hook_env, check=True, capture_output=True)
        target = self.root / "modal-omp/models.yml"
        target.parent.mkdir()
        target.write_text(json.dumps({"providers": {"modal-qwen-vl": {
            "models": [{"id": "Qwen/Qwen3.8-Max-VL-Thinking"}]}}}))
        invocation = [launcher, "models", "modal-qwen4"]
        isolated = dict(self.hook_env, PI_CODING_AGENT_DIR="/isolated")
        self.assertEqual(subprocess.check_output(invocation, env=isolated, text=True).strip(), "/isolated")
        self.assertIn("modal-qwen-vl", json.loads(target.read_text())["providers"])
        for _ in range(2):
            self.assertEqual(subprocess.check_output(invocation, env=self.hook_env, text=True).strip(),
                             str(target.parent))
            self.assertEqual(json.loads(target.read_text()), json.loads((codex / "modal-models.json").read_text()))
            target.unlink()
        custom = "#!/bin/bash\necho custom\n"
        launcher.write_text(custom)
        subprocess.run(command, env=self.hook_env, check=True, capture_output=True)
        self.assertEqual(launcher.read_text(), custom)

    def test_cloud_hook_records_missing_installer_but_skips_previews(self):
        self._hook_fixture()
        for arg in ("--help", "--dry-run"):
            self.assertEqual(self._hook_run(arg).returncode, 0)
        self.assertFalse(self.history.exists())
        self.hook.parents[1].joinpath("install.sh").unlink()
        result = self._hook_run()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("event=entered", result.stderr)
        self.assertIn(f"event=finished exit={result.returncode} stage=hook", self.history.read_text())
        self.assertIn(f"revision={self.revision}", self.history.read_text())
        self.assertFalse(self.receipt.exists())

    def test_early_failure_does_not_replace_another_attempts_receipt(self):
        self._hook_fixture()
        self.receipt.write_text("running uid=123 stage=skills\n")
        self.hook_env["META_API_KEY"] = "private-value"
        # Block one history destination. The other should still record both runs.
        (self.home / self.history.name).mkdir()
        result = self._hook_run("invalid-private-argument")
        self.assertEqual(result.returncode, 2)
        self.assertIn("exit=2 stage=configuration", self.history.read_text())
        (self.home / ".local").touch()
        result = self._hook_run()
        self.assertNotEqual(result.returncode, 0)
        history = self.history.read_text()
        self.assertIn(f"exit={result.returncode} stage=directory", history)
        self.assertEqual(history.count("event=entered"), 2)
        self.assertNotIn("private", history)
        self.assertEqual(self.receipt.read_text(), "running uid=123 stage=skills\n")

    def test_lock_contention_leaves_live_receipt_untouched(self):
        self._hook_fixture()
        self.receipt.write_text("running uid=123 stage=product\n")
        lock = self.home / ".local/share/astrid-env/install.lock"
        lock.parent.mkdir(parents=True)
        with lock.open("w") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            result = self._hook_run()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("stage=lock", self.history.read_text())
        self.assertEqual(self.receipt.read_text(), "running uid=123 stage=product\n")

    def test_failed_install_then_recovery_preserves_attempts_and_forwards_selection(self):
        self._hook_fixture()
        install = self.hook.parents[1]
        # Exercise the real entrypoint, lock, receipt and command publication offline.
        for tool in ("python3", "uv", "ffmpeg", "chromium", "node", "npm"):
            (self.home / tool).symlink_to("/bin/true")
        self.hook_env["PATH"] = f"{self.home}:{os.environ['PATH']}"
        for script in ("dev/install-tools.sh", "dev/install-skills.sh", "dev/doctor.sh"):
            (install / script).write_text("exit 0\n")
        product = install / "dev-setup.sh"
        product.write_text("exit 42\n")
        selection = ("17", "--plan", "63")
        failed = self._hook_run(*selection)
        self.assertEqual(failed.returncode, 42, failed.stderr)
        self.assertIn("stage=product", self.receipt.read_text())
        self.assertIn("exit=42", self.receipt.read_text())
        before = self.history.read_text()
        self.assertIn("event=finished exit=42 stage=product", before)
        # The real Cloud hook must install every provider without any runtime variables.
        interpreter = self.home / "python3"
        interpreter.unlink()
        interpreter.symlink_to(sys.executable)
        product.write_text('[[ "$*" == "17 --plan 63" ]]\n')
        success = self._hook_run(*selection)
        self.assertEqual(success.returncode, 0, success.stderr)
        catalog = json.loads((self.root / "modal-omp/models.yml").read_text())
        self.assertEqual(set(catalog["providers"]), {"modal", "modal-kimi", "modal-deepseek-nf", "modal-qwen4"})
        history = self.history.read_text()
        self.assertNotIn(".modal.direct", history + success.stdout + success.stderr)
        self.assertEqual(history, (self.home / self.history.name).read_text())
        self.assertTrue(history.startswith(before))
        self.assertEqual(history.count("event=entered"), 2)
        self.assertEqual(history.count("event=finished"), 2)
        self.assertIn("event=finished exit=0 stage=verification", history)
        self.assertIn(f"ready uid={os.getuid()} ", self.receipt.read_text())
        self.assertIn("exit=0", self.receipt.read_text())
        self.assertIn(f"revision={self.revision}", self.receipt.read_text())
        self.assertEqual(len({line.split()[1] for line in history.splitlines()}), 2)
        self.assertTrue((self.home / ".local/bin/astrid-cloud").is_file())

    def test_bootstrap_preserves_existing_command_and_records_failure(self):
        home = self.root / "home"
        command = home / ".local/bin/astrid-cloud"
        command.parent.mkdir(parents=True)
        command.write_text("custom")
        installer = self.root / "astrid-dev/env/codex/install.sh"
        shutil.copytree(ENV, installer.parents[1])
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


# F5 (astrid-dev release-18): the development selector keeps the Runtime checkout
# coherent with the selected Agent's runtime.lock.json so the schema digest matches
# the pin, while an explicit ahead-of-Agent Runtime selection is preserved and
# reported rather than silently repinned. Both modes are covered, including a
# changed lock.
class LockPinSelectionTests(unittest.TestCase):
    def _heads(self):
        return dict(HEADS)

    def test_coherent_mode_follows_the_agent_lock_pin(self):
        heads = self._heads()
        pins = {"astrid-runtime": "9" * 40, "VibeComfy": HEADS["VibeComfy"]}
        got, pinned = cloud.lock_pin_selection({}, dict.fromkeys(HEADS, "release/18/main"), heads, pins)
        self.assertEqual(got["astrid-runtime"], "9" * 40)
        self.assertEqual(pinned, {"astrid-runtime": "9" * 40})
        self.assertEqual(got["astrid-agent"], HEADS["astrid-agent"])
        self.assertEqual(heads["astrid-runtime"], HEADS["astrid-runtime"])  # input untouched

    def test_a_matching_pin_is_not_reapplied(self):
        heads = self._heads()
        pins = {"astrid-runtime": HEADS["astrid-runtime"], "VibeComfy": HEADS["VibeComfy"]}
        got, pinned = cloud.lock_pin_selection({}, dict.fromkeys(HEADS, "release/18/main"), heads, pins)
        self.assertEqual(got, HEADS)
        self.assertEqual(pinned, {})

    def test_an_explicit_runtime_override_is_preserved(self):
        heads = self._heads()
        pins = {"astrid-runtime": "9" * 40, "VibeComfy": HEADS["VibeComfy"]}
        overrides = {"astrid-runtime": "integration"}
        got, pinned = cloud.lock_pin_selection(overrides, {"astrid-runtime": "integration"}, heads, pins)
        self.assertEqual(got, HEADS)
        self.assertEqual(pinned, {})

    def test_a_changed_lock_moves_the_followed_commit(self):
        heads = self._heads()
        first, _ = cloud.lock_pin_selection({}, {}, heads, {"astrid-runtime": "1" * 40})
        second, _ = cloud.lock_pin_selection({}, {}, heads, {"astrid-runtime": "2" * 40})
        self.assertEqual(first["astrid-runtime"], "1" * 40)
        self.assertEqual(second["astrid-runtime"], "2" * 40)


class RuntimeLockPinTests(AstridCloudTest):
    PIN = "f" * 40  # differs from HEADS["astrid-runtime"] ("c" * 40)

    def _pins(self, runtime=None):
        return {"astrid-runtime": self.PIN if runtime is None else runtime,
                "VibeComfy": HEADS["VibeComfy"]}

    def test_coherent_mode_checks_out_the_pin_and_reports_it(self):
        self._run(["18"], pins=self._pins())
        folder = (self.root / "current").resolve()
        data = json.loads((folder / "snapshot.json").read_text())
        self.assertEqual(data["development_heads"]["astrid-runtime"], self.PIN)
        self.assertEqual(data["lock_pins"], {"astrid-runtime": self.PIN})
        self.assertEqual(data["repository_branches"]["astrid-runtime"], "release/18/main")
        self.assertEqual(self.checkout_pins["astrid-runtime"], self.PIN)
        self.assertIsNone(self.checkout_pins["astrid-agent"])
        self.assertIn("runtime.lock.json", self.out.getvalue())

    def test_ahead_of_agent_mode_preserves_the_explicit_runtime_branch(self):
        self._run(["18", "--branch", "astrid-runtime=integration"], pins=self._pins())
        data = json.loads(((self.root / "current").resolve() / "snapshot.json").read_text())
        self.assertEqual(data["repository_branches"]["astrid-runtime"], "integration")
        self.assertEqual(data["development_heads"]["astrid-runtime"], HEADS["astrid-runtime"])
        self.assertEqual(data["lock_pins"], {})
        self.assertIsNone(self.checkout_pins["astrid-runtime"])
        self.assertIn("differs from the astrid-agent pin", self.err.getvalue())

    def test_a_changed_lock_moves_the_runtime_checkout(self):
        self._run(["18"], pins={"astrid-runtime": "1" * 40, "VibeComfy": HEADS["VibeComfy"]})
        first = json.loads(((self.root / "current").resolve() / "snapshot.json").read_text())
        self.assertEqual(first["development_heads"]["astrid-runtime"], "1" * 40)
        self._run(["18"], pins={"astrid-runtime": "2" * 40, "VibeComfy": HEADS["VibeComfy"]})
        second = json.loads(((self.root / "current").resolve() / "snapshot.json").read_text())
        self.assertEqual(second["development_heads"]["astrid-runtime"], "2" * 40)
        self.assertEqual(self.checkout_pins["astrid-runtime"], "2" * 40)

    def test_resolve_json_reports_the_lock_pin(self):
        self._run(["resolve", "--release", "18", "--json"], pins=self._pins())
        data = json.loads(self.out.getvalue())
        self.assertEqual(data["runtime_lock_pin"], self.PIN)
        self.assertEqual(data["lock_pins"], {"astrid-runtime": self.PIN})
        self.assertEqual(data["development_heads"]["astrid-runtime"], self.PIN)
        self.assertEqual(data["different_from_pin"], [])
        self.assertEqual(self.checkouts, [])

    def test_expect_accepts_development_heads_when_runtime_is_lock_pinned(self):
        # resolve --json reports the lock-pinned Runtime; --expect must accept exactly
        # those heads instead of comparing against the raw release branch tip.
        self._run(["resolve", "--release", "18", "--json"], pins=self._pins())
        heads = json.loads(self.out.getvalue())["development_heads"]
        self.assertEqual(heads["astrid-runtime"], self.PIN)
        self.assertNotEqual(heads["astrid-runtime"], HEADS["astrid-runtime"])
        argv = ["18"]
        for repo, sha in heads.items():
            argv += ["--expect", f"{repo}={sha}"]
        self._run(argv, pins=self._pins())
        data = json.loads(((self.root / "current").resolve() / "snapshot.json").read_text())
        self.assertEqual(data["development_heads"]["astrid-runtime"], self.PIN)
        self.assertEqual(self.checkout_pins["astrid-runtime"], self.PIN)

    def test_expect_rejects_raw_branch_head_when_runtime_is_lock_pinned(self):
        old = self._make_current()
        with self.assertRaises(SystemExit) as caught:
            self._run(
                ["18", "--expect", f"astrid-runtime={HEADS['astrid-runtime']}"],
                pins=self._pins(),
            )
        self.assertIn("expected", str(caught.exception))
        self.assertIn("Selection unchanged.", str(caught.exception))
        current = self.root / "current"
        self.assertEqual(current.readlink(), Path(old.name))
        self.assertEqual(current.resolve(), old.resolve())
        self.assertEqual(self.checkouts, [])

    def test_expect_accepts_explicit_runtime_override_branch_head(self):
        # Ahead-of-Agent mode keeps the explicit branch, so --expect also matches its
        # head rather than a pin the resolver never applied.
        self._run(
            [
                "18",
                "--branch",
                "astrid-runtime=integration",
                "--expect",
                f"astrid-runtime={HEADS['astrid-runtime']}",
            ],
            pins=self._pins(),
        )
        data = json.loads(((self.root / "current").resolve() / "snapshot.json").read_text())
        self.assertEqual(data["development_heads"]["astrid-runtime"], HEADS["astrid-runtime"])
        self.assertEqual(data["lock_pins"], {})
        self.assertIsNone(self.checkout_pins["astrid-runtime"])


if __name__ == "__main__":
    unittest.main()
