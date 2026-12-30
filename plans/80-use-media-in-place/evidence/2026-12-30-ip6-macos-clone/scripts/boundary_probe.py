"""The clone route's boundary refusals, typed, against the live Runtime (Plan 80 IP-6 case 8).

Every refusal must carry a stable ``code`` from ``astrid/sdk/remote.py``'s typed
set and leave the catalog and the Runtime staging tree exactly as it found them.
Drives the same generated ``clone_project_media`` operation the Agent uses.

Prints one JSON array to stdout, one object per case.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

AGENT = Path(os.environ["IP6_AGENT"])
sys.path.insert(0, str(AGENT))

from astrid.sdk.client import AstridClient  # noqa: E402
from astrid.sdk.pagination import paged_rows  # noqa: E402
from astrid.sdk.workspace_client import WorkspaceClientError  # noqa: E402

SCRATCH = Path(os.environ["IP6_SCRATCH"])
STAGING = SCRATCH / "realm" / "staging"
PROJ = os.environ["PROJ"]
SCRATCH_DIR = SCRATCH / "boundary"


def identity(path: Path) -> dict:
    st = path.stat()
    return {"dev": st.st_dev, "ino": st.st_ino, "size": st.st_size, "mtime_ns": st.st_mtime_ns}


def staging_files() -> list[str]:
    uploads = STAGING / "uploads"
    return sorted(p.name for p in uploads.glob("*")) if uploads.exists() else []


def catalog_counts(transport) -> dict:
    objs, cursor = [], None
    while True:
        page, cursor = transport.list_project_objects(PROJ, cursor=cursor, limit=200)
        objs += page
        if not cursor:
            break
    gens = paged_rows(transport.list_generations, PROJ) or []
    variants = []
    for generation in gens:
        variants += paged_rows(transport.list_variants, generation["generation_id"]) or []
    return {"objects": len(objs), "generations": len(gens), "variants": len(variants)}


def main() -> int:
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    real = SCRATCH_DIR / "clip.mp4"
    real.write_bytes((SCRATCH / "media" / "a" / "clip.mp4").read_bytes())
    link = SCRATCH_DIR / "link.mp4"
    if link.is_symlink() or link.exists():
        link.unlink()
    link.symlink_to(real)
    directory = SCRATCH_DIR / "folder.mp4"
    directory.mkdir(exist_ok=True)
    fifo = SCRATCH_DIR / "pipe.mp4"
    if not fifo.exists():
        os.mkfifo(fifo)
    unreadable = SCRATCH_DIR / "denied.mp4"
    unreadable.write_bytes(real.read_bytes())
    os.chmod(unreadable, 0o000)

    cases = [
        ("relative-path", "clip.mp4", {"dev": 1, "ino": 1, "size": 1, "mtime_ns": 1}, None),
        ("missing-file", str(SCRATCH_DIR / "nope.mp4"), {"dev": 1, "ino": 1, "size": 1, "mtime_ns": 1}, None),
        ("directory", str(directory), identity(directory), None),
        ("symlink", str(link), identity(link), None),
        ("fifo", str(fifo), identity(fifo), None),
        ("unreadable", str(unreadable), identity(unreadable), None),
        ("identity-mismatch", str(real), dict(identity(real), mtime_ns=identity(real)["mtime_ns"] + 1), None),
        ("too-large", str(SCRATCH / "media" / "big" / "clip.mp4"), identity(SCRATCH / "media" / "big" / "clip.mp4"), None),
        ("expected-digest", str(real), identity(real), "sha256:" + "0" * 64),
    ]

    results = []
    with AstridClient.open_from_launcher(start_pack_host=False, client_name="ip6-macos-boundary") as client:
        transport = client._remote._transport
        for name, path, ident, expected in cases:
            before = catalog_counts(transport)
            staging_before = staging_files()
            record = {"case": name, "path": path, "identity": ident}
            try:
                result = transport.clone_project_media(
                    PROJ, path, ident, "video/mp4", idempotency_key=f"ip6-boundary-{name}",
                    filename=Path(path).name, expected_digest=expected,
                )
            except WorkspaceClientError as exc:
                record.update({"refused": True, "code": exc.code, "message": exc.message,
                               "details": dict(exc.details or {})})
            else:
                record.update({"refused": False, "result": result})
            record["catalog_before"] = before
            record["catalog_after"] = catalog_counts(transport)
            record["staging_before"] = staging_before
            record["staging_after"] = staging_files()
            record["left_nothing_behind"] = (
                record["catalog_before"] == record["catalog_after"]
                and record["staging_before"] == record["staging_after"] == []
            )
            results.append(record)
    os.chmod(unreadable, 0o600)
    print(json.dumps(results, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
