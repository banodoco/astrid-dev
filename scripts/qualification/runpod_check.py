#!/usr/bin/env python3
"""Attended RunPod checks; no network unless --go is supplied."""
import argparse
import contextlib
import datetime
import io
import json
import logging
import math
import os
from pathlib import Path
import re
import sys

ID = re.compile(r"[A-Za-z0-9_-]{1,128}\Z")
POD_FIELDS = ("id", "name", "state", "status", "desiredStatus", "cost", "cost_usd", "hourly_usd", "costPerHr", "cost_per_hour")
SCHEMA = {
    "metadata": ("attempt_id", "started_utc", "tuple", "authorization", "entry", "mode", "prompt", "gpu", "hourly_ceiling", "claim_cap", "deadline", "budget", "balance_before", "balance_after", "actual_spend", "remaining_cap", "account_attestation", "console_before", "console_after", "exclusive_use", "commands", "exit_codes", "image_digest", "image_judgment", "first_failure", "cleanup", "notes", "final_census", "disposition", "owner_ref", "next_check_utc"),
    "claim": ("ok", "error", "unknown", "machine", "lease", "operation_id"),
    "generation": ("error", "status", "task_id"),
    "release": ("ok", "error", "machine", "operation_id"),
}
MACHINE_FIELDS = ("id", "state", "status", "cost_usd", "hourly_usd", "release_at", "lease", "operation_id")
POLICY_FIELDS = ("max_usd", "max_hourly_usd", "retention_seconds", "capacity_timeout_seconds", "wait_for_capacity", "deadline")
ERROR_FIELDS = ("code", "type", "message", "recovery")
ISSUE_FIELDS = ("code", "severity", "message")
WARNING = "Listing can be partial; an owner console check remains required."
DIAGNOSTIC = "FREE_TEXT_OMITTED"


