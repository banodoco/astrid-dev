"""Caption tool: render every active contribution to caption_tool.palette.

The host reads the declarations other packs installed beside it in its own collection
(skipping any the project disables) and draws their colours. The colours come from those
files and from nothing the caller supplies. It imports no astrid module.
"""
import hashlib
import json
import re
import struct
import zlib
from pathlib import Path

POINT = "caption_tool.palette"
BAND = 16
LAYOUT = "rows"


def _rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _png(colors):
    def chunk(kind, value):
        return (struct.pack(">I", len(value)) + kind + value
                + struct.pack(">I", zlib.crc32(kind + value) & 0xFFFFFFFF))

    if LAYOUT == "rows":
        width, height = 64, BAND * max(len(colors), 1)
        rows = [bytes(_rgb(colors[y // BAND])) * width if colors else b"\xff\xff\xff" * width
                for y in range(height)]
    else:
        width, height = BAND * max(len(colors), 1), 48
        row = b"".join((bytes(_rgb(colors[x // BAND])) if colors else b"\xff\xff\xff") * 1
                       for x in range(width))
        rows = [row] * height
    pixels = b"".join(b"\x00" + row for row in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def _disabled(start):
    """Ids listed under [extensions] disable in the nearest project's .astrid/config.toml."""
    import tomllib
    for folder in (start, *start.parents):
        config = folder / ".astrid" / "config.toml"
        if config.is_file():
            data = tomllib.loads(config.read_text(encoding="utf-8"))
            return set(data.get("extensions", {}).get("disable", []))
    return set()


def _declared(text):
    """The `colors` list (flow or block style) and the `label` of one declaration."""
    colors, label, in_colors = [], None, False
    for line in text.splitlines():
        if line[:1] not in (" ", "-", "\t", "#") and ":" in line:
            in_colors = line.startswith("colors:")
            if line.startswith("label:"):
                label = line.partition(":")[2].strip().strip("'\"")
        if in_colors:
            colors += re.findall(r"#[0-9a-fA-F]{6}", line)
    return {"colors": colors, "label": label}


def _contributions(collection, disabled):
    """Every declaration other packs installed beside this host under its palette point."""
    found = []
    for path in sorted(collection.glob("*/extensions/" + POINT + "/*.yaml")):
        contribution_id = path.parent.parent.parent.name + "." + path.stem
        if contribution_id in disabled:
            continue
        found.append((contribution_id, _declared(path.read_text(encoding="utf-8"))))
    return found


def run():
    collection = Path(__file__).resolve().parents[2]
    used = _contributions(collection, _disabled(Path.cwd().resolve()))
    colors = [color for _, declared in used for color in declared["colors"]]
    image = _png(colors)
    output = Path("outputs/render.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image)
    receipt = {
        "schema_version": 1,
        "kind": "caption_tool_render",
        "inputs": {"point": POINT, "contributions": [i for i, _ in used],
                   "labels": [d.get("label") for _, d in used], "colors": colors},
        "created": "2026-12-29T00:00:00Z",
        "warnings": [],
        "outputs": [{
            "name": "image", "path": output.name, "type": "file",
            "content_hash": "sha256:" + hashlib.sha256(image).hexdigest(),
            "bytes": len(image), "media_type": "image/png", "is_primary": True,
        }],
    }
    (output.parent / "manifest.json").write_text(json.dumps(receipt, sort_keys=True))
    return {"image": output.name, "contributions": receipt["inputs"]["contributions"]}
