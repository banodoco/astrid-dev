"""Foreground, single-host watcher for the local-only Steerable Motion dispatcher route.

It re-runs exactly one existing command, and nothing else:

    python scripts/task_dispatch.py --lane steerable-motion --local-stage --supervise-local \
        --execute PERMIT --state-dir STATE --base-dir BASE

The permit bytes it starts with are the only grant it will ever run. A change to them stops the
watch: it never re-reads a broadened grant, invents a card or authorizes its own approval. It has
no path to ordinary execute, hosted proof, PR, push, publication, native handoff or board routes,
because the only arguments it builds are the ones above (plus ``--preflight`` for its own check).

The loop re-evaluates at once after every completed worker and, when nothing is eligible, waits
``--interval`` seconds before checking again. It holds ``supervisor/watch.lock`` to serialize
watchers. The dispatcher takes ``scheduler.lock`` for a supervised run and ``admission.lock`` for
each admission. A busy dispatcher lock is a deferral.

SERVICE NOTES
Run this in the foreground under a service manager. It installs nothing and is not a daemon; the
manager must own this process directly.

systemd (user unit at ~/.config/systemd/user/astrid-local-watch.service):
    [Unit]
    Description=Steerable Motion local-only dispatch watcher
    [Service]
    Type=simple
    WorkingDirectory=/path/to/astrid-dev
    ExecStart=/path/to/python /path/to/astrid-dev/scripts/local_dispatch_watch.py \\
        --lane steerable-motion --permit /path/to/permit.json \\
        --state-dir /path/to/state --base-dir /path/to/base
    Restart=no
    [Install]
    WantedBy=default.target
    systemctl --user daemon-reload
    systemctl --user start astrid-local-watch.service
    systemctl --user status astrid-local-watch.service
    journalctl --user -u astrid-local-watch.service -f

launchd (macOS, ~/Library/LaunchAgents/com.example.astrid-local-watch.plist):
    launchctl load -w ~/Library/LaunchAgents/com.example.astrid-local-watch.plist
    launchctl list | grep astrid-local-watch

Limitations. No host-restart durability is claimed: verify the manager is actually installed and
enabled (``systemctl --user is-enabled astrid-local-watch.service``, ``launchctl list``) before
relying on it. The locks are local to one host and one state directory, so a second host cannot be
serialized. SIGINT/SIGTERM stop the loop after the current supervisor drains; running workers are
preserved, never killed or replaced. A manager that kills the whole process group kills those
workers too, and a host restart is not survived.
"""
from __future__ import annotations

import argparse
import hashlib
import fcntl
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timezone

import glm_runner as modal
import local_stage
from ember_runner import DEFAULT_BASE_DIR

LANE = local_stage.LANE
LIMIT = local_stage.LIMIT
CHECKPOINT = "watch.json"
PAUSE = "pause"
# A watch that wrote one of these has finished; a later watch may adopt its budget and start.
TERMINAL = frozenset({"stopped", "held"})
# The dispatcher's own supervisor checkpoint is restartable only once it reads `finished`.
SUPERVISOR_DONE = frozenset({"finished"})
REFILL, IDLE, WAIT, STOP = "refill", "idle", "wait", "stop"


class Refused(Exception):
    """A stop condition an operator must clear: a changed or expired permit, drift, a hold."""


class Paused(Exception):
    """A transient wait: the operator's pause marker, a busy lock, a deferred preflight."""


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def load(raw: bytes) -> dict:
    try:
        permit = json.loads(raw)
    except ValueError as exc:
        raise Refused(f"permit is not JSON: {exc}") from None
    if not isinstance(permit, dict):
        raise Refused("permit is not a JSON object")
    return permit


def check_local_permit(permit: dict) -> None:
    """The permit must be exactly the local supervised route. Never a broader grant."""
    if permit.get("local_stage") is not True or permit.get("supervise_local") is not True:
        raise Refused("permit needs local_stage: true and supervise_local: true")
    cards = permit.get("cards")
    if not isinstance(cards, dict) or not cards:
        raise Refused("permit needs an explicit non-empty cards map")
    if "grant_ready" in permit:
        raise Refused("a local watch never derives grants from permit defaults")


