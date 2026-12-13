"""Budget guard and persistent ledger for the Plan 133 Modal smoke test.

Pure standard library: no Modal import, no network. smoke.py, dry runs and the
offline tests all use this module.

PRICE TABLE
-----------
Source: https://modal.com/pricing, read on 2026-12-13 (public pricing page, no
account call). Per-second list prices, USD:

    GPU  L40S 0.000553 | A10 0.000275 | L4 0.000206 | T4 0.000150
         A100-40GB 0.000608 | A100-80GB 0.000747 | RTX-PRO-6000 0.000942
         H100 0.001192 | H200 0.001386 | B200 0.002081 | B300 0.002497
    CPU  0.0000131 per physical core per second (min 0.125 core)
    RAM  0.00000222 per GiB per second
    Volume storage 0.09 per GiB-month (first 1 TiB per month free)
    Egress 0.04 per GiB
    Multipliers: region selection 1.15-1.75x; non-preemptible 3x (CPU/RAM
    only, and not available for GPU functions). This script selects no region
    and leaves preemption at its default, so base prices apply.

Conservative choices on top of the list price:
  * seconds are the CLIENT's wall clock from spawn to result, which includes
    queueing and cold start and is never shorter than the billed time;
  * every stage is multiplied by SAFETY_FACTOR (1.25);
  * image build billing is not stated on the pricing page; it is charged at
    UNVERIFIED_BUILD_RATE (0.0002 USD/s, about 8 cores + 32 GiB at list price);
  * storage is charged as one day of the full model volume per attempt even
    though it is inside the 1 TiB free allowance;
  * an attempt the ledger did not see finish counts at its full worst case
    until an operator closes it with the real figure from the Modal dashboard.
"""
from __future__ import annotations

import contextlib
import datetime as _dt
import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator, Mapping

try:  # POSIX advisory lock; the smoke session is Linux.
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None  # type: ignore[assignment]

PRICE_SOURCE = "https://modal.com/pricing"
PRICE_READ_ON = "2026-12-13"

GPU_USD_PER_SECOND: dict[str, float] = {
    "T4": 0.000150,
    "L4": 0.000206,
    "A10": 0.000275,
    "L40S": 0.000553,
    "A100-40GB": 0.000608,
    "A100-80GB": 0.000747,
    "RTX-PRO-6000": 0.000942,
    "H100": 0.001192,
    "H200": 0.001386,
    "B200": 0.002081,
    "B300": 0.002497,
}
CPU_USD_PER_CORE_SECOND = 0.0000131
RAM_USD_PER_GIB_SECOND = 0.00000222
STORAGE_USD_PER_GIB_MONTH = 0.09
EGRESS_USD_PER_GIB = 0.04
UNVERIFIED_BUILD_RATE = 0.0002
SAFETY_FACTOR = 1.25

HARD_CAP_USD = 20.0   # never exceeded across all attempts, cannot be raised
STOP_USD = 15.0       # stop and report; may be lowered with MODAL_SMOKE_STOP_USD

LEDGER_SCHEMA = "astrid.plan133.modal-smoke-ledger/v1"
LEDGER_ENV = "MODAL_SMOKE_LEDGER"
DEFAULT_LEDGER = "modal-smoke-ledger.json"


class BudgetRefused(RuntimeError):
    """An attempt (or a stage of one) would cross the stop line."""


class LedgerError(RuntimeError):
    """The ledger file is unreadable or inconsistent; nothing may start."""


@dataclass(frozen=True)
class Resources:
    gpu: str | None = None
    cpu_cores: float = 1.0
    memory_gib: float = 1.0

    def usd_per_second(self) -> float:
        gpu = 0.0
        if self.gpu is not None:
            if self.gpu not in GPU_USD_PER_SECOND:
                raise BudgetRefused(f"no verified price for GPU {self.gpu!r}; refusing to estimate")
            gpu = GPU_USD_PER_SECOND[self.gpu]
        return gpu + self.cpu_cores * CPU_USD_PER_CORE_SECOND + self.memory_gib * RAM_USD_PER_GIB_SECOND


@dataclass(frozen=True)
class Stage:
    """One billed stage. `cap_seconds` is the most it can run before a hard stop."""

    name: str
    cap_seconds: float
    rate_usd_per_second: float

    def usd(self, seconds: float) -> float:
        return round(max(0.0, seconds) * self.rate_usd_per_second * SAFETY_FACTOR, 6)

    @property
    def worst_case_usd(self) -> float:
        return self.usd(self.cap_seconds)


