#!/usr/bin/env python3
"""Deterministic synthetic fixture generator for Plan 148a `PC-1`.

Scope (Owner ruling `#5476/8107943419`): draft envelopes and synthetic fixtures
only. No Python CAS store (`cas/sha256/`), no product-repo edits, no merge into
`release/18`, `release/19` or any release branch.

The script is stdlib-only and strictly deterministic: fixed identifiers, fixed
timestamps, sorted keys and exactly one trailing newline, so repeated runs are
byte-identical. It writes the fixtures (`--output-dir`) and can check the
on-disk artefacts against the envelope schema plus every refusal invariant
(`--verify`).

Refusal codes (fail closed):
    unsupported_envelope_version
    duplicate_format_version
    missing_object
    nonportable_project_pack_effect
    stale_checkpoint_head
    missing_required_client_encryption
    missing_sse_kms
    keys_colocated
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

GENERATED_AT = "2026-12-27T00:00:00Z"
ENVELOPE_VERSION = "148a.draft.v1"
ARCHIVE_VERSION = "astrid.archive.transport.v1"
TIMELINE_VERSION = "open-timeline.v1"
SCHEMA_NAME = "envelope-v1.schema.json"
INDEX_NAME = "index.json"

REFUSAL_ORDER = (
    "unsupported_envelope_version",
    "duplicate_format_version",
    "missing_object",
    "nonportable_project_pack_effect",
    "stale_checkpoint_head",
    "missing_required_client_encryption",
    "missing_sse_kms",
    "keys_colocated",
)

# object_id -> (sha256 digest, size, media_type)
MEDIA: dict[str, tuple[str, int, str]] = {
    "obj_shared_plate": ("sha256:" + "11" * 32, 1048576, "video/mp4"),
    "obj_a0_only_sky": ("sha256:" + "22" * 32, 262144, "image/png"),
    "obj_b_only_interior": ("sha256:" + "33" * 32, 2097152, "video/mp4"),
    "obj_a0_take_sel": ("sha256:" + "44" * 32, 524288, "video/mp4"),
    "obj_a0_take_unsel": ("sha256:" + "55" * 32, 524288, "video/mp4"),
    "obj_a0_absent": ("sha256:" + "66" * 32, 131072, "video/mp4"),
}

ACTOR_ID = "act_creator_1"
LOCAL_REALM_ID = "realm_local_a0"
REMOTE_REALM_ID = "realm_remote_a1"
RECOVERY_ROOT_ID = "root_recovery_ab_1"


# --------------------------------------------------------------------------
# deterministic encoding helpers
# --------------------------------------------------------------------------
def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest_of(obj: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def render(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def archive_object(object_id: str) -> dict[str, Any]:
    digest, size, media_type = MEDIA[object_id]
    return {
        "object_id": object_id,
        "sha256": digest,
        "size": size,
        "media_type": media_type,
        "relation": "managed",
    }


def object_sha(object_id: str) -> str:
    return MEDIA[object_id][0]


# --------------------------------------------------------------------------
# synthetic workspace `A0` + `B`
# --------------------------------------------------------------------------
def timeline_a0() -> dict[str, Any]:
    return {
        "timeline_id": "tl_a0",
        "project_id": "prj_a0",
        "head_revision": "rev-004",
        "revisions": ["rev-001", "rev-002", "rev-003", "rev-004"],
        "nested_edits": [
            {"edit_id": "ed_a0_1", "parent_edit_id": None, "depth": 0, "op": "insert"},
            {"edit_id": "ed_a0_2", "parent_edit_id": "ed_a0_1", "depth": 1, "op": "split"},
            {"edit_id": "ed_a0_3", "parent_edit_id": "ed_a0_2", "depth": 2, "op": "trim"},
        ],
        "selected_take": {
            "take_id": "take_a0_sel",
            "generation_id": "gen_a0_1",
            "variant_id": "var_a0_1a",
            "object_id": "obj_a0_take_sel",
            "selected": True,
        },
        "unselected_takes": [
            {
                "take_id": "take_a0_unsel",
                "generation_id": "gen_a0_2",
                "variant_id": "var_a0_2b",
                "object_id": "obj_a0_take_unsel",
                "selected": False,
            }
        ],
    }


def timeline_b() -> dict[str, Any]:
    return {
        "timeline_id": "tl_b",
        "project_id": "prj_b",
        "head_revision": "rev-002",
        "revisions": ["rev-001", "rev-002"],
        "nested_edits": [
            {"edit_id": "ed_b_1", "parent_edit_id": None, "depth": 0, "op": "insert"},
            {"edit_id": "ed_b_2", "parent_edit_id": "ed_b_1", "depth": 1, "op": "move"},
        ],
        "selected_take": {
            "take_id": "take_b_sel",
            "generation_id": "gen_b_1",
            "variant_id": "var_b_1a",
            "object_id": "obj_b_only_interior",
            "selected": True,
        },
        "unselected_takes": [],
    }


def actor_state() -> dict[str, Any]:
    return {
        "actor_id": ACTOR_ID,
        "user_preferences": {"content": '{"autosave_seconds":15,"theme":"dark"}', "version": 3},
        "user_app_state": [
            {"key": "browser_workspace", "content_json": '{"sidebar":"open"}', "version": 2}
        ],
        "project_document_owners": [
            {
                "document_id": "doc_a0_timeline",
                "project_id": "prj_a0",
                "realm_id": LOCAL_REALM_ID,
                "actor_id": ACTOR_ID,
            }
        ],
        "project_selections": [
            {
                "actor_id": ACTOR_ID,
                "scope": "workspace",
                "project_id": "prj_a0",
                "updated_at": GENERATED_AT,
            }
        ],
    }


PORTABLE_EFFECTS = [
    {"effect_id": "fx_core_fade", "pack": "core", "portable": True},
    {"effect_id": "fx_pack_portable_wobble", "pack": "project_pack", "portable": True},
]

NONPORTABLE_EFFECTS = PORTABLE_EFFECTS + [
    {"effect_id": "fx_pack_glitch_lut", "pack": "project_pack", "portable": False}
]


def archive_a0() -> dict[str, Any]:
    """Archive closure for film `A0` only (the remote fork `A1` realm)."""
    return {
        "projects": [
            {
                "project_id": "prj_a0",
                "name": "Film A",
                "timelines": ["tl_a0"],
                "objects": [
                    "obj_shared_plate",
                    "obj_a0_only_sky",
                    "obj_a0_take_sel",
                    "obj_a0_take_unsel",
                ],
            }
        ],
        "timelines": [timeline_a0()],
        "objects": [
            archive_object("obj_shared_plate"),
            archive_object("obj_a0_only_sky"),
            archive_object("obj_a0_take_sel"),
            archive_object("obj_a0_take_unsel"),
        ],
        "effects": PORTABLE_EFFECTS,
        "actor_state": actor_state(),
    }


def archive_ab() -> dict[str, Any]:
    """Whole-workspace closure covering both `A0` and `B` (Pass-2 V2-7)."""
    return {
        "projects": [
            {
                "project_id": "prj_a0",
                "name": "Film A",
                "timelines": ["tl_a0"],
                "objects": [
                    "obj_shared_plate",
                    "obj_a0_only_sky",
                    "obj_a0_take_sel",
                    "obj_a0_take_unsel",
                ],
            },
            {
                "project_id": "prj_b",
                "name": "Film B",
                "timelines": ["tl_b"],
                "objects": ["obj_shared_plate", "obj_b_only_interior"],
            },
        ],
        "timelines": [timeline_a0(), timeline_b()],
        "objects": [
            archive_object("obj_shared_plate"),
            archive_object("obj_a0_only_sky"),
            archive_object("obj_b_only_interior"),
            archive_object("obj_a0_take_sel"),
            archive_object("obj_a0_take_unsel"),
        ],
        "effects": PORTABLE_EFFECTS,
        "actor_state": actor_state(),
    }


def media_digests_for_archive(archive: dict[str, Any]) -> dict[str, str]:
    return {entry["object_id"]: entry["sha256"] for entry in archive["objects"]}


def make_envelope(
    archive: dict[str, Any],
    *,
    envelope_version: str = ENVELOPE_VERSION,
    snapshot_head: str = "rev-004",
    live_head: str = "rev-004",
    trust_boundary: str = "cloud_operators_outside",
    client_side_encryption_required: bool = True,
    extra_media_digests: dict[str, str] | None = None,
) -> dict[str, Any]:
    media = media_digests_for_archive(archive)
    media.update(extra_media_digests or {})
    source_project = archive["projects"][0]["project_id"]
    source_timeline = archive["timelines"][0]["timeline_id"]
    return {
        "envelope_version": envelope_version,
        "archive_version": ARCHIVE_VERSION,
        "timeline_version": TIMELINE_VERSION,
        "source_project_id": source_project,
        "source_timeline_id": source_timeline,
        "fork_id": "fork_a1_remote",
        "parent_revision": "rev-004",
        "digest_coverage": {
            "archive_sha256": digest_of(archive),
            "timeline_sha256": digest_of(archive["timelines"][0]),
            "media_digests": media,
            "snapshot_head": snapshot_head,
            "live_head": live_head,
        },
        "encryption": {
            "trust_boundary": trust_boundary,
            "sse_kms_required": True,
            "client_side_encryption_required": client_side_encryption_required,
            "key_custody": "external_non_colocated",
        },
        "archive": archive,
    }


# --------------------------------------------------------------------------
# fixtures
# --------------------------------------------------------------------------
def fixture_positive_workspace_a0_b() -> dict[str, Any]:
    closure = [
        {
            **archive_object("obj_shared_plate"),
            "referenced_by": ["prj_a0", "prj_b"],
        },
        {**archive_object("obj_a0_only_sky"), "referenced_by": ["prj_a0"]},
        {**archive_object("obj_a0_take_sel"), "referenced_by": ["prj_a0"]},
        {**archive_object("obj_a0_take_unsel"), "referenced_by": ["prj_a0"]},
        {**archive_object("obj_b_only_interior"), "referenced_by": ["prj_b"]},
    ]
    return {
        "fixture": "positive_workspace_a0_b",
        "fixture_kind": "positive",
        "generated_at": GENERATED_AT,
        "revision": "rev-004",
        "workspace": {
            "local_realm_id": LOCAL_REALM_ID,
            "actor_id": ACTOR_ID,
            "projects": [
                {"project_id": "prj_a0", "name": "Film A", "role": "origin"},
                {"project_id": "prj_b", "name": "Film B", "role": "sibling"},
            ],
        },
        "managed_cas": {
            "policy": "plan-80-managed-only",
            "closure": closure,
            "shared_object_ids": ["obj_shared_plate"],
            "a0_only_object_ids": ["obj_a0_only_sky", "obj_a0_take_sel", "obj_a0_take_unsel"],
            "b_only_object_ids": ["obj_b_only_interior"],
        },
        "films": {
            "a0": {"project_id": "prj_a0", "timeline": timeline_a0()},
            "b": {"project_id": "prj_b", "timeline": timeline_b()},
        },
        "remote_fork": {
            "realm_id": REMOTE_REALM_ID,
            "fork_id": "fork_a1_remote",
            "parent_revision": "rev-004",
            "includes_projects": ["prj_a0"],
            "excludes_projects": ["prj_b"],
            "object_ids": [
                "obj_shared_plate",
                "obj_a0_only_sky",
                "obj_a0_take_sel",
                "obj_a0_take_unsel",
            ],
            "object_ids_must_never_reach": ["obj_b_only_interior"],
        },
        "state_classes": {
            "project": {
                "portable": True,
                "carrier": "Runtime realm SQLite (canonical_schema.py:64-69 projects, 155-163 timelines, 168-173 project_documents)",
                "tables": ["projects", "timelines", "project_documents", "project_objects"],
            },
            "user": {
                "portable": True,
                "rebindable": True,
                "keyed_by": "actor_id",
                "carrier": "Runtime realm SQLite (canonical_schema.py:174-180 project_document_owners carries actor_id; 181-185 user_preferences PK actor_id; 186-192 user_app_state PK (actor_id,key); 297-301 project_selections PK (actor_id,scope))",
                "tables": [
                    "user_preferences",
                    "user_app_state",
                    "project_document_owners",
                    "project_selections",
                ],
            },
            "device": {
                "portable": False,
                "excluded_from_portable_export": True,
                "carrier": "App client storage, not the realm database (astrid-app src/shared/settings/settingsStore.ts)",
                "examples": ["window_geometry", "browser_workspace_layout", "local_microphone_id"],
            },
            "machine": {
                "portable": False,
                "excluded_from_portable_export": True,
                "carrier": "deployment pins, not the realm database (astrid-agent runtime.lock.json source_commit)",
                "examples": ["runtime_pin_source_commit", "host_service_unit_revision", "tunnel_port"],
            },
            "secrets": {
                "portable": False,
                "excluded_from_portable_export": True,
                "carrier": "Runtime auth store / OS keychain, never the realm database",
                "examples": ["actor_bearer_token", "sse_kms_data_key", "backup_hmac_key"],
            },
        },
        "expectations": {
            "envelope_refusals": [],
            "sibling_b_untouched": True,
            "b_only_digests_reach_remote_a1": False,
            "device_machine_secrets_in_envelope": False,
        },
    }


def fixture_positive_envelope_a0() -> dict[str, Any]:
    return make_envelope(archive_a0())


def fixture_positive_whole_workspace_ab_backup() -> dict[str, Any]:
    archive = archive_ab()
    backup_envelope = make_envelope(
        archive,
        snapshot_head="rev-004",
        live_head="rev-004",
    )
    return {
        "fixture": "positive_whole_workspace_ab_backup",
        "fixture_kind": "positive",
        "generated_at": GENERATED_AT,
        "revision": "rev-004",
        "backup_envelope": backup_envelope,
        "recovery_root": {
            "root_id": RECOVERY_ROOT_ID,
            "distinct_from_remote_fork_realm": REMOTE_REALM_ID,
            "restored_project_ids": ["prj_a0", "prj_b"],
            "restored_object_ids": sorted(media_digests_for_archive(archive)),
        },
        "fresh_actor_provisioning": {
            "source_actor_id": ACTOR_ID,
            "new_actor_id": "act_recovered_1",
            "bearer_tokens_copied": False,
            "runtime_backed_user_preferences_version": 3,
            "runtime_backed_user_app_state_version": 2,
        },
        "inventory_comparison": {
            "equal": True,
            "projects": ["prj_a0", "prj_b"],
            "objects": sorted(media_digests_for_archive(archive)),
        },
        "excluded_from_portable_export": [
            {
                "class": "device",
                "carrier": "App client storage (settingsStore.ts)",
                "verified_absent_from_backup_envelope": True,
            },
            {
                "class": "machine",
                "carrier": "runtime.lock.json deployment pins",
                "verified_absent_from_backup_envelope": True,
            },
            {
                "class": "secrets",
                "carrier": "Runtime auth store / OS keychain",
                "verified_absent_from_backup_envelope": True,
            },
        ],
        "expectations": {
            "envelope_refusals": [],
            "recovery_root_distinct_from_a1": True,
            "inventory_equal": True,
        },
    }


def _negative(expected: str, invariant: str, envelope: dict[str, Any]) -> dict[str, Any]:
    return {
        "fixture_kind": "negative",
        "expected_refusal": expected,
        "invariant": invariant,
        "envelope": envelope,
    }


def fixture_negative_missing_object() -> dict[str, Any]:
    archive = archive_a0()
    env = make_envelope(
        archive,
        extra_media_digests={"obj_a0_absent": object_sha("obj_a0_absent")},
    )
    return _negative(
        "missing_object",
        "A media digest declared in digest_coverage.media_digests is absent from the archive closure, so the envelope must be refused rather than silently restored.",
        env,
    )


def fixture_negative_nonportable_custom_effect() -> dict[str, Any]:
    archive = archive_a0()
    archive["effects"] = NONPORTABLE_EFFECTS
    env = make_envelope(archive)
    return _negative(
        "nonportable_project_pack_effect",
        "A project-pack custom effect outside the portable closure must refuse the snapshot instead of dropping the effect silently.",
        env,
    )


def fixture_negative_unsupported_envelope_version() -> dict[str, Any]:
    env = make_envelope(archive_a0(), envelope_version="148a.draft.v999")
    return _negative(
        "unsupported_envelope_version",
        "An unrecognised draft envelope version must fail closed; no forward or capability negotiation is attempted.",
        env,
    )


def fixture_negative_stale_checkpoint_head() -> dict[str, Any]:
    env = make_envelope(archive_a0(), snapshot_head="rev-001", live_head="rev-002")
    return _negative(
        "stale_checkpoint_head",
        "Pass-2 V2-4: a valid but obsolete checkpoint (snapshot_head rev-001 while live_head is rev-002) must refuse terminate.",
        env,
    )


def fixture_negative_missing_client_encryption() -> dict[str, Any]:
    env = make_envelope(
        archive_a0(),
        trust_boundary="cloud_operators_outside",
        client_side_encryption_required=False,
    )
    return _negative(
        "missing_required_client_encryption",
        "Pass-2 V2-2: cloud operators outside the trust boundary require client-side encryption; SSE-KMS alone is refused.",
        env,
    )


FIXTURE_BUILDERS: tuple[tuple[str, str, Any], ...] = (
    ("positive_workspace_a0_b.json", "positive", fixture_positive_workspace_a0_b),
    ("positive_envelope_a0.json", "positive", fixture_positive_envelope_a0),
    (
        "positive_whole_workspace_ab_backup.json",
        "positive",
        fixture_positive_whole_workspace_ab_backup,
    ),
    (
        "negative_missing_object.json",
        "negative",
        fixture_negative_missing_object,
    ),
    (
        "negative_nonportable_custom_effect.json",
        "negative",
        fixture_negative_nonportable_custom_effect,
    ),
    (
        "negative_unsupported_envelope_version.json",
        "negative",
        fixture_negative_unsupported_envelope_version,
    ),
    (
        "negative_stale_checkpoint_head.json",
        "negative",
        fixture_negative_stale_checkpoint_head,
    ),
    (
        "negative_missing_client_encryption.json",
        "negative",
        fixture_negative_missing_client_encryption,
    ),
)


def build_fixture_files() -> dict[str, bytes]:
    """Return the fixture set as {relative file name: exact bytes}."""
    files: dict[str, bytes] = {}
    index_entries: list[dict[str, Any]] = []
    for name, kind, builder in FIXTURE_BUILDERS:
        payload = render(builder()).encode("utf-8")
        files[name] = payload
        entry: dict[str, Any] = {
            "file": name,
            "kind": kind,
            "sha256": sha256_hex(payload),
        }
        if kind == "negative":
            entry["expected_refusal"] = builder()["expected_refusal"]
        index_entries.append(entry)
    index = {
        "generated_by": "generate_pc1_fixtures.py",
        "generated_at": GENERATED_AT,
        "envelope_version": ENVELOPE_VERSION,
        "archive_version": ARCHIVE_VERSION,
        "timeline_version": TIMELINE_VERSION,
        "schema": SCHEMA_NAME,
        "fixtures": sorted(index_entries, key=lambda entry: entry["file"]),
    }
    files[INDEX_NAME] = render(index).encode("utf-8")
    return files


# --------------------------------------------------------------------------
# minimal JSON Schema (2020-12 subset) validator
# --------------------------------------------------------------------------
def _resolve_ref(root: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"only local refs are supported: {ref}")
    node: Any = root
    for token in ref[2:].split("/"):
        node = node[token.replace("~1", "/").replace("~0", "~")]
    return node


def validate(instance: Any, schema: dict[str, Any], root: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    if "$ref" in schema:
        return validate(instance, _resolve_ref(root, schema["$ref"]), root, path)

    if "type" in schema:
        expected = schema["type"]
        expected_list = expected if isinstance(expected, list) else [expected]
        if not any(_type_matches(instance, name) for name in expected_list):
            return [f"{path}: expected type {expected_list}, got {type(instance).__name__}"]

    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in enum {schema['enum']!r}")
    if "not" in schema and not validate(instance, schema["not"], root, path):
        errors.append(f"{path}: matched a forbidden 'not' subschema")

    if isinstance(instance, str):
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: {instance!r} does not match pattern {schema['pattern']!r}")
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: longer than maxLength {schema['maxLength']}")

    if isinstance(instance, int) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} below minimum {schema['minimum']}")

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if schema.get("uniqueItems") and len({canonical(item) for item in instance}) != len(instance):
            errors.append(f"{path}: items are not unique")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for position, item in enumerate(instance):
                errors.extend(validate(item, item_schema, root, f"{path}[{position}]"))

    if isinstance(instance, dict):
        if "minProperties" in schema and len(instance) < schema["minProperties"]:
            errors.append(f"{path}: fewer than minProperties {schema['minProperties']}")
        for name in schema.get("required", []):
            if name not in instance:
                errors.append(f"{path}: missing required property {name!r}")
        properties = schema.get("properties", {})
        for name, subschema in properties.items():
            if name in instance:
                errors.extend(validate(instance[name], subschema, root, f"{path}.{name}"))
        if "propertyNames" in schema:
            for name in instance:
                errors.extend(
                    validate(name, schema["propertyNames"], root, f"{path}.<propertyName:{name}>")
                )
        additional = schema.get("additionalProperties", True)
        extras = [name for name in instance if name not in properties]
        if additional is False:
            for name in extras:
                errors.append(f"{path}: additional property {name!r} is not allowed")
        elif isinstance(additional, dict):
            for name in extras:
                errors.extend(validate(instance[name], additional, root, f"{path}.{name}"))

    for branch in schema.get("allOf", []):
        errors.extend(validate(instance, branch, root, path))
    if "anyOf" in schema:
        if not any(not validate(instance, branch, root, path) for branch in schema["anyOf"]):
            errors.append(f"{path}: no anyOf branch matched")
    if "if" in schema:
        if not validate(instance, schema["if"], root, path):
            errors.extend(validate(instance, schema["then"], root, path))
    return errors


def _type_matches(instance: Any, name: str) -> bool:
    if name == "object":
        return isinstance(instance, dict)
    if name == "array":
        return isinstance(instance, list)
    if name == "string":
        return isinstance(instance, str)
    if name == "integer":
        return isinstance(instance, int) and not isinstance(instance, bool)
    if name == "number":
        return isinstance(instance, (int, float)) and not isinstance(instance, bool)
    if name == "boolean":
        return isinstance(instance, bool)
    if name == "null":
        return instance is None
    raise ValueError(f"unsupported JSON Schema type {name!r}")


def check_schema_self(schema: dict[str, Any]) -> list[str]:
    """Assert the schema itself is draft 2020-12 and fail-closed."""
    errors: list[str] = []
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        errors.append("schema: $schema is not draft 2020-12")
    if schema.get("additionalProperties") is not False:
        errors.append("schema: root additionalProperties must be false")

    def walk(node: Any, path: str, conditional: bool) -> None:
        if isinstance(node, dict):
            has_properties = isinstance(node.get("properties"), dict)
            if has_properties and not conditional and node.get("additionalProperties") is not False:
                errors.append(f"schema {path}: object with properties lacks additionalProperties:false")
            if node.get("type") == "object" and "additionalProperties" not in node:
                errors.append(f"schema {path}: object type lacks an additionalProperties rule")
            for name, child in (node.get("properties") or {}).items():
                walk(child, f"{path}.properties.{name}", conditional)
            if isinstance(node.get("items"), dict):
                walk(node["items"], f"{path}.items", conditional)
            if isinstance(node.get("additionalProperties"), dict):
                walk(node["additionalProperties"], f"{path}.additionalProperties", conditional)
            if isinstance(node.get("propertyNames"), dict):
                walk(node["propertyNames"], f"{path}.propertyNames", conditional)
            for keyword in ("$defs", "definitions"):
                for name, child in (node.get(keyword) or {}).items():
                    walk(child, f"{path}.{keyword}.{name}", conditional)
            for keyword in ("allOf", "anyOf", "oneOf"):
                for position, child in enumerate(node.get(keyword) or []):
                    walk(child, f"{path}.{keyword}[{position}]", conditional)
            for keyword in ("if", "then", "else", "not"):
                if isinstance(node.get(keyword), dict):
                    walk(node[keyword], f"{path}.{keyword}", True)

    walk(schema, "$", False)
    return errors


# --------------------------------------------------------------------------
# refusal invariants
# --------------------------------------------------------------------------
def refusals(env: dict[str, Any]) -> list[str]:
    """Return the ordered refusal codes an envelope must produce (empty = accepted)."""
    codes: set[str] = set()
    if env.get("envelope_version") != ENVELOPE_VERSION:
        codes.add("unsupported_envelope_version")

    versions = {env.get("envelope_version"), env.get("archive_version"), env.get("timeline_version")}
    if len(versions) != 3:
        codes.add("duplicate_format_version")

    coverage = env.get("digest_coverage") or {}
    archive = env.get("archive") or {}
    closure = {
        entry.get("object_id"): entry.get("sha256") for entry in archive.get("objects") or []
    }
    for object_id, digest in (coverage.get("media_digests") or {}).items():
        if object_id not in closure or closure[object_id] != digest:
            codes.add("missing_object")
    if coverage.get("snapshot_head") != coverage.get("live_head"):
        codes.add("stale_checkpoint_head")

    for effect in archive.get("effects") or []:
        if effect.get("portable") is not True:
            codes.add("nonportable_project_pack_effect")

    encryption = env.get("encryption") or {}
    if (
        encryption.get("trust_boundary") == "cloud_operators_outside"
        and encryption.get("client_side_encryption_required") is not True
    ):
        codes.add("missing_required_client_encryption")
    if encryption.get("sse_kms_required") is not True:
        codes.add("missing_sse_kms")
    if encryption.get("key_custody") != "external_non_colocated":
        codes.add("keys_colocated")

    return [code for code in REFUSAL_ORDER if code in codes]


def check_positive_workspace(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    projects = {entry["project_id"] for entry in doc["workspace"]["projects"]}
    if projects != {"prj_a0", "prj_b"}:
        errors.append("workspace must declare exactly prj_a0 and prj_b")

    closure = {entry["object_id"]: entry for entry in doc["managed_cas"]["closure"]}
    shared = [oid for oid, entry in closure.items() if set(entry["referenced_by"]) == {"prj_a0", "prj_b"}]
    if len(shared) != 1:
        errors.append("expected exactly one managed CAS digest shared by A0 and B")
    if not [oid for oid, entry in closure.items() if entry["referenced_by"] == ["prj_a0"]]:
        errors.append("expected at least one A0-only managed digest")
    if not [oid for oid, entry in closure.items() if entry["referenced_by"] == ["prj_b"]]:
        errors.append("expected at least one B-only managed digest")
    digests = [entry["sha256"] for entry in closure.values()]
    if len(set(digests)) != len(digests):
        errors.append("managed CAS digests must be distinct")

    fork = doc["remote_fork"]
    if "prj_b" not in fork["excludes_projects"]:
        errors.append("remote fork A1 must exclude sibling project B")
    if "obj_b_only_interior" not in fork["object_ids_must_never_reach"]:
        errors.append("B-only digest must be listed as never reaching remote realm A1")
    if any(oid.startswith("obj_b_") for oid in fork["object_ids"]):
        errors.append("remote fork A1 object list must not contain B-only objects")

    timeline = doc["films"]["a0"]["timeline"]
    depths = sorted(edit["depth"] for edit in timeline["nested_edits"])
    if depths != [0, 1, 2]:
        errors.append("A0 must carry nested edits at depth 0, 1 and 2")
    if not any(not take["selected"] for take in timeline["unselected_takes"]):
        errors.append("A0 must carry an unselected take")
    for take in [timeline["selected_take"], *timeline["unselected_takes"]]:
        for key in ("object_id", "generation_id", "variant_id"):
            if not take.get(key):
                errors.append(f"take {take.get('take_id')} is missing readable {key}")

    classes = doc["state_classes"]
    for name in ("project", "user", "device", "machine", "secrets"):
        if name not in classes:
            errors.append(f"state classification is missing class {name}")
    if classes["user"].get("keyed_by") != "actor_id":
        errors.append("user state must be classified as actor_id-keyed")
    for name in ("device", "machine", "secrets"):
        if classes[name].get("excluded_from_portable_export") is not True:
            errors.append(f"{name} state must be excluded from portable export")
    return errors


def check_whole_workspace(doc: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if refusals(doc["backup_envelope"]):
        errors.append("whole-workspace backup envelope must be accepted")

    archive = doc["backup_envelope"]["archive"]
    projects = {entry["project_id"] for entry in archive["projects"]}
    if projects != {"prj_a0", "prj_b"}:
        errors.append("whole-workspace backup must cover A0 and B")

    recovery = doc["recovery_root"]
    if recovery["root_id"] == doc["backup_envelope"]["fork_id"]:
        errors.append("recovery root must be distinct from the fork identity")
    if recovery.get("distinct_from_remote_fork_realm") is None:
        errors.append("recovery root must record the remote fork realm it is distinct from")
    if sorted(recovery["restored_project_ids"]) != ["prj_a0", "prj_b"]:
        errors.append("recovery root must restore both A0 and B")

    provisioning = doc["fresh_actor_provisioning"]
    if provisioning["new_actor_id"] == provisioning["source_actor_id"]:
        errors.append("recovery must provision a fresh actor identity")
    if provisioning["bearer_tokens_copied"] is not False:
        errors.append("recovery must not copy bearer tokens")

    excluded = {entry["class"] for entry in doc["excluded_from_portable_export"]}
    if excluded != {"device", "machine", "secrets"}:
        errors.append("device, machine and secrets classes must be recorded as excluded")
    if not doc["inventory_comparison"]["equal"]:
        errors.append("inventory comparison must be equal")
    return errors


NEGATIVE_SCHEMA_MUST_REJECT = (
    "unsupported_envelope_version",
    "missing_required_client_encryption",
)


def verify(output_dir: Path) -> tuple[int, list[str]]:
    """Validate every fixture on disk plus the schema and refusal invariants."""
    schema_path = Path(__file__).resolve().parent / SCHEMA_NAME
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    problems: list[str] = []
    problems.extend(check_schema_self(schema))

    expected = build_fixture_files()
    lines: list[str] = []
    for name in sorted(expected):
        target = output_dir / name
        if not target.exists():
            problems.append(f"{name}: missing on disk")
            continue
        on_disk = target.read_bytes()
        if on_disk != expected[name]:
            problems.append(f"{name}: on-disk bytes differ from a fresh deterministic build")

    for name, kind, builder in FIXTURE_BUILDERS:
        document = builder()
        if kind == "positive":
            continue
        envelope = document["envelope"]
        expected_code = document["expected_refusal"]
        produced = refusals(envelope)
        if produced != [expected_code]:
            problems.append(
                f"{name}: expected exactly [{expected_code}], produced {produced}"
            )
        schema_errors = validate(envelope, schema, schema)
        if expected_code in NEGATIVE_SCHEMA_MUST_REJECT:
            if not schema_errors:
                problems.append(f"{name}: schema must reject this fail-closed case")
        elif schema_errors:
            problems.append(
                f"{name}: expected a semantic refusal on a schema-valid envelope, got {schema_errors[:2]}"
            )

    positive_envelope = fixture_positive_envelope_a0()
    if validate(positive_envelope, schema, schema):
        problems.append("positive_envelope_a0.json: must validate against the envelope schema")
    if refusals(positive_envelope):
        problems.append("positive_envelope_a0.json: must produce no refusal code")

    problems.extend(check_positive_workspace(fixture_positive_workspace_a0_b()))
    problems.extend(check_whole_workspace(fixture_positive_whole_workspace_ab_backup()))

    for name, kind, builder in FIXTURE_BUILDERS:
        document = builder()
        if kind != "negative":
            continue
        envelope = document["envelope"]
        for forbidden in ("device", "machine", "secrets"):
            if forbidden in envelope:
                problems.append(f"{name}: envelope must not carry portable {forbidden} state")
        if set(envelope["archive"]["actor_state"]["user_preferences"]) != {"content", "version"}:
            problems.append(f"{name}: actor state shape drifted")

    for name in sorted(expected):
        lines.append(f"sha256 {sha256_hex(expected[name])}  {name}")
    lines.append(f"schema {sha256_hex(schema_path.read_bytes())}  {SCHEMA_NAME}")
    return (1 if problems else 0, lines + problems)


def write_fixtures(output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)
    files = build_fixture_files()
    for name, payload in sorted(files.items()):
        (output_dir / name).write_bytes(payload)
    return len(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic Plan 148a PC-1 synthetic fixtures")
    parser.add_argument(
        "--output-dir",
        default="fixtures",
        help="directory to write fixtures into (default: fixtures)",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="validate on-disk fixtures against the schema and refusal invariants",
    )
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    written = write_fixtures(output_dir)
    print(f"wrote {written} files to {output_dir}")

    if not args.verify:
        return 0

    status, lines = verify(output_dir)
    for line in lines:
        print(line)
    if status == 0:
        print("OK: fixtures deterministic, schema fail-closed, refusal invariants hold")
    else:
        print("FAIL: verification problems listed above", file=sys.stderr)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
