#!/usr/bin/env python3
"""Throwaway LS-1 resident script (plan 55 step a). NOT product code.

Holds ONE HTTP connection (http.client.HTTPConnection, HTTP/1.1 keep-alive)
and ONE websocket (websocket-client) to a real ComfyUI on a Modal T4 with the
model already loaded (warm). It fills a hand-prepared prompt (prompt.json),
submits it once, blocks on the websocket push for completion (never polls),
reads /history/{prompt_id} exactly once, then fetches and sha256-hashes each
declared output in a single streaming pass over the bytes.

Wake protocol, taken from ComfyUI 6bfaacc6 itself
(``main.py::prompt_worker``): the worker sends ``execution_success`` from
inside the executor *before* it commits the history record, then calls
``q.task_done()`` (which writes ``/history``), and only then sends
``executing`` with ``node: null``. So the post-commit push — not
``execution_success`` — is the signal that a single history read can be
trusted. Both events are queued through the same ``messages`` queue, so the
order on the wire is guaranteed.

Phases reported separately, in milliseconds:
  validation     fill the hand-prepared prompt + ComfyUI validates the graph
                 and issues a prompt id (submit start -> /prompt response)
  queue          /prompt response -> execution_start push event
  execution      execution_start -> execution_success push event
  history-ready  execution_success -> the post-commit push -> the single
                 /history/{prompt_id} read, parsed (sub-split reported as
                 history_wake_ms and history_read_ms)
  fetch+hash     fetch each declared output and sha256 it in one pass
  unaccounted    wall - (validation + queue + execution + history-ready
                 + fetch+hash)

wall is the caller's own wall clock for one job: from just before the template
is filled to the last output byte hashed.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import statistics
import sys
import time
import uuid
from urllib.parse import urlencode

import websocket


class Resident:
    """One held HTTP connection and one held websocket for the whole session."""

    def __init__(self, host: str, port: int, job_timeout: float) -> None:
        self.host = host
        self.port = port
        self.job_timeout = job_timeout
        self.client_id = str(uuid.uuid4())
        self.http = http.client.HTTPConnection(host, port, timeout=job_timeout)
        self.ws = websocket.create_connection(
            f"ws://{host}:{port}/ws?clientId={self.client_id}",
            timeout=job_timeout,
        )
        self.http_sock_id = id(self.http.sock) if self.http.sock is not None else None
        self.events_seen = 0

    # ---- HTTP (one held connection for every request of the session) -----
    def _json(self, method: str, path: str, body: dict | None = None) -> dict:
        headers = {"Accept": "application/json"}
        payload = None
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        self.http.request(method, path, body=payload, headers=headers)
        resp = self.http.getresponse()
        raw = resp.read()
        if resp.status != 200:
            raise RuntimeError(f"{method} {path} -> HTTP {resp.status}: {raw[:400]!r}")
        return json.loads(raw)

    def object_info(self) -> dict:
        return self._json("GET", "/object_info")

    def system_stats(self) -> dict:
        return self._json("GET", "/system_stats")

    def prompt(self, payload: dict) -> dict:
        return self._json("POST", "/prompt", payload)

    def history(self, prompt_id: str) -> dict:
        return self._json("GET", f"/history/{prompt_id}")

    def fetch_and_hash(self, filename: str, subfolder: str, folder: str) -> dict:
        query = urlencode({"filename": filename, "subfolder": subfolder, "type": folder})
        self.http.request("GET", f"/view?{query}", headers={"Accept": "*/*"})
        resp = self.http.getresponse()
        if resp.status != 200:
            raise RuntimeError(f"GET /view -> HTTP {resp.status}")
        digest = hashlib.sha256()
        size = 0
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
        return {"filename": filename, "bytes": size, "sha256": digest.hexdigest()}

    # ---- websocket: woken by pushes, never by polling --------------------
    def wait_event(self, describe: str, matches) -> tuple[dict, float, float]:
        """Block on the held socket until a matching push arrives.

        Returns (event, perf_counter receipt, epoch-ms receipt).
        """
        while True:
            raw = self.ws.recv()
            received_perf, received_epoch = time.perf_counter(), time.time() * 1000.0
            self.events_seen += 1
            event = json.loads(raw)
            if event.get("type") in ("execution_error", "execution_interrupted"):
                raise RuntimeError(f"ComfyUI {event['type']}: {json.dumps(event)[:600]}")
            if matches(event):
                return event, received_perf, received_epoch

    def close(self) -> None:
        try:
            self.ws.close()
        finally:
            self.http.close()


def build_payload(template: dict, seed: int, client_id: str) -> dict:
    """Fill the hand-prepared prompt: one seed slot and the private output prefix."""
    payload = json.loads(json.dumps(template))
    for node in payload["prompt"].values():
        if node.get("class_type") == "KSampler":
            node["inputs"]["seed"] = seed
        if node.get("class_type") == "SaveImage":
            node["inputs"]["filename_prefix"] = f"ls1_warm_{seed}"
    payload["client_id"] = client_id
    return payload


def received_lag(event: dict, received_epoch_ms: float) -> float | None:
    """Local receipt of a push minus ComfyUI's own server timestamp for it."""
    server_ts = (event.get("data") or {}).get("timestamp")
    return None if server_ts is None else received_epoch_ms - server_ts


