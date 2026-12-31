#!/usr/bin/env python3
"""LS-1 step (b) throwaway caller: admit one task through the product Runtime client.

NOT product code. Uses the product caller client ``astrid_runtime_client.WorkspaceClient``
(the generated Runtime client vendored by astrid-agent at the pinned revision) to do the
*create* half of the Runtime lifecycle, wait for the terminal state, then *fetch + hash* the
settled output object. Everything it calls is product code; only the surrounding timing and
the CLI wrapper are throwaway.

Runs two ways (LS-1(b)'s "Python SDK start" vs "native command-line start"):
  * imported as a function, ``run_call(...)`` — the caller is already in-process ("SDK");
  * executed as ``python caller.py --endpoint ... --token ... --spec-json ...`` — a fresh
    interpreter measures the command-line start cost before the same lifecycle runs ("CLI").
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

T_ENTRY = time.perf_counter()  # first statement executed in a fresh interpreter


def run_call(*, endpoint: str, token: str, capability_id: str, capability_digest: str,
             project_slug: str, spec: dict, storage_estimate: dict,
             idempotency_key: str, timeout_s: float = 1800.0) -> dict:
    """Admit one task, wait for it, fetch + hash the primary output. Returns ms marks."""
    marks: dict = {}
    t0 = time.perf_counter()
    from astrid_runtime_client import WorkspaceClient  # product caller client

    marks["import_ms"] = (time.perf_counter() - t0) * 1000.0

    client = WorkspaceClient(endpoint, token)
    t = time.perf_counter()
    client.handshake("ls1b-caller", "0.1.0", ["projects:read", "tasks:read", "objects:read"])
    marks["handshake_ms"] = (time.perf_counter() - t) * 1000.0

    t = time.perf_counter()
    project = client.create_project("LS1b", slug=project_slug,
                                    idempotency_key=project_slug + "-project")
    marks["project_ms"] = (time.perf_counter() - t) * 1000.0
    project_id = project.project_id

    t = time.perf_counter()
    task = client.admit_task(
        capability_id=capability_id,
        capability_digest=capability_digest,
        input_object_ids=[],
        project_id=project_id,
        idempotency_key=idempotency_key,
        spec=spec,
        storage_estimate=storage_estimate,
    )
    marks["create_ms"] = (time.perf_counter() - t) * 1000.0
    task_id = task.task_id

    t = time.perf_counter()
    state = None
    deadline = time.time() + timeout_s
    completed = None
    while time.time() < deadline:
        completed = client.get_task(task_id)
        state = completed.state
        if state in ("succeeded", "failed", "cancelled"):
            break
        time.sleep(0.05)
    marks["wait_ms"] = (time.perf_counter() - t) * 1000.0

    outputs = []
    fetch_ms = 0.0
    if state == "succeeded":
        result = completed.result or {}
        for row in (result.get("outputs") or []):
            t = time.perf_counter()
            obj = client.get_object(row["digest"])
            data = obj.data
            digest = "sha256:" + hashlib.sha256(data).hexdigest()
            fetch_ms += (time.perf_counter() - t) * 1000.0
            outputs.append({
                "name": row.get("name"),
                "declared_digest": row.get("digest"),
                "reexport_digest": digest,
                "match": digest == row.get("digest"),
                "bytes": len(data),
            })
    marks["fetch_hash_ms"] = fetch_ms
    return {"task_id": task_id, "state": state, "marks": marks, "outputs": outputs,
            "entry_perf": T_ENTRY}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", required=True)
    ap.add_argument("--token", required=True)
    ap.add_argument("--capability-id", required=True)
    ap.add_argument("--capability-digest", required=True)
    ap.add_argument("--project-slug", required=True)
    ap.add_argument("--spec-json", required=True)
    ap.add_argument("--storage-estimate-json", default="{}")
    ap.add_argument("--idempotency-key", required=True)
    ap.add_argument("--start-wall", type=float, default=None,
                    help="parent's time.time() when this process was spawned")
    ap.add_argument("--timeout-s", type=float, default=1800.0)
    args = ap.parse_args()
    try:
        report = run_call(
            endpoint=args.endpoint, token=args.token,
            capability_id=args.capability_id, capability_digest=args.capability_digest,
            project_slug=args.project_slug, spec=json.loads(args.spec_json),
            storage_estimate=json.loads(args.storage_estimate_json),
            idempotency_key=args.idempotency_key, timeout_s=args.timeout_s,
        )
        report["ok"] = True
    except BaseException as exc:  # noqa: BLE001
        import traceback
        report = {"ok": False, "error": f"{type(exc).__name__}: {exc}",
                  "traceback_tail": traceback.format_exc().splitlines()[-15:]}
    report["process_start_overhead_ms"] = (
        None if args.start_wall is None else (time.time() - args.start_wall) * 1000.0)
    print(json.dumps(report), flush=True)
    return 0 if report.get("ok") else 4


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
