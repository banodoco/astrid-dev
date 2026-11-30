#!/usr/bin/env python3
"""Attended RunPod checks; no network unless --go is supplied."""
import argparse
import contextlib
import io
import json
import logging
import os
from pathlib import Path
import re
import sys

ID = re.compile(r"[A-Za-z0-9_-]{1,128}\Z")
POD_FIELDS = ("id", "name", "state", "status", "cost", "cost_usd", "hourly_usd", "costPerHr", "cost_per_hour")
SCHEMA = {
    "metadata": ("tuple", "authorization", "entry", "mode", "prompt", "gpu", "hourly_ceiling", "claim_cap", "deadline", "budget", "balance_before", "balance_after", "actual_spend", "remaining_cap", "account_attestation", "console_before", "console_after", "exclusive_use", "commands", "exit_codes", "image_digest", "image_judgment", "first_failure", "cleanup", "notes"),
    "claim": ("ok", "machine", "policy", "lease", "operation_id"),
    "generation": ("error", "task_id", "image_paths"),
    "release": ("ok", "machine", "operation_id"),
}
MACHINE_FIELDS = ("id", "state", "status", "cost_usd", "hourly_usd", "release_at", "lease", "operation_id")
WARNING = "Listing can be partial; an owner console check remains required."


def safe(value, key):
    if isinstance(value, str):
        if key:
            value = value.replace(key, "[REDACTED]")
        return re.sub(r"(?i)(bearer\s+|(?:api[_-]?key|token|secret|password)\s*[:=]\s*)\S+", r"\1[REDACTED]", value)
    if isinstance(value, list):
        return [safe(v, key) for v in value]
    if isinstance(value, dict):
        return {k: safe(v, key) for k, v in value.items()}
    return value if value is None or isinstance(value, (bool, int, float)) else None


def select(obj, fields):
    if not isinstance(obj, dict):
        raise ValueError
    return {k: obj[k] for k in fields if k in obj and not isinstance(obj[k], (dict, list))}


def pods_from(value, key):
    if not isinstance(value, list):
        raise ValueError
    result = []
    for pod in value:
        row = select(pod, POD_FIELDS)
        if not isinstance(row.get("id"), str) or not ID.fullmatch(row["id"]):
            raise ValueError
        result.append(safe(row, key))
    if len({p["id"] for p in result}) != len(result):
        raise ValueError
    return result


@contextlib.contextmanager
def quiet_dependency():
    previous = logging.root.manager.disable
    logging.disable(sys.maxsize)
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            yield
    finally:
        logging.disable(previous)


def receipt(source, destination, key):
    result = {}
    for name, fields in SCHEMA.items():
        path = source / (name + ".json")
        if not path.exists():
            continue
        obj = json.loads(path.read_text(encoding="utf-8"))
        row = select(obj, fields)
        if name in ("claim", "release") and isinstance(obj.get("machine"), dict):
            row["machine"] = select(obj["machine"], MACHINE_FIELDS)
        if name == "generation" and isinstance(obj.get("image_paths"), list):
            row["image_paths"] = [p for p in obj["image_paths"] if isinstance(p, str)]
        result[name] = safe(row, key)
    for label in ("before", "after"):
        path = source / ("census-" + label + ".json")
        if path.exists():
            result["census_" + label] = pods_from(json.loads(path.read_text(encoding="utf-8"))["pods"], key)
    destination.mkdir()  # exclusively reserve a new directory
    data = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    markdown = "# Qualification receipt\n\n```json\n" + data + "```\n"
    for name, contents in (("receipt.json", data), ("receipt.md", markdown)):
        temp = destination / ("." + name + ".tmp")
        with temp.open("x", encoding="utf-8") as f:
            f.write(contents)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, destination / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("census", "absent", "terminate"):
        p = sub.add_parser(name)
        if name != "census":
            p.add_argument("pod_id")
        if name == "terminate":
            p.add_argument("--yes", action="store_true")
        p.add_argument("--go", action="store_true", help="perform the network call")
    p = sub.add_parser("receipt")
    p.add_argument("--input-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    key = os.environ.get("RUNPOD_API_KEY", "")
    if args.command == "receipt":
        try:
            receipt(args.input_dir, args.output_dir, key)
            print("RECEIPT_WRITTEN")
            return 0
        except Exception:
            print("RECEIPT_ERROR", file=sys.stderr)
            return 2
    if args.command != "census" and (not ID.fullmatch(args.pod_id) or (key and key in args.pod_id)):
        print("INVALID_ID", file=sys.stderr)
        return 2
    if args.command == "terminate" and not args.yes:
        print("CONFIRMATION_REQUIRED", file=sys.stderr)
        return 2
    if not args.go:
        print(json.dumps({"status": "DRY_RUN", "warning": WARNING}))
        return 0
    if not key:
        print("KEY_REQUIRED", file=sys.stderr)
        return 2
    try:
        with quiet_dependency():
            from runpod_lifecycle import api
            if args.command == "terminate":
                api.terminate_pod(args.pod_id, key)
            pods = pods_from(api.list_pods(key), key)
        if args.command == "census":
            print(json.dumps({"pods": pods, "warning": WARNING}))
            return 0
        present = any(p["id"] == args.pod_id for p in pods)
        print(json.dumps({"status": "PRESENT" if present else "ABSENT_FROM_LISTING", "warning": WARNING}))
        return 1 if present else 0
    except Exception:
        print("LIFECYCLE_ERROR", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
