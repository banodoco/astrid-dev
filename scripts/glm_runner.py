#!/usr/bin/env python3
"""Run one attempt on Modal through oh-my-pi (omp), inside a spend ceiling.

One call is one attempt on one isolated worktree. The runner:

1. reserves a fixed worst-case amount in a locked JSON ledger, and refuses to
   start when settled spend plus open reservations plus this reservation would
   pass the ceiling, or when an earlier attempt's charge is uncertain;
2. runs ``omp -p --mode json`` headless in the worktree with its own HOME and
   agent directory, a minimal environment and stdin closed;
3. settles the reservation from the token usage the run reports, or marks it
   uncertain (which holds every later attempt until someone reconciles it).

Every way out of an attempt also writes its exit record beside the ledger
(``exit_record``): how it ended, when, and the usage if known. A runner that
dies (killed, no record) leaves its reservation open, which holds the ledger's
ceiling; ``recover_dead`` settles each such attempt at its reserve once the
worker it launched is gone too.

The defaults come from the same OMP catalog the Codex installer publishes.
The key is passed to omp by environment variable name only
(``MODAL_PROXY_TOKEN``). It never appears in a file, argument or log written here.

The runner never commits, pushes, posts or retries. The caller (the
orchestrator) checks scope, commits, proves and records the holder's result.
"""
from __future__ import annotations

import argparse
from collections.abc import Callable
import contextlib
import fcntl
import functools
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

KEY_ENV = "MODAL_PROXY_TOKEN"
CATALOG = json.loads((Path(__file__).resolve().parents[1] / "env/codex/modal-models.json").read_text())["providers"]


@dataclass(frozen=True)
class Route:
    provider: str
    attempt_prefix: str
    short: str

    @property
    def config(self) -> dict:
        return CATALOG[self.provider]

    @property
    def model(self) -> dict:
        model, = self.config["models"]
        return model


ROUTES = {
    "glm": Route("modal", "glm-", "GLM"),
    "deepseek-flash": Route("modal-deepseek", "deepseek-", "DeepSeek Flash"),
    "kimi": Route("modal-kimi", "kimi-", "Kimi"),
    "qwen4": Route("modal-qwen4", "qwen4-", "Qwen4"),
}
MANAGED_DEEPSEEK_MODEL = ROUTES["deepseek-flash"].model["id"]


def route_spec(route: str) -> Route:
    try:
        return ROUTES[route]
    except KeyError:
        raise ValueError(f"unknown route {route!r}; expected one of {', '.join(sorted(ROUTES))}") from None


