#!/usr/bin/env python3
"""Operator tooling for historical stopped-process evidence.

An attempt whose runner identity can no longer be read on this host is `unknown`
to ``glm_runner.open_attempts``: no record names a process that could be judged
gone, so ``recover_dead`` will not settle it and the ledger keeps its charge
open. ``glm_runner.verified_historical_stop`` accepts a pinned, operator-reviewed
liveness record instead, but only one that carries this host, this boot, a real
observation time, the attempt's exact identity, an owner-authored release and
pinned history for the original PIDs, and only while those PIDs are absent or
zombies.

This tool builds exactly that record. It is explicit opt-in: it reads one
user-supplied JSON specification naming the ledger, the exact uncertain attempts
and, for each, the original holder, the original PIDs, the pinned history
sources and the owner-authored release URL. Under the scheduler, admission and
ledger locks, held in that order and never waited for, it re-reads the ledger,
matches each named attempt to its exact uncertain row and its currently-unknown
open attempt, verifies the release and history with the runner's own helpers,
confirms the original PIDs are absent or zombies in this host and PID namespace,
scans the host for live omp clients or daemons, and refuses on any ambiguous or
live state.

It never writes the ledger, an attempt, a receipt or an existing certificate. It
writes one new certificate atomically, create-exclusive and mode 0600, under
``<state>/stopped-evidence/``, and prints its path and SHA-256 for an explicitly
authorized per-card ``uncertain_override``. It makes no network write, board
post, PR, push, hosted CI call, GPU call, paid inference call or model call, and
it never retries, closes a task or fabricates an exit or usage record.

    python scripts/stopped_evidence.py --spec stopped-evidence-spec.json
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import glm_runner

TOOL = "scripts/stopped_evidence.py"
EVIDENCE_DIR = "stopped-evidence"
# ``verified_historical_stop`` refuses a record larger than this; refuse earlier
# with a clear reason rather than writing one that can never be accepted.
MAX_RECORD = 32768
SPEC_FIELDS = {"version", "ledger", "output", "attempts"}
ATTEMPT_FIELDS = {"attempt", "holder", "started", "pids", "evidence", "release"}


class EvidenceRefused(RuntimeError):
    """The evidence cannot be established safely. Nothing was written."""


# --- process table ----------------------------------------------------------

def _is_omp(name: str) -> bool:
    """Whether a process name is the omp client or daemon. The client is ``omp``; a daemon
    renames itself ``omp daemon`` (``comm`` is truncated by the kernel, so match its prefix)."""
    return name in ("omp", "__omp_worker_daemon") or name.startswith("omp ")


def live_omp_processes(table: Path = Path("/proc")) -> list[int]:
    """PIDs of live omp clients or daemons on this host, sorted.

    Raises ``EvidenceRefused`` when the process table cannot be read: a host that cannot be
    inspected is never evidence that nothing is running."""
    if not table.is_dir():
        raise EvidenceRefused("cannot read the process table on this host")
    try:
        pids = sorted(int(entry.name) for entry in table.iterdir() if entry.name.isdigit())
    except OSError as exc:
        raise EvidenceRefused(f"cannot read the process table: {exc}") from None
    found = []
    for pid in pids:
        try:
            _, state = glm_runner.process_state(pid)
            if not state or state in ("Z", "X"):
                continue  # Gone and zombie processes cannot execute or spawn.
            comm = (table / str(pid) / "comm").read_text(errors="replace").strip()
            argv = (table / str(pid) / "cmdline").read_bytes().split(b"\0")
        except FileNotFoundError:
            continue  # The process ended while it was being read.
        except OSError as exc:
            raise EvidenceRefused(f"cannot inspect process {pid}: {exc}") from None
        names = [comm] + [os.path.basename(part.decode(errors="replace")) for part in argv if part]
        if any(_is_omp(name) for name in names):
            found.append(pid)
    return found


# --- specification ----------------------------------------------------------

def validate_spec(spec) -> dict:
    """The user-supplied specification, checked for shape only. It names the ledger, an optional
    output file name, and one entry per exact uncertain attempt."""
    if not isinstance(spec, dict):
        raise EvidenceRefused("the specification must be a JSON object")
    unknown = set(spec) - SPEC_FIELDS
    if unknown:
        raise EvidenceRefused(f"unknown specification fields: {', '.join(sorted(unknown))}")
    if spec.get("version") != 1:
        raise EvidenceRefused("the specification must name version 1")
    ledger = spec.get("ledger")
    if not isinstance(ledger, str) or not ledger or not Path(ledger).is_absolute():
        raise EvidenceRefused("the specification must name an absolute ledger path")
    output = spec.get("output")
    if output is not None and (not isinstance(output, str) or not output
                               or Path(output).name != output or output in (".", "..")):
        raise EvidenceRefused("output must be a plain file name inside the evidence directory")
    attempts = spec.get("attempts")
    if not isinstance(attempts, list) or not attempts:
        raise EvidenceRefused("the specification must name at least one attempt")
    seen = set()
    for item in attempts:
        if not isinstance(item, dict):
            raise EvidenceRefused("each attempt must be an object")
        extra = set(item) - ATTEMPT_FIELDS
        if extra:
            raise EvidenceRefused(f"unknown attempt fields: {', '.join(sorted(extra))}")
        attempt, holder = item.get("attempt"), item.get("holder")
        if not isinstance(attempt, str) or not attempt:
            raise EvidenceRefused("each attempt must name its ledger attempt id")
        if attempt in seen:
            raise EvidenceRefused(f"{attempt} is named twice")
        seen.add(attempt)
        if not isinstance(holder, str) or not holder:
            raise EvidenceRefused(f"{attempt} must name its holder")
        pids = item.get("pids")
        if (not isinstance(pids, list) or not pids
                or any(type(pid) is not int or pid < 2 for pid in pids)):
            raise EvidenceRefused(f"{attempt} must name its original PIDs as whole numbers")
        if "started" in item and (isinstance(item["started"], bool)
                                  or not isinstance(item["started"], (int, float))):
            raise EvidenceRefused(f"{attempt} started must be a number")
        evidence = item.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise EvidenceRefused(f"{attempt} must name its pinned history sources")
        release = item.get("release")
        if not isinstance(release, str) or not release:
            raise EvidenceRefused(f"{attempt} must name its owner-authored release URL")
    return spec


def default_name(spec: dict) -> str:
    """A stable file name for one set of attempts, so a repeated run refuses to overwrite."""
    key = "|".join(sorted(item["attempt"] for item in spec["attempts"]))
    return f"stopped-evidence-{hashlib.sha256(key.encode()).hexdigest()[:16]}.json"


# --- locks ------------------------------------------------------------------

@contextlib.contextmanager
def _locks(folder: Path, ledger: Path):
    """Hold the scheduler, admission and ledger locks, in that order, without waiting.

    A lock that is already held is another pass, supervisor or runner: refuse rather than
    queue behind it, so the evidence is never built against a moving ledger."""
    paths = [folder / "scheduler.lock", folder / "admission.lock",
             ledger.with_suffix(ledger.suffix + ".lock")]
    handles = []
    try:
        for path in paths:
            path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            handle = open(path, "a")
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                handle.close()
                raise EvidenceRefused(f"{path.name} is held; refusing to write evidence") from None
            handles.append(handle)
        yield
    finally:
        for handle in reversed(handles):
            with contextlib.suppress(OSError):
                fcntl.flock(handle, fcntl.LOCK_UN)
            handle.close()


# --- record -----------------------------------------------------------------

def _read_ledger(ledger: Path) -> tuple[bytes, dict]:
    if not ledger.is_file():
        raise EvidenceRefused(f"no ledger at {ledger}")
    try:
        raw = ledger.read_bytes()
        data = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise EvidenceRefused(f"unreadable ledger {ledger}: {exc}") from None
    if not isinstance(data, dict) or not isinstance(data.get("attempts"), dict):
        raise EvidenceRefused(f"ledger {ledger} has no attempts")
    return raw, data


def build_record(spec: dict, ledger: Path, data: dict, *, spec_sha256: str, ledger_sha256: str,
                 now: float) -> dict:
    """The certificate ``verified_historical_stop`` accepts, or ``EvidenceRefused``.

    Every named attempt must be an exact uncertain row in the ledger and a currently-unknown
    open attempt: a runner identity that reads `alive` or `orphan` is not historical, and one
    that reads `gone` is reconciled by ``recover_dead`` instead."""
    open_states = glm_runner.open_attempts(data, ledger)
    workspace = ledger.parent.parent
    entries = {}
    for item in spec["attempts"]:
        attempt, holder = item["attempt"], item["holder"]
        row = data["attempts"].get(attempt)
        if not isinstance(row, dict):
            raise EvidenceRefused(f"{attempt} is not in the ledger")
        if row.get("state") != "uncertain":
            raise EvidenceRefused(f"{attempt} is {row.get('state')!r}, not an uncertain charge")
        if row.get("label") != holder:
            raise EvidenceRefused(f"{attempt} is held by {row.get('label')!r}, not {holder!r}")
        started = row.get("started")
        if isinstance(started, bool) or not isinstance(started, (int, float)):
            raise EvidenceRefused(f"{attempt} has no readable start time")
        if "started" in item and item["started"] != started:
            raise EvidenceRefused(f"{attempt} started {started!r}, not the pinned {item['started']!r}")
        if started > now:
            raise EvidenceRefused(f"{attempt} starts after the observation time")
        if open_states.get(attempt) != glm_runner.UNKNOWN:
            raise EvidenceRefused(f"{attempt} is {open_states.get(attempt)!r}, not an unknown open attempt")
        pids = item["pids"]
        for pid in pids:
            state = glm_runner.process_state(pid)[1]
            if state and state not in ("Z", "X"):
                raise EvidenceRefused(f"{attempt} original pid {pid} is live ({state})")
        if not glm_runner.reviewed_release(item["release"], holder):
            raise EvidenceRefused(f"{attempt} has no owner-authored release for {holder!r}")
        if not glm_runner.reviewed_history(item["evidence"], holder, pids, workspace):
            raise EvidenceRefused(f"{attempt} has no pinned history identifying {holder!r} and {pids}")
        entries[attempt] = {"label": holder, "started": started, "state": "uncertain",
                            "pids": list(pids), "evidence": item["evidence"], "release": item["release"]}
    return {
        "version": 1,
        "host": glm_runner._host(),
        "boot_id": glm_runner._boot_id(),
        "checked_at": now,
        "no_live_omp_observed": True,
        "provenance": {
            "tool": TOOL,
            "spec_sha256": spec_sha256,
            "ledger": str(ledger),
            "ledger_sha256": ledger_sha256,
            "generated_at": datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        "attempts": entries,
    }


def write_record(directory: Path, name: str, raw: bytes) -> Path:
    """Create ``directory/name`` atomically, create-exclusive and mode 0600.

    The bytes are written and fsynced to a private temporary file, then linked into place, which
    fails rather than replacing an existing certificate. A failed write leaves no destination."""
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise EvidenceRefused(f"{directory} is not a directory")
    directory.mkdir(parents=True, mode=0o700, exist_ok=True)
    target = directory / name
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".stopped-evidence-", suffix=".tmp")
    try:
        os.fchmod(fd, 0o600)
        os.close(fd)
        with open(tmp, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(tmp, target)
        except FileExistsError:
            raise EvidenceRefused(f"refusing to overwrite existing evidence {target}") from None
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise
    os.unlink(tmp)
    return target


# --- entry point ------------------------------------------------------------

def establish(spec_path, *, now: float | None = None) -> dict:
    """Build and write one stopped-evidence certificate from ``spec_path``.

    Returns ``{"path", "sha256", "attempts", "checked_at"}``: the path and digest are the exact
    ``uncertain_override.stopped_evidence`` the dispatcher re-reads."""
    spec_file = Path(spec_path)
    try:
        raw_spec = spec_file.read_bytes()
    except OSError as exc:
        raise EvidenceRefused(f"cannot read specification {spec_file}: {exc}") from None
    try:
        spec = validate_spec(json.loads(raw_spec))
    except ValueError as exc:
        raise EvidenceRefused(f"invalid specification {spec_file}: {exc}") from None
    ledger = Path(spec["ledger"]).resolve()
    folder = ledger.parent
    with _locks(folder, ledger):
        raw_ledger, data = _read_ledger(ledger)
        live = live_omp_processes()
        if live:
            raise EvidenceRefused(f"live omp client or daemon on this host: {sorted(live)}")
        moment = time.time() if now is None else now
        record = build_record(spec, ledger, data, spec_sha256=hashlib.sha256(raw_spec).hexdigest(),
                              ledger_sha256=hashlib.sha256(raw_ledger).hexdigest(), now=moment)
        raw = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
        if len(raw) > MAX_RECORD:
            raise EvidenceRefused(f"evidence record is {len(raw)} bytes, over the {MAX_RECORD} limit")
        if ledger.read_bytes() != raw_ledger:
            raise EvidenceRefused("the ledger changed while the evidence was being prepared")
        path = write_record(folder / EVIDENCE_DIR, spec.get("output") or default_name(spec), raw)
    return {"path": str(path), "sha256": hashlib.sha256(raw).hexdigest(),
            "attempts": sorted(record["attempts"]), "checked_at": record["checked_at"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build one pinned stopped-evidence certificate "
                                                 "for explicitly named uncertain ledger attempts.")
    parser.add_argument("--spec", required=True, help="JSON specification of the stopped attempts")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        result = establish(args.spec)
    except (EvidenceRefused, OSError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