@dataclass(frozen=True)
class AttemptPlan:
    stages: tuple[Stage, ...]
    storage_gib: float
    egress_cap_gib: float

    @property
    def fixed_usd(self) -> float:
        storage = self.storage_gib * STORAGE_USD_PER_GIB_MONTH / 30.0
        egress = self.egress_cap_gib * EGRESS_USD_PER_GIB
        return round((storage + egress) * SAFETY_FACTOR, 6)

    @property
    def worst_case_usd(self) -> float:
        return round(sum(s.worst_case_usd for s in self.stages) + self.fixed_usd, 6)

    def stage(self, name: str) -> Stage:
        for item in self.stages:
            if item.name == name:
                return item
        raise KeyError(name)

    def price_table(self) -> dict[str, Any]:
        return {
            "source": PRICE_SOURCE, "read_on": PRICE_READ_ON, "safety_factor": SAFETY_FACTOR,
            "stages_usd_per_second": {s.name: s.rate_usd_per_second for s in self.stages},
            "stage_caps_seconds": {s.name: s.cap_seconds for s in self.stages},
            "storage_usd_per_gib_month": STORAGE_USD_PER_GIB_MONTH,
            "egress_usd_per_gib": EGRESS_USD_PER_GIB,
            "build_rate_unverified": UNVERIFIED_BUILD_RATE,
        }


def stop_usd() -> float:
    """The stop line: STOP_USD unless the environment lowers it. Never above."""
    raw = os.environ.get("MODAL_SMOKE_STOP_USD")
    if raw is None or raw == "":
        return STOP_USD
    try:
        value = float(raw)
    except ValueError as exc:
        raise BudgetRefused("MODAL_SMOKE_STOP_USD is not a number") from exc
    if not (0.0 <= value <= STOP_USD):
        raise BudgetRefused(f"MODAL_SMOKE_STOP_USD may only lower the stop line (0..{STOP_USD})")
    return value


def ledger_path() -> Path:
    raw = os.environ.get(LEDGER_ENV)
    return Path(raw) if raw else Path.cwd() / DEFAULT_LEDGER


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def row_charge(row: Mapping[str, Any]) -> float:
    """What a row counts toward the total, conservatively."""
    estimate = float(row.get("estimated_usd") or 0.0)
    if row.get("closed"):
        actual = row.get("actual_usd")
        return max(estimate, float(actual)) if actual is not None else estimate
    # Not seen to finish: its reservation (the worst case) stands.
    return max(estimate, float(row.get("reserved_usd") or 0.0))


