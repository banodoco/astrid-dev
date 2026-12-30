"""The macOS clone-route probe: fclonefileat actually cloned (Plan 80 IP-6 case 8).

Drives ``POST /v1/projects/{project}/media-imports/clones`` through the Agent's own
generated client, exactly as the Linux half's ``scripts/clone_probe.py`` did, and
records the accepted result (with its ``transfer`` field), the source identity and
digest before and after, and the store's allocated size before and after.

Prints one JSON object to stdout.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

AGENT = Path(os.environ["IP6_AGENT"])
sys.path.insert(0, str(AGENT))

from astrid.sdk.client import AstridClient  # noqa: E402
from astrid.sdk.workspace_client import WorkspaceClientError  # noqa: E402

SCRATCH = Path(os.environ["IP6_SCRATCH"])
CAS = SCRATCH / "realm" / "cas"
STAGING = SCRATCH / "realm" / "staging"
PROJ = os.environ["PROJ"]
SOURCE = Path(os.environ["IP6_SOURCE"]).resolve()


def alloc_bytes(path: Path) -> int:
    if not path.exists():
        return 0
    out = subprocess.run(["du", "-sk", str(path)], capture_output=True, text=True).stdout.split()
    return int(out[0]) * 1024 if out else 0


def staging_files() -> list[str]:
    uploads = STAGING / "uploads"
    return sorted(p.name for p in uploads.glob("*")) if uploads.exists() else []


def identity(path: Path) -> dict:
    st = path.stat()
    return {"dev": st.st_dev, "ino": st.st_ino, "size": st.st_size, "mtime_ns": st.st_mtime_ns}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


report: dict = {"source": str(SOURCE), "exists": SOURCE.exists()}
if not SOURCE.exists():
    print(json.dumps(report, indent=2))
    raise SystemExit(1)

report["identity_before"] = identity(SOURCE)
report["source_sha256_before"] = digest(SOURCE)
report["store_allocated_before_bytes"] = alloc_bytes(CAS)
report["staging_before"] = staging_files()

with AstridClient.open_from_launcher(start_pack_host=False, client_name="ip6-macos-clone-probe") as client:
    remote = client._remote._transport
    try:
        result = remote.clone_project_media(
            PROJ, str(SOURCE), identity(SOURCE), "video/mp4", idempotency_key="ip6-macos-clone-probe-1",
            filename=SOURCE.name, width=320, height=240, duration_seconds=2.0,
        )
    except WorkspaceClientError as exc:
        report.update({
            "clone_route": "refused",
            "code": exc.code,
            "message": exc.message,
            "details": dict(exc.details or {}),
        })
    else:
        report["clone_route"] = "accepted"
        report["result"] = result
        data = result.get("data") if isinstance(result, dict) else None
        report["transfer"] = data.get("transfer") if isinstance(data, dict) else None

report["identity_after"] = identity(SOURCE)
report["source_sha256_after"] = digest(SOURCE)
report["store_allocated_after_bytes"] = alloc_bytes(CAS)
report["staging_after"] = staging_files()

print(json.dumps(report, indent=2, sort_keys=True, default=str))
