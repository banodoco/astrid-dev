"""Pin PG-1's synthetic recipe (examples.json) to capabilities.md.

Stdlib only: no product code runs. Run from the Dev root with
``python3 -m unittest discover -s plans/138-portable-producers-in-the-stage/evidence -p test_capabilities.py``.
"""

import hashlib
import json
import posixpath
import re
import unittest
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
RECIPE = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
RECORD = (HERE / "capabilities.md").read_text(encoding="utf-8")

PYTHON_MODES = {"sequence", "frame"}
_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")
_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# Exact tokens the record must carry for PG-2, PG-3 and PG-4 to consume it.
REQUIRED_TOKENS = [
    "invoke_host_clip_render",
    "lookup_clip_copy",
    "_prepare_clip_render_inputs",
    "execute_clip_task",
    "_clip_identity",
    "freeze_clip_render_request",
    "_execute_timeline_commit",
    "resolveAstridElementParamDescriptor",
    "compile_authoring_candidate",
    "check_import_manifest",
    "prepare_import",
    "astrid.clip-copy.v1",
    "astrid.timeline/1",
    '"preview": "blocked", "browserExport": "blocked", "workerExport": "supported"',
    "864000",
    "600 s",
    "no installed Python RGBA producer exists at these shas",
    "**Decision needed (route to the Lead).**",
    "custom effects can't travel yet",
    "_text_binding_media",
    "ffmpegAdapter: audio-reactive-colour/v1",
    "**That install was not built in this card.**",
]

AUDIO_REACTIVE = "audio-reactive-colour"


def problems(recipe: dict) -> list[str]:
    """Return every way ``recipe`` disagrees with itself or the record."""
    out: list[str] = []
    for label, sha in recipe["bases"].items():
        if sha not in RECORD:
            out.append(f"base {label} {sha} missing from capabilities.md")
    for label, value in recipe["versions"].items():
        token = str(value)
        if label.endswith("_tgz"):
            token = f"banodoco-timeline-composition-{value}.tgz"
        if token not in RECORD:
            out.append(f"version {label} {value} missing from capabilities.md")
    for token in REQUIRED_TOKENS:
        if token not in RECORD:
            out.append(f"required token {token!r} missing from capabilities.md")

    examples = {item["id"]: item for item in recipe["examples"]}
    managed = examples["managed-file"]
    digest = hashlib.sha256(managed["media"]["bytes"].encode()).hexdigest()
    if digest != managed["media"]["sha256"]:
        out.append("managed-file media digest mismatch")
    if managed["media"]["archive_entry"] != f"media/{digest}":
        out.append("managed-file archive entry mismatch")
    if managed["element_ref"] is not None:
        out.append("managed-file must have no elementRef (no fictitious controls)")
    if managed["portable_approved_copy"] != "bound":
        out.append("managed-file portable binding must be bound")

    python = examples["python-rgba"]
    runtime = python["element"]["runtime"]
    entry = runtime["entry"]
    portable = PurePosixPath(entry)
    normalized = PurePosixPath(posixpath.normpath(portable.as_posix()))
    if (
        "\\" in entry
        or portable.is_absolute()
        or ".." in portable.parts
        or normalized.as_posix() != portable.as_posix()
        or normalized.suffix != ".py"
    ):
        out.append(f"python entry {entry!r} is not a normalized pack-relative .py path")
    if not _IDENTIFIER.match(runtime["function"]):
        out.append("python function must be an identifier")
    if runtime["mode"] not in PYTHON_MODES:
        out.append(f"python mode {runtime['mode']!r} not in {sorted(PYTHON_MODES)}")
    if python["renderability"] != {
        "preview": "blocked",
        "browserExport": "blocked",
        "workerExport": "supported",
    }:
        out.append("python renderability pin mismatch")
    if python["portable_approved_copy"] != "held":
        out.append("python portable claim must stay held")
    # No installed Python producer exists at the pinned shas: the recipe must
    # not claim one, and the record's verdict row must say registration is not pinned.
    if python.get("installed") is not False or python.get("registration_pinned") is not False:
        out.append("python example must be recorded as not installed and not registration-pinned")
    if "| Python RGBA | **No.**" not in RECORD:
        out.append("capabilities.md verdict row must mark Python registration as not pinned")
    if managed.get("registration_pinned") is not True:
        out.append("managed-file registration must be pinned")

    remotion = examples["remotion-js"]
    if remotion["element"]["runtime"] != {"adapter": "remotion"}:
        out.append("remotion runtime pin mismatch")
    if remotion["renderability"] != {
        "preview": "supported",
        "browserExport": "supported",
        "workerExport": "supported",
    }:
        out.append("remotion renderability pin mismatch")
    if remotion["portable_approved_copy"] != "held":
        out.append("remotion portable claim must stay held")
    if remotion.get("registration_pinned") is not True:
        out.append("remotion registration must be pinned")
    # The Remotion example must use a timeline shape that routes to Remotion,
    # never the FFmpeg audio-reactive specialization (exactly the effect at 0
    # plus one audio clip on one visual and one audio track).
    shape = remotion["timeline"]
    track_kinds = {track["id"]: track["kind"] for track in shape["tracks"]}
    clips_by_id = {item["clip"]["id"]: item["clip"] for item in recipe["examples"]}
    shape_clips = [clips_by_id.get(clip_id) for clip_id in shape["clip_ids"]]
    if None in shape_clips or remotion["clip"]["id"] not in shape["clip_ids"]:
        out.append("remotion timeline must reference recipe clips including the remotion clip")
    else:
        if any(track_kinds.get(clip["track"]) is None for clip in shape_clips):
            out.append("remotion timeline clip on an undeclared track")
        if "audio" in track_kinds.values():
            out.append("remotion timeline must have no audio track (FFmpeg specialization shape)")
        if any(clip.get("clipType") == "py-square" for clip in shape_clips):
            out.append("remotion timeline must have no Python element")
        if [clip.get("clipType") for clip in shape_clips].count(AUDIO_REACTIVE) != 1:
            out.append("remotion timeline must hold exactly one audio-reactive-colour clip")
    if shape.get("renderer") is not None:
        out.append("remotion timeline must leave the renderer unnamed (default routing)")
    params = remotion["clip"]["params"]
    if not _COLOR.match(params["initialColor"]):
        out.append("remotion initialColor must be a hex colour")
    for event in params["events"]:
        if set(event) - {"id", "frame", "color"} or not {"frame", "color"} <= set(event):
            out.append(f"remotion event keys invalid: {sorted(event)}")
        elif type(event["frame"]) is not int or event["frame"] < 1 or not _COLOR.match(event["color"]):
            out.append(f"remotion event invalid: {event}")

    arc2 = recipe["arc2_p4"]
    if hashlib.sha256(arc2["declared_bytes"].encode()).hexdigest() != arc2["declared_sha256_base16"]:
        out.append("ARC-2 P4 declared digest mismatch")
    if hashlib.sha256(arc2["undeclared_extra_bytes"].encode()).hexdigest() != arc2["undeclared_extra_sha256_base16"]:
        out.append("ARC-2 P4 undeclared-extra digest mismatch")

    baseline = recipe["baseline_receipts"]
    canvas = baseline["canvas"]
    if baseline["window_frames"] != round(baseline["window_seconds"] * canvas["fps"]):
        out.append("window frame count mismatch")
    if baseline["window_raw_rgba_bytes"] != baseline["window_frames"] * canvas["width"] * canvas["height"] * 4:
        out.append("window raw RGBA byte count mismatch")
    if baseline["element_only_frames"] != baseline["element_only_seconds"] * canvas["fps"]:
        out.append("element-only frame count mismatch")
    if baseline["cache_hit_sequence"] != [False, True]:
        out.append("cache-hit receipt mismatch")
    return out