DEFAULT_RESERVE = 10.0
DEFAULT_TIMEOUT = 45 * 60
PASSTHROUGH_ENV = ("PATH", "LANG", "LC_ALL", "TZ", "SSL_CERT_FILE", "NODE_EXTRA_CA_CERTS",
                   "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy", "http_proxy",
                   "no_proxy", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE")


class LedgerRefused(RuntimeError):
    """The ledger will not admit another attempt."""


class RunnerStopped(BaseException):
    """A signal asked the runner to stop (`main` installs the handlers). The attempt ends
    uncertain and its exit record names the signal; `code` is the process exit status."""

    def __init__(self, name: str):
        super().__init__(name)
        self.signal = name
        self.code = 128 + signal.Signals[name].value


# --- runner liveness and exit records -----------------------------------------

ALIVE, GONE, ORPHAN, UNKNOWN = "alive", "gone", "orphan", "unknown"


@functools.cache
def _host() -> str:
    """This host as a process number means something on it: its name and, under /proc, its PID
    namespace. A process named on another host or namespace is never judged here."""
    try:
        return f"{os.uname().nodename} {os.readlink('/proc/self/ns/pid')}"
    except OSError:
        return os.uname().nodename


@functools.cache
def _boot_id() -> str:
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def process_state(pid: int) -> tuple[str, str]:
    """What makes `pid` the process it is now, and the state it is in: under /proc its start time
    since this host's boot and its state letter; elsewhere both as `ps` prints them. ("", "") when
    no such process exists. OSError when the table cannot be read: the process may well be alive."""
    if Path("/proc/self").exists():
        try:
            stat = Path(f"/proc/{pid}/stat").read_text()
        except (FileNotFoundError, ProcessLookupError):
            return "", ""
        # The command name may hold spaces or parentheses; the fields start after its closing
        # parenthesis, and the start time is the 20th of them.
        fields = stat[stat.rindex(")") + 2:].split()
        return f"{_boot_id()}:{fields[19]}", fields[0]
    # macOS: one process's start time and state as `ps` prints them; nothing for a process that is gone.
    with subprocess.Popen(["ps", "-o", "lstart=,stat=", "-p", str(pid)], stdout=subprocess.PIPE, text=True) as ps:
        listed = ps.communicate()[0].split()
    return (" ".join(listed[:-1]), listed[-1]) if listed else ("", "")


def process_identity(pid: int) -> dict:
    """Process `pid` as a later reader tells it from a later process with the same number, or the
    same number on another host."""
    return {"pid": pid, "started": process_state(pid)[0], "host": _host()}


@functools.cache
def _own_token() -> str:
    return process_state(os.getpid())[0]


def runner_identity() -> dict:
    """The running process (`process_identity`), as every record names its runner."""
    return {"pid": os.getpid(), "started": _own_token(), "host": _host()}


def liveness(identity) -> str:
    """Whether the process a record names (`process_identity`) is `alive`, `gone` or `unknown`.

    Gone: no process has its number now, another one has it (a later start time, or a later boot of
    this host), or it is a zombie. Unknown never counts as gone: the record names no process, or one
    on another host or PID namespace, or this host cannot read its process table."""
    if (not isinstance(identity, dict) or type(identity.get("pid")) is not int or not identity.get("started")
            or identity.get("host") != _host()):
        return UNKNOWN
    try:
        started, state = process_state(identity["pid"])
    except (OSError, ValueError, IndexError):
        return UNKNOWN
    return GONE if started != identity["started"] or state in ("Z", "X") else ALIVE


def exit_record(ledger: Path, attempt: str) -> Path:
    """Where an attempt's runner records how the attempt ended, beside the ledger."""
    return ledger.with_name(ledger.name + ".exits") / f"{attempt}.json"


def write_exit(ledger: Path, attempt: str, **fields) -> Path:
    """Write an attempt's exit record atomically: how the attempt ended, when, and the usage if known."""
    target = exit_record(ledger, attempt)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text(json.dumps(dict(attempt=attempt, ended=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                   **fields), indent=2, sort_keys=True) + "\n")
    os.replace(tmp, target)
    return target


# --- ledger -----------------------------------------------------------------

@contextlib.contextmanager
def _locked(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_suffix(path.suffix + ".lock")
    with open(lock, "a+") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        data = json.loads(path.read_text()) if path.exists() and path.stat().st_size else {}
        data.setdefault("attempts", {})
        yield data
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        os.replace(tmp, path)


def ledger_totals(data: dict) -> dict:
    settled = reserved = 0.0
    uncertain = []
    for attempt_id, row in data.get("attempts", {}).items():
        if row["state"] == "settled":
            settled += row["charge"]
        elif row["state"] == "reserved":
            reserved += row["reserve"]
        elif row["state"] == "uncertain":
            reserved += row["reserve"]
            uncertain.append(attempt_id)
    return {"settled": round(settled, 6), "reserved": round(reserved, 6), "uncertain": uncertain}


def reviewed_release(url, holder):
    """Require the original holder's owner-authored release, not free text."""
    match = re.fullmatch(r"https://github\.com/banodoco/astrid-dev/issues/(\d+)#issuecomment-(\d+)", str(url))
    if not match:
        return False
    issue, comment = match.groups()
    try:
        def gh(*args):
            return subprocess.run(["gh", "api", *args], check=True, capture_output=True,
                                  text=True, timeout=15).stdout
        login = json.loads(gh("user"))["login"]
        item = json.loads(gh(f"repos/banodoco/astrid-dev/issues/comments/{comment}"))
        body = item["body"]
        return (item["user"]["login"] == login
                and item["issue_url"].endswith(f"/repos/banodoco/astrid-dev/issues/{issue}")
                and "type: RELEASE" in body and f" holder: {holder}" in body
                and f":release:{holder} -->" in body and bool(re.search(r"stopp|defunct|timed out", body, re.I)))
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError):
        return False


def reviewed_history(sources, holder, pids, workspace):
    """Check pinned local logs or owner-authored comments identify the PIDs."""
    try:
        if not isinstance(sources, list) or not sources or len(sources) > 5:
            return False
        texts = []
        for source in sources:
            if source.get("kind") == "file":
                path = Path(source["path"])
                allowed = [(workspace / name).resolve() for name in ("logs", "archive")]
                if (not path.is_absolute() or path.is_symlink()
                        or not any(path.resolve().is_relative_to(root) for root in allowed)):
                    return False
                raw = path.read_bytes()
                if len(raw) > 1048576 or hashlib.sha256(raw).hexdigest() != source["sha256"]:
                    return False
                texts.append(raw.decode())
            elif source.get("kind") == "comment":
                url = source["url"]
                match = re.fullmatch(r"https://github\.com/banodoco/astrid-dev/issues/(\d+)#issuecomment-(\d+)", url)
                if not match:
                    return False
                def gh(*args):
                    return subprocess.run(["gh", "api", *args], check=True, capture_output=True,
                                          text=True, timeout=15).stdout
                login = json.loads(gh("user"))["login"]
                item = json.loads(gh(f"repos/banodoco/astrid-dev/issues/comments/{match[2]}"))
                if (item["user"]["login"] != login or not item["issue_url"].endswith(
                        f"/repos/banodoco/astrid-dev/issues/{match[1]}")):
                    return False
                texts.append(item["body"])
            else:
                return False
        text = "\n".join(texts)
        return holder in text and all(re.search(rf"(?<!\d){pid}(?!\d)", text) for pid in pids)
    except (OSError, KeyError, TypeError, ValueError, UnicodeError, subprocess.SubprocessError):
        return False


def verified_historical_stop(ledger, attempt_id, row, proof):
    """Check a pinned, operator-reviewed liveness record, never a charge."""
    try:
        if not isinstance(proof, dict) or set(proof) != {"path", "sha256"}:
            return False
        path = Path(proof["path"])
        directory = (ledger.parent / "stopped-evidence").resolve()
        if not path.is_absolute() or path.resolve().parent != directory or path.is_symlink():
            return False
        raw = path.read_bytes()
        if len(raw) > 32768 or hashlib.sha256(raw).hexdigest() != proof["sha256"]:
            return False
        doc = json.loads(raw)
        entry = doc["attempts"][attempt_id]
        pids = entry["pids"]
        if (doc.get("version") != 1 or doc.get("host") != _host() or doc.get("boot_id") != _boot_id()
                or doc.get("no_live_omp_observed") is not True
                or not isinstance(doc.get("checked_at"), (int, float))
                or not row.get("started", 0) <= doc["checked_at"] <= time.time()
                or entry.get("label") != row.get("label") or entry.get("started") != row.get("started")
                or not isinstance(entry.get("evidence"), list) or not entry["evidence"]
                or not reviewed_release(entry.get("release"), row["label"])
                or not isinstance(pids, list) or not pids or any(type(p) is not int or p < 2 for p in pids)):
            return False
        return (reviewed_history(entry["evidence"], row["label"], pids, ledger.parent.parent)
                and all(not state or state in ("Z", "X") for _, state in map(process_state, pids)))
    except (OSError, KeyError, TypeError, ValueError):
        return False


def check_reservation(data, ledger, ceiling, amount, label, allow_uncertain, owner_authority, first_delivery,
                      stopped_evidence=None):
    """Read-only preflight. Repeat under the ledger lock immediately before reserving."""
    # A local-only holder cannot acknowledge remotely. Retain the delivery fence
    # even if a controller dies before it can persist the attempt id.
    if first_delivery:
        if any(row.get("label") == label for row in data["attempts"].values()):
            raise LedgerRefused(f"{label} already has a delivery, reconcile before retry")
        if any(state != ALIVE and not (attempt in allow_uncertain and
               (state == GONE or state == UNKNOWN and owner_authority.strip()
                and verified_historical_stop(ledger, attempt, data["attempts"][attempt], stopped_evidence)))
               for attempt, state in open_attempts(data, ledger).items()):
            raise LedgerRefused("unverified provider attempt, reconcile before starting")
    totals = ledger_totals(data)
    if ((totals["uncertain"] or allow_uncertain or owner_authority)
            and (set(allow_uncertain) != set(totals["uncertain"])
                 or not totals["uncertain"] or not owner_authority.strip())):
        raise LedgerRefused("uncertain charge on " + ", ".join(totals["uncertain"])
                            + "; reconcile before starting another attempt")
    if totals["settled"] + totals["reserved"] + amount > ceiling + 1e-9:
        raise LedgerRefused(f"ceiling {ceiling:.2f}: settled {totals['settled']:.2f} + reserved "
                            f"{totals['reserved']:.2f} + {amount:.2f} would exceed it")
    return totals


def reserve(ledger: Path, ceiling: float, amount: float, label: str, route: str = "glm",
            *, allow_uncertain: tuple[str, ...] = (), owner_authority: str = "",
            first_delivery: bool = False, stopped_evidence=None) -> str:
    """Reserve ``amount`` against ``ceiling``; return the attempt ID or raise."""
    with _locked(ledger) as data:
        totals = check_reservation(data, ledger, ceiling, amount, label,
                                   allow_uncertain, owner_authority, first_delivery, stopped_evidence)
        attempt_id = f"{route_spec(route).attempt_prefix}{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{uuid.uuid4().hex[:8]}"
        data["attempts"][attempt_id] = {"label": label, "state": "reserved", "reserve": amount,
                                        "started": time.time(), "runner": runner_identity()}
        if totals["uncertain"]:
            data["attempts"][attempt_id]["owner_override"] = {"authority": owner_authority, "uncertain": sorted(totals["uncertain"])}
            if stopped_evidence is not None:
                data["attempts"][attempt_id]["owner_override"]["stopped_evidence_sha256"] = stopped_evidence["sha256"]
        return attempt_id


def settle(ledger: Path, attempt_id: str, charge: float | None, usage: dict | None, note: str = "") -> None:
    """Settle with a known charge, or mark uncertain when ``charge`` is None."""
    with _locked(ledger) as data:
        row = data["attempts"][attempt_id]
        row["finished"] = time.time()
        row["usage"] = usage
        row["note"] = note
        if charge is None:
            row["state"] = "uncertain"
        else:
            row["state"] = "settled"
            row["charge"] = round(charge, 6)


def name_worker(ledger: Path, attempt: str, worker: dict) -> None:
    """Record under `attempt` the worker its runner launched (`process_identity`), so that a later
    reader can tell a dead attempt from a runner that died and left omp running."""
    with _locked(ledger) as data:
        data["attempts"][attempt]["worker"] = worker


def reconcile(ledger: Path, attempt_id: str, charge: float, note: str) -> None:
    """Record a charge for an attempt whose charge is still open: uncertain, or reserved because
    its runner never settled it (from the provider's bill, or at the reserve for one that died)."""
    with _locked(ledger) as data:
        row = data["attempts"][attempt_id]
        if row["state"] not in ("reserved", "uncertain"):
            raise LedgerRefused(f"{attempt_id} is {row['state']}, not an open charge")
        row.update(state="settled", charge=round(charge, 6), note=note, reconciled=time.time())


def attempt_liveness(row: dict) -> str:
    """`alive`, `gone`, `orphan` or `unknown` for a ledger attempt: its runner's `liveness`, or
    `orphan` when the runner is gone but the worker it launched (`name_worker`) still runs. Unknown,
    which never counts as gone, when the runner or the worker cannot be read, and while no worker is
    named: a runner killed between launching omp and naming it left a worker that no record names.
    Such an attempt has no exit record, which is written only once omp has stopped, so `open_attempts`
    never settles it: it is reconciled by hand."""
    runner = liveness(row.get("runner"))
    if runner != GONE:
        return runner
    worker = liveness(row["worker"]) if row.get("worker") else UNKNOWN
    return ORPHAN if worker == ALIVE else worker


def open_attempts(data: dict, ledger: Path, label: str = "") -> dict[str, str]:
    """{attempt: state} of the attempts in ledger `data` whose charge is still open and that have no
    exit record, among `label`'s alone when it is named, each by `attempt_liveness`. Only a `gone`
    one, whose runner and named worker are both gone, may settle at its reserve (`recover_dead`); one
    whose worker is not named is unknown, since omp may run under it."""
    return {attempt_id: attempt_liveness(row) for attempt_id, row in data.get("attempts", {}).items()
            if row.get("state") in ("reserved", "uncertain") and (not label or row.get("label") == label)
            and not exit_record(ledger, attempt_id).exists()}


def recover_dead(ledger: Path, label: str = "") -> list[dict]:
    """Settle at its reserve every open attempt whose runner and named worker are gone, and record
    each as DIED.

    Such an attempt's charge is still open (reserved, or uncertain without an exit record) and
    nothing of it runs any more (`open_attempts`). An unknown charge is booked at the reserve
    (R61/R68), so the ledger's ceiling accounts for it and no later attempt is held by it. `label`
    limits this to one holder's attempts. Returns what was settled: attempt, label and charge."""
    if not ledger.exists():
        return []
    recovered = []
    with _locked(ledger) as data:
        for attempt_id, state in open_attempts(data, ledger, label).items():
            if state != GONE:
                continue  # Alive, an orphan whose worker still runs, or unknown.
            row = data["attempts"][attempt_id]
            row.update(state="settled", charge=round(row["reserve"], 6), reconciled=time.time(),
                       note="runner died with no exit record; unknown charge reconciled at the reserve (R61/R68)")
            recovered.append(dict(attempt=attempt_id, label=row["label"], charge=row["charge"]))
    for item in recovered:
        write_exit(ledger, item["attempt"], status="DIED", exit=None, usage=None)
    return recovered


# --- omp run ----------------------------------------------------------------

def models_yaml(base_url: str, model: str, route: str = "glm") -> str:
    spec = route_spec(route)
    provider = dict(spec.config, baseUrl=base_url, models=[dict(spec.model, id=model)])
    return json.dumps({"providers": {spec.provider: provider}}, indent=2) + "\n"


@dataclass
class RunResult:
    exit_code: int | None
    final_text: str
    usage: dict | None
    charge: float | None
    models: list[str]
    timed_out: bool


def parse_events(lines: list[str]) -> tuple[str, dict | None, list[str]]:
    """Return the final assistant text, summed token usage and models seen."""
    usage = {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0}
    seen_usage = False
    final_text = ""
    models: list[str] = []
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") != "message_end":
            continue
        message = event.get("message") or {}
        if message.get("role") != "assistant":
            continue
        if message.get("model") and message["model"] not in models:
            models.append(message["model"])
        raw = message.get("usage")
        if isinstance(raw, dict):
            seen_usage = True
            for key in usage:
                usage[key] += int(raw.get(key) or 0)
        texts = [part.get("text", "") for part in message.get("content") or []
                 if isinstance(part, dict) and part.get("type") == "text"]
        if texts:
            final_text = "\n".join(texts)
    return final_text, (usage if seen_usage else None), models


def charge_for(usage: dict, route: str = "glm") -> float:
    # Dispatch keeps the owner's conservative GLM rates until billing is reconciled.
    if route in ("glm", "deepseek-flash"):
        rates = ROUTES["glm"].model["cost"]
        inputs = usage["input"] + usage["cacheRead"] + usage["cacheWrite"]
        return (inputs * rates["input"] + usage["output"] * rates["output"]) / 1e6
    rates = route_spec(route).model["cost"]
    return sum(usage[key] * rates[key] for key in ("input", "output", "cacheRead", "cacheWrite")) / 1e6


def require_token(route: str = "glm") -> None:
    """Fail closed before any reservation when the Modal key is absent."""
    if not os.environ.get(KEY_ENV):
        raise RuntimeError(f"{KEY_ENV} must be set for the {route} route via Modal; "
                           f"without it the attempt fails closed and nothing is spent")


def run_omp(worktree: Path, prompt: str, base_url: str, model: str, timeout: int,
            omp: str = "omp", events_path: Path | None = None, route: str = "glm",
            on_spawn: Callable[[dict], None] | None = None) -> RunResult:
    worktree = worktree.resolve()
    spec = route_spec(route)
    require_token(route)
    home = Path(tempfile.mkdtemp(prefix="glm-home-"))
    try:
        agent_dir = home / "omp-config"
        agent_dir.mkdir()
        (agent_dir / "models.yml").write_text(models_yaml(base_url, model, route))
        env = {k: os.environ[k] for k in PASSTHROUGH_ENV if k in os.environ}
        env.update(HOME=str(home), PI_CODING_AGENT_DIR=str(agent_dir), **{KEY_ENV: os.environ[KEY_ENV]})
        cmd = [omp, "-p", "--mode", "json", "--model", f"{spec.provider}/{model}",
               "--cwd", str(worktree), prompt]
        timed_out = False
        # Give the child the event file itself: a parent crash must not discard
        # events already emitted into a pipe that only the parent could drain, and
        # `usage_so_far` reads what a stopped attempt wrote until then.
        # Never put stderr in this file: it may contain provider diagnostics.
        # Spawned rather than through `subprocess.run`, so that `on_spawn` can name omp while it runs: a
        # runner killed from here on leaves omp running, and `recover_dead` must tell that from a
        # dead attempt.
        with (open(events_path, "w+", encoding="utf-8") if events_path
              else tempfile.TemporaryFile(mode="w+", encoding="utf-8")) as events, \
             tempfile.TemporaryFile(mode="w+", encoding="utf-8") as errors:
            with subprocess.Popen(cmd, env=env, cwd=worktree, stdin=subprocess.DEVNULL,
                                  stdout=events, stderr=errors, text=True) as proc:
                if on_spawn:
                    on_spawn(process_identity(proc.pid))
                try:
                    proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    # As `subprocess.run` does: omp is stopped, and what it wrote until then is kept.
                    timed_out = True
                    proc.kill()
                except BaseException:
                    proc.kill()  # A stop signal raised in `wait`: omp must not outlive the runner.
                    raise
                exit_code = proc.returncode
            events.seek(0)
            stdout = events.read()
        final_text, usage, models = parse_events(stdout.splitlines())
        # A timeout can cut off a turn whose tokens were billed but not reported.
        mismatch = any(m not in (model, f"{spec.provider}/{model}") for m in models)
        charge = None if usage is None or timed_out or mismatch else charge_for(usage, route)
        return RunResult(exit_code, final_text, usage, charge, models, timed_out)
    finally:
        shutil.rmtree(home, ignore_errors=True)


def reserve_attempt(ledger: Path, ceiling: float, reserve_amount: float, label: str,
                    route: str = "glm", *, allow_uncertain: tuple[str, ...] = (),
                    owner_authority: str = "", first_delivery: bool = False, stopped_evidence=None) -> str:
    """The reservation half of ``run_with_ledger``. A missing token raises before
    any reservation, so nothing is spent or held, and ``LedgerRefused`` raises
    here, before any launch. A caller with a side effect that must not outlive a
    refusal reserves here first and runs the attempt with ``run_attempt``."""
    require_token(route)
    return reserve(ledger, ceiling, reserve_amount, label, route, allow_uncertain=allow_uncertain,
                   owner_authority=owner_authority, first_delivery=first_delivery, stopped_evidence=stopped_evidence)


def usage_so_far(events_path: Path | None, began: float) -> dict | None:
    """The usage an interrupted attempt already reported, when its event file was written during
    this run: none before the run, or when no usage event was written."""
    try:
        if events_path is None or events_path.stat().st_mtime < began:
            return None
        return parse_events(events_path.read_text().splitlines())[1]
    except OSError:
        return None


def run_attempt(worktree: Path, prompt: str, base_url: str, model: str, timeout: int,
                ledger: Path, attempt: str, route: str = "glm", omp: str = "omp",
                events_path: Path | None = None) -> RunResult:
    """Run one attempt reserved by ``reserve_attempt`` and settle it. Any runner
    error or stop signal leaves the reservation uncertain and re-raises, so every
    later attempt on the ledger holds until it is reconciled.

    Every way out writes the attempt's exit record beside the ledger after
    settling: a runner that leaves none has died, and ``recover_dead`` settles
    its open reservation at the reserve."""
    began = time.time()
    try:
        result = run_omp(worktree, prompt, base_url, model, timeout,
                         omp=omp, events_path=events_path, route=route,
                         on_spawn=lambda worker: name_worker(ledger, attempt, worker))
    except BaseException as exc:
        # The reservation settles first: a stop between the two leaves an open charge with no
        # record, which is what a dead runner leaves, and `recover_dead` settles that at the reserve.
        usage = usage_so_far(events_path, began)
        stopped = getattr(exc, "signal", None)
        settle(ledger, attempt, None, usage,
               note=f"runner stopped by {stopped}" if stopped else f"runner error: {type(exc).__name__}")
        write_exit(ledger, attempt, exit=None, signal=stopped, error=type(exc).__name__, usage=usage)
        raise
    note = "timeout" if result.timed_out else f"exit {result.exit_code}"
    settle(ledger, attempt, result.charge, result.usage, note=note)
    write_exit(ledger, attempt, exit=result.exit_code, timed_out=result.timed_out,
               usage=result.usage, charge=result.charge, models=result.models)
    return result


def run_with_ledger(worktree: Path, prompt: str, base_url: str, model: str, timeout: int,
                    ledger: Path, ceiling: float, reserve_amount: float, label: str,
                    route: str = "glm", omp: str = "omp",
                    events_path: Path | None = None, allow_uncertain: tuple[str, ...] = (),
                    owner_authority: str = "") -> tuple[str, RunResult]:
    """Reserve, run one attempt and settle it. A missing token raises before
    any reservation, so nothing is spent or held; ``LedgerRefused`` raises
    before launch; any other runner error leaves the reservation uncertain
    and re-raises, so every later attempt on the ledger holds until it is
    reconciled."""
    attempt = reserve_attempt(ledger, ceiling, reserve_amount, label, route, allow_uncertain=allow_uncertain, owner_authority=owner_authority)
    return attempt, run_attempt(worktree, prompt, base_url, model, timeout, ledger, attempt,
                                route=route, omp=omp, events_path=events_path)


def default_base_url(route: str) -> str:
    return route_spec(route).config["baseUrl"]


def default_model(route: str) -> str:
    return route_spec(route).model["id"]


def unverified(row: dict) -> str:
    """Why an open attempt cannot be judged on this host, for the line that names it."""
    runner = row.get("runner") or {}
    host = runner.get("host")
    if not host:
        return "with no runner identity"
    if host != _host():
        return f"whose runner is on {host}"
    if liveness(runner) == GONE and not row.get("worker"):
        return "whose runner died before it named its worker"
    return "whose runner or worker cannot be read on this host"


def recover_command(ledger: Path, label: str = "") -> int:
    """The `recover` step: one `RECOVERED <label>` line per attempt settled at its reserve. To
    stderr, one `ORPHAN` line per open attempt whose runner is gone but whose worker still runs, and
    one `UNVERIFIED` line per open attempt that cannot be judged on this host: one whose worker is
    not named, or whose runner or worker cannot be read here. Both are reconciled by hand, the
    orphan once its worker is stopped."""
    data = json.loads(ledger.read_text()) if ledger.exists() else {}
    for attempt_id, state in sorted(open_attempts(data, ledger, label).items()):
        row = data["attempts"][attempt_id]
        hand = f"reconcile --attempt {attempt_id} --charge <USD> --note <bill>"
        if state == ORPHAN:
            print(f"ORPHAN {row['label']} ({attempt_id}): runner {row['runner']['pid']} is gone but its worker "
                  f"{row['worker']['pid']} still runs; stop it, then reconcile it by hand: {hand}", file=sys.stderr)
        elif state == UNKNOWN:
            print(f"UNVERIFIED {row['label']} ({attempt_id}): open {row['state']} charge {unverified(row)}; "
                  f"reconcile it by hand: {hand}", file=sys.stderr)
    for item in recover_dead(ledger, label):
        print(f"RECOVERED {item['label']} ({item['attempt']}) settled at its reserve, "
              f"USD {item['charge']:.2f}")
    return 0


# --- CLI --------------------------------------------------------------------

def child_command(script, args):
    """The command that starts `script` again with `args` in a child process: this interpreter with the options
    it was itself started with, then the script by absolute path, so the command holds from any working
    directory. `sys.orig_argv` has those options before the script, and the script is followed there by exactly
    what `sys.argv` holds: `python3 -W ignore script.py` gives `-W ignore`. An interpreter whose command line
    does not end in `sys.argv` gives none."""
    original = list(getattr(sys, "orig_argv", None) or [])
    at = len(original) - len(sys.argv)  # Where in `original` the script is.
    return [sys.executable, *(original[1:at] if 0 < at < len(original) else []),
            str(Path(script).resolve()), *args]


def detached_run(args, argv):
    """`--detach`: the same command again with `--detached`, in a session of its own with its output in a log
    beside the ledger. Returns at once with one JSON line naming the runner's PID and its log. The attempt
    then runs and settles as one started in the foreground does, and outlives the turn whose tool call
    started it: a harness that ends that call kills its process tree, not a session of its own."""
    logs = args.ledger.with_name(args.ledger.name + ".logs")
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{os.getpid()}.log"
    with open(log, "a", encoding="utf-8") as output:
        child = subprocess.Popen(child_command(__file__, [*argv, "--detached"]),
                                 stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                                 start_new_session=True)
    print(json.dumps(dict(detached=True, pid=child.pid, log=str(log.resolve()))))
    return 0


def main(argv: list[str] | None = None) -> int:
    command = sys.argv[1:] if argv is None else list(argv)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Run one attempt")
    run.add_argument("--worktree", type=Path, required=True)
    run.add_argument("--prompt-file", type=Path, required=True)
    run.add_argument("--ledger", type=Path, required=True)
    run.add_argument("--ceiling", type=float, required=True, help="Total USD for this ledger")
    run.add_argument("--reserve", type=float, default=DEFAULT_RESERVE)
    run.add_argument("--label", required=True, help="Holder or card, e.g. timeline-format-129-OCD-9b-x1")
    run.add_argument("--output", type=Path, required=True, help="File for the final message")
    run.add_argument("--events", type=Path, help="File for the raw JSON event stream")
    run.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    run.add_argument("--route", choices=sorted(ROUTES),
                     help="Catalog route (default glm)")
    run.add_argument("--base-url", default=None)
    run.add_argument("--model", help="Catalog provider/id or model ID for the selected route")
    run.add_argument("--omp", default="omp")
    run.add_argument("--allow-uncertain", action="append", default=[], metavar="ATTEMPT_ID")
    run.add_argument("--owner-authority", default="", help="Recorded owner authorization reference")
    run.add_argument("--detach", action="store_true",
                     help="start the attempt in a session of its own and return at once with one JSON line naming "
                          "its PID and log, so the attempt outlives the turn that ran this command")
    run.add_argument("--detached", action="store_true", help=argparse.SUPPRESS)  # The run --detach started.

    status = sub.add_parser("status", help="Print ledger totals")
    status.add_argument("--ledger", type=Path, required=True)

    fix = sub.add_parser("reconcile", help="Settle an open attempt from the provider's bill or at its reserve")
    fix.add_argument("--ledger", type=Path, required=True)
    fix.add_argument("--attempt", required=True)
    fix.add_argument("--charge", type=float, required=True)
    fix.add_argument("--note", required=True)

    dead = sub.add_parser("recover", help="Settle at the reserve every attempt whose runner died")
    dead.add_argument("--ledger", type=Path, required=True)
    dead.add_argument("--label", default="", help="Only the attempts of this holder")

    args = parser.parse_args(command)
    if args.command == "run" and args.detach and not args.detached:
        # A run started with --detached keeps --detach on its command line and is itself the detached run.
        return detached_run(args, command)
    if args.command == "status":
        data = json.loads(args.ledger.read_text()) if args.ledger.exists() else {}
        print(json.dumps(ledger_totals(data), indent=2))
        return 0
    if args.command == "reconcile":
        reconcile(args.ledger, args.attempt, args.charge, args.note)
        return 0
    if args.command == "recover":
        return recover_command(args.ledger, args.label)

    if args.model and not args.base_url:
        matches = [key for key, spec in ROUTES.items()
                   if args.model in (spec.model["id"], f"{spec.provider}/{spec.model['id']}")]
        if len(matches) != 1 or (args.route and args.route != matches[0]):
            parser.error("use an exact catalog model or provider/id matching the selected route")
        args.route, args.model = matches[0], None
    args.route = args.route or "glm"
    args.base_url = args.base_url or default_base_url(args.route)
    args.model = args.model or default_model(args.route)
    if not args.base_url or not args.model:
        parser.error("missing endpoint or model ID in the Modal catalog")
    if not args.worktree.is_dir():
        parser.error(f"worktree {args.worktree} does not exist")
    prompt = args.prompt_file.read_text()

    def stop(signum, _frame):
        # The default action would end the process at once: omp would outlive it and the ledger
        # would keep an open reservation. Raised instead, the attempt ends through `run_attempt`,
        # which stops omp, settles the reservation and writes the exit record.
        raise RunnerStopped(signal.Signals(signum).name)

    for name in ("SIGTERM", "SIGHUP", "SIGINT", "SIGQUIT"):
        # A signal the parent left ignored stays so (`nohup` does that to SIGHUP): a hangup must not
        # end an attempt its owner asked to survive it.
        if signal.getsignal(getattr(signal, name)) is not signal.SIG_IGN:
            signal.signal(getattr(signal, name), stop)
    try:
        attempt, result = run_with_ledger(
            args.worktree, prompt, args.base_url, args.model, args.timeout,
            args.ledger, args.ceiling, args.reserve, args.label,
            route=args.route, omp=args.omp, events_path=args.events,
            allow_uncertain=tuple(args.allow_uncertain), owner_authority=args.owner_authority)
    except LedgerRefused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 3
    except RunnerStopped as exc:
        print(f"STOPPED: {exc}; the attempt's charge is uncertain in {args.ledger}, "
              "reconcile it before the next attempt", file=sys.stderr)
        return exc.code
    args.output.write_text(result.final_text)
    print(json.dumps({"attempt": attempt, "exit": result.exit_code, "timed_out": result.timed_out,
                      "models": result.models, "usage": result.usage, "charge": result.charge,
                      "exit_record": str(exit_record(args.ledger, attempt))}))
    if result.charge is None:
        print(f"HOLD: charge uncertain; reconcile before the next {route_spec(args.route).short} attempt",
              file=sys.stderr)
        return 4
    return 0 if result.exit_code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
