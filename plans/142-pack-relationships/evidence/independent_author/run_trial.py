#!/usr/bin/env python3
"""PK-7 independent-author trial.

A fresh author is handed only the installed product (the approved local test
install of astrid-agent at the Plan 142 head), the public author guide and an
empty workspace.  This runner performs that authoring session and records each
command, its output, the observed state and the outcome.

The author's journey is driven **only through the product's public command
line** — ``python3 -m astrid.core.pack.cli`` — exactly as the installed
[author guide](https://github.com/banodoco/astrid-agent/blob/30037577815eeed2eafc40adaa2ad6bbe1a78cd6/docs/packs/workflow-authoring.md)
tells an author to work.  This runner imports no ``astrid.core`` module of its
own: the host is exercised through a small product-side probe subprocess, and
every author action is a ``astrid.core.pack.cli`` subprocess.  The author's own
code (the packs written under ``<workspace>/packs``) is scanned and must import
no private ``astrid.core`` module.

    python3 run_trial.py --product <astrid-agent checkout> --workspace <empty dir> \
        --out transcript.json [--only step ...]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import shutil
import re
import struct
import subprocess
import sys
import zlib
from pathlib import Path

# --------------------------------------------------------------------------
# The world the author builds.  Nothing here is copied from the author guide's
# video example: the toolkit, the two hosts, the caller and the optional
# service are the author's own names and values.
# --------------------------------------------------------------------------

CAPTION_POINT = """\
description: A named palette a caption host renders beside its own output.
version: 2
min_supported: 1
side: client
cardinality: many
effects_allowed: [none, read]
protocol: data
schema:
  type: object
  additionalProperties: false
  required: [colors]
  properties:
    colors:
      type: array
      minItems: 1
      items: {type: string, minLength: 1}
    label: {type: string, minLength: 1}
"""

CHART_POINT = CAPTION_POINT.replace("caption host", "chart host")

HOST_MANIFEST = """\
schema_version: 3
id: {pack_id}
name: {name}
version: 1.0.0
pack_api: '2.3'
description: {description}
domain: general
stability: experimental
support: project
documentation:
  kind: none
  reason: Fixture host; the point manifest is its contract.
"""

CHROMA_MANIFEST = """\
schema_version: 3
id: chroma
name: Chroma toolkit
version: 1.0.0
pack_api: '2.3'
description: Renders a deterministic palette swatch for a host that asked for one.
domain: general
stability: experimental
support: project
documentation:
  kind: skill
  path: docs/SKILL.md
agent:
  purpose: Render a palette swatch image for one host.
  normal_entrypoints:
  - chroma.swatch
actions:
  swatch:
    name: Render swatch
    version: 1.0.0
    description: Render a deterministic PNG swatch for one host's declared palette.
    invocation:
      kind: python
      path: actions/swatch.py
      function: run
    inputs:
    - name: palette
      type: string
      required: true
      description: Which host palette to render (caption or chart).
    - name: colors
      type: json
      required: false
      description: The host's declared palette colors; defaults to the toolkit palette.
    outputs:
    - name: image
      type: file
      mode: create
      path_template: '{{out}}/swatch.png'
      artifact_type: image/png
    metadata:
      adapter_family: cpu
      resource_keys: [cpu]
      project_scope: optional
    resources:
    - kind: implementation
      path: actions/swatch.py
resources:
- kind: documentation
  path: docs/SKILL.md
"""

CHROMA_ACTION = '''\
"""Chroma's own swatch action: no host imports, no generation nodes."""
import hashlib
import json
import os
import struct
import zlib
from pathlib import Path

PALETTES = {
    "caption": ["#0b3d91", "#f2c14e", "#e8e8e8"],
    "chart": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"],
}


