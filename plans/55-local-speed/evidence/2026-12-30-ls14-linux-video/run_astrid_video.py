#!/usr/bin/env python3
"""LS-14 Linux GPU: drive Astrid's own VibeComfy local-server path against a real ComfyUI.

Throwaway measurement harness (NOT product code) — the **video** half of LS-14. It calls
the *product* entry ``astrid.packs.vibecomfy.production_engine.run_workflow_result_path``
— the real Astrid path for a local ComfyUI target — on a text-to-video workflow
(Wan 2.1 T2V 1.3B, UI-workflow form in ``workflow-wan21-t2v.json``).

The first call is a warm-up (cold model load + first canonicalization); calls 2..N are the
measured warm path (the diffusion model is resident and, per LS-5/LS-15, the target's
transport/session is retained). The KSampler's ``control_after_generate`` is ``randomize``,
so VibeComfy binds a fresh seed per attempt and ComfyUI cannot serve a cache replay.

For every call the driver records:
  * the caller wall clock;
  * the transport operations it can observe by wrapping
    ``astrid.core.generation.backends.comfy_target.ComfyTargetClient``;
  * the run artifacts VibeComfy wrote under ``.vibecomfy-runtime/out/runs/<run>``;
  * every media file the call produced (bytes + sha256).

Prints one JSON document; parse ``calls`` for the numbers.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
import urllib.request
import uuid
from pathlib import Path

COMFY_URL = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")
COMFY_OUTPUT_DIR = os.environ.get("COMFY_OUTPUT_DIR", "/opt/ComfyUI/output")
WORKFLOW = os.environ.get("WORKFLOW_PATH", "/opt/ls14/workflow-wan21-t2v.json")
ROOT = Path(os.environ.get("OUT_DIR", "/tmp/ls14-video-attempt"))
CALLS = int(os.environ.get("CALLS", "2"))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _timing_view(value, depth=0):
    """Pull timing-ish keys out of an artifact without returning the whole blob."""
    if depth > 4:
        return None
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            low = str(key).lower()
            if any(token in low for token in ("tim", "phase", "duration", "elapsed",
                                              "started", "ended", "seconds", "latency",
                                              "wall", "counts", "prompt_id", "comfy")):
                out[key] = item if not isinstance(item, (dict, list)) or depth < 2 else _timing_view(item, depth + 1)
        return out or None
    return None


def _artifact_summary(run_dir: Path) -> dict:
    summary: dict = {"run_dir": run_dir.name, "files": {}}
    for name in ("metadata.json", "completion.json", "managed-generation-result.json",
                 "logs.json", "attempt.json"):
        path = run_dir / name
        if not path.is_file():
            continue
        info: dict = {"bytes": path.stat().st_size, "sha256": _sha256(path)}
        try:
            doc = json.loads(path.read_text())
            info["top_level_keys"] = sorted(doc) if isinstance(doc, dict) else None
            info["timing_view"] = _timing_view(doc)
        except Exception as exc:  # noqa: BLE001
            info["parse_error"] = f"{type(exc).__name__}: {exc}"
        summary["files"][name] = info
    tx = run_dir / "transactions"
    if tx.is_dir():
        summary["lifecycle_event_sample"] = []
        for fin in sorted(tx.glob("*/lifecycle_events.jsonl")):
            lines = fin.read_text(errors="replace").splitlines()
            for line in lines[:40]:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                summary["lifecycle_event_sample"].append(event)
            break
    return summary


def _media_files(dest: Path) -> list[dict]:
    """Every video/image file this call produced, with size and hash."""
    out = []
    for path in sorted(dest.rglob("*")):
        if not path.is_file() or path.name.startswith("."):
            continue
        if ".vibecomfy-runtime" in path.parts:
            continue
        if path.suffix.lower() not in (".mp4", ".webm", ".webp", ".gif", ".png", ".mov"):
            continue
        out.append({
            "path": path.as_posix(),
            "bytes": path.stat().st_size,
            "sha256": _sha256(path),
        })
    return out


def main() -> int:
    report: dict = {"kind": "ls14-astrid-video", "calls_planned": CALLS, "workflow": WORKFLOW}
    try:
        from astrid.packs.vibecomfy import production_engine

        report["import_ok"] = True
        report["production_engine_file"] = production_engine.__file__
    except BaseException as exc:  # noqa: BLE001
        import traceback

        report["import_ok"] = False
        report["import_error"] = f"{type(exc).__name__}: {exc}"
        report["import_traceback_tail"] = traceback.format_exc().splitlines()[-20:]
        print(json.dumps(report, indent=2), flush=True)
        return 3

    events: list[tuple[float, str]] = []
    lock = threading.Lock()

    # Independent observer of ComfyUI's own push events (a second websocket client, not
    # Astrid's transport) so its execution_start / execution_success timestamps can be read
    # back per call.
    observer_stop = threading.Event()
    observer_events: list[dict] = []
    observer_prompts: list[str] = []

    def _observe() -> None:
        try:
            import websocket  # websocket-client, in the ComfyUI image
        except Exception as exc:  # noqa: BLE001
            observer_events.append({"error": f"{type(exc).__name__}: {exc}"})
            return
        t0 = time.perf_counter()
        try:
            ws = websocket.WebSocket()
            ws.connect(f"ws://127.0.0.1:8188/ws?clientId={uuid.uuid4().hex}")
            ws.settimeout(1.0)
        except Exception as exc:  # noqa: BLE001
            observer_events.append({"error": f"connect: {type(exc).__name__}: {exc}"})
            return
        while not observer_stop.is_set():
            try:
                raw = ws.recv()
            except Exception:  # noqa: BLE001  (timeout or close)
                continue
            if not isinstance(raw, str):
                continue
            try:
                message = json.loads(raw)
            except ValueError:
                continue
            data = message.get("data") or {}
            prompt_id = data.get("prompt_id")
            observer_events.append({
                "t_ms": (time.perf_counter() - t0) * 1000.0,
                "type": message.get("type"),
                "prompt_id": prompt_id,
                "node": data.get("node"),
            })
            if message.get("type") == "execution_start" and prompt_id and prompt_id not in observer_prompts:
                observer_prompts.append(prompt_id)
        try:
            ws.close()
        except Exception:  # noqa: BLE001
            pass

    observer_thread = threading.Thread(target=_observe, daemon=True)
    observer_thread.start()
    try:
        from astrid.core.generation.backends import comfy_target

        Client = comfy_target.ComfyTargetClient
        for name in ("submit_prompt", "history", "download_output", "objects_info", "object_info"):
            if not hasattr(Client, name):
                continue
            original = getattr(Client, name)

            def wrapper(self, *args, _name=name, _original=original, **kwargs):
                t = time.perf_counter()
                result = _original(self, *args, **kwargs)
                with lock:
                    events.append((t, _name))
                return result

            setattr(Client, name, wrapper)
    except BaseException as exc:  # noqa: BLE001
        report["instrument_error"] = f"{type(exc).__name__}: {exc}"

    calls = []
    for number in range(CALLS):
        dest = ROOT / f"call-{number}" / "outputs"
        dest.mkdir(parents=True, exist_ok=True)
        with lock:
            events.clear()
        start = time.perf_counter()
        entry: dict = {"call": number, "role": "warm_up" if number == 0 else "measured"}
        try:
            result = production_engine.run_workflow_result_path(
                WORKFLOW,
                dest,
                task_identity=f"ls14-linux-video-{number}",
                attempt_identity=f"ls14-video-attempt-{number}",
                profile_id="local_server",
                comfy_url=COMFY_URL,
                comfy_output_dir=COMFY_OUTPUT_DIR,
            )
            entry["result_type"] = type(result).__name__
            entry["result_outputs"] = [str(p) for p in getattr(result, "outputs", ())]
        except BaseException as exc:  # noqa: BLE001
            import traceback

            entry["error"] = f"{type(exc).__name__}: {exc}"
            entry["error_traceback_tail"] = traceback.format_exc().splitlines()[-25:]
        entry["wall_ms"] = (time.perf_counter() - start) * 1000.0
        with lock:
            entry["transport_events_ms"] = [
                {"t_ms": (t - start) * 1000.0, "op": name} for t, name in events
            ]
        runs = sorted((dest / ".vibecomfy-runtime" / "out" / "runs").glob("*")) \
            if (dest / ".vibecomfy-runtime").is_dir() else []
        if runs:
            entry["artifact"] = _artifact_summary(runs[-1])
        entry["media"] = _media_files(dest)
        calls.append(entry)

    observer_stop.set()
    observer_thread.join(timeout=5)
    report["observer_events"] = observer_events

    # ComfyUI's own server-side timestamps for each observed prompt.
    histories = {}
    for prompt_id in observer_prompts:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:8188/history/{prompt_id}", timeout=10) as resp:
                record = json.loads(resp.read())
            entry = record.get(prompt_id) or {}
            status = entry.get("status") or {}
            histories[prompt_id] = {
                "messages": status.get("messages"),
                "completed": status.get("completed"),
                "status_str": status.get("status_str"),
            }
            messages = status.get("messages") or []
            stamps = {}
            for name, payload in messages:
                if name in ("execution_start", "execution_success") and isinstance(payload, dict):
                    stamps[name] = payload.get("timestamp")
            if "execution_start" in stamps and "execution_success" in stamps:
                histories[prompt_id]["comfy_span_ms"] = float(stamps["execution_success"] - stamps["execution_start"])
        except Exception as exc:  # noqa: BLE001
            histories[prompt_id] = {"error": f"{type(exc).__name__}: {exc}"}
    report["comfy_histories"] = histories
    report["calls"] = calls
    report["object_info_digest_files"] = [
        {"name": p.name, "bytes": p.stat().st_size, "sha256": _sha256(p)}
        for p in sorted((ROOT / "call-0" / "outputs").glob(".vibecomfy-schema/object_info.*.json"))
    ]
    report["internal_invocation"] = os.environ.get("ASTRID_INTERNAL_INVOCATION")
    print(json.dumps(report, indent=2), flush=True)
    return 0 if all("error" not in c for c in calls) else 4


if __name__ == "__main__":
    sys.exit(main())
