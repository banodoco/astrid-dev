#!/usr/bin/env python3
"""Attended RunPod checks; no network unless --go is supplied."""
import argparse
import contextlib
import datetime
import hashlib
import io
import json
import logging
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from unittest.mock import patch

ID = re.compile(r"[A-Za-z0-9_-]{1,128}\Z")
POD_FIELDS = ("id", "name", "state", "status", "desiredStatus", "cost", "cost_usd", "hourly_usd", "costPerHr", "cost_per_hour")
SCHEMA = {
    "metadata": ("attempt_id", "started_utc", "tuple", "authorization", "entry", "mode", "prompt", "gpu", "hourly_ceiling", "claim_cap", "deadline", "budget", "balance_before", "balance_after", "actual_spend", "remaining_cap", "account_attestation", "console_before", "console_after", "exclusive_use", "commands", "exit_codes", "image_digest", "image_judgment", "first_failure", "cleanup", "notes", "final_census", "disposition", "owner_ref", "next_check_utc"),
    "claim": ("ok", "error", "unknown", "machine", "lease", "operation_id"),
    "generation": ("error", "status", "task_id"),
    "generation_preflight": ("status",),
    "release": ("ok", "error", "machine", "operation_id"),
}
MACHINE_FIELDS = ("id", "state", "status", "cost_usd", "hourly_usd", "release_at", "lease", "operation_id")
POLICY_FIELDS = ("max_usd", "max_hourly_usd", "retention_seconds", "capacity_timeout_seconds", "wait_for_capacity", "deadline")
ERROR_FIELDS = ("code", "type", "message", "recovery")
ISSUE_FIELDS = ("code", "severity", "message")
WARNING = "Listing can be partial; an owner console check remains required."
DIAGNOSTIC = "FREE_TEXT_OMITTED"
PROMPT = "A small red lighthouse on a rocky coast at sunrise."
OPERATION = re.compile(r"[0-9a-f]{32}\Z")
TOKEN = re.compile(r"(?i)rpa_[A-Za-z0-9_-]+|[A-Za-z0-9_-]{24,}")
PROVIDER_ENDPOINTS = {"RUNPOD_API_BASE_URL": "https://api.runpod.io",
                      "RUNPOD_ENDPOINT_BASE_URL": "https://api.runpod.ai/v2"}
TRANSPORT_OVERRIDES = ("http_proxy", "https_proxy", "all_proxy", "no_proxy",
                       "requests_ca_bundle", "curl_ca_bundle", "ssl_cert_file", "ssl_cert_dir",
                       "node_extra_ca_certs")
PLATFORM_CA = "/root/.ccr/ca-bundle.crt"
PLATFORM_CA_VARS = ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "NODE_EXTRA_CA_CERTS")


def approved_provider_environment(environ=None, approved_route=None):
    """Resolve both locked clients' routes without creating a connection."""
    environ = os.environ if environ is None else environ
    approved_route = approved_route if approved_route is not None else os.environ.get("QUALIFIER_APPROVED_ROUTE", "")
    if approved_route != "DIRECT" and not re.fullmatch(r"http://127\.0\.0\.1:(?:[0-9]{1,5})", approved_route):
        return False
    if approved_route != "DIRECT" and not 1 <= int(approved_route.rsplit(":", 1)[1]) <= 65535:
        return False
    if environ.get("SSLKEYLOGFILE") or any(name in environ and environ[name] != default
           for name, default in PROVIDER_ENDPOINTS.items()):
        return False
    allowed = {"HTTPS_PROXY", "NO_PROXY", *PLATFORM_CA_VARS}
    for name, value in environ.items():
        if (name.lower() in TRANSPORT_OVERRIDES or name.lower().endswith("_proxy")) and name not in allowed:
            # Empty aliases are harmless in direct mode; with a proxy they
            # can override an uppercase setting.
            if approved_route != "DIRECT" or value:
                return False
    if any(environ.get(name) and environ[name] != PLATFORM_CA for name in PLATFORM_CA_VARS):
        return False
    if approved_route == "DIRECT" and any(value for name, value in environ.items()
                                          if name.lower().endswith("_proxy")):
        return False
    no_proxy = environ.get("NO_PROXY", "")
    if no_proxy and ("*" in no_proxy or any(domain in no_proxy.lower() for domain in ("runpod.io", "runpod.ai", "runpod.net"))):
        return False
    try:
        import requests
        import requests.utils
        import httpx
        from httpx._utils import URLPattern, get_environment_proxies
        with patch.dict(os.environ, environ, clear=True):
            patterns = sorted((URLPattern(k), v) for k, v in get_environment_proxies().items())
            for url in ("https://api.runpod.io/graphql", "https://api.runpod.io/v2/pods", "https://api.runpod.ai/v2", "https://example-443.proxy.runpod.net"):
                settings = requests.Session().merge_environment_settings(url, {}, None, None, None)
                request_proxy = requests.utils.select_proxy(url, settings["proxies"])
                httpx_proxy = next((v for pattern, v in patterns if pattern.matches(httpx.URL(url))), None)
                expected = None if approved_route == "DIRECT" else approved_route
                if request_proxy != expected or httpx_proxy != expected:
                    return False
    except Exception:
        return False
    return True