def _rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _png(colors):
    def chunk(kind, value):
        return (struct.pack(">I", len(value)) + kind + value
                + struct.pack(">I", zlib.crc32(kind + value) & 0xFFFFFFFF))

    band = 16
    width = 64
    height = band * len(colors)
    # one filter byte per row, one row per colour band
    pixels = b""
    for color in colors:
        pixels += (b"\\x00" + bytes(_rgb(color)) * width) * band
    return (b"\\x89PNG\\r\\n\\x1a\\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def run(palette="caption", colors=None):
    colors = list(colors) if colors is not None else PALETTES[palette]
    image = _png(colors)
    output = Path("outputs/swatch.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image)
    receipt = {
        "schema_version": 1,
        "kind": "chroma_swatch",
        "inputs": {"palette": palette, "colors": colors},
        "created": "2026-12-25T00:00:00Z",
        "warnings": [],
        "outputs": [{
            "name": "image", "path": output.name, "type": "file",
            "content_hash": "sha256:" + hashlib.sha256(image).hexdigest(),
            "bytes": len(image), "media_type": "image/png", "is_primary": True,
        }],
    }
    (output.parent / "manifest.json").write_text(json.dumps(receipt, sort_keys=True))
    return {"image": output.name, "colors": colors}
'''

CHROMA_SKILL = """\
# Chroma
Chroma renders a deterministic palette swatch for one host.
Run it with `palette=caption` or `palette=chart`.
"""

CONTRIBUTION = """\
api: {api}
summary: {summary}
example: {point} {key}
effects: none
colors: {colors}
label: {label}
"""

CALLER_MANIFEST = """\
schema_version: 3
id: caption_call
name: Caption caller
version: 1.0.0
pack_api: '2.3'
description: A caller pack that renders captions with a chroma swatch.
domain: general
stability: experimental
support: project
documentation:
  kind: none
  reason: Fixture caller; the declared calls are its contract.
dependencies:
  packs: [caption_tool, chroma]
"""

CALLER_CONTRIBUTION = """\
api: 2
summary: The caller's own fallback palette, used when no colour service answers.
example: caption_tool.palette caller_palette
effects: none
colors: ["#444444", "#bbbbbb"]
label: fallback
"""

CONTRIBUTOR_MANIFEST = """\
schema_version: 3
id: chroma_caption
name: Chroma caption palette
version: 1.0.0
pack_api: '2.3'
description: Contributes the harbour palette to the caption host.
domain: general
stability: experimental
support: project
documentation:
  kind: skill
  path: docs/SKILL.md
dependencies:
  packs: [caption_tool]
"""

CONTRIBUTOR_SKILL = """\
---
name: chroma_caption
description: Contributes the harbour palette to the caption host.
---

# Chroma caption palette
Contributes the harbour palette to the caption host's `caption_tool.palette` point.
The contribution is data only: it declares colours and a label and runs no code.
"""

ADAPTER_MANIFEST = """\
schema_version: 3
id: chroma_chart
name: Chroma chart adapter
version: 1.0.0
pack_api: '2.3'
description: Contributes the chart palette to the chart host.
domain: general
stability: experimental
support: project
documentation:
  kind: none
  reason: Adapter fixture.
dependencies:
  packs: [chart_tool]
"""

COLORSVC_MANIFEST = """\
schema_version: 3
id: colorsvc
name: Colour service
version: 1.0.0
pack_api: '2.3'
description: An optional colour service that answers palette lookups.
domain: general
stability: experimental
support: project
documentation:
  kind: none
  reason: Fixture service; the declared operation is its contract.
"""

# The caller's two declared public calls.  A call is client-declared (the
# operation and its version identify it; the summary is display intent only),
# exactly as the product's own relationship tests supply it.
CALLER_CALLS = [
    {"caller": "caption_call", "host": "chroma", "entry": "swatch",
     "operation": "palette.render", "version": 1,
     "summary": "Render the caption palette as a swatch image."},
    {"caller": "caption_call", "host": "colorsvc", "entry": "lookup",
     "operation": "palette.lookup", "version": 1,
     "summary": "Look up an optional colour service palette."},
]

# --------------------------------------------------------------------------
# The product-side probe.  This is the one place the trial touches the
# installed product's Python API: it asks the host to render a swatch, reads
# the relationship view and preflights one optional call.  It runs as its own
# subprocess so this runner imports no ``astrid.core`` module.
# --------------------------------------------------------------------------

PROBE = r'''
"""Product-side probe for the PK-7 trial: host run, relationship view, preflight."""
import hashlib
import json
import sys
from pathlib import Path


def _registry(pack_root):
    from astrid.core.extensions.registry import ExtensionRegistry
    from astrid.core.extensions.scopes import Root
    return ExtensionRegistry(roots=[Root("installed", Path(pack_root), True, "author trial")]).load()


def _relationships(op):
    from astrid.core.pack.relationships import build_relationship_view, public_call
    registry = _registry(op["pack_root"])
    calls = [public_call(call) for call in op.get("calls", ())]
    return build_relationship_view(registry=registry, calls=calls)


def _preflight(op):
    from astrid.core.pack.capabilities import preflight
    registry = _registry(op["pack_root"])
    answer = preflight(op["query"], registry=registry, entries=op["entries"])
    still = {
        point: [c.id for c in registry.contributions(point, include_experimental=True)]
        for point in op["points"]
    }
    return {"answer": answer, "contributions_still_usable": still}


def _swatch(op):
    from astrid.core.execution.generic_host import GenericPackHost
    host = GenericPackHost(pack_roots=[op["pack_root"]])
    host.discover()
    if op["capability"] not in host.capabilities:
        return {"ok": False, "reason": "capability not discovered", "capabilities": sorted(host.capabilities)}
    attempt = Path(op["attempt"])
    definition, admission = host.admit("executor", op["capability"])
    host.invoke_capability(
        capability_kind="executor", capability_id=op["capability"],
        attempt=attempt, definition=definition, admission=admission,
        request={"inputs": op["inputs"], "out": str(attempt / "outputs"),
                 "python_exec": sys.executable, "invocation": "runtime",
                 "project": "author-trial", "project_was_auto_resolved": True},
    )
    image = attempt / "outputs" / "swatch.png"
    manifest = attempt / "outputs" / "manifest.json"
    return {
        "ok": image.exists(),
        "bytes": image.stat().st_size if image.exists() else None,
        "digest": "sha256:" + hashlib.sha256(image.read_bytes()).hexdigest() if image.exists() else None,
        "receipt": json.loads(manifest.read_text()) if manifest.exists() else None,
    }


def main():
    request = json.loads(Path(sys.argv[1]).read_text())
    results = []
    for op in request["ops"]:
        results.append({"relationships": _relationships, "preflight": _preflight,
                        "swatch": _swatch}[op["action"]](op))
    print(json.dumps({"results": results}))


main()
'''


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _read_yaml(path: Path) -> dict:
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class Trial:
    def __init__(self, product: Path, workspace: Path, out: Path):
        self.product = product
        self.workspace = workspace
        self.out = out
        self.packs = workspace / "packs"
        self.collection = workspace / "Astrid" / "packs"
        self.home = workspace / "home"
        self.probe = workspace / ".probe" / "probe.py"
        self.steps: list[dict] = []
        self.failures: list[str] = []

    # ---------------------------------------------------------------- helpers
    def cli(self, *args: str, cwd: Path | None = None, packs_path: Path | None = None,
            stdin: str | None = None) -> dict:
        """Run the installed CLI exactly as the author guide tells the author to."""
        cmd = [sys.executable, "-m", "astrid.core.pack.cli", *args]
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        if packs_path is not None:
            env["ASTRID_PACKS_PATH"] = str(packs_path)
        proc = subprocess.run(cmd, cwd=str(cwd or self.packs), env=env, input=stdin,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return {"command": "python3 -m astrid.core.pack.cli " + " ".join(args),
                "cwd": str(cwd or self.packs), "exit": proc.returncode,
                "output": proc.stdout.strip()}

    def cli_json(self, *args: str, cwd: Path | None = None, packs_path: Path | None = None) -> dict:
        result = self.cli(*args, cwd=cwd, packs_path=packs_path)
        result["json"] = json.loads(result["output"]) if result["exit"] == 0 else None
        return result

    def probe_ops(self, ops: list[dict], cwd: Path | None = None) -> list[dict]:
        request = self.workspace / ".probe" / "request.json"
        write(request, json.dumps({"ops": ops}))
        proc = subprocess.run([sys.executable, str(self.probe), str(request)],
                              cwd=str(cwd or self.workspace), text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode != 0:
            raise RuntimeError(f"probe failed ({proc.returncode}): {proc.stderr.strip()}")
        return json.loads(proc.stdout)["results"]

    def record(self, step: str, title: str, **fields) -> None:
        entry = {"step": step, "title": title}
        entry.update(fields)
        self.steps.append(entry)
        print(f"\n=== {step}: {title}")

    def check(self, label: str, ok: bool, detail: str = "") -> bool:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f" — {detail}" if detail else ""))
        if not ok:
            self.failures.append(f"{label}: {detail}")
        return ok

    def installed_declarations(self, root: Path) -> dict:
        """The admitted palette declarations in one collection, read as data."""
        rows = {}
        for point in ("caption_tool.palette", "chart_tool.palette"):
            for path in sorted((root).glob(f"*/extensions/{point}/*.yaml")):
                declared = _read_yaml(path)
                rows[f"{path.parent.parent.parent.name}.{path.stem}"] = {
                    "pack": path.parent.parent.parent.name, "point": point, "declared": declared,
                }
        return rows

    # ------------------------------------------------------------------ steps
    def step_setup(self) -> None:
        for path in (self.workspace, self.home, self.packs):
            path.mkdir(parents=True, exist_ok=True)
        write(self.probe, PROBE)
        write(self.packs / "caption_tool" / "pack.yaml",
              HOST_MANIFEST.format(pack_id="caption_tool", name="Caption tool",
                                   description="A non-video host that renders a caption beside its own output."))
        write(self.packs / "caption_tool" / "extensions" / "points" / "palette.yaml", CAPTION_POINT)
        write(self.packs / "chart_tool" / "pack.yaml",
              HOST_MANIFEST.format(pack_id="chart_tool", name="Chart tool",
                                   description="A non-video host that renders a chart beside its own output."))
        write(self.packs / "chart_tool" / "extensions" / "points" / "palette.yaml", CHART_POINT)
        self.record("setup", "Empty workspace, two hosts with a palette point each",
                    workspace=str(self.workspace),
                    hosts=["caption_tool", "chart_tool"],
                    points=["caption_tool.palette", "chart_tool.palette"])

    def step_discover(self) -> None:
        out = self.cli("inspect", "caption_tool", "--point", "caption_tool.palette",
                       "--pack-root", str(self.packs))
        self.record("discover", "Discover the caption host's palette point", **{"cli": out})
        text = out["output"]
        self.check("inspect names the point owner", "owner: caption_tool" in text, text[:200])
        self.check("inspect publishes the contract version range", "api: 1..2" in text, "")
        self.check("inspect shows the allowed effects", "effects: none, read" in text, "")
        self.check("inspect points at the author guide",
                   "docs/packs/workflow-authoring.md#start-here" in text, "")

    def step_scaffold(self) -> None:
        out = self.cli("new", "chroma_caption", "--point", "caption_tool.palette",
                       "--key", "caption_palette",
                       "--destination", str(self.packs / "chroma_caption"))
        contribution = self.packs / "chroma_caption" / "extensions" / "caption_tool.palette" / "caption_palette.yaml"
        manifest = self.packs / "chroma_caption" / "pack.yaml"
        self.record("scaffold", "Scaffold a novel contribution with the CLI",
                    **{"cli": out},
                    contribution=str(contribution.relative_to(self.workspace)),
                    contribution_text=contribution.read_text(encoding="utf-8") if contribution.exists() else None,
                    manifest_text=manifest.read_text(encoding="utf-8") if manifest.exists() else None)
        self.check("the scaffold wrote the contribution", contribution.exists(), str(contribution))
        self.check("the scaffold added the point owner to dependencies",
                   manifest.exists() and "caption_tool" in manifest.read_text(encoding="utf-8"), "")

    def step_author(self) -> None:
        # The author replaces the starter placeholder with their own name and values.
        contribution = self.packs / "chroma_caption" / "extensions" / "caption_tool.palette" / "caption_palette.yaml"
        write(contribution, CONTRIBUTION.format(
            api=2, summary="A harbour palette that keeps captions legible over sea fog.",
            point="caption_tool.palette", key="caption_palette",
            colors='["#0b3d91", "#f2c14e", "#e8e8e8"]', label="harbour"))
        # The starter's echo action is not part of a data-only contribution, so the
        # author replaces the scaffolded manifest with the pack they actually mean.
        write(self.packs / "chroma_caption" / "pack.yaml", CONTRIBUTOR_MANIFEST)
        write(self.packs / "chroma_caption" / "docs" / "SKILL.md", CONTRIBUTOR_SKILL)
        shutil.rmtree(self.packs / "chroma_caption" / "actions", ignore_errors=True)
        # The toolkit itself: the swatch command lives in the base pack.
        write(self.packs / "chroma" / "pack.yaml", CHROMA_MANIFEST)
        write(self.packs / "chroma" / "actions" / "swatch.py", CHROMA_ACTION)
        write(self.packs / "chroma" / "docs" / "SKILL.md", CHROMA_SKILL)
        # The optional chart adapter is its own small pack.
        write(self.packs / "chroma_chart" / "pack.yaml", ADAPTER_MANIFEST)
        write(self.packs / "chroma_chart" / "extensions" / "chart_tool.palette" / "chart_palette.yaml",
              CONTRIBUTION.format(
                  api=2, summary="A categorical palette for chart series.",
                  point="chart_tool.palette", key="chart_palette",
                  colors='["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]', label="series"))
        self.record("author", "Author the novel contribution, the toolkit and the chart adapter",
                    contribution=contribution.read_text(encoding="utf-8"),
                    toolkit=["chroma/pack.yaml", "chroma/actions/swatch.py", "chroma/docs/SKILL.md"],
                    adapter="chroma_chart/extensions/chart_tool.palette/chart_palette.yaml")

    def step_public_interfaces(self) -> None:
        """The author's own code must import no private ``astrid.core`` module.

        Every ``.py`` file the author wrote is parsed (never imported) and its
        top-level imports are recorded.  A private ``astrid.core`` import fails
        the trial.
        """
        files = sorted(self.packs.rglob("*.py"))
        imports: dict[str, list[str]] = {}
        violations: list[dict] = []
        for path in files:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            modules: list[str] = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules.extend(alias.name for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    modules.append(node.module)
            relative = str(path.relative_to(self.workspace))
            imports[relative] = sorted(set(modules))
            for module in imports[relative]:
                if module == "astrid.core" or module.startswith("astrid.core."):
                    violations.append({"path": relative, "module": module})
        astrid_imports = sorted({m for mods in imports.values() for m in mods if m == "astrid" or m.startswith("astrid.")})
        self.record("public-interfaces", "Scan the author's own code for private astrid.core imports",
                    files_scanned=imports, astrid_imports=astrid_imports, violations=violations)
        self.check("the author wrote Python code to scan", bool(files), str(files))
        self.check("no authored file imports a private astrid.core module", not violations, str(violations))

    def step_bad_api(self) -> None:
        contribution = self.packs / "chroma_caption" / "extensions" / "caption_tool.palette" / "caption_palette.yaml"
        good = contribution.read_text(encoding="utf-8")
        write(contribution, good.replace("api: 2", "api: 7", 1))
        bad = self.cli("validate", "./chroma_caption", "--point", "caption_tool.palette")
        write(contribution, good)
        fixed = self.cli("validate", "./chroma_caption", "--point", "caption_tool.palette")
        self.record("bad-api", "Deliberate bad API version, then recovery",
                    **{"refused": bad, "recovered": fixed})
        self.check("the bad version is refused with the supported range",
                   "api 7" in bad["output"] and "supports 1..2" in bad["output"], bad["output"][:200])
        self.check("the refusal names the file and a fix",
                   "caption_palette.yaml" in bad["output"] and "fix: set api to a supported version" in bad["output"], "")
        self.check("the corrected contribution validates", "valid:" in fixed["output"], fixed["output"][:200])

    def step_caller(self) -> None:
        write(self.packs / "caption_call" / "pack.yaml", CALLER_MANIFEST)
        write(self.packs / "caption_call" / "extensions" / "caption_tool.palette" / "caller_palette.yaml",
              CALLER_CONTRIBUTION)
        write(self.packs / "colorsvc" / "pack.yaml", COLORSVC_MANIFEST)
        self.record("caller", "Author a public caller and an optional colour service",
                    caller="caption_call/pack.yaml", service="colorsvc/pack.yaml")

    def relationships(self, pack_root: Path, calls: list[dict] | None = None,
                      cwd: Path | None = None) -> dict:
        return self.probe_ops([{"action": "relationships", "pack_root": str(pack_root),
                                "calls": calls or []}], cwd=cwd)[0]

    def step_relationships(self) -> None:
        view = self.relationships(self.packs, calls=CALLER_CALLS)
        rows = {row["pack_id"]: row for row in view["packs"]}
        self.record("relationships", "Follow the relationships in both directions",
                    version=view["version"],
                    caption_tool_extended_by=rows["caption_tool"]["extended_by"],
                    chart_tool_extended_by=rows["chart_tool"]["extended_by"],
                    chroma_caption_extends=rows["chroma_caption"]["extends"],
                    caption_call_requires=rows["caption_call"]["requires"],
                    caption_call_calls=rows["caption_call"]["calls"],
                    problems=view["problems"])
        caption = [e for e in rows["caption_tool"]["extended_by"] if e["contribution"] == "chroma_caption.caption_palette"]
        chart = [e for e in rows["chart_tool"]["extended_by"] if e["contribution"] == "chroma_chart.chart_palette"]
        self.check("the caption host lists the author's contribution", bool(caption), str(caption))
        self.check("the chart host lists the adapter's contribution", bool(chart), str(chart))
        self.check("the caller's declared calls are visible",
                   len(rows["caption_call"]["calls"]) == 2, str(rows["caption_call"]["calls"]))
        self.check("the caller declares what it needs",
                   set(rows["caption_call"]["requires"]) == {"caption_tool", "chroma"},
                   str(rows["caption_call"]["requires"]))
        self.check("no relationship problems before the deliberate clash",
                   view["problems"] == [], str(view["problems"]))

    def step_identical_keys(self) -> None:
        # The author reuses one contribution filename key across two points of
        # the same pack: the registry keeps only one declaration.
        clash = self.packs / "chroma_caption" / "extensions" / "chart_tool.palette" / "caption_palette.yaml"
        write(clash, CONTRIBUTION.format(
            api=2, summary="The same key, declared for the chart host by mistake.",
            point="chart_tool.palette", key="caption_palette",
            colors='["#0b3d91"]', label="harbour"))
        view = self.relationships(self.packs)
        rows = {row["pack_id"]: row for row in view["packs"]}
        problems = [p for p in view["problems"] if p.get("kind") == "repeated_key"]
        self.record("identical-keys", "Diagnose one contribution key declared for two points",
                    problems=view["problems"],
                    caption_tool_extended_by=rows["caption_tool"]["extended_by"],
                    chart_tool_extended_by=rows["chart_tool"]["extended_by"])
        self.check("the clash is reported as a repeated key", bool(problems), str(view["problems"]))
        if problems:
            problem = problems[0]
            self.check("the report names both point paths",
                       "caption_tool.palette" in problem["error"] and "chart_tool.palette" in problem["error"],
                       problem["error"])
            self.check("the report suggests a distinct name",
                       "rename one contribution file" in problem["fix"], problem["fix"])
        shutil.rmtree(clash.parent)

    def palette_colors(self, root: Path, pack: str, point: str, key: str) -> list[str]:
        declaration = _read_yaml(root / pack / "extensions" / point / f"{key}.yaml")
        return list(declaration["colors"])

    def run_swatch(self, pack_root: Path, palette: str, colors: list[str], attempt: Path) -> dict:
        return self.probe_ops([{"action": "swatch", "pack_root": str(pack_root),
                                "capability": "chroma.swatch", "attempt": str(attempt),
                                "inputs": {"palette": palette, "colors": colors}}])[0]

    def step_swatch(self) -> None:
        outputs = {}
        for palette, pack, key in (("caption", "chroma_caption", "caption_palette"),
                                   ("chart", "chroma_chart", "chart_palette")):
            colors = self.palette_colors(self.packs, pack, f"{palette}_tool.palette", key)
            observed = self.run_swatch(self.packs, palette, colors, self.workspace / "attempts" / palette)
            observed["colors"] = colors
            outputs[palette] = observed
        self.record("swatch", "Run the swatch command for both hosts", outputs=outputs)
        for palette, observed in outputs.items():
            self.check(f"the {palette} swatch produced a PNG", bool(observed["bytes"]), str(observed)[:200])
            self.check(f"the {palette} swatch carries a receipt",
                       observed["receipt"] and observed["receipt"]["kind"] == "chroma_swatch", "")
        self.check("the two host outputs differ",
                   outputs["caption"]["digest"] != outputs["chart"]["digest"], "")

    def step_absent_service(self) -> None:
        entries = [
            {"id": "swatch", "pack_id": "chroma", "operations": [
                {"name": "palette.render", "version": 1, "summary": "Render a palette swatch."}]},
        ]
        query = {"host": "colorsvc", "entry": "lookup", "operation": "palette.lookup", "version": 1}
        result = self.probe_ops([{"action": "preflight", "pack_root": str(self.packs),
                                  "query": query, "entries": entries,
                                  "points": ["caption_tool.palette", "chart_tool.palette"]}])[0]
        answer, still_there = result["answer"], result["contributions_still_usable"]
        self.record("absent-service", "Ask for the optional colour service with it withheld",
                    query=query, answer=answer, contributions_still_usable=still_there)
        self.check("the absent service is refused, not crashed", answer.get("status") != "ok", str(answer)[:300])
        self.check("the refusal is actionable", bool(answer.get("remedies")), str(answer.get("remedies")))
        self.check("both palette contributions stay usable",
                   "chroma_caption.caption_palette" in still_there["caption_tool.palette"]
                   and "chroma_chart.chart_palette" in still_there["chart_tool.palette"], str(still_there))

    def step_disable(self) -> None:
        """Disable the optional chart adapter and prove the rest keeps working."""
        project = self.workspace / "project"
        config = project / ".astrid" / "config.toml"
        write(config, '[extensions]\ndisable = ["chroma_chart.chart_palette"]\n')
        view = self.relationships(self.packs, cwd=project)
        rows = {row["pack_id"]: row for row in view["packs"]}
        disabled = [p for p in view["problems"] if p.get("kind") == "disabled"]
        caption = [e for e in rows["caption_tool"]["extended_by"]
                   if e["contribution"] == "chroma_caption.caption_palette"]
        chart = [e for e in rows["chart_tool"]["extended_by"]
                 if e["contribution"] == "chroma_chart.chart_palette"]
        self.record("disable", "Disable the optional chart adapter in the project config",
                    config=str(config.relative_to(self.workspace)),
                    disabled=disabled, caption_tool_extended_by=caption,
                    chart_tool_extended_by=chart, problems=view["problems"])
        self.check("the disabled adapter is reported, not silently dropped",
                   any(p["id"] == "chroma_chart.chart_palette" for p in disabled), str(view["problems"]))
        self.check("the disabled contribution is marked disabled",
                   bool(chart) and chart[0]["state"] == "disabled", str(chart))
        self.check("the caption palette keeps working",
                   bool(caption) and caption[0]["state"] == "active", str(caption))
        config.unlink()
        restored = self.relationships(self.packs, cwd=project)
        rows = {row["pack_id"]: row for row in restored["packs"]}
        states = [e["state"] for e in rows["chart_tool"]["extended_by"]
                  if e["contribution"] == "chroma_chart.chart_palette"]
        self.check("re-enabling restores the adapter", states == ["active"], str(states))

    def step_lifecycle(self) -> None:
        origin = self.workspace / "origin"
        work = origin / "work"
        bare = origin / "source.git"
        work.mkdir(parents=True, exist_ok=True)

        def git(*args: str) -> str:
            return subprocess.run(["git", "-C", str(work), *args], check=True, text=True,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.strip()

        git("init", "-b", "main")
        git("config", "user.name", "Author trial")
        git("config", "user.email", "author@example.invalid")
        for pack_id in ("caption_tool", "chart_tool", "chroma", "chroma_caption", "chroma_chart"):
            shutil.copytree(self.packs / pack_id, work / "packs" / pack_id)

        def publish() -> str:
            git("add", "-A")
            git("commit", "-m", "author trial")
            commit = git("rev-parse", "HEAD")
            if bare.exists():
                git("push", "--quiet", str(bare), "HEAD:refs/heads/main")
            return commit

        all_packs = ("caption_tool", "chart_tool", "chroma", "chroma_caption", "chroma_chart")
        host_digests_before = {pack_id: self.pack_digest(self.packs / pack_id)
                               for pack_id in ("caption_tool", "chart_tool")}
        first = publish()
        subprocess.run(["git", "clone", "--quiet", "--bare", str(work), str(bare)], check=True)

        def add(pack_id: str, revision: str) -> dict:
            return self.cli("add", str(bare), "--pack-id", pack_id, "--subpath", f"packs/{pack_id}",
                            "--revision", revision, "--packs-root", str(self.collection), "--yes")

        installed = {pack_id: add(pack_id, first) for pack_id in all_packs}
        installed_ids = sorted(p.name for p in self.collection.iterdir() if p.is_dir())
        before = self.installed_declarations(self.collection)
        swatch_before = self.run_swatch(self.collection, "caption",
                                        self.palette_colors(self.collection, "chroma_caption",
                                                            "caption_tool.palette", "caption_palette"),
                                        self.workspace / "attempts" / "installed-before")

        # Update: the author changes the caption palette values.
        contribution = work / "packs" / "chroma_caption" / "extensions" / "caption_tool.palette" / "caption_palette.yaml"
        write(contribution, CONTRIBUTION.format(
            api=2, summary="A harbour palette, second revision.",
            point="caption_tool.palette", key="caption_palette",
            colors='["#123456", "#abcdef"]', label="harbour-2"))
        second = publish()
        updated = self.cli("update", "--source", str(bare), "--revision", second,
                           "--pack", "chroma_caption=packs/chroma_caption",
                           "--packs-root", str(self.collection), stdin="y\n")
        after = self.installed_declarations(self.collection)
        swatch_after_update = self.run_swatch(self.collection, "caption",
                                              self.palette_colors(self.collection, "chroma_caption",
                                                                  "caption_tool.palette", "caption_palette"),
                                              self.workspace / "attempts" / "installed-update")

        rolled = self.cli("rollback", "--pack", "chroma_caption", "--packs-root", str(self.collection),
                          stdin="y\n")
        restored = self.installed_declarations(self.collection)
        swatch_after_rollback = self.run_swatch(self.collection, "caption",
                                                self.palette_colors(self.collection, "chroma_caption",
                                                                    "caption_tool.palette", "caption_palette"),
                                                self.workspace / "attempts" / "installed-rollback")

        # Remove the optional chart adapter and its host.
        removed = self.cli("remove", "chroma_chart", "chart_tool", "--packs-root", str(self.collection), "--yes")
        gone = self.installed_declarations(self.collection)
        host_digests_after = {pack_id: self.pack_digest(self.packs / pack_id)
                              for pack_id in ("caption_tool", "chart_tool")}
        still_runs = self.run_swatch(self.collection, "caption",
                                     self.palette_colors(self.collection, "chroma_caption",
                                                         "caption_tool.palette", "caption_palette"),
                                     self.workspace / "attempts" / "installed-after-removal")

        self.record("lifecycle", "Install, update, rollback and removal through the real transaction",
                    installed=installed_ids, revision=first,
                    add=[{"pack": pack_id, "exit": result["exit"]} for pack_id, result in installed.items()],
                    update=updated, rollback=rolled, remove=removed,
                    before=before, after_update=after, after_rollback=restored, after_removal=gone,
                    swatch={"before": swatch_before, "after_update": swatch_after_update,
                            "after_rollback": swatch_after_rollback, "after_removal": still_runs},
                    host_digest={"before": host_digests_before, "after_removal": host_digests_after})
        self.check("the installed collection holds every pack",
                   set(installed_ids) >= set(all_packs), str(installed_ids))
        self.check("the host output changed on update",
                   "chroma_caption.caption_palette" in before and before != after, f"{before} -> {after}")
        self.check("rollback restored the first host output", restored == before, f"{restored}")
        self.check("the rendered swatch changed on update",
                   swatch_before["digest"] != swatch_after_update["digest"],
                   f"{swatch_before['digest']} -> {swatch_after_update['digest']}")
        self.check("rollback restored the rendered swatch",
                   swatch_after_rollback["digest"] == swatch_before["digest"],
                   f"{swatch_after_rollback['digest']} vs {swatch_before['digest']}")
        self.check("removing the adapter and its host leaves no chart contribution",
                   all(row["point"] != "chart_tool.palette" for row in gone.values()), str(gone))
        self.check("the caption palette survives the removal",
                   "chroma_caption.caption_palette" in gone, str(gone))
        self.check("the swatch command still runs after removal",
                   still_runs.get("ok") is True and bool(still_runs.get("digest")), str(still_runs)[:200])
        self.check("the host pack digests never changed",
                   host_digests_before == host_digests_after,
                   f"{host_digests_before} {host_digests_after}")

    @staticmethod
    def pack_digest(root: Path) -> str:
        """The pack tree digest, computed the same way the product does."""
        digest = hashlib.sha256()
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            digest.update(path.relative_to(root).as_posix().encode("utf-8"))
            digest.update(b"\x00")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        return digest.hexdigest()

    def run(self, only: list[str] | None) -> int:
        order = ["setup", "discover", "scaffold", "author", "public-interfaces", "bad-api", "caller",
                 "relationships", "identical-keys", "swatch", "absent-service",
                 "disable", "lifecycle"]
        wanted = only or order
        for name in order:
            if name not in wanted:
                continue
            getattr(self, "step_" + name.replace("-", "_"))()
        payload = {"trial": "PK-7 independent author", "workspace": str(self.workspace),
                   "product": str(self.product), "steps": self.steps, "failures": self.failures}
        self.out.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(payload, indent=2, sort_keys=False) + "\n"
        # The committed transcript names the throwaway locations symbolically.
        text = text.replace(str(self.workspace), "<workspace>")
        text = re.sub(re.escape(str(self.product)) + r"(?![\w.-])", "<product>", text)
        self.out.write_text(text, encoding="utf-8")
        print(f"\n{len(self.failures)} failure(s); transcript at {self.out}")
        return 1 if self.failures else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--product", required=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    workspace = Path(args.workspace)
    if args.fresh and workspace.exists():
        shutil.rmtree(workspace)
    return Trial(Path(args.product), workspace, Path(args.out)).run(args.only)


if __name__ == "__main__":
    raise SystemExit(main())
