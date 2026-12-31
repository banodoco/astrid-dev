#!/usr/bin/env python3
"""LS-1 step (b) throwaway pack command: run one ComfyUI workflow and publish its media.

NOT product code. The GenericPackHost (product) invokes this as the pack's command with
argv ``<task_spec_json> <out>``. It converts the named UI workflow to ComfyUI **API**
format (``/prompt`` rejects UI graphs), submits it to the real ComfyUI server, waits for
completion, fetches the produced media, writes it to a deterministic
``<out>/out.<ext>`` name (declared by the pack's ``path_template``, a direct leaf
because the Runtime managed-output contract carries only a direct filename), and writes the
universal ``<out>/manifest.json`` receipt.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

COMFY = os.environ.get("COMFY_URL", "http://127.0.0.1:8188")

# Roots added to sys.path so the converters resolve inside the ComfyUI image:
# VibeComfy is vendored at /opt/VibeComfy, the ComfyUI checkout at /opt/ComfyUI.
_API_ROOTS = ("/opt/VibeComfy", "/opt/ComfyUI")


def _looks_like_api_graph(doc) -> bool:
    """True when *doc* is already a ComfyUI API graph (``{node_id: {class_type, inputs}}``)."""
    if not isinstance(doc, dict) or not doc:
        return False
    return all(isinstance(node, dict) and "class_type" in node for node in doc.values())


def _canonical_prompt(api: dict) -> dict:
    """Reduce a converter result to ComfyUI's exact API form: ``{id: {class_type, inputs}}``.

    VibeComfy's normalizer attaches extra node-level evidence keys (``_ui``,
    ``_input_provenance``, ``native_*``, ``_raw_widgets``); ComfyUI ignores them
    but they are not part of the API prompt, so they are dropped.
    """
    return {
        str(node_id): {"class_type": node["class_type"], "inputs": node.get("inputs", {})}
        for node_id, node in api.items()
    }


def _schema_provider():
    """Build a VibeComfy schema provider from the live server's ``/object_info``.

    ComfyUI's ``/prompt`` rejects a node whose real input names are missing, and
    the newer ComfyUI frontend no longer lists every widget as a node input: with
    no schema VibeComfy's normalizer leaves those widgets as ``widget_0``/``widget_1``
    and ComfyUI then reports "Required input is missing". The running server's
    ``/object_info`` is the authoritative node schema, so the conversion is driven
    by it. Returns ``None`` when VibeComfy or the server is unavailable.
    """
    try:
        payload = json.loads(_get("/object_info"))
        from vibecomfy.schema.provider import TargetSchemaProvider

        return TargetSchemaProvider.from_object_info(payload, server_url=COMFY)
    except Exception:  # noqa: BLE001 - fall back to schema-less normalization
        return None


def _to_api_graph(doc: dict) -> dict:
    """Convert a UI/graph workflow document to ComfyUI API format.

    ComfyUI's ``/prompt`` endpoint only accepts API-format graphs
    (``{node_id: {"class_type": ..., "inputs": {...}}}``); posting a LiteGraph UI
    document (keys ``last_node_id``/``nodes``/``links``) is rejected, so the
    document is converted before submission.  A document that is already
    API-shaped is passed through unchanged.

    Preferred converter is VibeComfy's ``normalize_to_api`` (vendored at
    ``/opt/VibeComfy``), driven by the live server's object_info schema so widget
    values take their real input names. Falls back to schema-less normalization,
    then to the ComfyUI ``convert_ui_to_api`` converter.
    """
    if _looks_like_api_graph(doc):
        return doc
    for root in _API_ROOTS:
        if os.path.isdir(root) and root not in sys.path:
            sys.path.append(root)
    api = None
    try:
        from vibecomfy.ingest.normalize import normalize_to_api
    except Exception:  # noqa: BLE001 - VibeComfy absent; use the ComfyUI converter
        normalize_to_api = None
    if normalize_to_api is not None:
        schema_provider = _schema_provider()
        attempts = []
        if schema_provider is not None:
            attempts.append({"schema_provider": schema_provider, "use_comfy_converter": False})
        attempts.extend(({"use_comfy_converter": False}, {}))
        for kwargs in attempts:
            try:
                candidate = normalize_to_api(doc, **kwargs)
            except Exception:  # noqa: BLE001 - try the next converter
                continue
            if _looks_like_api_graph(candidate):
                api = candidate
                break
    if api is None:
        from comfy.component_model.workflow_convert import convert_ui_to_api
        api = convert_ui_to_api(doc)
    if not _looks_like_api_graph(api):
        raise ValueError("workflow conversion produced no API-format nodes")
    return _canonical_prompt(api)


def _get(path: str) -> bytes:
    with urllib.request.urlopen(COMFY + path, timeout=60) as resp:
        return resp.read()


def _post(path: str, payload) -> dict:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(COMFY + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())


def _apply_overrides(workflow: dict, params: dict) -> None:
    """Best-effort binding of a text prompt / seed / steps onto the workflow nodes."""
    prompt = params.get("prompt")
    seed = params.get("seed")
    for node in workflow.values():
        if not isinstance(node, dict):
            continue
        inputs = node.get("inputs")
        if not isinstance(inputs, dict):
            continue
        if prompt is not None and "text" in inputs and isinstance(inputs["text"], str):
            inputs["text"] = prompt
        if seed is not None and "seed" in inputs:
            inputs["seed"] = int(seed)
        if "filename_prefix" in inputs:
            inputs["filename_prefix"] = "ls1b"


def main(argv: list[str]) -> int:
    envelope = json.loads(argv[0])
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    params = dict(envelope.get("spec", {}).get("params") or {})
    workflow_path = params["workflow"]
    ext = str(params.get("ext", "png")).lstrip(".")
    workflow = _to_api_graph(json.loads(Path(workflow_path).read_text(encoding="utf-8")))
    _apply_overrides(workflow, params)

    t_submit = time.perf_counter()
    resp = _post("/prompt", {"prompt": workflow, "client_id": "ls1b"})
    prompt_id = resp["prompt_id"]
    t_accepted = time.perf_counter()
    deadline = time.time() + float(params.get("timeout_s", 1800))
    record = None
    while time.time() < deadline:
        hist = json.loads(_get("/history/" + prompt_id))
        rec = hist.get(prompt_id)
        if rec is not None:
            record = rec
            break
        time.sleep(0.4)
    if record is None:
        print(json.dumps({"error": "comfy_timeout", "prompt_id": prompt_id}), flush=True)
        return 5
    t_executed = time.perf_counter()

    media = []
    for node in (record.get("outputs") or {}).values():
        for key in ("images", "gifs", "videos"):
            for item in node.get(key, []) or []:
                query = urllib.parse.urlencode({
                    "filename": item["filename"],
                    "subfolder": item.get("subfolder", ""),
                    "type": item.get("type", "output"),
                })
                data = _get("/view?" + query)
                dest = out / ("out." + ext)
                dest.write_bytes(data)
                media.append(dest)
    if not media:
        print(json.dumps({"error": "comfy_no_media", "prompt_id": prompt_id}), flush=True)
        return 6
    t_fetched = time.perf_counter()

    primary = media[0]
    digest = "sha256:" + hashlib.sha256(primary.read_bytes()).hexdigest()
    manifest = {
        "schema_version": 1,
        "kind": "ls1b.pack",
        "inputs": {},
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "warnings": [],
        "outputs": [
            {
                "name": "generated_media",
                "artifact_type": params.get("artifact_type", "application/octet-stream"),
                "path": ".",
                "entries": [{
                    "path": primary.name,
                    "bytes": primary.stat().st_size,
                    "content_hash": digest,
                    "ordinal": 0,
                    "is_primary": True,
                }],
            }
        ],
    }
    (out / "manifest.json").write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")
    print(json.dumps({
        "prompt_id": prompt_id,
        "bytes": primary.stat().st_size,
        "content_hash": digest,
        "submit_ms": (t_accepted - t_submit) * 1000.0,
        "exec_ms": (t_executed - t_accepted) * 1000.0,
        "fetch_ms": (t_fetched - t_executed) * 1000.0,
    }), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
