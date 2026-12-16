#!/usr/bin/env python3
"""Run one attempt on GLM or DeepSeek Flash via Modal through oh-my-pi (omp), inside a spend ceiling.

One call is one attempt on one isolated worktree. The runner:

1. reserves a fixed worst-case amount in a locked JSON ledger, and refuses to
   start when settled spend plus open reservations plus this reservation would
   pass the ceiling, or when an earlier attempt's charge is uncertain;
2. runs ``omp -p --mode json`` headless in the worktree with its own HOME and
   agent directory, a minimal environment and stdin closed;
3. settles the reservation from the token usage the run reports, or marks it
   uncertain (which holds every later attempt until someone reconciles it).

The endpoint and model come from ``GLM_BASE_URL`` and ``GLM_MODEL`` (or
``--base-url`` / ``--model``); the ``deepseek-flash`` route preset (owner,
16 Dec 2026) uses the same endpoint and key with its own model ID, so GLM
stays the extra-hard route and DeepSeek Flash carries the cards Muse Ember
can no longer start for free. The key is passed to omp by environment
variable name only (``MODAL_PROXY_TOKEN``); it never appears in a file,
argument or log written here.

The runner never commits, pushes, posts or retries. The caller (the
orchestrator) checks scope, commits, proves and records the holder's result.
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

KEY_ENV = "MODAL_PROXY_TOKEN"
PROVIDER = "modal-glm"
# USD per million tokens (Lead, 12 Dec 2026). Cached input is charged as input.
INPUT_PER_M = 1.40
OUTPUT_PER_M = 4.40
# The DeepSeek Flash route (owner, 16 Dec 2026): same Modal endpoint and key
# as GLM, its own model ID. No DeepSeek price is recorded in this repository
# (agent-tests, Dec 2026), so its rates are provisional at the GLM rate, a
# conservative upper bound, until the provider's bill records the real ones.
DEEPSEEK_FLASH_MODEL_ID = "peteromallet--ep-deepseek-v4-1-flash-server.us-west.modal.direct"
MANAGED_DEEPSEEK_MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1214"


@dataclass(frozen=True)
class Route:
    provider: str
    display: str
    attempt_prefix: str
    input_per_m: float
    output_per_m: float
    short: str  # Name used in the uncertain-charge hold message.


ROUTES = {
    "glm": Route(PROVIDER, "GLM via Modal", "glm-", INPUT_PER_M, OUTPUT_PER_M, "GLM"),
    "deepseek-flash": Route("modal-deepseek-flash", "DeepSeek V4.1 Flash via Modal",
                            "deepseek-", INPUT_PER_M, OUTPUT_PER_M, "DeepSeek Flash"),
}
GLM_ROUTE = ROUTES["glm"]
DEEPSEEK_FLASH_ROUTE = ROUTES["deepseek-flash"]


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


def reserve(ledger: Path, ceiling: float, amount: float, label: str, route: str = "glm") -> str:
    """Reserve ``amount`` against ``ceiling``; return the attempt ID or raise."""
    with _locked(ledger) as data:
        totals = ledger_totals(data)
        if totals["uncertain"]:
            raise LedgerRefused("uncertain charge on " + ", ".join(totals["uncertain"])
                                + "; reconcile before starting another attempt")
        if totals["settled"] + totals["reserved"] + amount > ceiling + 1e-9:
            raise LedgerRefused(f"ceiling {ceiling:.2f}: settled {totals['settled']:.2f} + reserved "
                                f"{totals['reserved']:.2f} + {amount:.2f} would exceed it")
        attempt_id = f"{route_spec(route).attempt_prefix}{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{uuid.uuid4().hex[:8]}"
        data["attempts"][attempt_id] = {"label": label, "state": "reserved", "reserve": amount,
                                        "started": time.time()}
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


def reconcile(ledger: Path, attempt_id: str, charge: float, note: str) -> None:
    """Record an actual charge for an uncertain attempt (from the provider's bill)."""
    with _locked(ledger) as data:
        row = data["attempts"][attempt_id]
        if row["state"] != "uncertain":
            raise LedgerRefused(f"{attempt_id} is {row['state']}, not uncertain")
        row.update(state="settled", charge=round(charge, 6), note=note, reconciled=time.time())


# --- omp run ----------------------------------------------------------------

def models_yaml(base_url: str, model: str, route: str = "glm") -> str:
    spec = route_spec(route)
    # JSON is valid YAML, which avoids quoting surprises in URLs and IDs.
    return json.dumps({"providers": {spec.provider: {
        "baseUrl": base_url, "api": "openai-responses", "apiKey": KEY_ENV, "authHeader": True,
        "models": [{"id": model, "name": spec.display, "reasoning": True,
                    "contextWindow": 200000, "maxTokens": 32000,
                    "cost": {"input": spec.input_per_m, "output": spec.output_per_m,
                             "cacheRead": spec.input_per_m, "cacheWrite": spec.input_per_m}}],
    }}}, indent=2) + "\n"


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
    spec = route_spec(route)
    inputs = usage["input"] + usage["cacheRead"] + usage["cacheWrite"]
    return inputs * spec.input_per_m / 1e6 + usage["output"] * spec.output_per_m / 1e6


def require_token(route: str = "glm") -> None:
    """Fail closed before any reservation when the Modal key is absent."""
    if not os.environ.get(KEY_ENV):
        raise RuntimeError(f"{KEY_ENV} must be set for the {route} route via Modal; "
                           f"without it the attempt fails closed and nothing is spent")


def run_omp(worktree: Path, prompt: str, base_url: str, model: str, timeout: int,
            omp: str = "omp", events_path: Path | None = None, route: str = "glm") -> RunResult:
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
        try:
            proc = subprocess.run(cmd, env=env, cwd=worktree, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, timeout=timeout)
            stdout, exit_code = proc.stdout, proc.returncode
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            exit_code = None
        if events_path:
            events_path.write_text(stdout)
        final_text, usage, models = parse_events(stdout.splitlines())
        # A timeout can cut off a turn whose tokens were billed but not reported.
        charge = None if (usage is None or timed_out) else charge_for(usage, route)
        return RunResult(exit_code, final_text, usage, charge, models, timed_out)
    finally:
        shutil.rmtree(home, ignore_errors=True)


def run_with_ledger(worktree: Path, prompt: str, base_url: str, model: str, timeout: int,
                    ledger: Path, ceiling: float, reserve_amount: float, label: str,
                    route: str = "glm", omp: str = "omp",
                    events_path: Path | None = None) -> tuple[str, RunResult]:
    """Reserve, run one attempt and settle it. A missing token raises before
    any reservation, so nothing is spent or held; ``LedgerRefused`` raises
    before launch; any other runner error leaves the reservation uncertain
    and re-raises, so every later attempt on the ledger holds until it is
    reconciled."""
    require_token(route)
    attempt = reserve(ledger, ceiling, reserve_amount, label, route)
    try:
        result = run_omp(worktree, prompt, base_url, model, timeout,
                         omp=omp, events_path=events_path, route=route)
    except BaseException as exc:
        settle(ledger, attempt, None, None, note=f"runner error: {type(exc).__name__}")
        raise
    note = "timeout" if result.timed_out else f"exit {result.exit_code}"
    settle(ledger, attempt, result.charge, result.usage, note=note)
    return attempt, result


def default_base_url(route: str) -> str | None:
    if route == "deepseek-flash":
        return os.environ.get("DEEPSEEK_BASE_URL") or os.environ.get("GLM_BASE_URL")
    return os.environ.get("GLM_BASE_URL")


def default_model(route: str) -> str | None:
    if route == "deepseek-flash":
        return os.environ.get("DEEPSEEK_MODEL") or DEEPSEEK_FLASH_MODEL_ID
    return os.environ.get("GLM_MODEL")


# --- CLI --------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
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
    run.add_argument("--route", choices=sorted(ROUTES), default="glm",
                     help="Model route preset; --base-url/--model override it")
    run.add_argument("--base-url", default=None)
    run.add_argument("--model", default=None)
    run.add_argument("--omp", default="omp")

    status = sub.add_parser("status", help="Print ledger totals")
    status.add_argument("--ledger", type=Path, required=True)

    fix = sub.add_parser("reconcile", help="Settle an uncertain attempt from the provider's bill")
    fix.add_argument("--ledger", type=Path, required=True)
    fix.add_argument("--attempt", required=True)
    fix.add_argument("--charge", type=float, required=True)
    fix.add_argument("--note", required=True)

    args = parser.parse_args(argv)
    if args.command == "status":
        data = json.loads(args.ledger.read_text()) if args.ledger.exists() else {}
        print(json.dumps(ledger_totals(data), indent=2))
        return 0
    if args.command == "reconcile":
        reconcile(args.ledger, args.attempt, args.charge, args.note)
        return 0

    args.base_url = args.base_url or default_base_url(args.route)
    args.model = args.model or default_model(args.route)
    if not args.base_url or not args.model:
        if args.route == "deepseek-flash":
            parser.error("set GLM_BASE_URL and DEEPSEEK_MODEL (or --base-url and --model) "
                         "for the deepseek-flash route")
        parser.error("set GLM_BASE_URL and GLM_MODEL (or --base-url and --model)")
    if not args.worktree.is_dir():
        parser.error(f"worktree {args.worktree} does not exist")
    prompt = args.prompt_file.read_text()
    try:
        attempt, result = run_with_ledger(
            args.worktree, prompt, args.base_url, args.model, args.timeout,
            args.ledger, args.ceiling, args.reserve, args.label,
            route=args.route, omp=args.omp, events_path=args.events)
    except LedgerRefused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 3
    args.output.write_text(result.final_text)
    print(json.dumps({"attempt": attempt, "exit": result.exit_code, "timed_out": result.timed_out,
                      "models": result.models, "usage": result.usage, "charge": result.charge}))
    if result.charge is None:
        print(f"HOLD: charge uncertain; reconcile before the next {route_spec(args.route).short} attempt",
              file=sys.stderr)
        return 4
    return 0 if result.exit_code == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
