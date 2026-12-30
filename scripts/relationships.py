"""Bind Otto's shared relationship graph to Dev's legacy API and messages."""
from __future__ import annotations

from functools import cache
from typing import Iterable

from otto.records import Record
from otto.relationships import (
    EnablerRule,
    RecordRef as _RecordRef,
    Relationship as _Relationship,
    RelationshipError as _RelationshipError,
    RelationshipIndex as _RelationshipIndex,
    RelationshipSchema,
)

from workspace import get_workspace


class RelationshipError(ValueError):
    """A structurally invalid Dev record identity or authored link."""


# Read declaration data only, not the workspace inventory. In-memory callers
# and delivery queries over partial source trees do not require otto.toml in
# their selected root. This is a local, immutable schema, not an Otto global.
@cache
def _schema() -> RelationshipSchema:
    """Dev's relationship schema, resolved once on first use.

    Importing this module performs no config load: the schema resolves from the
    workspace Otto validated and an adapter entrypoint bound, else from a strict
    read of this checkout (standalone callers).
    """
    workspace = get_workspace()
    return RelationshipSchema.from_declarations(
        (kind.name for kind in workspace.config.record_kinds),
        workspace.config.relation_kinds, workspace.source_map,
        enablers=EnablerRule("project", "addresses", "primary",
                             "foundational enabler must be an existing project"))


def __getattr__(name: str):
    """Expose the relationship schema lazily to importers of this module.

    A dunder (``__path__``, ``__all__``) is never the schema; refuse it without
    resolving the declaration, so a stray import never loads config.
    """
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if name == "_SCHEMA":
        return _schema()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def RecordRef(kind: str, id: str) -> _RecordRef:
    # Membership and identity must fail at construction, as before; Otto's
    # schema.ref owns both checks and returns the shared typed identity.
    try:
        return _schema().ref(kind, id)
    except _RelationshipError as exc:
        raise RelationshipError(exc.message) from exc


def Relationship(source: _RecordRef, kind: str, target: _RecordRef,
                 role: str, source_path: str,
                 source_line: int | None = None) -> _Relationship:
    try:
        return _Relationship(source, kind, target, role, source_path,
                             source_line, schema=_schema())
    except _RelationshipError as exc:
        # The legacy body can already contain a path. Do not prepend another
        # path/line, or attempt to strip a prefix from the body itself.
        raise RelationshipError(exc.message) from exc


def RelationshipIndex(records: Iterable[Record | _RecordRef],
                      relationships: Iterable[_Relationship], *,
                      enablers: Iterable[_RecordRef] = ()) -> _RelationshipIndex:
    try:
        return _RelationshipIndex(records, relationships, schema=_schema(),
                                  enablers=enablers)
    except _RelationshipError as exc:
        raise RelationshipError(exc.message) from exc