def expiry(permit: dict) -> datetime:
    try:
        when = datetime.fromisoformat(str(permit.get("expires")))
    except ValueError:
        raise Refused("permit has no readable expiry") from None
    if when.tzinfo is None:
        raise Refused("permit expiry needs a timezone")
    return when


def last_json(text: str):
    """The last JSON object in `text`, as the dispatcher prints its report last."""
    text = text or ""
    try:
        return json.loads(text)
    except ValueError:
        pass
    lines = text.splitlines()
    for start in range(len(lines) - 1, -1, -1):
        if not lines[start].lstrip().startswith("{"):
            continue
        try:
            return json.loads("\n".join(lines[start:]))
        except ValueError:
            continue
    return None


def save(target: Path, entry: dict) -> None:
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as handle:
        json.dump(entry, handle)
    os.replace(handle.name, target)


def read_json(path: Path):
    """One checkpoint object, or None when it is absent. An unreadable one is a refusal."""
    if not path.exists():
        return None
    try:
        row = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        raise Refused(f"{path.name} is unreadable: {exc}") from None
    if not isinstance(row, dict):
        raise Refused(f"{path.name} is not a checkpoint object")
    return row


class Watcher:
    """Re-run the local supervised dispatcher route on one immutable permit, for one host."""

    def __init__(self, *, permit, lane, state_dir, base_dir, dispatch, interval=60.0,
                 max_starts=LIMIT, limit=None, reserve_on_board=False, idle_limit=0,
                 pause_file=None, once=False, python=sys.executable,
                 run=subprocess.run, sleep=None, now=None, identity=None, liveness=None,
                 git=None, err=None):
        self.permit = Path(permit)
        self.lane = lane
        self.state_dir = Path(state_dir)
        self.base_dir = Path(base_dir)
        self.dispatch = Path(dispatch)
        self.root = self.dispatch.resolve().parent.parent
        self.interval = float(interval)
        self.max_starts = int(max_starts)
        self.limit = limit
        self.reserve_on_board = bool(reserve_on_board)
        self.idle_limit = int(idle_limit)
        self.pause_file = Path(pause_file) if pause_file is not None else None
        self.once = bool(once)
        self.python = python
        self.run = run
        self.stop_event = threading.Event()
        self.sleep = sleep or self.stop_event.wait
        self.now = now or (lambda: datetime.now(timezone.utc))
        self.identity = identity or modal.runner_identity
        self.liveness = liveness or modal.liveness
        self.git = git or self._git
        self.err = err or sys.stderr
        # Read the grant once. Only these bytes are ever run, and only under this digest.
        self.raw = self.permit.read_bytes()
        self.permit_sha256 = digest(self.raw)
        self.grant = load(self.raw)
        check_local_permit(self.grant)
        self.expires = expiry(self.grant)
        self.starts = 0
        self.cycles = 0
        self.idle_cycles = 0
        self.last = {}
        self.isolated = []
        self.checkpoint_path = self.state_dir / "supervisor" / CHECKPOINT
        self.supervisor_path = self.state_dir / "supervisor" / "local.json"

    # --- seams ---------------------------------------------------------------------------------

    def _git(self, args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True,
                              capture_output=True, text=True, timeout=120).stdout.strip()

    def log(self, message: str) -> None:
        print(f"WATCH {message}", file=self.err, flush=True)

    def install_signals(self) -> None:
        def handler(signum, _frame):
            self.log(f"signal {signum}: stopping after the current supervisor drains")
            self.stop_event.set()

        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, handler)
            except (ValueError, OSError):
                pass  # Not the main thread: the caller owns interruption.

    # --- the one command -----------------------------------------------------------------------

    def batch_limit(self) -> int:
        """Starts this invocation may admit: the operator's cap, the four-writer limit and what is
        left of the watch budget. The dispatcher never sees a larger number."""
        limit = LIMIT if self.limit is None else min(self.limit, LIMIT)
        if self.max_starts:
            limit = min(limit, max(1, self.max_starts - self.starts))
        return limit

    def command(self, *, execute=True) -> list:
        argv = [self.python, str(self.dispatch), "--lane", self.lane, "--local-stage", "--supervise-local",
                "--state-dir", str(self.state_dir), "--base-dir", str(self.base_dir),
                "--execute" if execute else "--preflight", str(self.permit)]
        if self.reserve_on_board:
            argv.append("--reserve-on-board")
        if execute:
            argv += ["--limit", str(self.batch_limit())]
        return argv

    # --- checks --------------------------------------------------------------------------------

    def check(self) -> None:
        """Everything this host can refuse before another supervisor is started."""
        try:
            raw = self.permit.read_bytes()
        except OSError as exc:
            raise Refused(f"permit is unreadable: {exc}") from None
        if digest(raw) != self.permit_sha256:
            raise Refused("permit bytes changed; stop and re-review the grant")
        if self.pause_file is not None and self.pause_file.exists():
            raise Paused(f"operator pause marker {self.pause_file}")
        if self.now() >= self.expires:
            raise Refused("permit expired")
        self.check_controller()
        self.check_supervisor()

    def check_controller(self) -> None:
        """The cheap local half of the dispatcher's controller pin: the checkout is at the pinned
        head and clean. The remote base and the file allowlist stay with the dispatcher."""
        pin = self.grant.get("local_controller")
        if pin is None:
            return
        if not isinstance(pin, dict) or set(pin) != {"base_sha", "head_sha"}:
            raise Refused("local_controller pin is malformed")
        try:
            head = self.git(["rev-parse", "HEAD"])
            dirty = self.git(["status", "--porcelain", "--untracked-files=all"])
        except (OSError, subprocess.SubprocessError) as exc:
            raise Refused(f"cannot read the controller checkout: {exc}") from None
        if head != pin["head_sha"] or dirty:
            raise Refused("controller checkout drifted from the pinned local controller")

    def check_supervisor(self) -> None:
        row = read_json(self.supervisor_path)
        if row is None:
            return
        if row.get("state") not in SUPERVISOR_DONE:
            raise Refused(f"supervisor checkpoint is unfinished ({row.get('state')}); "
                          "reconcile the original attempts before restarting")

    # --- checkpoint ----------------------------------------------------------------------------

    def adopt(self) -> None:
        """Refuse a second watcher, or carry a stopped one's budget forward. Never resets it."""
        row = read_json(self.checkpoint_path)
        if row is None or row.get("state") in TERMINAL:
            return
        if self.liveness(row.get("runner")) != "gone":
            raise Refused("another watcher may be running; verify it has stopped before starting a second")
        if row.get("permit_sha256") != self.permit_sha256:
            raise Refused("unfinished watcher checkpoint belongs to a different permit")
        self.check_supervisor()
        self.starts = int(row.get("starts") or 0)
        self.cycles = int(row.get("cycles") or 0)
        self.log(f"adopted a stopped watcher's checkpoint: {self.starts} start(s), {self.cycles} cycle(s)")

    def checkpoint(self, state: str, **extra) -> None:
        save(self.checkpoint_path, dict(
            runner=self.identity(), lane=self.lane, permit_sha256=self.permit_sha256, state=state,
            starts=self.starts, cycles=self.cycles, idle_cycles=self.idle_cycles,
            isolated_failures=self.isolated, last=self.last,
            updated=self.now().isoformat(), **extra))

    # --- invocation ----------------------------------------------------------------------------

    def preflight(self) -> dict:
        """One read-only pass before the supervised one: the dispatcher's own preflight result."""
        argv = self.command(execute=False)
        self.log("preflight " + " ".join(shlex.quote(part) for part in argv))
        proc = self.run(argv, cwd=str(self.root), capture_output=True, text=True)
        report = last_json(proc.stdout or "")
        if not isinstance(report, dict):
            raise Refused(f"unreadable preflight report (exit {proc.returncode})")
        if "deferred" in report:
            raise Paused(f"preflight deferred: {report['deferred']}")
        if proc.returncode:
            raise Refused(f"preflight failed (exit {proc.returncode})")
        if report.get("error"):
            raise Refused(f"preflight refused: {report['error']}")
        holds = [str(hold) for hold in report.get("holds") or []]
        if holds:
            raise Refused("preflight holds: " + "; ".join(holds))
        if report.get("local_stage") is not True or report.get("lane") != self.lane:
            raise Refused("preflight did not confirm the local lane")
        if report.get("permit") != "checked":
            raise Refused("preflight did not confirm the permit")
        return report

    def invoke(self):
        argv = self.command()
        self.log("invoking " + " ".join(shlex.quote(part) for part in argv))
        proc = self.run(argv, cwd=str(self.root), capture_output=True, text=True)
        report = last_json(proc.stdout or "")
        if report is None and (proc.stderr or "").strip():
            self.log("dispatcher stderr: " + (proc.stderr or "").strip()[-400:])
        return int(proc.returncode), report

    def classify(self, code: int, report):
        if not isinstance(report, dict):
            return STOP, f"unreadable dispatcher report (exit {code})", 2
        if "deferred" in report:
            return WAIT, str(report["deferred"]), 0
        if report.get("error"):
            return STOP, str(report["error"]), 2
        holds = [str(hold) for hold in report.get("holds") or []]
        if holds:
            # The dispatcher's own busy message is a deferral, not a hold to reconcile.
            if len(holds) == 1 and "busy" in holds[0]:
                return WAIT, holds[0], 0
            return STOP, "; ".join(holds), 3
        self.isolated = [str(holder) for holder in report.get("isolated_failures") or []]
        if code:
            results = report.get("results")
            isolated_ok = (report.get("supervised") is True and self.isolated and isinstance(results, list)
                           and all(isinstance(r, dict) and (r.get("status") == "LOCAL_TESTED" or
                                   (r.get("status") == "LOCAL_HELD" and r.get("holder") in self.isolated
                                    and r.get("hold_scope") == "focused_check")) for r in results)
                           and any(r.get("status") == "LOCAL_HELD" for r in results))
            if not isolated_ok:
                return STOP, f"dispatcher failed (exit {code})", 3
        starts = int(report.get("starts") or 0)
        self.starts += starts
        self.last = dict(exit=code, starts=starts, passes=report.get("passes"))
        if self.max_starts and self.starts >= self.max_starts:
            return STOP, f"start budget spent ({self.starts}/{self.max_starts})", 0
        if starts:
            self.idle_cycles = 0
            return REFILL, f"{starts} start(s)", 0
        self.idle_cycles += 1
        return IDLE, "no eligible local work", 0

    def cycle(self):
        self.cycles += 1
        self.checkpoint("invoking")
        preflight = self.preflight()
        prepared = preflight.get("prepared", [])
        if not isinstance(prepared, list):
            raise Refused("preflight prepared list is malformed")
        if not prepared:
            self.idle_cycles += 1
            self.last = dict(exit=0, starts=0, passes=0)
            self.log("preflight: no eligible local work; no execute pass")
            return IDLE, "no eligible local work", 0
        code, report = self.invoke()
        verdict, detail, exit_code = self.classify(code, report)
        self.log(f"exit {code}: {verdict} ({detail})")
        return verdict, detail, exit_code

    # --- the loop ------------------------------------------------------------------------------

    def wait(self, detail: str) -> None:
        self.checkpoint("idle", reason=detail)
        self.log(f"idle: {detail}; next check in {self.interval:g}s")
        if self.sleep(self.interval):
            self.stop_event.set()

    def finish(self, state: str, reason: str, code: int = 0) -> dict:
        self.checkpoint(state, reason=reason, exit=code)
        self.log(f"{state}: {reason}")
        return dict(state=state, reason=reason, exit=code, lane=self.lane, starts=self.starts,
                    cycles=self.cycles, permit_sha256=self.permit_sha256, last=self.last,
                    isolated_failures=self.isolated)

    def watch(self) -> dict:
        self.checkpoint_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (self.checkpoint_path.parent / "watch.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Refused("another watcher owns the local watch lock") from None
            return self._watch_locked()

    def _watch_locked(self) -> dict:
        self.adopt()
        while True:
            if self.stop_event.is_set():
                return self.finish("stopped", "interrupted")
            try:
                self.check()
                verdict, detail, code = self.cycle()
            except Paused as exc:
                if self.once:
                    return self.finish("stopped", f"paused: {exc}")
                self.wait(str(exc))
                continue
            except Refused as exc:
                return self.finish("held", str(exc), code=3)
            if verdict == STOP:
                return self.finish("held", detail, code=code)
            if self.once:
                return self.finish("stopped", f"once: {detail}")
            if verdict == REFILL:
                continue
            if verdict == IDLE and self.idle_limit and self.idle_cycles >= self.idle_limit:
                return self.finish("stopped", f"idle limit reached: {detail}")
            self.wait(detail)


def status(state_dir) -> int:
    """The watch and supervisor checkpoints, with each runner's liveness."""
    folder = Path(state_dir) / "supervisor"
    report = {"watch": None, "supervisor": None}
    for name, path in (("watch", folder / CHECKPOINT), ("supervisor", folder / "local.json")):
        try:
            report[name] = read_json(path)
        except Refused as exc:
            report[name] = {"error": str(exc)}
        runner = (report[name] or {}).get("runner")
        if isinstance(runner, dict):
            report[name + "_liveness"] = modal.liveness(runner)
    print(json.dumps(report, indent=2))
    return 0


def _whole(text: str) -> int:
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("expected a whole number of zero or more")
    return value


def _positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("expected a positive whole number")
    return value


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lane", help=f"the local lane to watch (this route is {LANE})")
    parser.add_argument("--permit", type=Path, metavar="PERMIT_JSON", help="the owner-supplied local permit")
    parser.add_argument("--state-dir", type=Path, default=Path.home() / ".local/state/astrid-dispatch")
    parser.add_argument("--base-dir", type=Path, default=DEFAULT_BASE_DIR)
    parser.add_argument("--dispatch", type=Path, default=Path(__file__).with_name("task_dispatch.py"))
    parser.add_argument("--interval", type=float, default=60.0, metavar="SECONDS",
                        help="idle re-check interval; must be positive")
    parser.add_argument("--max-starts", type=_whole, default=LIMIT, metavar="N",
                        help=f"total worker starts this watch may admit (default {LIMIT}); 0 is unbounded")
    parser.add_argument("--limit", type=_positive, default=None, metavar="N",
                        help=f"starts per invocation; never more than the {LIMIT}-writer limit")
    parser.add_argument("--reserve-on-board", action="store_true",
                        help="pass the explicit fresh-reservation switch through to the dispatcher")
    parser.add_argument("--idle-limit", type=_whole, default=0, metavar="N",
                        help="exit after N consecutive idle cycles; 0 waits")
    parser.add_argument("--pause-file", type=Path, default=None,
                        help=f"while this file exists, wait instead of starting work (default "
                             f"<state-dir>/supervisor/{PAUSE})")
    parser.add_argument("--once", action="store_true", help="one supervisor invocation, then exit")
    parser.add_argument("--status", action="store_true", help="print the watch and supervisor checkpoints")
    parser.add_argument("--print-service", action="store_true",
                        help="print the foreground service commands and their limitations")
    args = parser.parse_args(argv)
    if args.print_service:
        print(__doc__)
        return 0
    if args.status:
        return status(args.state_dir)
    if not args.lane or args.permit is None:
        parser.error("--lane and --permit are required to watch")
    if args.lane != LANE:
        parser.error(f"this route is scoped to the {LANE} lane")
    if args.interval <= 0:
        parser.error("--interval must be positive")
    pause_file = args.pause_file if args.pause_file is not None else args.state_dir / "supervisor" / PAUSE
    try:
        watcher = Watcher(permit=args.permit, lane=args.lane, state_dir=args.state_dir, base_dir=args.base_dir,
                          dispatch=args.dispatch, interval=args.interval, max_starts=args.max_starts,
                          limit=args.limit, reserve_on_board=args.reserve_on_board, idle_limit=args.idle_limit,
                          pause_file=pause_file, once=args.once)
        watcher.install_signals()
        report = watcher.watch()
    except (Refused, OSError, ValueError) as exc:
        report = dict(state="held", reason=str(exc), exit=3)
    print(json.dumps(report, indent=2))
    return int(report["exit"])


if __name__ == "__main__":
    raise SystemExit(main())