class CapabilitiesPinTest(unittest.TestCase):
    def test_recipe_matches_record(self) -> None:
        self.assertEqual(problems(RECIPE), [])

    def test_tampered_digest_is_detected(self) -> None:
        recipe = json.loads(json.dumps(RECIPE))
        recipe["examples"][0]["media"]["sha256"] = "0" * 64
        self.assertTrue(problems(recipe))

    def test_bad_python_mode_is_detected(self) -> None:
        recipe = json.loads(json.dumps(RECIPE))
        recipe["examples"][1]["element"]["runtime"]["mode"] = "stream"
        self.assertTrue(problems(recipe))

    def test_python_claimed_installed_is_detected(self) -> None:
        recipe = json.loads(json.dumps(RECIPE))
        recipe["examples"][1]["installed"] = True
        self.assertTrue(problems(recipe))

    def test_remotion_specialization_shape_is_detected(self) -> None:
        recipe = json.loads(json.dumps(RECIPE))
        recipe["examples"][2]["timeline"]["tracks"].append({"id": "audio", "kind": "audio"})
        self.assertTrue(problems(recipe))

    def test_unpinned_app_plan_137_is_detected(self) -> None:
        recipe = json.loads(json.dumps(RECIPE))
        recipe["bases"]["app_release_18_plan_137"] = "f" * 40
        self.assertTrue(problems(recipe))

    def test_unheld_binding_is_detected(self) -> None:
        recipe = json.loads(json.dumps(RECIPE))
        recipe["examples"][1]["portable_approved_copy"] = "bound"
        self.assertTrue(problems(recipe))


if __name__ == "__main__":
    unittest.main()