def approved_ca_environment(environ, approved_hash, root=Path("/")):
    """Require the same owner-approved file for Requests and HTTPX."""
    if not re.fullmatch(r"[0-9a-f]{64}", approved_hash or ""):
        return False
    if any(environ.get(name) != PLATFORM_CA for name in ("REQUESTS_CA_BUNDLE", "SSL_CERT_FILE")):
        return False
    try:
        return hashlib.sha256((root / PLATFORM_CA.lstrip("/")).read_bytes()).hexdigest() == approved_hash
    except OSError:
        return False


def transport_record(environ, approved_route):
    # Only the validated, non-secret settings are recorded; unrelated NO_PROXY
    # entries can contain private hostnames and are represented by presence only.
    return {"https_proxy": None if approved_route == "DIRECT" else approved_route,
            "ca_variables": [name for name in PLATFORM_CA_VARS if environ.get(name)],
            "no_proxy_other_hosts": bool(environ.get("NO_PROXY"))}


def identity(value, *, operation=False):
    key = os.environ.get("RUNPOD_API_KEY", "")
    if not isinstance(value, str) or not ID.fullmatch(value) or (key and key in value):
        return False
    if operation:
        return bool(OPERATION.fullmatch(value))
    return not TOKEN.search(value)


def local_image(value, task):
    if not isinstance(value, str) or not identity(task, operation=True):
        return False
    # The documented command supplies no --out: delivery writes here. Resolve
    # symlinks too, so an apparently local path cannot escape the output tree.
    root = Path.cwd() / "outputs" / task
    path = Path(value)
    name = path.name
    return (path.parent == root and bool(re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", name))
            and not TOKEN.search(name) and not (os.environ.get("RUNPOD_API_KEY") and os.environ["RUNPOD_API_KEY"] in name)
            and path.resolve() == root / name and path.is_file())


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


def policy_checks(preferences):
    valid = False
    sufficient = False
    try:
        from astrid.packs.runpod.target_selection import RunPodPreferences
        if isinstance(preferences, dict) and all(preferences.get(k) for k in
                ("provider_account_ref", "image", "gpu_types", "budget_cap_usd")):
            policy = RunPodPreferences.from_mapping(preferences)
            valid = True
            sufficient = policy.budget_cap_usd >= 1
    except Exception:
        pass
    return {"policy_valid": valid, "claim_cap_within_saved_ceiling": sufficient}


def capture(kind, stream, destination, root=None, realm=None, requirements=None):
    # Only stdout is JSON; stderr is discarded by the caller, never echoed.
    try:
        if kind.startswith("help-"):
            flags = {"help-claim": ("--gpu", "--max-usd", "--max-hourly-usd", "--deadline", "--for", "--no-wait-for-capacity", "--consent", "--json"),
                     "help-release": ("--json",),
                     "help-generation": ("--entry", "--mode", "--placement", "--dry-run", "--json")}[kind]
            raw = stream.read()
            row = {"diagnostic": DIAGNOSTIC, "flags_present": all(flag in raw for flag in flags)}
            data = json.dumps(row, sort_keys=True) + "\n"
            with destination.open("x", encoding="utf-8") as f:
                f.write(data)
            print(data, end="")
            return 0
        obj = json.loads(stream.read(), parse_float=finite_number, parse_constant=finite_number)
        if not isinstance(obj, list if kind == "machines" else dict):
            raise ValueError
        row = {"diagnostic": DIAGNOSTIC}
        if kind == "machines":
            if any(not isinstance(item, dict) or type(item.get("live")) is not bool for item in obj):
                raise ValueError
            live = [item for item in obj if item["live"]]
            row["live_count"] = len(live)
            row["live"] = []
            for item in live:
                machine = {}
                for field in ("id", "lease"):
                    if identity(item.get(field), operation=field == "lease"):
                        machine[field] = item[field]
                if item.get("state") in ("idle", "active", "ended", "releasing", "preparing", "unresolved"):
                    machine["state"] = item["state"]
                for field in ("hourly_usd", "cost_usd", "release_at"):
                    value = item.get(field)
                    if type(value) in (int, float) and math.isfinite(value):
                        machine[field] = value
                row["live"].append(machine)
        elif kind == "defaults":
            slots = obj.get("slots")
            if not isinstance(slots, list) or any(not isinstance(s, dict) for s in slots):
                raise ValueError
            placement = obj.get("placement")
            resolved = isinstance(placement, dict) and isinstance(placement.get("resolved"), dict)
            matching = [s for s in slots if s.get("kind") == "image" and s.get("mode") == "t2i"]
            row["image_t2i"] = [{"selected_z_image": s.get("entry") == "z-image",
                                  "ready": s.get("ready") if resolved and type(s.get("ready")) is bool else None,
                                  "z_image_offered": s.get("entry") == "z-image" or any(
                                      isinstance(o, dict) and o.get("entry") == "z-image"
                                      for o in (s.get("others") if isinstance(s.get("others"), list) else []))}
                                 for s in matching]
            row["placement_resolved"] = resolved
        elif kind == "doctor":
            diagnostic = obj.get("diagnostic") or {}
            facts = diagnostic.get("facts") or {} if isinstance(diagnostic, dict) else {}
            runtime = facts.get("runtime") or {} if isinstance(facts, dict) else {}
            row.update(ok=obj.get("ok") is True, runtime_ready=isinstance(runtime, dict) and runtime.get("value") == "ready")
        elif kind == "project":
            data = obj.get("data") if isinstance(obj.get("data"), dict) else {}
            project = data.get("project") if isinstance(data.get("project"), dict) else {}
            row.update(ok=obj.get("ok") is True, project_matches=bool(root) and project.get("project_id") == root)
        elif kind == "setup":
            store = obj.get("runtime_user_app_state")
            if not isinstance(store, dict):
                raise ValueError
            preferences = obj.get("preferences")
            if not isinstance(preferences, dict):
                raise ValueError
            effective_ref = preferences.get("credential_ref")
            if effective_ref is None:
                effective_ref = "env:RUNPOD_API_KEY"
            row.update(policy_checks(preferences))
            row.update(data_root_matches=(store.get("data_root") == root),
                       realm_matches=(store.get("realm") == realm),
                       credential_ref_matches=(effective_ref == "env:RUNPOD_API_KEY"))
        elif kind == "generation-preflight":
            entry = obj.get("entry") if isinstance(obj.get("entry"), dict) else {}
            target = obj.get("target") if isinstance(obj.get("target"), dict) else {}
            effective = entry.get("effective_values") if isinstance(entry.get("effective_values"), dict) else {}
            expected = json.loads(Path(requirements).read_text(encoding="utf-8")) if requirements else None
            row["status"] = obj.get("status") if obj.get("status") in ("ready", "ready_with_warnings", "blocked") else "unknown"
            row["checks"] = {
                "entry": all(entry.get(k) == v for k, v in {"id": "z-image", "model": "z-image", "kind": "image", "mode": "t2i"}.items()),
                "prompt": effective.get("prompt") == PROMPT,
                "rejected_inputs_empty": entry.get("rejected_inputs") == [],
                "target": all(target.get(k) == v for k, v in {"placement": "runpod", "engine": "comfyui", "state": "pending_host_readiness"}.items()),
                "requirements_match": isinstance(expected, dict) and bool(expected) and entry.get("requirements") == expected,
            }
        elif kind == "generation":
            row["error"] = None if "error" in obj and obj["error"] is None else "ERROR_OR_MISSING"
            task = obj.get("task_id")
            if identity(task, operation=True):
                row["task_id"] = task
            paths = obj.get("image_paths")
            if isinstance(paths, list) and paths and all(local_image(p, task) for p in paths):
                row["image_paths"] = paths
        else:
            for field in ("ok", "unknown"):
                if type(obj.get(field)) is bool:
                    row[field] = obj[field]
            machine = obj.get("machine")
            if isinstance(machine, dict):
                projected = {}
                for field in ("id", "lease", "operation_id"):
                    value = machine.get(field)
                    if identity(value, operation=field in ("lease", "operation_id")):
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


def pods_from(value, *, attested=False):
    if not isinstance(value, list):
        raise ValueError
    result = []
    for pod in value:
        row = select(pod, POD_FIELDS)
        if not identity(row.get("id")):
            raise ValueError
        if not attested:
            row = {k: v for k, v in row.items() if k != "name" and
                   (k == "id" or type(v) in (int, float) or
                    (k in ("state", "status", "desiredStatus") and v in ("RUNNING", "EXITED", "STOPPED", "CREATED", "TERMINATED", "PENDING", "PROVISIONING", "STARTING")))}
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
    if name == "generation_preflight" and isinstance(obj.get("checks"), dict):
        checks = obj["checks"]
        fields = ("entry", "prompt", "rejected_inputs_empty", "target", "requirements_match")
        row["checks"] = {k: checks[k] for k in fields if type(checks.get(k)) is bool}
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


def frozen_requirements(destination):
    """Derive the proposed invocation's declarations in an isolated offline Agent."""
    import socket
    def blocked(*args, **kwargs):
        raise OSError("offline")
    socket.socket.connect = blocked
    socket.socket.connect_ex = blocked
    # Do not consult launcher settings or credentials on the freeze source host.
    os.environ.clear()
    with tempfile.TemporaryDirectory(prefix="astrid-freeze-") as home:
        os.environ.update(HOME=home, XDG_CONFIG_HOME=home, XDG_DATA_HOME=home,
                          XDG_CACHE_HOME=home, PATH=os.defpath)
        with quiet_dependency(), tempfile.TemporaryDirectory(dir=home) as scratch:
            from astrid.sdk.generation import _load_model_registry, _prepare_catalog_target_workflow
            from astrid.core.generation.backends.vibecomfy import VibeComfyBackend
            from astrid.core.generation import entries
            from astrid.core.generation.managed_preparation import judge_declarations
            from astrid.packs.vibecomfy.production_engine import _canonical_bundle_value, load_workflow_path
            from vibecomfy.workflow_bundle import emit_bundle
            registry = _load_model_registry()
            workflow, _, _, _ = _prepare_catalog_target_workflow(
                registry=registry, candidate=registry.get("z-image"), mode="t2i", modality="image",
                inputs={"prompt": PROMPT}, target_client=None, backend=VibeComfyBackend(target_client=None),
                defer_target=True, reuse_default_registry=True)
            root = Path(scratch)
            capsule = root / "workflow.py"
            emit_bundle(workflow, capsule, {"operation": "authored"})
            canonical = _canonical_bundle_value(load_workflow_path(capsule, root / "load").resolved).workflow
            requirements, _ = judge_declarations(canonical, root / "engine", entries.engine_table()["comfyui"])
        if not isinstance(requirements, dict) or not requirements:
            raise ValueError
        with destination.open("x", encoding="utf-8") as f:
            json.dump(requirements, f, sort_keys=True)
            f.write("\n")
    print("REQUIREMENTS_WRITTEN")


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
                transport = obj.get("transport")
                if isinstance(transport, dict):
                    proxy = transport.get("https_proxy")
                    ca = transport.get("ca_variables")
                    no_proxy = transport.get("no_proxy_other_hosts")
                    if ((proxy is None or (isinstance(proxy, str) and
                         approved_provider_environment({"HTTPS_PROXY": proxy}, proxy))) and
                        isinstance(ca, list) and all(v in PLATFORM_CA_VARS for v in ca) and
                        type(no_proxy) is bool):
                        result[name + "_transport"] = {"https_proxy": proxy, "ca_variables": ca,
                                                      "no_proxy_other_hosts": no_proxy}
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
        if name == "generation_preflight" and row.get("status") in ("ready", "ready_with_warnings", "blocked", "unknown"):
            result[name]["status"] = row["status"]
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
        if name == "census":
            p.add_argument("--owner-attests-same-credential", action="store_true")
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
    p.add_argument("kind", choices=("setup", "machines", "defaults", "doctor", "project", "claim", "release", "generation", "generation-preflight", "help-claim", "help-release", "help-generation"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expect-data-root")
    p.add_argument("--expect-realm")
    p.add_argument("--expect-requirements", type=Path)
    sub.add_parser("saved-policy", allow_abbrev=False)
    p = sub.add_parser("frozen-requirements", allow_abbrev=False)
    p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "saved-policy":
        try:
            with quiet_dependency():
                from astrid.core.generation import settings
                checks = policy_checks(settings.machine_policy("runpod"))
            print(json.dumps(checks, sort_keys=True))
            return 0 if all(checks.values()) else 2
        except Exception:
            print("SAVED_POLICY_ERROR", file=sys.stderr)
            return 2
    if args.command == "frozen-requirements":
        try:
            frozen_requirements(args.output)
            return 0
        except Exception:
            print("REQUIREMENTS_ERROR", file=sys.stderr)
            return 2
    if args.command == "capture":
        try:
            if (args.kind == "setup" and (not args.expect_data_root or not args.expect_realm)) or (args.kind == "project" and not args.expect_data_root):
                raise ValueError
            return capture(args.kind, sys.stdin, args.output, args.expect_data_root, args.expect_realm, args.expect_requirements)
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
    if args.command != "census" and not identity(args.pod_id):
        print("INVALID_ID", file=sys.stderr)
        return 2
    if args.command == "terminate" and not args.yes:
        print("CONFIRMATION_REQUIRED", file=sys.stderr)
        return 2
    if not args.go:
        print(json.dumps({"status": "DRY_RUN", "warning": WARNING}))
        return 0
    if os.environ.get("SSLKEYLOGFILE"):
        print("SSLKEYLOGFILE_FORBIDDEN", file=sys.stderr)
        return 2
    if not approved_provider_environment() or not approved_ca_environment(os.environ, os.environ.get("QUALIFIER_APPROVED_CA_SHA256")):
        print("UNAPPROVED_PROVIDER_ENDPOINT", file=sys.stderr)
        return 2
    if not key:
        print("KEY_REQUIRED", file=sys.stderr)
        return 2
    try:
        with quiet_dependency():
            from runpod_lifecycle import api
            if args.command == "terminate":
                api.terminate_pod(args.pod_id, key)
            pods = pods_from(api.list_pods(key), attested=args.command == "census" and args.owner_attests_same_credential)
        if args.command == "census":
            print(json.dumps({"pods": safe(pods, key), "warning": WARNING,
                              "transport": transport_record(os.environ, os.environ["QUALIFIER_APPROVED_ROUTE"])}))
            return 0
        present = any(p["id"] == args.pod_id for p in pods)
        print(json.dumps({"status": "PRESENT" if present else "ABSENT_FROM_LISTING", "warning": WARNING}))
        return 1 if present else 0
    except Exception:
        print("LIFECYCLE_ERROR", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
