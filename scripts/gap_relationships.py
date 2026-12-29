"""Resolve each gap to one primary aspiration and any supporting aspirations.

The source names aspirations; the schema-v1 element relationships remain a
projection so existing App builds can keep reading the public feed.
"""
from __future__ import annotations

from functools import cache
import posixpath
import re
from pathlib import Path, PurePosixPath

from otto.markdown import markdown_heading_anchors
from vision_subject import parse_subject
from workspace import get_workspace

ENTRY = re.compile(
    r"\[([^\]\n]+)\]\(((?:[^/#?():\\\s]+/)*(?:pillars|principles)/[a-z0-9-]+\.md)#([^()\s]+)\)"
    r"\s+\((primary|supporting)\)"
)
@cache
def _vision() -> Path:
    """The declaration's vision root, resolved once on first use.

    Importing this module performs no config load: the value resolves from the
    workspace Otto validated and an adapter entrypoint bound, else from a strict
    read of this checkout (standalone callers).
    """
    return get_workspace().paths["vision"]


@cache
def _vision_from_gaps() -> PurePosixPath:
    """The vision path as a gap document names it, resolved from the declaration once.

    Use the executing declaration's topology even for a caller's partial data
    tree (vision_root), which intentionally need not carry its own otto.toml.
    """
    settings = get_workspace()
    return PurePosixPath(posixpath.relpath(
        settings.relative_path("vision").as_posix(),
        settings.relative_path("gaps").as_posix()))


def __getattr__(name: str):
    """Expose the vision roots lazily to importers of this module."""
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if name == "VISION":
        return _vision()
    if name == "VISION_FROM_GAPS":
        return _vision_from_gaps()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def gap_metadata(text: str) -> str:
    """Reject old, repeated or mixed relationship lines, not just the first one."""
    lines = [line for line in text.splitlines()
             if line.startswith(("**Aspiration:**", "**Applies to:**"))]
    if len(lines) != 1 or not lines[0].startswith("**Aspiration:**"):
        raise ValueError("expected exactly one Aspiration metadata line; Applies to is no longer accepted")
    return lines[0]


def parse_gap_aspirations(metadata: str, vision_root: Path | None = None) -> tuple[list[str], str]:
    """Return ordered aspiration refs and the primary, checking their actual headings."""
    if vision_root is None:
        vision_root = _vision()
    if (not metadata.startswith("**Aspiration:**") or "**Assessment:**" not in metadata
            or "\n" in metadata or "**Applies to:**" in metadata):
        raise ValueError("expected Aspiration and Assessment on the same metadata line")
    raw = metadata.split("**Assessment:**", 1)[0].removeprefix("**Aspiration:**").strip()
    tokens = [token.strip() for token in raw.removesuffix("·").strip().split("·")]
    if not tokens or any(not token for token in tokens):
        raise ValueError("gap must have clearly separated Aspiration entries")
    references: list[str] = []
    primary: list[str] = []
    for token in tokens:
        match = ENTRY.fullmatch(token)
        if not match:
            raise ValueError(f"invalid gap aspiration or role: {token}")
        label, target, anchor, role = match.groups()
        relative = PurePosixPath(target)
        folder, name = relative.parent.name, relative.name
        # The link must name a direct canonical subject in the declared
        # vision root, not a same-named decoy, absolute path or traversal alias.
        if target != (_vision_from_gaps() / folder / name).as_posix():
            raise ValueError(f"invalid gap aspiration or role: {token}")
        path = vision_root / folder / name
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ValueError(f"unknown aspiration element: {target}") from exc
        subject = parse_subject(text, str(path))
        headings = {fragment: title for level, title, fragment in markdown_heading_anchors(text) if level == 3}
        title = headings.get(anchor)
        aspiration = next((item for item in subject["characteristics"] if item["title"] == title), None)
        if aspiration is None:
            raise ValueError(f"unknown aspiration anchor: {target}#{anchor}")
        if label != aspiration["title"]:
            raise ValueError(f"aspiration link text must be its title: {aspiration['title']}")
        kind = "pillar" if folder == "pillars" else "principle"
        ref = f"{kind}:{path.stem}/{aspiration['id']}"
        if ref in references:
            raise ValueError(f"duplicate gap aspiration: {ref}")
        references.append(ref)
        if role == "primary":
            primary.append(ref)
    if len(primary) != 1:
        raise ValueError(f"exactly one primary gap aspiration required, found {len(primary)}")
    if references[0] != primary[0]:
        raise ValueError("put the primary aspiration first")
    return references, primary[0]


def parse_gap_relationships(metadata: str, vision_root: Path | None = None) -> tuple[list[str], str]:
    """Keep (element refs, primary element) for the schema-v1 consumer contract."""
    if vision_root is None:
        vision_root = _vision()
    aspirations, primary = parse_gap_aspirations(metadata, vision_root)
    relationships = list(dict.fromkeys(ref.split("/", 1)[0] for ref in aspirations))
    return relationships, primary.split("/", 1)[0]