def one_job(session: Resident, template: dict, seed: int) -> dict:
    t0 = time.perf_counter()

    # 1. validation: fill the template, ComfyUI validates the graph and queues it.
    payload = build_payload(template, seed, session.client_id)
    accepted = session.prompt(payload)
    t_post = time.perf_counter()
    if not accepted.get("prompt_id"):
        raise RuntimeError(f"no prompt_id in /prompt response: {json.dumps(accepted)[:600]}")
    prompt_id = accepted["prompt_id"]
    if accepted.get("node_errors"):
        raise RuntimeError(f"prompt refused: {json.dumps(accepted['node_errors'])[:600]}")

    def for_prompt(event_type):
        return lambda event: (
            event.get("type") == event_type
            and (event.get("data") or {}).get("prompt_id") == prompt_id
        )

    # 2. queue: the executor picks the prompt up.
    start_event, t_exec_start, start_recv = session.wait_event(
        "execution_start", for_prompt("execution_start")
    )

    # 3. execution: ComfyUI's own graph execution.
    done_event, t_exec_done, done_recv = session.wait_event(
        "execution_success", for_prompt("execution_success")
    )

    # 4. history-ready: ComfyUI's post-commit push (executing, node=null),
    #    then exactly one history read.
    ready_event, t_ready, ready_recv = session.wait_event(
        "executing(node=null)",
        lambda event: event.get("type") == "executing"
        and (event.get("data") or {}).get("node") is None,
    )
    history_reads = 1
    history = session.history(prompt_id)
    t_history = time.perf_counter()

    record = history.get(prompt_id)
    if not record:
        raise RuntimeError(
            f"/history has no record for {prompt_id} after the post-commit push"
        )
    status = (record.get("status") or {}).get("status_str")
    files = [
        (node_id, item)
        for node_id, node_out in (record.get("outputs") or {}).items()
        for item in node_out.get("images", [])
    ]

    # 5. fetch+hash: one streaming pass over each declared output.
    hashes = []
    for node_id, item in files:
        got = session.fetch_and_hash(
            item["filename"], item.get("subfolder", ""), item.get("type", "output")
        )
        got["node_id"] = node_id
        hashes.append(got)
    t_end = time.perf_counter()

    phases = {
        "validation_ms": (t_post - t0) * 1000.0,
        "queue_ms": (t_exec_start - t_post) * 1000.0,
        "execution_ms": (t_exec_done - t_exec_start) * 1000.0,
        "history_ready_ms": (t_history - t_exec_done) * 1000.0,
        "fetch_hash_ms": (t_end - t_history) * 1000.0,
    }
    wall_ms = (t_end - t0) * 1000.0
    phases["unaccounted_ms"] = wall_ms - sum(phases.values())

    return {
        "kind": "job",
        "seed": seed,
        "prompt_id": prompt_id,
        "status": status,
        "queue_number": accepted.get("number"),
        "history_reads": history_reads,
        "outputs": hashes,
        "phases": phases,
        "wall_ms": wall_ms,
        "phase_sum_ms": sum(v for k, v in phases.items() if k != "unaccounted_ms"),
        "history_ready_split_ms": {
            "history_wake_ms": (t_ready - t_exec_done) * 1000.0,
            "history_read_ms": (t_history - t_ready) * 1000.0,
        },
        "comfy_span_ms": (
            (done_event.get("data") or {}).get("timestamp")
            - (start_event.get("data") or {}).get("timestamp")
        ),
        # local receipt of a push minus ComfyUI's own server timestamp for it.
        # The post-commit push is sent without a timestamp, so it reports None.
        "ws_receive_lag_ms": {
            "execution_start": received_lag(start_event, start_recv),
            "execution_success": received_lag(done_event, done_recv),
            "history_ready": received_lag(ready_event, ready_recv),
        },
    }