class Ledger:
    """A JSON ledger of attempts. Every write is atomic (temp file + rename)."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path) if path is not None else ledger_path()

    # -- storage ---------------------------------------------------------
    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"schema": LEDGER_SCHEMA, "hard_cap_usd": HARD_CAP_USD, "stop_usd": STOP_USD,
                    "attempts": []}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise LedgerError(f"ledger {self.path} is unreadable: {exc}") from exc
        if not isinstance(data, dict) or data.get("schema") != LEDGER_SCHEMA \
                or not isinstance(data.get("attempts"), list):
            raise LedgerError(f"ledger {self.path} has an unknown shape; refusing to guess the spend")
        return data

    def _save(self, data: Mapping[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".ledger-", dir=str(self.path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2, sort_keys=True)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self.path)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(tmp)
            raise

    @contextlib.contextmanager
    def locked(self) -> Iterator[dict[str, Any]]:
        """Load, let the caller mutate, then save, under an exclusive lock."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_name(self.path.name + ".lock")
        with open(lock_path, "a+", encoding="utf-8") as lock:
            if fcntl is not None:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                data = self.load()
                yield data
                self._save(data)
            finally:
                if fcntl is not None:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    # -- queries ---------------------------------------------------------
    def total_usd(self, data: Mapping[str, Any] | None = None, *, exclude: str | None = None) -> float:
        data = self.load() if data is None else data
        return round(sum(row_charge(r) for r in data["attempts"] if r.get("attempt_id") != exclude), 6)

    def open_attempts(self) -> list[dict[str, Any]]:
        return [r for r in self.load()["attempts"] if not r.get("closed")]

    # -- lifecycle -------------------------------------------------------
    def reserve(self, attempt_id: str, plan: AttemptPlan, *, gpu: str, app_name: str) -> dict[str, Any]:
        """Admit one attempt or raise BudgetRefused. Writes the row before any spend."""
        stop = stop_usd()
        with self.locked() as data:
            if any(not r.get("closed") for r in data["attempts"]):
                raise BudgetRefused(
                    "an earlier attempt is still open in the ledger (it may have died mid-run); "
                    "check the Modal dashboard, tear it down, then `smoke.py ledger close`")
            if any(r.get("attempt_id") == attempt_id for r in data["attempts"]):
                raise LedgerError(f"attempt id {attempt_id} already exists")
            total = self.total_usd(data)
            worst = plan.worst_case_usd
            if total >= stop:
                raise BudgetRefused(f"ledger total ${total:.2f} has reached the ${stop:.2f} stop line")
            if total + worst > stop:
                raise BudgetRefused(
                    f"ledger total ${total:.2f} + this attempt's worst case ${worst:.2f} "
                    f"would exceed the ${stop:.2f} stop line")
            if total + worst > HARD_CAP_USD:  # implied by the above; kept as an invariant
                raise BudgetRefused("hard cap would be exceeded")
            row = {
                "attempt_id": attempt_id, "started_at": _now(), "gpu": gpu, "app_name": app_name,
                "app_id": None, "run_ids": [], "stages": [], "reserved_usd": worst,
                "estimated_usd": 0.0, "actual_usd": None, "closed": False, "outcome": "started",
                "price_table": plan.price_table(), "teardown": None, "measurements": {},
            }
            data["attempts"].append(row)
            return dict(row)

    def update(self, attempt_id: str, **fields: Any) -> dict[str, Any]:
        with self.locked() as data:
            row = _find(data, attempt_id)
            for key, value in fields.items():
                if key == "run_id":
                    if value not in row["run_ids"]:
                        row["run_ids"].append(value)
                elif key == "measurements":
                    row["measurements"].update(value)
                else:
                    row[key] = value
            return dict(row)

    def record_stage(self, attempt_id: str, stage: Stage, seconds: float, *, run_id: str | None = None,
                     outcome: str = "ok") -> float:
        """Add one stage's estimated cost; returns the attempt's running estimate."""
        usd = stage.usd(seconds)
        with self.locked() as data:
            row = _find(data, attempt_id)
            row["stages"].append({
                "stage": stage.name, "seconds": round(seconds, 3),
                "usd_per_second": stage.rate_usd_per_second, "safety_factor": SAFETY_FACTOR,
                "estimated_usd": usd, "run_id": run_id, "outcome": outcome, "at": _now(),
            })
            if run_id and run_id not in row["run_ids"]:
                row["run_ids"].append(run_id)
            row["estimated_usd"] = round(row["estimated_usd"] + usd, 6)
            return row["estimated_usd"]

    def close(self, attempt_id: str, outcome: str, *, plan: AttemptPlan | None = None,
              actual_usd: float | None = None, egress_gib: float = 0.0) -> dict[str, Any]:
        with self.locked() as data:
            row = _find(data, attempt_id)
            if plan is not None and not row.get("fixed_charged"):
                storage = plan.storage_gib * STORAGE_USD_PER_GIB_MONTH / 30.0
                fixed = round((storage + egress_gib * EGRESS_USD_PER_GIB) * SAFETY_FACTOR, 6)
                row["estimated_usd"] = round(row["estimated_usd"] + fixed, 6)
                row["fixed_charged"] = fixed
            if actual_usd is not None:
                row["actual_usd"] = float(actual_usd)
            row["closed"] = True
            row["outcome"] = outcome
            row["closed_at"] = _now()
            return dict(row)

    def stage_allowed(self, attempt_id: str, remaining: tuple[Stage, ...], fixed_usd: float) -> None:
        """Mid-attempt check: spent so far + what is still possible must stay under the stop line."""
        data = self.load()
        row = _find(data, attempt_id)
        others = self.total_usd(data, exclude=attempt_id)
        possible = row["estimated_usd"] + sum(s.worst_case_usd for s in remaining) + fixed_usd
        if others + possible > stop_usd():
            raise BudgetRefused(
                f"stopping: ${others:.2f} spent before + ${possible:.2f} possible in this attempt "
                f"would exceed the ${stop_usd():.2f} stop line")


def _find(data: Mapping[str, Any], attempt_id: str) -> dict[str, Any]:
    for row in data["attempts"]:
        if row.get("attempt_id") == attempt_id:
            return row
    raise LedgerError(f"attempt {attempt_id} is not in the ledger")


def max_attempts(plan: AttemptPlan, typical_usd: float, start_total: float = 0.0) -> int:
    """How many attempts of `typical_usd` each the stop line admits, given worst-case gating."""
    stop, total, count = stop_usd(), start_total, 0
    while total + plan.worst_case_usd <= stop and total < stop:
        total += typical_usd
        count += 1
        if count > 1000:
            break
    return count
