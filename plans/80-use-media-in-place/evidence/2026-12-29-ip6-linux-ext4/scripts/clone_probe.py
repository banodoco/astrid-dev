"""Capture the Linux clone-route refusal, typed, from the live Runtime (Plan 80 IP-6)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

AGENT = Path(os.environ["IP6_AGENT"])
sys.path.insert(0, str(AGENT))

from astrid.sdk.client import AstridClient  # noqa: E402
from astrid.sdk.workspace_client import WorkspaceClientError  # noqa: E402

connection = json.loads(Path(os.environ["IP6_SCRATCH"], "connection.json").read_text())
project = os.environ["PROJ"]
source = Path(os.environ["IP6_SOURCE"]).resolve()
info = source.stat()
identity = {"dev": info.st_dev, "ino": info.st_ino, "size": info.st_size, "mtime_ns": info.st_mtime_ns}

with AstridClient.open_from_launcher(start_pack_host=False, client_name="ip6-clone-probe") as client:
    remote = client._remote._transport
    try:
        result = remote.clone_project_media(
            project, str(source), identity, "video/mp4", idempotency_key="ip6-clone-probe-1",
            filename=source.name, width=320, height=240, duration_seconds=2.0,
        )
    except WorkspaceClientError as exc:
        print(json.dumps({"clone_route": "refused", "code": exc.code, "message": exc.message,
                          "details": dict(getattr(exc, "details", {}) or {})}, indent=2))
    else:
        print(json.dumps({"clone_route": "accepted", "result": str(result)}, indent=2))
