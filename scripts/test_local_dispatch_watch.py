"""Offline checks for the local-only dispatch watcher: fake subprocesses, clocks and temp dirs.

Nothing here contacts GitHub, starts a model, takes a lock or writes outside a temporary directory.
"""
from __future__ import annotations

import contextlib
import fcntl
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import glm_runner as modal
import local_dispatch_watch as watch
import local_stage as stage


class FakeDispatcher:
    """A scripted stand-in for the local supervised dispatcher command."""

    def __init__(self):
        self.reports = []
        self.preflight = []
        self.calls = []

    def __call__(self, argv, **kwargs):
        self.calls.append(list(argv))
        if "--preflight" in argv:
            report = self.preflight.pop(0) if self.preflight else self.clean_preflight()
        else:
            report = self.reports.pop(0) if self.reports else {"starts": 0, "holds": []}
        report = dict(report)
        code = int(report.pop("_exit", 0))
        return subprocess.CompletedProcess(argv, code, json.dumps(report), "")

    @staticmethod
    def clean_preflight():
        return {"lane": stage.LANE, "local_stage": True, "permit": "checked", "holds": [], "prepared": [{"card": "EXAMPLE"}]}


class WatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.state = self.home / "state"
        self.base = self.home / "base"
        self.dispatch = self.home / "scripts" / "task_dispatch.py"
        self.dispatch.parent.mkdir(parents=True)
        self.dispatch.write_text("# stand-in for the real dispatcher\n")
        self.permit = self.home / "permit.json"
        self.permit.write_text(json.dumps(self.grant()))
        self.runner = FakeDispatcher()
        self.logs = io.StringIO()
        self.slept = []
        self.stop_after = None
        self.now = [datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)]
        self.states = {}
        self.identity = {"pid": os.getpid(), "started": "boot-1", "host": "test-host"}

    # --- fixtures ------------------------------------------------------------------------------

    def grant(self, **changes):
        permit = dict(
            session="steerable-motion-deployer-manager", brief_sha256="b" * 64, activation="ACTIVATE-1",
            expires="2099-01-01T00:00:00Z", local_stage=True, supervise_local=True,
            cards={"140/EXAMPLE": dict(holder="holder-140", repo="banodoco/steerable-motion",
                                       base_sha="a" * 40, paths=["subpacks/example/tests/"],
                                       local_cwd="subpacks/example",
                                       local_tests=["tests/test_example.py"],
                                       claims_left="hosted proof, review")})
        permit.update(changes)
        return permit

    def write_permit(self, **changes):
        self.permit.write_text(json.dumps(self.grant(**changes)))

    def sleep(self, seconds):
        self.slept.append(seconds)
        return self.stop_after is not None and len(self.slept) >= self.stop_after

    def watcher(self, **changes):
        options = dict(permit=self.permit, lane=stage.LANE, state_dir=self.state, base_dir=self.base,
                       dispatch=self.dispatch, interval=30.0, run=self.runner, sleep=self.sleep,
                       now=lambda: self.now[0], identity=lambda: self.identity, err=self.logs,
                       liveness=lambda identity: self.states.get(identity.get("pid"), "gone"))
        options.update(changes)
        return watch.Watcher(**options)

    @property
    def executed(self):
        return [call for call in self.runner.calls if "--execute" in call]

    @property
    def preflights(self):
        return [call for call in self.runner.calls if "--preflight" in call]

    def limit_of(self, call):
        return call[call.index("--limit") + 1]

    # --- the command is only the local supervised route ----------------------------------------

    def test_command_is_only_the_local_supervised_route(self):
        argv = self.watcher(limit=12).command()
        self.assertEqual(argv[0], sys.executable)
        self.assertEqual(argv[1], str(self.dispatch))
        self.assertIn("--local-stage", argv)
        self.assertIn("--supervise-local", argv)
        self.assertIn("--execute", argv)
        self.assertEqual(self.limit_of(argv), str(stage.LIMIT))
        for forbidden in ("--detach", "--preflight", "--native-astra", "--native-parent", "--bind-proof",
                          "--inspect", "--status", "--reserve-on-board"):
            self.assertNotIn(forbidden, argv)
        self.assertEqual(self.watcher().command(execute=False)[argv.index("--execute")], "--preflight")

    def test_a_non_local_permit_is_refused_before_any_invocation(self):
        for changes in ({"local_stage": False}, {"supervise_local": False}, {"cards": {}},
                        {"grant_ready": True}):
            self.write_permit(**changes)
            with self.assertRaises(watch.Refused):
                self.watcher()
        self.assertEqual(self.runner.calls, [])

    def test_preflight_hold_stops_before_executing(self):
        self.runner.preflight = [{"lane": stage.LANE, "local_stage": True, "holds": ["release paused"]}]
        report = self.watcher().watch()
        self.assertEqual(report["state"], "held")
        self.assertIn("paused", report["reason"])
        self.assertEqual(self.executed, [])

    def test_preflight_must_confirm_the_permit(self):
        self.runner.preflight = [{"lane": stage.LANE, "local_stage": True, "holds": []}]
        report = self.watcher().watch()
        self.assertEqual(report["state"], "held")
        self.assertIn("permit", report["reason"])
        self.assertEqual(self.executed, [])

    def test_preflight_deferral_waits_without_executing(self):
        self.runner.preflight = [{"deferred": "admission busy, retry next pass"}]
        self.stop_after = 1
        report = self.watcher().watch()
        self.assertEqual((report["state"], report["reason"]), ("stopped", "interrupted"))
        self.assertEqual(self.executed, [])
        self.assertEqual(self.slept, [30.0])

    # --- budget, refill and idle ---------------------------------------------------------------

    def test_the_watch_never_exceeds_the_four_start_budget(self):
        self.runner.reports = [{"starts": 3, "holds": []}, {"starts": 1, "holds": []}]
        report = self.watcher(max_starts=4).watch()
        self.assertEqual(report["starts"], 4)
        self.assertEqual(report["state"], "held")
        self.assertIn("budget", report["reason"])
        self.assertEqual([self.limit_of(call) for call in self.executed], ["4", "1"])

    def test_an_unbounded_watch_still_asks_for_no_more_than_four(self):
        self.runner.reports = [{"starts": 4, "holds": []}, {"starts": 0, "holds": []}]
        report = self.watcher(max_starts=0, idle_limit=1).watch()
        self.assertEqual([self.limit_of(call) for call in self.executed], ["4", "4"])
        self.assertEqual(report["starts"], 4)

    def test_completion_refill_reevaluates_before_any_wait(self):
        self.runner.reports = [{"starts": 2, "holds": []}, {"starts": 0, "holds": []}]
        report = self.watcher(idle_limit=1).watch()
        self.assertEqual(self.slept, [])
        self.assertEqual(len(self.executed), 2)
        self.assertEqual(report["starts"], 2)

    def test_idle_wake_rechecks_on_the_interval_without_a_busy_loop(self):
        self.runner.reports = [{"starts": 0, "holds": []}, {"starts": 0, "holds": []}]
        report = self.watcher(idle_limit=2).watch()
        self.assertEqual(self.slept, [30.0])
        self.assertEqual(len(self.executed), 2)
        self.assertEqual(report["state"], "stopped")
        self.assertIn("idle limit", report["reason"])

    def test_once_runs_one_supervisor_and_exits(self):
        self.runner.reports = [{"starts": 1, "holds": []}]
        report = self.watcher(once=True).watch()
        self.assertEqual(report["state"], "stopped")
        self.assertEqual(report["starts"], 1)
        self.assertEqual(len(self.executed), 1)
        self.assertEqual(self.slept, [])

    def test_lock_contention_defers_without_spending_the_budget(self):
        self.runner.reports = [{"deferred": "scheduler busy, verify the existing scheduler", "_exit": 2},
                               {"starts": 1, "holds": []},
                               {"starts": 0, "holds": []}]
        report = self.watcher(idle_limit=1).watch()
        self.assertEqual(self.slept, [30.0])
        self.assertEqual(len(self.executed), 3)
        self.assertEqual(report["starts"], 1)

    def test_a_dispatcher_hold_stops_the_watch(self):
        self.runner.reports = [{"starts": 0, "holds": ["140/EXAMPLE: release paused"]}]
        report = self.watcher().watch()
        self.assertEqual(report["state"], "held")
        self.assertEqual(report["exit"], 3)
        self.assertEqual(len(self.executed), 1)

    def test_an_unreadable_report_stops_the_watch(self):
        def run(argv, **kwargs):
            self.runner.calls.append(list(argv))
            if "--execute" in argv:
                return subprocess.CompletedProcess(argv, 2, "not a report\n", "boom\n")
            return subprocess.CompletedProcess(argv, 0, json.dumps(self.runner.clean_preflight()), "")

        report = self.watcher(run=run).watch()
        self.assertEqual((report["state"], report["exit"]), ("held", 2))
        self.assertEqual(len(self.executed), 1)

    def test_nonzero_preflight_never_executes(self):
        self.runner.preflight = [dict(self.runner.clean_preflight(), _exit=1)]
        report = self.watcher().watch()
        self.assertEqual(report['state'], 'held')
        self.assertIn('preflight failed', report['reason'])
        self.assertEqual(self.executed, [])

    def test_empty_preflight_waits_without_an_execute_pass(self):
        self.runner.preflight = [dict(self.runner.clean_preflight(), prepared=[])]
        report = self.watcher(idle_limit=1).watch()
        self.assertIn('idle limit', report['reason'])
        self.assertEqual(self.executed, [])

    def test_malformed_prepared_list_is_held(self):
        self.runner.preflight = [dict(self.runner.clean_preflight(), prepared='not-a-list')]
        report = self.watcher().watch()
        self.assertEqual(report['state'], 'held')
        self.assertIn('prepared list', report['reason'])
        self.assertEqual(self.executed, [])

    def test_nonzero_dispatcher_is_not_treated_as_idle(self):
        self.runner.reports = [dict(starts=0, holds=[], _exit=1)]
        report = self.watcher().watch()
        self.assertEqual(report['state'], 'held')
        self.assertIn('dispatcher failed', report['reason'])

    def test_recognized_isolated_failure_keeps_disjoint_refill(self):
        self.runner.reports = [dict(starts=1, holds=[], supervised=True, _exit=1,
                                    isolated_failures=['a'], results=[dict(holder='a',status='LOCAL_HELD',hold_scope='focused_check')]),
                               dict(starts=0, holds=[])]
        report = self.watcher(idle_limit=1).watch()
        self.assertEqual(report['starts'], 1)
        self.assertEqual(len(self.executed), 2)

    # --- permit change, expiry, pause and drift ------------------------------------------------

    def test_changed_permit_stops_the_watch_without_a_second_invocation(self):
        def run(argv, **kwargs):
            self.runner.calls.append(list(argv))
            if "--execute" in argv:
                self.permit.write_text(json.dumps(self.grant(session="broadened")))
                return subprocess.CompletedProcess(argv, 0, json.dumps({"starts": 1, "holds": []}), "")
            return subprocess.CompletedProcess(argv, 0, json.dumps(self.runner.clean_preflight()), "")

        report = self.watcher(run=run).watch()
        self.assertEqual(report["state"], "held")
        self.assertIn("changed", report["reason"])
        self.assertEqual(len(self.executed), 1)

    def test_expired_permit_is_refused_before_any_invocation(self):
        self.write_permit(expires="2000-01-01T00:00:00Z")
        report = self.watcher().watch()
        self.assertEqual(report["state"], "held")
        self.assertIn("expired", report["reason"])
        self.assertEqual(self.runner.calls, [])

    def test_pause_marker_waits_then_releases(self):
        pause = self.state / "supervisor" / watch.PAUSE
        pause.parent.mkdir(parents=True, exist_ok=True)
        pause.write_text("operator hold\n")

        def sleep(seconds):
            self.slept.append(seconds)
            if len(self.slept) == 2:
                pause.unlink()
            return False

        self.runner.reports = [{"starts": 0, "holds": []}]
        report = self.watcher(sleep=sleep, pause_file=pause, idle_limit=1).watch()
        self.assertEqual(self.slept, [30.0, 30.0])
        self.assertEqual(len(self.executed), 1)
        self.assertEqual(report["state"], "stopped")

    def test_stale_controller_stops_before_invoking(self):
        self.write_permit(local_controller={"base_sha": "b" * 40, "head_sha": "c" * 40})
        report = self.watcher(git=lambda args: "d" * 40 if args[0] == "rev-parse" else "").watch()
        self.assertEqual(report["state"], "held")
        self.assertIn("controller", report["reason"])
        self.assertEqual(self.runner.calls, [])

    def test_a_matching_controller_pin_proceeds(self):
        self.write_permit(local_controller={"base_sha": "b" * 40, "head_sha": "c" * 40})
        self.runner.reports = [{"starts": 0, "holds": []}]
        report = self.watcher(git=lambda args: "c" * 40 if args[0] == "rev-parse" else "",
                              idle_limit=1).watch()
        self.assertEqual(len(self.executed), 1)
        self.assertEqual(report["state"], "stopped")

    # --- restart, single flight and preserved attempts -----------------------------------------

    def test_a_crashed_watcher_checkpoint_is_adopted_without_resetting_the_budget(self):
        watch.save(self.state / "supervisor" / watch.CHECKPOINT,
                   dict(runner={"pid": 999999, "started": "boot-1", "host": "test-host"},
                        state="invoking", starts=3, cycles=2,
                        permit_sha256=watch.digest(self.permit.read_bytes())))
        self.runner.reports = [{"starts": 1, "holds": []}]
        report = self.watcher(max_starts=4).watch()
        self.assertEqual(report["starts"], 4)
        self.assertIn("budget", report["reason"])
        self.assertEqual([self.limit_of(call) for call in self.executed], ["1"])

    def test_a_live_watcher_checkpoint_refuses_a_second_start(self):
        watch.save(self.state / "supervisor" / watch.CHECKPOINT,
                   dict(runner=self.identity, state="invoking", starts=1))
        self.states[os.getpid()] = "alive"
        with self.assertRaisesRegex(watch.Refused, "another watcher"):
            self.watcher().watch()
        self.assertEqual(self.runner.calls, [])

    def test_an_unfinished_supervisor_checkpoint_preserves_the_running_attempt(self):
        folder = self.state / "supervisor"
        watch.save(folder / "local.json", dict(state="waiting", pending=["holder-140"],
                                               runner={"pid": 4242, "started": "boot-1", "host": "test-host"}))
        before = (folder / "local.json").read_bytes()
        report = self.watcher().watch()
        self.assertEqual(report["state"], "held")
        self.assertIn("supervisor", report["reason"])
        self.assertEqual(self.runner.calls, [])
        self.assertEqual((folder / "local.json").read_bytes(), before)

    def test_the_watch_writes_only_its_own_checkpoint(self):
        self.runner.reports = [{"starts": 0, "holds": []}]
        self.watcher(once=True).watch()
        written = sorted(str(path.relative_to(self.state))
                         for path in self.state.rglob("*") if path.is_file())
        self.assertEqual(written, ["supervisor/watch.json", "supervisor/watch.lock"])

    def test_watcher_lock_prevents_concurrent_checkpoint_owners(self):
        folder = self.state / 'supervisor'
        folder.mkdir(parents=True)
        with (folder / 'watch.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(watch.Refused, 'watch lock'):
                self.watcher().watch()
        self.assertEqual(self.runner.calls, [])

    def test_non_object_checkpoint_is_not_treated_as_absent(self):
        folder = self.state / 'supervisor'
        folder.mkdir(parents=True)
        (folder / watch.CHECKPOINT).write_text('[]')
        with self.assertRaisesRegex(watch.Refused, 'checkpoint object'):
            self.watcher().watch()

    def test_interrupt_stops_after_the_running_supervisor_drains(self):
        watcher = self.watcher()

        def run(argv, **kwargs):
            self.runner.calls.append(list(argv))
            if "--execute" in argv:
                watcher.stop_event.set()  # SIGTERM arrives while the supervisor runs.
                return subprocess.CompletedProcess(argv, 0, json.dumps({"starts": 1, "holds": []}), "")
            return subprocess.CompletedProcess(argv, 0, json.dumps(self.runner.clean_preflight()), "")

        watcher.run = run
        report = watcher.watch()
        self.assertEqual((report["state"], report["reason"]), ("stopped", "interrupted"))
        self.assertEqual(report["starts"], 1)
        self.assertEqual(len(self.executed), 1)

    # --- evidence and service notes ------------------------------------------------------------

    def test_status_reports_the_checkpoint_evidence(self):
        folder = self.state / "supervisor"
        runner = modal.runner_identity()  # This process: real liveness reads it as alive.
        watch.save(folder / watch.CHECKPOINT, dict(runner=runner, state="idle", starts=2, cycles=4))
        watch.save(folder / "local.json", dict(runner=runner, state="finished", starts=2))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = watch.status(self.state)
        report = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(report["watch"]["starts"], 2)
        self.assertEqual(report["supervisor"]["state"], "finished")
        self.assertEqual(report["watch_liveness"], "alive")

    def test_print_service_names_the_commands_and_limits(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = watch.main(["--print-service"])
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("systemctl --user start astrid-local-watch.service", text)
        self.assertIn("launchctl load", text)
        self.assertIn("No host-restart durability is claimed", text)

    def test_main_refuses_a_bad_permit_with_exit_three(self):
        self.write_permit(local_stage=False)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = watch.main(["--lane", stage.LANE, "--permit", str(self.permit),
                               "--state-dir", str(self.state), "--base-dir", str(self.base),
                               "--dispatch", str(self.dispatch)])
        self.assertEqual(code, 3)
        self.assertEqual(json.loads(out.getvalue())["state"], "held")

    def test_main_rejects_a_lane_outside_the_local_scope(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            watch.main(["--lane", "timeline-format", "--permit", str(self.permit)])

    def test_last_json_reads_the_report_the_dispatcher_prints_last(self):
        text = ('noise\n{\n  "starts": 2,\n  "results": [\n    {\n      "status": "LOCAL_TESTED"\n'
                '    }\n  ]\n}\n')
        self.assertEqual(watch.last_json(text)["starts"], 2)
        self.assertEqual(watch.last_json('{"deferred": "busy"}')["deferred"], "busy")
        self.assertIsNone(watch.last_json("no report"))


if __name__ == "__main__":
    unittest.main()