def handoff(obj):
    disposition = obj.get("disposition")
    row = {"disposition": disposition if disposition in ("OPEN", "CLOSED") else "OPEN"}
    owner = obj.get("owner_ref")
    if isinstance(owner, str) and re.fullmatch(r"owner-[0-9]{1,6}", owner):
        row["owner_ref"] = owner
    check = obj.get("next_check_utc")
    if isinstance(check, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", check):
        try:
            datetime.datetime.strptime(check, "%Y-%m-%dT%H:%M:%SZ")
            row["next_check_utc"] = check
        except ValueError:
            pass
    return row


def capture(kind, stream, destination, root=None, realm=None):
    # Treat both streams as one untrusted JSON document; never echo parse errors.
    try:
        obj = json.loads(stream.read(), parse_float=finite_number, parse_constant=finite_number)
        if not isinstance(obj, dict):
            raise ValueError
        row = {"diagnostic": DIAGNOSTIC}
        if kind == "setup":
            store = obj.get("runtime_user_app_state")
            if not isinstance(store, dict):
                raise ValueError
            row.update(data_root_matches=(store.get("data_root") == root),
                       realm_matches=(store.get("realm") == realm))
        else:
            for field in ("ok", "unknown"):
                if type(obj.get(field)) is bool:
                    row[field] = obj[field]
            machine = obj.get("machine")
            if isinstance(machine, dict):
                projected = {}
                for field in ("id", "lease", "operation_id"):
                    value = machine.get(field)
                    if isinstance(value, str) and ID.fullmatch(value):
                        projected[field] = value
                if machine.get("state") in ("idle", "active", "ended", "releasing", "preparing", "unresolved"):
                    projected["state"] = machine["state"]
                for field in ("cost_usd", "hourly_usd", "release_at"):
                    value = machine.get(field)
                    if type(value) in (int, float) and math.isfinite(value):
                        projected[field] = value
                row["machine"] = projected
            policy = obj.get("policy")
            if kind == "claim" and isinstance(policy, dict):
                row["policy"] = {k: v for k, v in policy.items() if k in POLICY_FIELDS
                                 and (v is None or type(v) is bool or
                                      (type(v) in (int, float) and math.isfinite(v)))}
        valid = True
    except (ValueError, TypeError, RecursionError, UnicodeError):
        row = {"diagnostic": DIAGNOSTIC, "capture": "INVALID_JSON"}
        valid = False
    data = json.dumps(row, sort_keys=True) + "\n"
    with destination.open("x", encoding="utf-8") as f:
        f.write(data)
    print(data, end="")
    return 0 if valid else 2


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


def pods_from(value):
    if not isinstance(value, list):
        raise ValueError
    result = []
    for pod in value:
        row = select(pod, POD_FIELDS)
        if not isinstance(row.get("id"), str) or not ID.fullmatch(row["id"]):
            raise ValueError
        result.append(row)
    if len({p["id"] for p in result}) != len(result):
        raise ValueError
    return result


def without_text(value):
    if isinstance(value, dict):
        return {k: without_text(v) for k, v in value.items() if not isinstance(v, str)}
    if isinstance(value, list):
        return [without_text(v) for v in value if not isinstance(v, str)]
    return value


def receipt_row(name, obj):
    row = select(obj, SCHEMA[name])
    if name in ("claim", "release") and obj.get("machine") is not None:
        row["machine"] = select(obj["machine"], MACHINE_FIELDS)
    if name == "claim" and "policy" in obj:
        row["policy"] = select(obj["policy"], POLICY_FIELDS)
    if name in ("generation", "release") and isinstance(obj.get("error"), dict):
        row["error"] = select(obj["error"], ERROR_FIELDS)
    if name == "generation":
        if "image_paths" in obj:
            paths = obj["image_paths"]
            if not isinstance(paths, list) or any(not isinstance(path, str) for path in paths):
                raise ValueError
            row["image_paths"] = paths
        if "issues" in obj:
            issues = obj["issues"]
            if not isinstance(issues, list):
                raise ValueError
            row["issues"] = [select(issue, ISSUE_FIELDS) for issue in issues]
    if not row:
        raise ValueError
    return row


def finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError
    return number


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
    if not source.is_dir():
        raise ValueError
    steps = {}
    result = {"steps": steps, "redaction_context": "available" if key else "restricted",
              "handoff": {"disposition": "OPEN"}}
    for name in (*SCHEMA, "census_before", "census_after_1", "census_after_2"):
        path = source / (name.replace("_", "-") + ".json")
        try:
            contents = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            steps[name] = "missing"
            continue
        except (OSError, UnicodeError):
            steps[name] = "invalid"
            continue
        if not contents.strip():
            steps[name] = "empty"
            continue
        try:
            obj = json.loads(contents, parse_float=finite_number, parse_constant=finite_number)
            if not isinstance(obj, dict):
                raise ValueError
            if name in SCHEMA:
                row = receipt_row(name, obj)
            else:
                row = pods_from(obj["pods"])
        except (ValueError, KeyError, RecursionError):
            steps[name] = "invalid"
            continue
        steps[name] = "recorded"
        if name == "metadata":
            result["handoff"] = handoff(obj)
            final_census = row.get("final_census")
            if isinstance(final_census, str) and re.fullmatch(r"census-after-[1-9][0-9]{0,5}\.json", final_census):
                result["final_census"] = final_census
        result[name] = safe(row, key) if key else without_text(row)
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
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("census", "absent", "terminate"):
        p = sub.add_parser(name, allow_abbrev=False)
        if name != "census":
            p.add_argument("pod_id")
        if name == "terminate":
            p.add_argument("--yes", action="store_true")
        p.add_argument("--go", action="store_true", help="perform the network call")
    p = sub.add_parser("receipt", allow_abbrev=False)
    p.add_argument("--input-dir", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--owner-attests-same-credential", action="store_true",
                   help="owner attests helper and Agent host used the same original credential")
    p = sub.add_parser("capture", allow_abbrev=False)
    p.add_argument("kind", choices=("setup", "claim", "release"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expect-data-root")
    p.add_argument("--expect-realm")
    args = parser.parse_args()
    if args.command == "capture":
        try:
            if args.kind == "setup" and (not args.expect_data_root or not args.expect_realm):
                raise ValueError
            return capture(args.kind, sys.stdin, args.output, args.expect_data_root, args.expect_realm)
        except Exception:
            print("CAPTURE_ERROR", file=sys.stderr)
            return 2
    key = os.environ.get("RUNPOD_API_KEY", "")
    if args.command == "receipt":
        try:
            receipt(args.input_dir, args.output_dir, key if args.owner_attests_same_credential else "")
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
            pods = pods_from(api.list_pods(key))
        if args.command == "census":
            print(json.dumps({"pods": safe(pods, key), "warning": WARNING}))
            return 0
        present = any(p["id"] == args.pod_id for p in pods)
        print(json.dumps({"status": "PRESENT" if present else "ABSENT_FROM_LISTING", "warning": WARNING}))
        return 1 if present else 0
    except Exception:
        print("LIFECYCLE_ERROR", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