def summarize(jobs: list[dict]) -> dict:
    def col(path: str) -> list[float]:
        values = []
        for job in jobs:
            cur = job
            for key in path.split("."):
                cur = cur[key]
            values.append(cur)
        return values

    names = [
        "phases.validation_ms",
        "phases.queue_ms",
        "phases.execution_ms",
        "phases.history_ready_ms",
        "phases.fetch_hash_ms",
        "phases.unaccounted_ms",
        "wall_ms",
        "history_ready_split_ms.history_wake_ms",
        "history_ready_split_ms.history_read_ms",
        "ws_receive_lag_ms.execution_start",
        "ws_receive_lag_ms.execution_success",
        "ws_receive_lag_ms.history_ready",
    ]
    summary = {"kind": "summary", "n": len(jobs)}
    for name in names:
        values = [v for v in col(name) if v is not None]
        summary[name] = (
            None
            if not values
            else {
                "median": statistics.median(values),
                "slowest": max(values),
                "fastest": min(values),
            }
        )
    summary["prompt_ids"] = [job["prompt_id"] for job in jobs]
    summary["all_succeeded"] = all(job["status"] == "success" for job in jobs)
    summary["history_reads_per_job"] = sorted({job["history_reads"] for job in jobs})
    summary["distinct_outputs"] = len({out["sha256"] for job in jobs for out in job["outputs"]})
    summary["output_bytes"] = sorted({out["bytes"] for job in jobs for out in job["outputs"]})
    summary["wall_minus_phases_max_abs_error_ms"] = max(
        abs(job["wall_ms"] - job["phase_sum_ms"] - job["phases"]["unaccounted_ms"]) for job in jobs
    )
    return summary


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8188)
    ap.add_argument("--template", default=os.path.join(os.path.dirname(__file__), "prompt.json"))
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--seed", type=int, default=20261229)
    ap.add_argument("--job-timeout", type=float, default=300.0)
    ap.add_argument("--out", default="-")
    args = ap.parse_args()

    with open(args.template, encoding="utf-8") as handle:
        template = json.load(handle)
    session = Resident(args.host, args.port, args.job_timeout)
    out = sys.stdout if args.out == "-" else open(args.out, "w", encoding="utf-8")

    def emit(obj: dict) -> None:
        out.write(json.dumps(obj) + "\n")
        out.flush()

    try:
        info = session.object_info()
        stats = session.system_stats()
        device = (stats.get("devices") or [{}])[0]
        system = stats.get("system") or {}
        emit({
            "kind": "boot",
            "client_id": session.client_id,
            "object_info_classes": len(info),
            "object_info_has_KSampler": "KSampler" in info,
            "history_readable": isinstance(session.history("__ls1_probe__"), dict),
            "device": {
                "name": device.get("name"),
                "type": device.get("type"),
                "vram_total": device.get("vram_total"),
                "torch_version": system.get("pytorch_version"),
                "comfyui_version": system.get("comfyui_version"),
                "python_version": system.get("python_version"),
            },
            "http_socket_id": session.http_sock_id,
            "websocket_held": True,
        })

        for i in range(args.warmup):
            job = one_job(session, template, args.seed + 100000 + i)
            job["kind"] = "warmup"
            emit(job)

        jobs = []
        for i in range(args.runs):
            job = one_job(session, template, args.seed + i)
            jobs.append(job)
            emit(job)

        emit(summarize(jobs))
        emit({"kind": "connection", "http_socket_id": session.http_sock_id,
              "ws_events_seen": session.events_seen})
    finally:
        session.close()
        if out is not sys.stdout:
            out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
