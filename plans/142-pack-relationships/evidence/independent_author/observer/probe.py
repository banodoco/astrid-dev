"""Product-side probe for the PK-7 fresh-author trial.

Run by `astrid-pack` (and by the trial harness) as its own subprocess. It is
harness instrumentation, not author code: the product has no public command that
runs a pack action without a Runtime, or that prints the relationship view, so
this uses the product's own Python API to do both, on the collection it is given.
It never reads a colour from a contribution: the host action does that itself.
"""
import hashlib
import json
import sys
from pathlib import Path


def _registry(collection, extra=None):
    from astrid.core.extensions.registry import ExtensionRegistry
    from astrid.core.extensions.scopes import Root
    roots = [Root("installed", Path(collection), True, "fresh-author trial")]
    if extra:
        roots.append(Root("user", Path(extra), True, "author working copies"))
    return ExtensionRegistry(roots=roots).load()


def relationships(op):
    from astrid.core.pack.relationships import build_relationship_view
    view = build_relationship_view(registry=_registry(op["collection"], op.get("working")), calls=[])
    return view


def render(op):
    from astrid.core.execution.generic_host import GenericPackHost
    host = GenericPackHost(pack_roots=[op["collection"]])
    host.discover()
    capability = f"{op['host']}.render"
    if capability not in host.capabilities:
        return {"ok": False, "reason": f"{capability} is not installed",
                "capabilities": sorted(c for c in host.capabilities if c.endswith(".render"))}
    attempt = Path(op["attempt"])
    attempt.mkdir(parents=True, exist_ok=True)
    definition, admission = host.admit("executor", capability)
    host.invoke_capability(
        capability_kind="executor", capability_id=capability,
        attempt=attempt, definition=definition, admission=admission,
        request={"inputs": {}, "out": str(attempt / "outputs"),
                 "python_exec": sys.executable, "invocation": "runtime",
                 "project": "fresh-author-trial", "project_was_auto_resolved": True},
    )
    image = attempt / "outputs" / "render.png"
    manifest = attempt / "outputs" / "manifest.json"
    receipt = json.loads(manifest.read_text()) if manifest.exists() else None
    return {
        "ok": image.exists(), "host": op["host"], "attempt": str(attempt),
        "bytes": image.stat().st_size if image.exists() else None,
        "digest": "sha256:" + hashlib.sha256(image.read_bytes()).hexdigest() if image.exists() else None,
        "receipt": receipt,
    }


def main():
    op = json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps({"relationships": relationships, "render": render}[op["action"]](op)))


main()
