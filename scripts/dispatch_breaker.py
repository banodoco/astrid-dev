"""Durable retry breaker for the dispatcher.

A worker route that answers a request with a deterministic provider `400` will answer it the
same way next pass: quarantine that route, so no card spends another start on it. A card whose
attempts keep ending the same way is stopped on its own: the lane, and every other card, keeps
dispatching. Both survive a restart because the record is a file in the dispatcher's state
directory, written under its own lock, and neither lifts without an explicit `clear`.

The record keeps only a normalised fingerprint of each failure, never the failure text: a
provider error can carry a request body or a credential. It lives under `<state>/aux/`, never
among the receipts: the dispatcher reads every `*.json` in the state root as a receipt, and a
half-written or foreign file there would refuse every pass of the lane.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

AUX = "aux"  # Auxiliary state, outside the receipt directory the dispatcher scans.
NAME = "breakers.json"
PROVIDER_400 = "provider-400"  # `ember_runner.PROVIDER_400`: the typed class a real worker run reports.
CARD_STOP_AFTER = 2  # Identical failures in a row that stop one card.
FAILED = frozenset({"BLOCKED", "RECONCILE", "DIED"})
SUCCEEDED = frozenset({"READY-PROOF", "PROOF_PENDING"})

_VOLATILE = re.compile(r"(?i)0x[0-9a-f]+|\b[0-9a-f]{7,}\b|(?:/[^\s/'\"]+){2,}|\d+")


class Tripped(ValueError):
    """The breaker refuses this card or route until its owner clears it."""


def fingerprint(reason: str | None, error_class: str | None = None) -> str:
    """The failure's class and its text with ids, paths and numbers removed, hashed: equal for
    repeats of one fault."""
    text = _VOLATILE.sub("#", (reason or "").lower())
    return hashlib.sha256(f"{error_class or ''}|{' '.join(text.split())[:400]}".encode()).hexdigest()[:16]


def aux_dir(folder: Path) -> Path:
    return Path(folder) / AUX


def path(folder: Path) -> Path:
    return aux_dir(folder) / NAME


def _read(target: Path) -> dict:
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"routes": {}, "cards": {}}
    except (OSError, ValueError):
        # An unreadable record must not read as "nothing tripped": the pass refuses until it is repaired.
        raise Tripped(f"retry breaker record {target.name} is unreadable; repair or clear it")
    if (not isinstance(data, dict) or not isinstance(data.get("routes"), dict)
            or not isinstance(data.get("cards"), dict)):
        raise Tripped(f"retry breaker record {target.name} is malformed; repair or clear it")
    return data


def write_atomic(target: Path, data: dict) -> None:
    """Replace `target` with `data` whole or not at all: a temporary file beside it, flushed to disk,
    then renamed. An interrupted write leaves the old record and a `.tmp` file nothing reads."""
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            json.dump(data, out, sort_keys=True)
            out.flush()
            os.fsync(out.fileno())
        os.replace(name, target)
        directory = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    except BaseException:
        try:
            os.unlink(name)
        except OSError:
            pass
        raise


_write = write_atomic


class _Locked:
    def __init__(self, folder: Path):
        self.folder = Path(folder)

    def __enter__(self):
        aux_dir(self.folder).mkdir(mode=0o700, parents=True, exist_ok=True)
        self.lock = (aux_dir(self.folder) / "breakers.lock").open("a")
        fcntl.flock(self.lock, fcntl.LOCK_EX)
        return path(self.folder)

    def __exit__(self, *exc):
        self.lock.close()


def check(folder: Path, key: str, route: str) -> None:
    """Refuse a card the breaker holds: its route is quarantined or the card itself is stopped."""
    with _Locked(folder) as target:
        data = _read(target)
    if (held := data["routes"].get(route)) is not None:
        raise Tripped(f"route {route} is quarantined after a deterministic provider 400 "
                      f"({held['count']} seen, since {held['since']}); change the route or clear the breaker")
    if (held := data["cards"].get(key)) is not None and held["count"] >= CARD_STOP_AFTER:
        raise Tripped(f"{key} stopped after {held['count']} identical failures "
                      f"(fingerprint {held['fingerprint']}, last {held['last']}); fix the cause or clear the breaker")


def observe(folder: Path, key: str, route: str, status: str, reason: str | None, *,
            error_class: str | None = None, now: datetime | None = None) -> None:
    """Fold one finished attempt in. A delivered result clears the card's streak; a failure extends
    it only when it is the same failure as the last one. Only `error_class`, the label a real worker
    run attaches when its model provider itself answered HTTP 400, quarantines the route: a
    failure's text, or a 400 from GitHub, never does."""
    if status not in FAILED and status not in SUCCEEDED:
        return  # Still running, or a state this breaker does not judge.
    stamp = (now or datetime.now(timezone.utc)).isoformat()
    with _Locked(folder) as target:
        data = _read(target)
        if status in SUCCEEDED:
            if data["cards"].pop(key, None) is not None:
                _write(target, data)
            return
        current = fingerprint(reason, error_class)
        streak = data["cards"].get(key)
        count = streak["count"] + 1 if streak and streak["fingerprint"] == current else 1
        data["cards"][key] = dict(fingerprint=current, count=count, last=stamp, route=route)
        if error_class == PROVIDER_400:
            held = data["routes"].get(route)
            data["routes"][route] = dict(since=held["since"] if held else stamp, fingerprint=current,
                                         count=held["count"] + 1 if held else 1)
        _write(target, data)


def clear(folder: Path, target_name: str) -> bool:
    """Lift one card (`plan/card`) or one route (`provider/model`). True when something was held."""
    with _Locked(folder) as target:
        data = _read(target)
        removed = False
        for section in ("cards", "routes"):
            removed = data[section].pop(target_name, None) is not None or removed
        if removed:
            _write(target, data)
        return removed


def snapshot(folder: Path) -> dict:
    with _Locked(folder) as target:
        return _read(target)
