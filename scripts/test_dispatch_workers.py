"""Offline checks for dispatch workers, using local Git and stubbed CLIs."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from threading import Barrier
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import ember_runner as runner  # noqa: E402
import test_ember_runner as fixtures  # noqa: E402


class WorkerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        seed = fixtures.EmberRunnerTests()
        self.remote, base = seed._seed_remote(root)
        self.spec = seed._spec()
        self.trees = root / "worktrees"
        self.options = dict(root=SCRIPTS.parent, plan=self.spec.plan, card=self.spec.card,
                            holder="author", base_dir=base, worktree_dir=self.trees,
                            cache_dir=root / "cache", no_post=True, allowed_paths=("inputs.md",))
        self.branch = f"task/{self.spec.plan}/{self.spec.card}"
        self.real = subprocess.run
        self.git(base / "astrid-dev", "config", "user.name", "Author")
        self.git(base / "astrid-dev", "config", "user.email", "author@example.org")
        self.worker = mock.Mock()
        self.fail_push = False
        for patch in (
            mock.patch.dict(os.environ, {"META_API_KEY": "sentinel", "GH_TOKEN": "private"}),
            mock.patch.object(subprocess, "run", side_effect=self.invoke),
            mock.patch.object(runner, "prove_on_records_pr", return_value={"status": "READY-PROOF"}),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def invoke(self, cmd, **kwargs):
        if cmd[0] == "git":
            if self.fail_push and "push" in cmd:
                raise subprocess.CalledProcessError(1, cmd, stderr="private")
            return self.real(cmd, **kwargs)
        self.assertIn(cmd[0], ("muse", "codex"))
        return self.worker(cmd, **kwargs)

    def git(self, path, *args):
        return self.real(["git", "-C", str(path), *args], check=True,
                         capture_output=True, text=True).stdout.strip()

    def codex(self, **kwargs):
        return runner.run_card(**self.options, spec=replace(self.spec, route="X"),
                               provider="codex", model="gpt-6-astra", effort="high", **kwargs)

    def test_routes_fail_closed_before_checkout(self):
        for route, provider, model, effort in (
            ("S", "muse", runner.DEFAULT_MODEL, None), ("N", "muse", "other", None),
            ("N", "codex", "gpt-6-astra", "high"), ("T", "codex", "gpt-6-astra", "high"),
            ("X", "codex", "gpt-6-sol", "high"), ("S", "codex", "gpt-6-astra", None),
        ):
            with self.subTest(route=route, model=model), self.assertRaises(ValueError):
                runner.run_card(**self.options, spec=replace(self.spec, route=route),
                                provider=provider, model=model, effort=effort)
        self.worker.assert_not_called()
        self.assertFalse(self.trees.exists())

    def test_deepseek_flash_requires_n_card_preset_model_and_ledger(self):
        binding = {"ledger": str(self.trees.parent / "ledger.json"), "ceiling": 50}
        for route, kwargs in (
                ("X", dict(provider="deepseek-flash", model=runner.modal.MANAGED_DEEPSEEK_MODEL,
                           modal_binding=binding)),
                ("N", dict(provider="deepseek-flash", model="other-model", modal_binding=binding)),
                ("N", dict(provider="deepseek-flash", model=runner.modal.MANAGED_DEEPSEEK_MODEL))):
            with self.subTest(route=route, kwargs=kwargs), self.assertRaises(ValueError):
                runner.run_card(**self.options, spec=replace(self.spec, route=route), **kwargs)
        self.worker.assert_not_called()
        self.assertFalse(self.trees.exists())

    def test_deepseek_flash_missing_token_or_endpoint_fails_before_checkout(self):
        binding = {"ledger": str(self.trees.parent / "ledger.json"), "ceiling": 50}
        options = dict(self.options, spec=self.spec, provider="deepseek-flash",
                       model=runner.modal.MANAGED_DEEPSEEK_MODEL, modal_binding=binding)
        with mock.patch.dict(os.environ):
            os.environ.pop("MODAL_PROXY_TOKEN", None)
            with self.assertRaisesRegex(ValueError, "MODAL_PROXY_TOKEN must be set"):
                runner.run_card(**options)
        with mock.patch.dict(os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            with mock.patch.object(runner.modal, "default_base_url", return_value=None), self.assertRaisesRegex(
                    ValueError, "missing catalog endpoint"):
                runner.run_card(**options)
        self.worker.assert_not_called()
        self.assertFalse(self.trees.exists())
        self.assertFalse(Path(binding["ledger"]).exists())

    def test_deepseek_flash_reserves_the_ledger_before_the_start_acknowledgement(self):
        """A refused reserve acknowledges and posts nothing, so the holder stays unstarted; an
        admitted one is reserved before the acknowledgement and released if that fails."""
        ledger = self.trees.parent / "ledger.json"
        binding = dict(ledger=str(ledger), ceiling=25)
        options = dict(self.options, spec=self.spec, no_post=False, provider="deepseek-flash",
                       model=runner.modal.MANAGED_DEEPSEEK_MODEL, modal_binding=binding)
        commands = []

        def run(cmd, **kwargs):
            commands.append(cmd[0])
            return self.invoke(cmd, **kwargs)

        def totals():
            return runner.modal.ledger_totals(json.loads(ledger.read_text()))

        # An unreconciled charge refuses the reserve: no acknowledgement, no worker, no post.
        uncertain = runner.modal.reserve(ledger, 25.0, 10.0, "earlier")
        runner.modal.settle(ledger, uncertain, None, None, note="timeout")
        starts = []
        with mock.patch.dict(os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}), \
                mock.patch.object(subprocess, "run", side_effect=run):
            result = runner.run_card(**options, on_start=starts.append)
            self.assertEqual(result["status"], "BLOCKED")
            self.assertIn("ledger refused: uncertain charge", result["reason"])
            self.assertNotIn("post", result)
            self.assertEqual(totals(), dict(settled=0.0, reserved=10.0, uncertain=[uncertain]))
            # A reconciled ledger admits the reservation first. The acknowledgement finds it
            # reserved, and an acknowledgement that fails releases it: nothing was launched.
            runner.modal.reconcile(ledger, uncertain, 0.5, "billed")
            seen = []

            def start(sha):
                seen.append(totals()["reserved"])
                raise RuntimeError("acknowledgement failed")

            with self.assertRaisesRegex(RuntimeError, "acknowledgement failed"):
                runner.run_card(**options, on_start=start)
            self.assertEqual(seen, [10.0])
            self.assertEqual(totals(), dict(settled=0.5, reserved=0.0, uncertain=[]))
            # An acknowledged start then launches under that reservation.
            with mock.patch.object(runner.modal, "run_attempt", side_effect=RuntimeError("launch")) as launch:
                with self.assertRaisesRegex(RuntimeError, "launch"):
                    runner.run_card(**options, on_start=starts.append)
        self.assertEqual(len(starts), 1)
        reserved = [k for k, r in json.loads(ledger.read_text())["attempts"].items() if r["state"] == "reserved"]
        self.assertEqual(reserved, [launch.call_args.args[6]])
        self.assertEqual([c for c in commands if c != "git"], [])
        self.assertEqual(list(self.trees.iterdir()), [])

    def test_worker_keeps_host_network_configuration(self):
        with mock.patch.dict(os.environ, {"HTTPS_PROXY": "http://example.invalid", "no_proxy": "localhost"}):
            for provider in ("codex", "muse"):
                env = runner._worker_env(provider, self.trees)
                self.assertEqual(env["HTTPS_PROXY"], "http://example.invalid")
                self.assertEqual(env["no_proxy"], "localhost")
                self.assertNotIn("GH_TOKEN", env)
                self.assertNotIn("META_API_KEY", env)

    def test_managed_n_uses_ledger_and_rejects_an_unverified_model(self):
        expected = runner.modal.MANAGED_DEEPSEEK_MODEL
        result = runner.modal.RunResult(0, "OK", {}, 0.01, [expected], False)
        binding = dict(base_url="https://example.invalid", ledger="ledger", ceiling=25)
        def attempt():
            return runner._run_deepseek_flash(self.trees, "prompt", binding, 90, Path("events"),
                                              model=expected, attempt="receipt")
        with mock.patch.object(runner.modal, "run_attempt", return_value=result) as run:
            self.assertEqual(attempt(), (0, "OK"))
            self.assertEqual(run.call_args.args[3], expected)
            self.assertEqual((run.call_args.args[5], run.call_args.args[6]), (Path("ledger"), "receipt"))
            self.assertEqual(run.call_args.kwargs["route"], "deepseek-flash")
            for observed in ([], ["unversioned"], [expected, "fallback"]):
                run.return_value = replace(result, models=observed)
                with self.assertRaisesRegex(runner._WorkerBlocked, "mismatched"):
                    attempt()

    def test_managed_parent_brief_delegates_bounded_work_and_keeps_controller_commit(self):
        def author(prompt, worktree, deadline):
            text = prompt.read_text()
            self.assertIn(f"Delegate most separable work to {runner.modal.MANAGED_DEEPSEEK_MODEL}", text)
            self.assertIn("approved helper capacity and ledger reservations", text)
            self.assertIn("Leave edits uncommitted", text)
            self.assertIn("File hints for coordination and review (advisory): inputs.md", text)
            (worktree / "inputs.md").write_text("Supervised change")
            return "COMMIT inputs.md\nProof: test_check_docs.py\n"

        result = runner.run_card(**self.options, spec=replace(self.spec, route="S"),
                                 provider=runner.PARENT_PROVIDER, model="gcp-native/gemini-4-neon", effort="high",
                                 managed_profile="modal-v1", native_handoff=author)
        self.assertEqual(result["status"], "READY-PROOF")
        self.worker.assert_not_called()
        self.assertEqual(self.git(self.remote, "show", self.branch + ":inputs.md"), "Supervised change")

    def test_worker_home_is_fresh_and_empty_unless_cli_login(self):
        host = self.trees.parent / "host-home"
        (host / ".claude" / "skills" / "personal").mkdir(parents=True)
        with mock.patch.dict(os.environ, {"HOME": str(host), "XDG_CONFIG_HOME": str(host / ".config")}):
            os.environ.pop("CODEX_HOME", None)
            for provider in ("codex", "muse"):
                env = runner._worker_env(provider, self.trees)
                home = Path(env["HOME"])
                self.assertNotEqual(home, host)
                self.assertTrue(home.is_dir())
                self.assertEqual(list(home.iterdir()), [])
                self.assertTrue(env["XDG_CONFIG_HOME"].startswith(str(home)))
            self.assertEqual(runner._worker_env("codex", self.trees)["CODEX_HOME"], str(host / ".codex"))
            self.assertEqual(runner._worker_env("muse", self.trees, keep_host_home=True)["HOME"], str(host))

    def test_codex_launch_auth_failure_reports_action_without_provider_output(self):
        self.worker.return_value = subprocess.CompletedProcess(
            ["codex"], 1, stdout='{"message":"unexpected status 401 Unauthorized: private"}',
            stderr="sensitive details")
        result = self.codex()
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("HTTP 401", result["reason"])
        self.assertIn("verify worker sign-in", result["post"])
        self.assertNotIn("sensitive", str(result))
        self.assertNotIn("private", str(result))
        self.assertEqual(list(self.trees.iterdir()), [])
        self.assertEqual(self.git(self.remote, "branch", "--list", self.branch), "")

    def test_a_provider_400_from_the_worker_is_typed_without_publishing_its_text(self):
        """The class is the sanitized label the breaker acts on; the provider's words never leave the worker."""
        self.worker.return_value = subprocess.CompletedProcess(
            ["codex"], 1, stdout='{"message":"unexpected status 400: invalid_request_error private-prompt"}',
            stderr="sensitive details")
        result = self.codex()
        self.assertEqual((result["status"], result["error_class"]), ("BLOCKED", runner.PROVIDER_400))
        self.assertNotIn("private", str(result))
        self.assertNotIn("sensitive", str(result))
        self.worker.return_value = subprocess.CompletedProcess([], 1, stdout="", stderr="HTTP 400 Bad Request")
        result = runner.run_card(**self.options, spec=self.spec, provider="muse", model=runner.DEFAULT_MODEL)
        self.assertEqual(result["error_class"], runner.PROVIDER_400)

    def test_other_failures_carry_no_provider_class(self):
        self.worker.return_value = subprocess.CompletedProcess(["codex"], 1, stdout="{}", stderr="segfault")
        self.assertNotIn("error_class", self.codex())

    def test_a_github_400_from_the_runners_own_git_or_gh_call_is_never_a_provider_class(self):
        self.worker.return_value = subprocess.CompletedProcess(
            ["codex"], 0, stdout='{"type":"turn.completed"}')
        real = self.invoke

        def github_refuses(cmd, **kwargs):
            if cmd[0] == "git" and "fetch" in cmd:
                raise subprocess.CalledProcessError(
                    1, cmd, stderr="remote: HTTP 400 Bad Request invalid_request_error")
            return real(cmd, **kwargs)

        with mock.patch.object(subprocess, "run", side_effect=github_refuses):
            result = runner.run_card(
                **self.options, spec=replace(self.spec, route="X"), provider="codex", model="gpt-6-astra",
                effort="high")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("400", result["reason"])
        self.assertNotIn("error_class", result)

    def test_a_deepseek_provider_400_turn_is_typed_and_a_plain_exit_is_not(self):
        expected = runner.modal.MANAGED_DEEPSEEK_MODEL
        failed = runner.modal.RunResult(1, "", {}, 0.01, [expected], False,
                                        {"event": "turn_end", "stopReason": "error", "errorStatus": 400})
        binding = dict(base_url="https://example.invalid", ledger="ledger", ceiling=25)

        def attempt():
            return runner._run_deepseek_flash(self.trees, "prompt", binding, 90, Path("events"),
                                              model=expected, attempt="receipt")

        with mock.patch.object(runner.modal, "run_attempt", return_value=failed):
            with self.assertRaises(runner._WorkerBlocked) as raised:
                attempt()
        self.assertEqual(raised.exception.error_class, runner.PROVIDER_400)
        with mock.patch.object(runner.modal, "run_attempt", return_value=replace(
                failed, error={"event": "turn_end", "stopReason": "error", "errorStatus": 500})):
            self.assertEqual(attempt(), (1, ""))

    def test_a_provider_400_with_an_uncertain_charge_keeps_both_the_hold_and_the_class(self):
        """Usage is unknown after a refused request, so the charge is uncertain: that hold stays, and the
        route is quarantined all the same instead of spending another uncertain attempt on it."""
        import dispatch_breaker
        ledger = self.trees.parent / "ledger.json"
        binding = dict(ledger=str(ledger), ceiling=25)
        options = dict(self.options, spec=self.spec, provider="deepseek-flash",
                       model=runner.modal.MANAGED_DEEPSEEK_MODEL, modal_binding=binding)
        refused = runner.modal.RunResult(1, "", None, None, [], False,
                                         {"event": "turn_end", "stopReason": "error", "errorStatus": 400})
        reserved = []
        with mock.patch.dict(os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}), \
                mock.patch.object(runner.modal, "run_attempt", return_value=refused):
            result = runner.run_card(**options, on_start=lambda sha: None, on_reserve=reserved.append)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("charge uncertain; reconcile the Modal ledger", result["reason"])
        self.assertEqual(result["error_class"], runner.PROVIDER_400)
        self.assertEqual(len(reserved), 1)
        state = self.trees.parent / "state"
        dispatch_breaker.observe(state, "125/RS1.18", "deepseek-flash/model", result["status"], result["reason"],
                                 error_class=result.get("error_class"))
        with self.assertRaisesRegex(dispatch_breaker.Tripped, "quarantined"):
            dispatch_breaker.check(state, "126/OTHER", "deepseek-flash/model")

    def test_an_uncertain_charge_without_a_provider_400_carries_no_class(self):
        refused = runner.modal.RunResult(1, "", None, None, [], False,
                                         {"event": "turn_end", "stopReason": "error", "errorStatus": 500})
        binding = dict(base_url="https://example.invalid", ledger="ledger", ceiling=25)
        with mock.patch.object(runner.modal, "run_attempt", return_value=refused):
            with self.assertRaises(runner._WorkerBlocked) as raised:
                runner._run_deepseek_flash(self.trees, "prompt", binding, 90, Path("events"),
                                           model=runner.modal.MANAGED_DEEPSEEK_MODEL, attempt="receipt")
        self.assertIsNone(raised.exception.error_class)

    def test_native_disconnect_preserves_even_a_clean_workspace(self):
        result = self.codex(native_handoff=mock.Mock(side_effect=TimeoutError()))
        self.assertEqual(result["status"], "RECONCILE")
        self.assertTrue(Path(result["worktree"]).is_dir())
        self.worker.assert_not_called()
        self.assertEqual(self.git(self.remote, "branch", "--list", self.branch), "")

    def test_parent_route_relays_its_bound_author_and_fails_closed(self):
        parent = dict(provider=runner.PARENT_PROVIDER, model="example-parent-model", effort="max")
        for route, kwargs in (("N", dict(parent, native_handoff=mock.Mock())),
                              ("S", dict(parent)),
                              ("X", dict(parent, model="two words", native_handoff=mock.Mock())),
                              ("X", dict(parent, effort="", native_handoff=mock.Mock()))):
            with self.subTest(route=route, kwargs=kwargs), self.assertRaises(ValueError):
                runner.run_card(**self.options, spec=replace(self.spec, route=route), **kwargs)
        self.assertFalse(self.trees.exists())
        starts = []

        def author(prompt, worktree, deadline):
            text = prompt.read_text()
            self.assertIn("supervised native author", text)
            self.assertIn("Leave edits uncommitted", text)
            self.assertIn("COMMIT <repo-relative file>", text)
            (worktree / "inputs.md").write_text("Parent change")
            return "COMMIT inputs.md\nProof: test_check_docs.py\n"

        result = runner.run_card(**self.options, spec=replace(self.spec, route="S"), **parent,
                                 native_handoff=author, on_start=starts.append)
        self.assertEqual(result["status"], "READY-PROOF")
        self.worker.assert_not_called()
        self.assertEqual(self.git(self.remote, "show", self.branch + ":inputs.md"), "Parent change")
        self.assertEqual(starts, [self.git(self.remote, "rev-parse", self.branch + "~1")])

    def test_bound_codex_route_keeps_its_key_out_of_argv_and_commands(self):
        config = self.trees.parent / "codex-x.toml"
        config.write_text('model_provider = "example"\n[model_providers.example]\n'
                          'base_url = "http://127.0.0.1:9/v1"\nenv_key = "EXAMPLE_PROVIDER_KEY"\n')
        config.chmod(0o600)
        binding = dict(config=str(config), key_env="EXAMPLE_PROVIDER_KEY")
        options = dict(self.options, spec=replace(self.spec, route="X"), provider="codex",
                       model="example-x-model", effort="high", codex_binding=binding)
        homes = []

        def edit(cmd, cwd, env, input, **kwargs):
            self.assertEqual(env["EXAMPLE_PROVIDER_KEY"], "sentinel-value")
            self.assertNotIn("sentinel-value", " ".join(cmd))
            self.assertEqual(cmd[cmd.index("--model") + 1], "example-x-model")
            policy = next(c for c in cmd if c.startswith("shell_environment_policy.include_only="))
            self.assertNotIn("EXAMPLE_PROVIDER_KEY", policy)
            self.assertIn("shell_environment_policy.ignore_default_excludes=true", cmd)
            home = Path(env["CODEX_HOME"])
            homes.append(home)
            self.assertTrue(home.is_relative_to(env["HOME"]))
            self.assertEqual((home / "config.toml").read_text(), config.read_text())
            self.assertIn("the Codex author", input)
            self.assertNotIn("Codex Astra", input)
            (Path(cwd) / "inputs.md").write_text("Bound change")
            Path(cmd[cmd.index("--output-last-message") + 1]).write_text("COMMIT inputs.md\nProof: test_check_docs.py\n")
            return subprocess.CompletedProcess(cmd, 0, stdout='{"type":"turn.completed"}')

        self.worker.side_effect = edit
        with mock.patch.dict(os.environ, {"EXAMPLE_PROVIDER_KEY": ""}), self.assertRaises(ValueError):
            runner.run_card(**options)
        with mock.patch.dict(os.environ, {"EXAMPLE_PROVIDER_KEY": "sentinel-value"}):
            for bad in (dict(options, model="gpt-6-sol two"), dict(options, native_handoff=mock.Mock()),
                        dict(options, spec=replace(self.spec, route="N"))):
                with self.assertRaises(ValueError):
                    runner.run_card(**bad)
            result = runner.run_card(**options)
        self.assertEqual(result["status"], "READY-PROOF")
        self.assertNotIn("sentinel-value", str(result))
        self.assertFalse(homes[0].exists())
        self.assertEqual(self.git(self.remote, "show", self.branch + ":inputs.md"), "Bound change")

    def test_codex_sandbox_request_ack_push_and_resume(self):
        starts = []

        def edit(cmd, cwd, env, input, **kwargs):
            self.assertTrue(starts)
            self.assertEqual(cmd[:3], ["codex", "exec", "--json"])
            self.assertEqual(cmd[cmd.index("--sandbox") + 1], "workspace-write")
            self.assertIn("gpt-6-astra", cmd)
            self.assertIn('model_reasoning_effort="high"', cmd)
            self.assertNotIn("META_API_KEY", env)
            self.assertNotIn("GH_TOKEN", env)
            self.assertIn("Codex Astra", input)
            self.assertIn(starts[-1], input)
            (Path(cwd) / "inputs.md").write_text(f"Change {len(starts)}")
            response = Path(cmd[cmd.index("--output-last-message") + 1])
            response.write_text("COMMIT inputs.md\nProof: test_check_docs.py\n")
            return subprocess.CompletedProcess(cmd, 0, stdout='{"type":"turn.completed"}')

        self.worker.side_effect = edit
        for _ in range(2):
            self.assertEqual(self.codex(on_start=starts.append, muse_cli_login=True)["status"], "READY-PROOF")
            self.assertEqual(list(self.trees.iterdir()), [])
        self.assertEqual(starts[1], self.git(self.remote, "rev-parse", self.branch + "~1"))
        self.assertEqual(self.git(self.remote, "show", self.branch + ":inputs.md"), "Change 2")

    def test_parallel_workers_share_stale_base_and_clean_independent_worktrees(self):
        tip = self.git(self.remote, "rev-parse", self.spec.plan_branch)
        self.git(self.remote, "update-ref", "refs/heads/main", tip)
        cards = [f"RS-{i}" for i in range(4)]
        start = Barrier(len(cards), timeout=10)
        editing = Barrier(len(cards), timeout=10)

        def edit(cmd, cwd, **kwargs):
            editing.wait()  # All workers must reach the provider concurrently.
            card = self.git(cwd, "branch", "--show-current").split("/")[-1]
            (Path(cwd) / card).write_text(card)
            response = Path(cmd[cmd.index("--output-last-message") + 1])
            response.write_text(f"COMMIT {card}\nProof: test_check_docs.py\n")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        def run(card):
            options = dict(self.options, card=card, holder=card, allowed_paths=(card,))
            start.wait()
            return runner.run_card(**options, spec=replace(self.spec, card=card, route="X"),
                                   provider="codex", model="gpt-6-astra", effort="high")

        self.worker.side_effect = edit
        with ThreadPoolExecutor(max_workers=len(cards)) as pool:
            results = list(pool.map(run, cards))
        for card, result in zip(cards, results):
            self.assertEqual(result["status"], "READY-PROOF", result)
            branch = f"task/{self.spec.plan}/{card}"
            self.assertEqual(self.git(self.remote, "rev-parse", branch + "~1"), tip)
            self.assertEqual(self.git(self.remote, "show", f"{branch}:{card}"), card)
        self.assertEqual(list(self.trees.iterdir()), [])
        self.assertEqual(self.git(self.options["base_dir"] / "astrid-dev", "branch", "--list", "task/*"), "")

    def test_muse_stored_login_is_explicit_and_failure_private(self):
        event = '{"payload_type":"run.terminal.failed","payload":{"reason":"sentinel"}}'
        self.worker.return_value = subprocess.CompletedProcess([], 1, stdout=event, stderr="private")
        for login in (True, False):
            result = runner.run_card(**self.options, spec=self.spec, provider="muse",
                                     model=runner.DEFAULT_MODEL, muse_cli_login=login)
            cmd = self.worker.call_args.args[0]
            options = self.worker.call_args.kwargs
            self.assertEqual(cmd[cmd.index("--contributor-mode") + 1], "off")
            self.assertEqual("--api-key-stdin" in cmd, not login)
            self.assertEqual(options["input"], "" if login else "sentinel\n")
            self.assertNotIn("META_API_KEY", options["env"])
            self.assertFalse(Path(cmd[cmd.index("--prompt-file") + 1]).exists())
            self.assertEqual(result["status"], "BLOCKED")
            self.assertNotIn("sentinel", str(result))
            self.assertNotIn("private", str(result))
            self.assertEqual(list(self.trees.iterdir()), [])

    def test_missing_binary_cleans_empty_checkout(self):
        self.worker.side_effect = FileNotFoundError("private")
        result = self.codex()
        self.assertEqual(result["status"], "BLOCKED")
        self.assertNotIn("private", str(result))
        self.assertEqual(list(self.trees.iterdir()), [])

    def test_refused_ack_never_launches(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.codex(on_start=mock.Mock(side_effect=subprocess.TimeoutExpired("ack", 5)))
        self.worker.assert_not_called()
        self.assertEqual(list(self.trees.iterdir()), [])

    def test_revoked_after_ack_never_spawns_a_cli_worker(self):
        def authorize():
            if started:
                raise ValueError("withdrawn")

        started = []
        with runner.dispatch_guard.checking(authorize), self.assertRaisesRegex(ValueError, "withdrawn"):
            self.codex(on_start=started.append)
        self.worker.assert_not_called()
        self.assertEqual(list(self.trees.iterdir()), [])

    def test_revoked_before_modal_spawn_releases_the_unspent_reserve(self):
        ledger = self.trees.parent / "ledger.json"
        binding = dict(ledger=str(ledger), ceiling=25)
        with mock.patch.dict(os.environ, {"MODAL_PROXY_TOKEN": "sentinel"}):
            attempt = runner._reserve_deepseek_flash("author", binding)
            with runner.dispatch_guard.checking(mock.Mock(side_effect=ValueError("withdrawn"))), \
                    mock.patch.object(subprocess, "Popen") as spawn, self.assertRaisesRegex(ValueError, "withdrawn"):
                runner._run_deepseek_flash(self.trees, "prompt", binding, 90, ledger.with_suffix(".events"),
                                           model=runner.modal.MANAGED_DEEPSEEK_MODEL, attempt=attempt)
        spawn.assert_not_called()
        self.assertEqual(runner.modal.ledger_totals(json.loads(ledger.read_text())),
                         dict(settled=0.0, reserved=0.0, uncertain=[]))

    def test_timeout_preserves_dirty_tree_and_excludes_second_writer(self):
        def interrupted(cmd, cwd, **kwargs):
            (Path(cwd) / "draft").write_text("unfinished")
            raise subprocess.TimeoutExpired(cmd, 1, stderr="private")

        self.worker.side_effect = interrupted
        result = self.codex()
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("timed out", result["reason"])
        self.assertEqual(self.codex()["status"], "BLOCKED")
        self.worker.assert_called_once()
        self.assertEqual((Path(result["worktree"]) / "draft").read_text(), "unfinished")

    def test_competing_writer_cannot_be_fast_forwarded(self):
        def edit(cmd, cwd, **kwargs):
            (Path(cwd) / "inputs.md").write_text("only my change")
            self.git(cwd, "commit", "-am", "work")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        self.worker.side_effect = edit
        base = self.git(self.remote, "rev-parse", "main")
        result = self.codex(before_push=lambda: self.git(self.remote, "update-ref", "refs/heads/"+self.branch, base))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.git(self.remote, "rev-parse", self.branch), base)
        self.assertEqual(self.git(result["worktree"], "rev-parse", "HEAD"), result["head_sha"])

    def test_moved_base_preserves_commit_and_post_failure_preserves_run(self):
        def edit(cmd, cwd, **kwargs):
            (Path(cwd) / "inputs.md").write_text("unpublished")
            self.git(cwd, "commit", "-am", "work")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        def moved(*args):
            raise ValueError("base advanced")

        self.worker.side_effect = edit
        result = self.codex(before_push=moved)
        self.assertEqual(result["status"], "RECONCILE")
        self.assertEqual(self.git(result["worktree"], "rev-parse", "HEAD"), result["head_sha"])
        post = runner.publish_result(self.spec, dict(status="READY-PROOF", run_id=41), False, moved)
        self.assertEqual((post["status"], post["run_id"]), ("RECONCILE", 41))

    def test_push_failure_keeps_commit(self):
        def commit(cmd, cwd, **kwargs):
            (Path(cwd) / "inputs.md").write_text("unpublished")
            self.git(cwd, "commit", "-am", "Work")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        self.worker.side_effect = commit
        self.fail_push = True
        result = self.codex()
        # The refused push is named after its stage: the git call and its stderr, nothing of the worker's.
        self.assertRegex(result["reason"], r"^push failed \(git exited 1: git -C \S+ push origin [0-9a-f]{40}"
                         r":refs/heads/task/125/RS1\.18 \| stderr: private\)$")
        self.assertNotEqual(result["base_sha"], result["head_sha"])
        self.assertEqual(self.git(result["worktree"], "rev-parse", "HEAD"), result["head_sha"])

    def test_unexpected_reverted_path_is_reported_without_blocking_push(self):
        def commit(cmd, cwd, **kwargs):
            self.git(cwd, "mv", "inputs.md", "inputs.md.extra")
            self.git(cwd, "commit", "-m", "Unapproved rename")
            self.git(cwd, "mv", "inputs.md.extra", "inputs.md")
            (Path(cwd) / "inputs.md").write_text("within scope at tip")
            self.git(cwd, "commit", "-am", "Put back")
            return subprocess.CompletedProcess(cmd, 0, stdout="")

        self.worker.side_effect = commit
        result = self.codex()
        self.assertEqual(result["status"], "READY-PROOF", result)
        self.assertEqual(result["scope_review"]["unexpected"], ["inputs.md.extra"])
        self.assertTrue(self.git(self.remote, "branch", "--list", self.branch))

    def test_native_author_can_request_real_file_behind_review_shorthand(self):
        def author(prompt, worktree, deadline):
            self.assertNotIn("Writable paths only", prompt.read_text())
            target = worktree / "astrid/packs/vibecomfy/actions/run/run.py"
            target.parent.mkdir(parents=True)
            target.write_text("# normalize output")
            return ("COMMIT astrid/packs/vibecomfy/actions/run/run.py\n"
                    "WHY Normalize the producer result at copy-back.\nProof: test_check_docs.py\n")

        self.options["allowed_paths"] = ("actions/run/run.py",)
        result = self.codex(native_handoff=author)
        self.assertEqual(result["status"], "READY-PROOF", result)
        self.assertEqual(result["scope_review"]["unexpected"], ["astrid/packs/vibecomfy/actions/run/run.py"])
        message = self.git(self.remote, "log", "-1", "--format=%B", self.branch)
        self.assertIn("Supporting edits: Normalize", message)
        self.assertTrue(message.endswith("Proof: test_check_docs.py"))

    def test_file_hints_never_authorize_credentials(self):
        def author(prompt, worktree, deadline):
            (worktree / ".env").write_text("private")
            return "COMMIT .env\nProof: test_check_docs.py\n"
        self.options["allowed_paths"] = (".env",)
        result = self.codex(native_handoff=author)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("credential", result["reason"])
        self.assertEqual(self.git(self.remote, "branch", "--list", self.branch), "")

    def test_managed_profile_accepts_model_routing_override_and_rejects_mismatch(self):
        routing = self.trees.parent / "model-routing.yaml"
        routing.write_text(
            "default_route: X\n"
            "defaults_by_role:\n  worker: X\n"
            "routes:\n"
            "  X:\n    model: modal/zai-org/GLM-5.4\n    effort: default\n    transport: native\n",
            encoding="utf-8",
        )

        def author(prompt, worktree, deadline):
            (worktree / "inputs.md").write_text("Overridden X change")
            return "COMMIT inputs.md\nProof: test_check_docs.py\n"

        with mock.patch.dict(os.environ, {"OTTO_MODEL_ROUTING": str(routing)}):
            with self.assertRaisesRegex(ValueError, "worker disagrees with managed profile"):
                runner.run_card(**self.options, spec=replace(self.spec, route="X"),
                                provider=runner.PARENT_PROVIDER,
                                model="aws/us.anthropic.claude-sonnet-5-5", effort="default",
                                managed_profile="modal-v1", native_handoff=author)
            result = runner.run_card(**self.options, spec=replace(self.spec, route="X"),
                                     provider=runner.PARENT_PROVIDER,
                                     model="modal/zai-org/GLM-5.4", effort="default",
                                     managed_profile="modal-v1", native_handoff=author)
        self.assertEqual(result["status"], "READY-PROOF")
        self.assertEqual(self.git(self.remote, "show", self.branch + ":inputs.md"), "Overridden X change")

    def test_task_tip_retry_accepts_trailer_only_fast_forward_commit(self):
        # Seed a preserved remote task branch whose tree is already right, with a narrowed Proof trailer.
        seed = self.trees.parent / "seed-retry"
        self.real(["git", "clone", "-q", str(self.remote), str(seed)], check=True)
        self.git(seed, "config", "user.name", "Author")
        self.git(seed, "config", "user.email", "author@example.org")
        self.git(seed, "checkout", "-q", "-b", self.branch, "origin/main")
        (seed / "inputs.md").write_text("Already verified tree")
        self.git(seed, "add", "inputs.md")
        self.git(seed, "commit", "-q", "-m", "RS1.18 (125)", "-m", "Proof: test_check_docs.py::only_one")
        preserved_tip = self.git(seed, "rev-parse", "HEAD")
        preserved_tree = self.git(seed, "rev-parse", "HEAD^{tree}")
        self.git(seed, "push", "-q", "origin", f"HEAD:refs/heads/{self.branch}")

        # A fresh non-retry run still blocks when the worker makes no file changes.
        bad = runner.run_card(
            **self.options, spec=replace(self.spec, route="X", proof="Run `test_check_docs.py`."),
            provider=runner.PARENT_PROVIDER, model="example-parent-model", effort="default",
            native_handoff=lambda p, w, d: "Proof: test_check_docs.py\n",
        )
        self.assertEqual(bad["status"], "BLOCKED")
        self.assertIn("no new commit", bad["reason"])

        # A task_tip retry with a Proof trailer outside the card's selectors still blocks. A node
        # id inside the declared file is no longer "wrong": #6437 item 2 accepts it (see
        # `test_ember_runner.py`), so this case names another file.
        wrong = runner.run_card(
            **self.options, spec=replace(self.spec, route="X", proof="Run `test_check_docs.py`."),
            provider=runner.PARENT_PROVIDER, model="example-parent-model", effort="default",
            task_tip=preserved_tip,
            native_handoff=lambda p, w, d: "COMMIT inputs.md\nProof: other_test_check.py::only_one\n",
        )
        self.assertEqual(wrong["status"], "BLOCKED")

        # A task_tip retry with a card-matching Proof trailer creates a fast-forward empty commit.
        ok = runner.run_card(
            **self.options, spec=replace(self.spec, route="X", proof="Run `test_check_docs.py`."),
            provider=runner.PARENT_PROVIDER, model="example-parent-model", effort="default",
            task_tip=preserved_tip, before_push=lambda: None,
            native_handoff=lambda p, w, d: "COMMIT inputs.md\nProof: test_check_docs.py\n",
        )
        self.assertEqual(ok["status"], "READY-PROOF")
        new_tip = self.git(self.remote, "rev-parse", f"refs/heads/{self.branch}")
        self.assertNotEqual(new_tip, preserved_tip)
        self.assertEqual(self.git(self.remote, "rev-parse", f"{new_tip}~1"), preserved_tip)
        self.assertEqual(self.git(self.remote, "rev-parse", f"{new_tip}^{{tree}}"), preserved_tree)
        self.assertIn("Proof: test_check_docs.py", self.git(self.remote, "log", "-1", "--format=%B", new_tip))

    def test_native_handoff_value_error_reason_is_preserved(self):
        result = self.codex(native_handoff=mock.Mock(
            side_effect=ValueError("native handoff expired, check the parent and worker before recovery")))
        self.assertEqual(result["status"], "RECONCILE")
        self.assertIn("native handoff expired", result["reason"])


if __name__ == "__main__":
    unittest.main()
