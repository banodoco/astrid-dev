"""Reproducible local output comparison for Plan 138 PG-4.

Stdlib only: no product code runs and no installed producer is invoked.
The script compares one synthetic sample (expected RGBA frames, actual
RGBA frames, a copy status record and a timing record) against the
rules in local.md, which follow the local checks in journey.md:

- pixels: exact lossless RGBA unless a tolerance is declared in the
  sample profile before comparison; alpha and edge pixels are checked
  at the first, interior and last active frames; a shifted alpha
  plane, an alpha plane offset by whole frames (temporal shift), a
  changed tint, a flat actual frame and an extra or missing frame are
  each reported under their own problem code;
- frame rate: the profile declares fps, and the expected and actual
  sequences must each record the same fps (fps_mismatch otherwise), so
  a wrong frame rate with the right frame count does not pass;
- status: a copy is current only when its identity equals the saved
  revision identity (contract astrid.clip-copy.v1 fields, as pinned
  for PG-3 in capabilities.md); a mismatched copy presented as
  current is stale_presented_as_current, and any stale or unavailable
  copy denies the final-output verdict;
- timing: every required measurement must be present as a number;
  an absent or null measurement is missing_timing, which is distinct
  from a measured zero.

Usage (from the Dev root):

    python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py SAMPLE.json
    python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --fixture plans/138-portable-producers-in-the-stage/evidence/samples.json
    python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-fixture plans/138-portable-producers-in-the-stage/evidence/samples.json
    python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-receipt RECEIPT.json --zip ARCHIVE.zip --render RENDER.json --import IMPORT.json
    python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --emit-pinned-manifest MANIFEST.json --frozen FROZEN.json
    python3 plans/138-portable-producers-in-the-stage/evidence/compare_local.py --frozen-manifest MANIFEST.json --receipt RECEIPT.json --zip ARCHIVE.zip --repo-dir DIR

Exit status is 0 only when every compared sample passes, 1 with one
``FAIL <problem>`` line per problem, and 2 on bad usage.

The Python RGBA variant (case ids py-fixture-rgba, py-fixture-rgba-B) is
the py_fixture adapter test fixture (Agent
tests/packs/rendering/test_python_element_adapter.py): no installed Python
producer exists at the pinned shas (capabilities.md, Missing paths; Lead
RULING on astrid-dev#4341).

PG-5 adds the joined replay on top of the same rules: one receipt is
checked against the pinned manifest recorded in join.md - the build pins,
the replay target, the declared transcript set, the SWN-7 frame samples
and the PG-4 case matrix. A swapped target, a stale copy, an extra
transcript, an excluded draft, an opaque lookalike and a mismatched
build each report their own problem code. join.json pins the manifest,
the good receipt and every negative control.

R1.22 adds the two producers TF-4 needs, so `--frozen-manifest` has real
evidence to grade: `build_pinned_manifest(frozen)` turns the Lead's frozen SHA
tuple into a `pg5.pinned-manifest/v1`, and `build_joined_receipt(export_zip,
render_outputs, import_outputs)` reads a real export ZIP and the render and
import artifacts into a `pg5.joined-receipt/v1`, exposed as
`--emit-pinned-manifest` and `--emit-receipt`. The Lead's frozen tuple also
fixes the ancestry chain `receipt ⊂ joining commit ⊂ frozen build`; the
manifest it builds may widen the built-in receipts and provenance from a
`receipts` mapping and a `provenance` list carried in FROZEN.json, so the
operator supplies the real main-reachable pins rather than this script's
plan-tip ones.

The two artifacts `--emit-receipt` reads (`--render RENDER.json` and
`--import IMPORT.json`) are produced by the installed joined replay on the
frozen build, not by any landed command: journey.md#joined-replay steps 1-5
run the edited film on a second clean installation, and the render-side
sections (`build`, `target`, `comparisons`, `saved_identity`, `copy`) and the
import-side ones (`transcripts` plus the portability observations) are what
that run wrote. join.md names the producing step and records the missing
emitter as a claim; nothing here invents one.

R324.1 pins the writer's bare entry names (`manifest.json`,
`timeline.json`, `media/<sha256>`, `transcripts/<sha256>.<source_id>.json`,
fields.md:230) instead of the `astrid.timeline/` prefixed names, verifies
a real archive's embedded digests against them, and adds
--frozen-manifest, which judges a receipt and its archive by a manifest
read from disk rather than by this script's own pins. A `media/<hex>` entry
is named after its own bytes; a `transcripts/<hex>.<source_id>.json` entry
is named after the media object it transcribes (`content.media_id`,
`timeline_export.py:353-359`), so its name must carry that digest, not its
own.
"""

import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

SAMPLE_SCHEMA = "pg4.local-sample/v1"
FIXTURE_SCHEMA = "pg4.local-fixture/v1"
PROFILE_FORMAT = "rgba8"
PROFILE_NAME = "lossless-rgba-v1"
COPY_CONTRACT = "astrid.clip-copy.v1"

IDENTITY_FIELDS = [
    "contract",
    "timeline",
    "revision",
    "clip",
    "renderer",
    "snapshot",
    "checked_sources",
]
STATUSES = {"current", "stale", "reopened", "unavailable"}

TIMING_FIELDS = [
    "elapsed_s",
    "cpu_s",
    "setup_s",
    "machine_wait_s",
    "peak_rss_bytes",
    "scratch_high_water_bytes",
    "retained_bytes",
    "cache_hits",
    "retries",
]
TIMING_COUNT_FIELDS = {
    "peak_rss_bytes",
    "scratch_high_water_bytes",
    "retained_bytes",
    "cache_hits",
    "retries",
}
CONTEXT_FIELDS = ["command", "host", "versions", "cache_state"]
CACHE_STATES = {"cold", "warm"}
JOIN_RECEIPT_SCHEMA = "pg5.joined-receipt/v1"
JOIN_MANIFEST_SCHEMA = "pg5.pinned-manifest/v1"
JOIN_FIXTURE_SCHEMA = "pg5.join-fixture/v1"
JOIN_TARGET_FIELDS = ["project", "timeline"]
PIN_RE = re.compile(r"[0-9a-f]{40}")
JOIN_COMMIT_BUILD_FIELDS = ("dev", "agent", "app", "runtime")

# R1.7: which pinned commit joined each receipt. A receipt pinned only by
# length proves nothing - the oracle could accept a build that never joined
# it - so every receipt carries a provenance record naming the repository
# commit that contains it, and check_join_provenance refuses a receipt whose
# build lacks it (`unjoined_build:<repo>:<name>`) or a pin that is not a full
# lowercase commit sha (`invalid_pinned_receipt:<name>`, `invalid_build_pin:<repo>`).
# verify_join_provenance re-derives each record from the real repositories.
JOIN_PROVENANCE = [
    {
        "receipt": "pg4",
        "repo": "dev",
        "build": "d7b60c7bf436c5971ed5413f6cb58f05fc8b026a",
        "source": "astrid-dev release/18/plan-138",
        "ancestor": True,
    },
    {
        "receipt": "swn10a",
        "repo": "dev",
        "build": "c2a7e7ed314aee719c3dafb733f6b00813ba09e8",
        "source": "astrid-dev release/18/plan-136",
        "ancestor": True,
    },
    {
        "receipt": "swn7",
        "repo": "agent",
        "build": "378fc0ab18924c56b561e2c407cfcb63c457b9df",
        "source": "astrid-agent release/18/main",
        "ancestor": True,
    },
    {
        "receipt": "arc6",
        "repo": "agent",
        "build": "378fc0ab18924c56b561e2c407cfcb63c457b9df",
        "source": "astrid-agent release/18/main",
        "ancestor": True,
    },
]

SHIFT_RANGE = range(-3, 4)


def snapshot_digest(params: dict, inputs: dict, profile: str) -> str:
    """Digest a copy identity snapshot the way PG-1 describes it.

    Parameters, inputs and profile enter the astrid.clip-copy.v1
    identity through the snapshot digest, never through a filename.
    """
    canonical = json.dumps(
        {"params": params, "inputs": inputs, "profile": profile},
        sort_keys=True,
        separators=(",", ":"),
    )
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()


def _plate(width: int, height: int, frame_index: int, step: int) -> list[list[list[int]]]:
    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            row.append(
                [
                    (x + step * frame_index) % 256,
                    (y + step * frame_index) % 256,
                    (x + y + step * frame_index) % 256,
                    0,
                ]
            )
        rows.append(row)
    return rows


def render_expected(recipe: dict, tint: list[int]) -> list[bytes]:
    """Generate the independently expected RGBA overlay sequence.

    The moving plate advances by the recipe step per frame. The timed
    half-transparent square (tint RGB with alpha 128 inside, alpha 0
    outside, as in the PG-1 baseline receipts) appears only on the
    active frames. This generator is the oracle for PG-4 synthetic
    samples; TF-3 compares installed producer output against the same
    recipe after declaring any profile conversion.
    """
    width = recipe["width"]
    height = recipe["height"]
    square = recipe["square"]
    active = set(recipe["active_frames"])
    step = recipe.get("plate_step", 8)
    frames = []
    for index in range(recipe["frame_count"]):
        rows = _plate(width, height, index, step)
        if index in active:
            for y in range(square["y"], square["y"] + square["height"]):
                for x in range(square["x"], square["x"] + square["width"]):
                    rows[y][x] = list(tint)
        frames.append(bytes(channel for row in rows for pixel in row for channel in pixel))
    return frames


def frame_record(data: bytes) -> dict:
    return {"sha256": hashlib.sha256(data).hexdigest(), "rgba_hex": data.hex()}


def _decode_frame(record, width: int, height: int):
    """Return (bytes_or_none, problem_suffix_or_none)."""
    if not isinstance(record, dict):
        return None, "malformed"
    hex_data = record.get("rgba_hex")
    if not isinstance(hex_data, str):
        return None, "malformed"
    try:
        data = bytes.fromhex(hex_data)
    except ValueError:
        return None, "malformed"
    if len(data) != width * height * 4:
        return None, "size"
    declared = record.get("sha256")
    if declared is not None and declared != hashlib.sha256(data).hexdigest():
        return None, "digest"
    return data, None


def _alpha_plane(data: bytes, width: int, height: int) -> list[int]:
    return [data[(y * width + x) * 4 + 3] for y in range(height) for x in range(width)]


def _is_shifted_alpha(expected: bytes, actual: bytes, width: int, height: int, tolerance: int) -> bool:
    expected_alpha = _alpha_plane(expected, width, height)
    actual_alpha = _alpha_plane(actual, width, height)
    if all(abs(a - b) <= tolerance for a, b in zip(expected_alpha, actual_alpha)):
        return False
    for dy in SHIFT_RANGE:
        for dx in SHIFT_RANGE:
            if dx == 0 and dy == 0:
                continue
            matches = True
            for y in range(height):
                for x in range(width):
                    source_x, source_y = x - dx, y - dy
                    if 0 <= source_x < width and 0 <= source_y < height:
                        want = expected_alpha[source_y * width + source_x]
                    else:
                        want = 0
                    if abs(want - actual_alpha[y * width + x]) > tolerance:
                        matches = False
                        break
                if not matches:
                    break
            if matches:
                return True
    return False


def _is_temporal_shift(expected_frames, index: int, actual: bytes, width: int, height: int, tolerance: int) -> bool:
    """True when the actual alpha plane equals the expected alpha of an adjacent frame."""
    actual_alpha = _alpha_plane(actual, width, height)
    for neighbour in (index - 1, index + 1):
        if 0 <= neighbour < len(expected_frames):
            other = _alpha_plane(expected_frames[neighbour], width, height)
            if all(abs(a - b) <= tolerance for a, b in zip(other, actual_alpha)):
                return True
    return False


def _is_flat(data: bytes, width: int, height: int) -> bool:
    first = data[:4]
    return all(data[i : i + 4] == first for i in range(0, width * height * 4, 4))


def compare_frames(expected_frames, actual_frames, width, height, tolerance, active_frames):
    """Compare decoded frame bytes; return (problems, per-frame report)."""
    problems: list[str] = []
    report: dict = {}
    if len(expected_frames) != len(actual_frames):
        problems.append("frame_count_mismatch")
    active = list(active_frames)
    checked = []
    if active:
        checked = sorted({active[0], active[-1], *active[1:-1]})
    for index in range(min(len(expected_frames), len(actual_frames))):
        expected = expected_frames[index]
        actual = actual_frames[index]
        entry = {"max_delta": 0, "mismatched_pixels": 0, "alpha_mismatched_pixels": 0}
        codes: list[str] = []
        rgb_mismatch = False
        alpha_mismatch = False
        for pixel in range(width * height):
            offset = pixel * 4
            delta = max(abs(expected[offset + c] - actual[offset + c]) for c in range(4))
            entry["max_delta"] = max(entry["max_delta"], delta)
            if delta > tolerance:
                entry["mismatched_pixels"] += 1
            if abs(expected[offset + 3] - actual[offset + 3]) > tolerance:
                alpha_mismatch = True
                entry["alpha_mismatched_pixels"] += 1
            if any(abs(expected[offset + c] - actual[offset + c]) > tolerance for c in range(3)):
                rgb_mismatch = True
        if entry["mismatched_pixels"]:
            codes.append("pixel_mismatch")
            if alpha_mismatch and _is_shifted_alpha(expected, actual, width, height, tolerance):
                codes.append("shifted_alpha")
            elif alpha_mismatch and _is_temporal_shift(
                expected_frames, index, actual, width, height, tolerance
            ):
                codes.append("temporal_shift")
            elif not alpha_mismatch and rgb_mismatch:
                codes.append("tint_change")
            if _is_flat(actual, width, height) and not _is_flat(expected, width, height):
                codes.append("flat_actual")
        entry["codes"] = codes
        report[str(index)] = entry
        problems.extend(f"{code}@{index}" for code in codes)
        if index in checked and codes:
            problems.append(f"active_frame_mismatch@{index}")
    return problems, report


def check_profile(profile):
    problems: list[str] = []
    if not isinstance(profile, dict):
        return ["invalid_profile"], 0, (0, 0)
    if profile.get("format") != PROFILE_FORMAT:
        problems.append("unsupported_profile_format")
    if "tolerance" not in profile or profile.get("tolerance") is None:
        problems.append("undeclared_tolerance")
        tolerance = 0
    elif isinstance(profile["tolerance"], bool) or not isinstance(profile["tolerance"], int):
        problems.append("invalid_tolerance")
        tolerance = 0
    else:
        tolerance = profile["tolerance"]
        if not 0 <= tolerance <= 255:
            problems.append("invalid_tolerance")
    width, height = profile.get("width"), profile.get("height")
    if not (isinstance(width, int) and not isinstance(width, bool) and width > 0):
        problems.append("invalid_profile:width")
        width = 0
    if not (isinstance(height, int) and not isinstance(height, bool) and height > 0):
        problems.append("invalid_profile:height")
        height = 0
    fps = profile.get("fps")
    if isinstance(fps, bool) or not isinstance(fps, (int, float)) or fps <= 0:
        problems.append("invalid_profile:fps")
    return problems, tolerance, (width, height)


def check_fps(profile, sample: dict) -> list[str]:
    """Each sequence must record the frame rate the profile declares."""
    declared = profile.get("fps") if isinstance(profile, dict) else None
    problems: list[str] = []
    mismatch = False
    for side in ("expected", "actual"):
        section = sample.get(side)
        fps = section.get("fps") if isinstance(section, dict) else None
        if fps is None:
            problems.append(f"missing_fps:{side}")
        elif fps != declared:
            mismatch = True
    if mismatch:
        problems.append("fps_mismatch")
    return problems


def check_status(saved_identity, copy_record):
    """Return problems for a copy record against the saved identity.

    The copy is final-ready only when its status is current, its contract is
    the documented copy contract, and every identity field is present, non-null
    and equal to the saved revision. A late-finishing older revision therefore
    reports stale_presented_as_current when it is labelled current, and
    copy_stale when it is labelled stale. A copy the product labels reopened
    (the last approved copy denied at reopen) reports copy_reopened and keeps
    final output denied. A null or absent identity is never current, so a
    receipt cannot report ready on (None == None).
    """
    problems: list[str] = []
    if not isinstance(copy_record, dict):
        return ["unknown_status"]
    status = copy_record.get("status")
    if status not in STATUSES:
        problems.append("unknown_status")
    identity = copy_record.get("identity")
    if not isinstance(identity, dict):
        identity = {}
    if not isinstance(saved_identity, dict):
        saved_identity = {}
    mismatched = []
    for field in IDENTITY_FIELDS:
        if field not in identity:
            mismatched.append(field)
            problems.append(f"identity_mismatch:{field}")
        elif identity.get(field) is None:
            mismatched.append(field)
            problems.append(f"identity_null:{field}")
        elif identity.get(field) != saved_identity.get(field):
            mismatched.append(field)
            problems.append(f"identity_mismatch:{field}")
    if identity.get("contract") != COPY_CONTRACT:
        if "contract" not in mismatched:
            mismatched.append("contract")
        problems.append("contract_not_astrid_clip_copy_v1")
    if status == "current" and mismatched:
        problems.append("stale_presented_as_current")
    elif status == "stale":
        problems.append("copy_stale")
    elif status == "reopened":
        problems.append("copy_reopened")
    elif status == "unavailable":
        problems.append("copy_unavailable")
    return problems


def check_timing(timing):
    """Return problems for a timing and cost record.

    Absent and null measurements are missing; a measured zero such as
    retries 0, cache_hits 0 or machine_wait_s 0.0 is present and
    passes. Booleans are not numbers here, count fields must be
    integral, and negative values are invalid.
    """
    problems: list[str] = []
    if not isinstance(timing, dict):
        return ["missing_timing:record"]
    for field in TIMING_FIELDS:
        if field not in timing or timing[field] is None:
            problems.append(f"missing_timing:{field}")
            continue
        value = timing[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            problems.append(f"invalid_timing:{field}")
        elif field in TIMING_COUNT_FIELDS and not float(value).is_integer():
            problems.append(f"invalid_timing:{field}")
        elif value < 0:
            problems.append(f"invalid_timing:{field}")
    for field in CONTEXT_FIELDS:
        if field not in timing or timing[field] is None:
            problems.append(f"missing_measurement:{field}")
    if "command" in timing and timing["command"] is not None:
        if not isinstance(timing["command"], str) or not timing["command"]:
            problems.append("invalid_timing:command")
    if "host" in timing and timing["host"] is not None:
        if not isinstance(timing["host"], str) or not timing["host"]:
            problems.append("invalid_timing:host")
    if "versions" in timing and timing["versions"] is not None:
        if not isinstance(timing["versions"], dict) or not timing["versions"]:
            problems.append("invalid_timing:versions")
    if "cache_state" in timing and timing["cache_state"] is not None:
        if timing["cache_state"] not in CACHE_STATES:
            problems.append("invalid_timing:cache_state")
    return problems


def compare_sample(sample: dict) -> dict:
    """Compare one sample dict; return ok, problems and section reports."""
    problems: list[str] = []
    report: dict = {"frames": {}, "status": [], "timing": [], "profile": []}
    if not isinstance(sample, dict):
        return {"ok": False, "problems": ["malformed_sample"], **report}
    if sample.get("schema") != SAMPLE_SCHEMA:
        problems.append("unknown_sample_schema")
    profile_problems, tolerance, (width, height) = check_profile(sample.get("profile"))
    problems.extend(profile_problems)
    fps_problems = check_fps(sample.get("profile"), sample)
    problems.extend(fps_problems)
    report["profile"] = profile_problems + fps_problems
    expected_frames: list[bytes] = []
    actual_frames: list[bytes] = []
    if width and height:
        for side, target in (("expected", expected_frames), ("actual", actual_frames)):
            records = sample.get(side, {}).get("frames") if isinstance(sample.get(side), dict) else None
            if not isinstance(records, list):
                problems.append(f"missing_frames:{side}")
                continue
            for index, record in enumerate(records):
                data, issue = _decode_frame(record, width, height)
                if issue == "size":
                    problems.append(f"frame_size_mismatch:{side}@{index}")
                elif issue == "digest":
                    problems.append(f"frame_digest_mismatch:{side}@{index}")
                elif issue == "malformed":
                    problems.append(f"frame_malformed:{side}@{index}")
                if data is not None:
                    target.append(data)
    active = sample.get("active_frames")
    if not isinstance(active, list) or not active:
        problems.append("missing_active_frames")
        active = []
    if expected_frames or actual_frames:
        frame_problems, frame_report = compare_frames(
            expected_frames, actual_frames, width, height, tolerance, active
        )
        problems.extend(frame_problems)
        report["frames"] = frame_report
    status_problems = check_status(sample.get("saved_identity"), sample.get("copy"))
    problems.extend(status_problems)
    report["status"] = status_problems
    timing_problems = check_timing(sample.get("timing"))
    problems.extend(timing_problems)
    report["timing"] = timing_problems
    return {"ok": not problems, "problems": problems, **report}


def check_build(receipt_build, manifest_build) -> list[str]:
    """Every pinned build field must be present and equal, and nothing extra.

    A receipt that pins a different value, or pins a field the manifest
    does not, ran on a different build and cannot stand in for the join.
    """
    if not isinstance(receipt_build, dict):
        return ["missing_build"]
    if not isinstance(manifest_build, dict):
        return ["missing_pinned_build"]
    problems = []
    for field in sorted(manifest_build):
        if field not in receipt_build:
            problems.append(f"missing_build:{field}")
        elif receipt_build[field] != manifest_build[field]:
            problems.append(f"build_mismatch:{field}")
    for field in sorted(receipt_build):
        if field not in manifest_build:
            problems.append(f"unpinned_build:{field}")
    return problems


def check_target(receipt_target, manifest_target) -> list[str]:
    """The replay must have run on the pinned project, timeline and graphics."""
    if not isinstance(receipt_target, dict):
        return ["missing_target"]
    if not isinstance(manifest_target, dict):
        return ["missing_pinned_target"]
    problems = []
    for field in JOIN_TARGET_FIELDS:
        if field not in receipt_target:
            problems.append(f"missing_target:{field}")
        elif receipt_target[field] != manifest_target[field]:
            problems.append(f"target_swapped:{field}")
    pinned = manifest_target.get("graphic_ids")
    seen = receipt_target.get("graphic_ids")
    if pinned is not None:
        if not isinstance(seen, list):
            problems.append("missing_target:graphic_ids")
        else:
            for graphic in seen:
                if graphic not in pinned:
                    problems.append(f"target_swapped:graphic:{graphic}")
            for graphic in pinned:
                if graphic not in seen:
                    problems.append(f"missing_target:graphic:{graphic}")
    return problems


def check_transcripts(receipt, manifest) -> list[str]:
    """Only the declared references travel; an opaque lookalike is not one.

    An id that appears solely inside an opaque extension payload is not a
    declared reference (ARC-4): presenting it as one is
    opaque_lookalike_counted, not extra_transcript, so the cause is named.
    """
    pinned = manifest.get("transcripts")
    recorded = receipt.get("transcripts")
    if not isinstance(recorded, dict):
        return ["missing_transcripts"]
    declared = pinned.get("declared") if isinstance(pinned, dict) else None
    if not isinstance(declared, list):
        return ["missing_pinned_transcripts"]
    excluded = pinned.get("excluded") or []
    presented = recorded.get("present")
    if not isinstance(presented, list):
        return ["missing_transcripts:present"]
    opaque = recorded.get("opaque") or []
    problems = []
    for reference in presented:
        if reference in excluded:
            problems.append(f"excluded_transcript_present:{reference}")
        elif reference not in declared:
            if reference in opaque:
                problems.append(f"opaque_lookalike_counted:{reference}")
            else:
                problems.append(f"extra_transcript:{reference}")
    for reference in declared:
        if reference not in presented:
            problems.append(f"missing_transcript:{reference}")
    return problems


def check_comparisons(receipt, manifest) -> list[str]:
    """The joined receipt carries the SWN-7 frame samples and the PG-4 cases."""
    pinned = manifest.get("comparisons")
    recorded = receipt.get("comparisons")
    if not isinstance(recorded, dict):
        return ["missing_comparisons"]
    if not isinstance(pinned, dict):
        return ["missing_pinned_comparisons"]
    problems = []
    cases = recorded.get("pg4_cases")
    pinned_cases = pinned.get("pg4_cases")
    if not isinstance(cases, list):
        problems.append("missing_comparisons:pg4_cases")
    elif isinstance(pinned_cases, list):
        for case_id in pinned_cases:
            if case_id not in cases:
                problems.append(f"missing_comparison:pg4_cases:{case_id}")
    frames = recorded.get("frames")
    pinned_frames = pinned.get("frames")
    if not isinstance(frames, dict):
        problems.append("missing_comparisons:frames")
    elif isinstance(pinned_frames, dict):
        for frame in sorted(pinned_frames, key=int):
            if frame not in frames:
                problems.append(f"missing_comparison:frames:{frame}")
            elif frames[frame] != pinned_frames[frame]:
                problems.append(f"comparison_mismatch:frames:{frame}")
    for field in ("score_samples_per_channel", "fps"):
        if field not in recorded:
            problems.append(f"missing_comparison:{field}")
        elif pinned.get(field) != recorded.get(field):
            problems.append(f"comparison_mismatch:{field}")
    return problems


def check_pinned_identity(receipt, manifest) -> list[str]:
    """The copy must be the revision the manifest pins, not merely one it saved.

    Comparing a receipt only with its own saved_identity proves nothing about
    the pinned build: with no pinned copy the oracle reports ready for bytes no
    manifest approved. The manifest's pinned copy is the reference, and it must
    sit on the manifest's target timeline and one of its target graphics.
    """
    problems: list[str] = []
    pinned = manifest.get("copy") if isinstance(manifest, dict) else None
    if not isinstance(pinned, dict) or not pinned:
        return ["missing_pinned_copy"]
    identity = None
    if isinstance(receipt, dict):
        copy_record = receipt.get("copy")
        if isinstance(copy_record, dict):
            identity = copy_record.get("identity")
    if not isinstance(identity, dict):
        identity = {}
    for field in IDENTITY_FIELDS:
        if identity.get(field) != pinned.get(field):
            problems.append(f"identity_not_pinned:{field}")
    target = manifest.get("target")
    if not isinstance(target, dict):
        target = {}
    if pinned.get("timeline") != target.get("timeline"):
        problems.append("pinned_copy_off_target:timeline")
    graphic_ids = target.get("graphic_ids")
    if isinstance(graphic_ids, list) and pinned.get("clip") not in graphic_ids:
        problems.append("pinned_copy_off_target:clip")
    return problems


def _membership_problems(seen, pinned, key, missing_code, extra_code) -> list[str]:
    """A membership set that must match the pin exactly, naming each id."""
    if not isinstance(seen, list):
        return [f"missing_portability:{key}"]
    if not isinstance(pinned, list):
        return []
    problems = [f"{missing_code}:{item}" for item in pinned if item not in seen]
    problems += [f"{extra_code}:{item}" for item in seen if item not in pinned]
    return problems


def _remap_problems(seen, pinned) -> list[str]:
    """Declared remaps travel; an undeclared one is named as its own cause."""
    if not isinstance(seen, list):
        return ["missing_portability:remaps"]
    if not isinstance(pinned, list):
        return []
    problems = [f"remap_missing:{remap.get('from')}" for remap in pinned if remap not in seen]
    problems += [f"remap_undeclared:{remap.get('from')}" for remap in seen if remap not in pinned]
    return problems


# The two digest-embedded writer entry families (`timeline_export.py:353-425`):
# a `media/<hex>` entry is named after the SHA-256 of its own bytes, and a
# `transcripts/<hex>.<source_id>.json` entry after the SHA-256 of the media
# object it transcribes — the `media/<hex>` entry in the same archive.
ZIP_MEDIA_ENTRY_RE = re.compile(r"^media/([0-9a-f]{64})$")
ZIP_TRANSCRIPT_ENTRY_RE = re.compile(r"^transcripts/([0-9a-f]{64})\.[^/]+\.json$")


def media_entry_digest(name):
    """The SHA-256 a ``media/<hex>`` entry name declares, else ``None``."""
    match = ZIP_MEDIA_ENTRY_RE.match(name) if isinstance(name, str) else None
    return match.group(1) if match else None


def transcript_media_digest(name):
    """The media SHA-256 a ``transcripts/<hex>.<source_id>.json`` name declares."""
    match = ZIP_TRANSCRIPT_ENTRY_RE.match(name) if isinstance(name, str) else None
    return match.group(1) if match else None


def entry_digest(name):
    """The SHA-256 a digest-embedded writer entry name declares, else ``None``."""
    return media_entry_digest(name) or transcript_media_digest(name)


def _declared_media_id(payload):
    """The ``sha256:<hex>`` a transcript entry body declares, else ``None``."""
    try:
        content = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None
    media_id = content.get("media_id") if isinstance(content, dict) else None
    return media_id if isinstance(media_id, str) and media_id else None


def check_zip_entries(zip_path, pinned_entries) -> list[str]:
    """Verify a REAL writer archive against the pinned entry names (R324.1).

    Opens ``zip_path`` with stdlib ``zipfile`` and reports
    ``zip_entry_missing:<name>`` for a pinned entry the archive lacks,
    ``zip_entry_extra:<name>`` for an archive entry the pin does not name,
    ``zip_entry_digest_mismatch:<name>`` when a ``media/<hex>`` entry's bytes
    do not hash to the digest its own name declares, or a
    ``transcripts/<hex>.<source_id>.json`` entry does not carry the media it
    transcribes (its ``content.media_id`` disagrees with its name),
    ``zip_entry_missing:media/<hex>`` when a transcript's declared media has
    no entry in the archive, and ``zip_unreadable:<path>`` when the archive
    cannot be opened or read.
    """
    if not isinstance(pinned_entries, list) or not pinned_entries:
        return ["missing_pinned_zip_entries"]
    try:
        with zipfile.ZipFile(zip_path) as archive:
            payloads = {
                info.filename: archive.read(info)
                for info in archive.infolist()
                if not info.is_dir()
            }
    except (OSError, EOFError, RuntimeError, zipfile.BadZipFile, zipfile.LargeZipFile):
        return [f"zip_unreadable:{zip_path}"]
    problems = [f"zip_entry_missing:{name}" for name in pinned_entries if name not in payloads]
    problems += [f"zip_entry_extra:{name}" for name in payloads if name not in pinned_entries]
    # Every entry whose name declares a digest is checked, pinned or not: an
    # undeclared entry cannot smuggle bytes or a target its name disowns.
    for name in sorted(payloads):
        declared = media_entry_digest(name)
        if declared is not None and hashlib.sha256(payloads[name]).hexdigest() != declared:
            problems.append(f"zip_entry_digest_mismatch:{name}")
        declared = transcript_media_digest(name)
        if declared is None:
            continue
        media_id = _declared_media_id(payloads[name])
        if media_id is None or media_id.removeprefix("sha256:") != declared:
            problems.append(f"zip_entry_digest_mismatch:{name}")
        elif f"media/{declared}" not in payloads:
            problems.append(f"zip_entry_missing:media/{declared}")
    return list(dict.fromkeys(problems))


# The two writer documents an archive carries besides its media and transcripts
# (`timeline_export.py:495-520`). Their entry names embed no digest, so
# `check_zip_entries` cannot tell a real document from garbage: the bodies are
# checked here against the manifest's own pins (R1.21).
ZIP_DOCUMENT_ENTRIES = ("manifest.json", "timeline.json")


def _document_descriptors(document):
    """Every element descriptor id a writer document declares, in order."""
    if not isinstance(document, dict):
        return []
    ids = []
    declared = document.get("descriptor")
    if not isinstance(declared, str) or not declared:
        declared = document.get("descriptor_id")
    if isinstance(declared, str) and declared:
        ids.append(declared)
    elements = document.get("elements")
    for element in elements if isinstance(elements, list) else []:
        if not isinstance(element, dict):
            continue
        for key in ("descriptor", "descriptor_id"):
            value = element.get(key)
            if isinstance(value, str) and value:
                ids.append(value)
    return ids


def check_zip_documents(zip_path, manifest) -> list[str]:
    """Verify the archive's own writer documents against the pins (R1.21).

    ``check_zip_entries`` reads entry NAMES and media digests, so an archive a
    hand-made writer produced — garbage ``manifest.json``/``timeline.json``, or
    an element descriptor that is not the pinned one — passes it unchanged. Each
    document must parse (``zip_entry_invalid_json:<name>``); the archive format,
    timeline and frame rate it declares must be the manifest's pins
    (``zip_entry_content_mismatch:<name>``); and every element descriptor id it
    carries must be the pinned descriptor
    (``zip_descriptor_not_pinned:<id>``). An archive that cannot be read is left
    to ``check_zip_entries`` (``zip_unreadable:<path>``), and a document the
    archive does not hold is left to its ``zip_entry_missing:<name>``.
    """
    manifest = manifest if isinstance(manifest, dict) else {}
    pins = manifest.get("portability") if isinstance(manifest.get("portability"), dict) else {}
    build_pins = manifest.get("build") if isinstance(manifest.get("build"), dict) else {}
    target = manifest.get("target") if isinstance(manifest.get("target"), dict) else {}
    comparisons = (
        manifest.get("comparisons") if isinstance(manifest.get("comparisons"), dict) else {}
    )
    try:
        with zipfile.ZipFile(zip_path) as archive:
            payloads = {
                info.filename: archive.read(info)
                for info in archive.infolist()
                if not info.is_dir()
            }
    except (OSError, EOFError, RuntimeError, zipfile.BadZipFile, zipfile.LargeZipFile):
        return []
    documents = {}
    problems = []
    for name in ZIP_DOCUMENT_ENTRIES:
        if name not in payloads:
            continue
        try:
            documents[name] = json.loads(payloads[name].decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            problems.append(f"zip_entry_invalid_json:{name}")
    # Only a field the document actually declares can contradict a pin, so an
    # unknown writer shape is never failed for a field it never carried.
    declared = {
        "manifest.json": (
            ("format", build_pins.get("archive_format")),
            ("timeline", target.get("timeline")),
        ),
        "timeline.json": (
            ("timeline", target.get("timeline")),
            ("fps", comparisons.get("fps")),
        ),
    }
    pinned_descriptor = pins.get("descriptor")
    for name in ZIP_DOCUMENT_ENTRIES:
        document = documents.get(name)
        if document is None:
            continue
        if not isinstance(document, dict):
            problems.append(f"zip_entry_content_mismatch:{name}")
            continue
        for field, pin in declared[name]:
            seen = document.get(field)
            if seen is not None and pin is not None and seen != pin:
                problems.append(f"zip_entry_content_mismatch:{name}")
        for descriptor in _document_descriptors(document):
            if pinned_descriptor is not None and descriptor != pinned_descriptor:
                problems.append(f"zip_descriptor_not_pinned:{descriptor}")
    return list(dict.fromkeys(problems))


def declared_zip_path(receipt):
    """The archive a receipt says it read, or ``None`` (R324.1)."""
    portability = receipt.get("portability") if isinstance(receipt, dict) else None
    declared = portability.get("zip") if isinstance(portability, dict) else None
    return declared if isinstance(declared, str) and declared else None


def _export_problems(recorded, element) -> list[str]:
    """A project_* pack export must be refused (capabilities.md:440)."""
    if not isinstance(recorded, dict):
        return ["missing_portability:project_pack_export"]
    if element is None:
        return []
    if recorded.get("element") != element:
        return [f"project_pack_export_wrong_element:{recorded.get('element')}"]
    if not recorded.get("refused"):
        return [f"project_pack_export_not_refused:{element}"]
    return []


def _descriptor_problems(recorded) -> list[str]:
    """A missing or mismatched descriptor must be refused before import."""
    if not isinstance(recorded, dict):
        return ["missing_portability:descriptor"]
    state = recorded.get("state")
    if state in ("missing", "mismatched") and recorded.get("imported"):
        return [f"descriptor_accepted_without_match:{state}"]
    if state == "matched" and not recorded.get("imported"):
        return ["descriptor_matched_not_imported"]
    return []


def _binding_problems(recorded, declared) -> list[str]:
    """A carried copy must declare its binding; the held binding is rejected."""
    if not isinstance(recorded, dict):
        return ["missing_portability:binding"]
    if declared is not None and recorded.get("declared") != declared:
        return ["copy_without_declared_binding"]
    return []


def check_portability(recorded, pinned, zip_path=None) -> list[str]:
    """The portability rules capabilities.md:440 routes to PG-5 (R1.8).

    Publication-media membership, the project_* pack export refusal, ZIP
    entry names and declared remaps, descriptor refusal before import, the
    held binding as an explicit rejection case, and the admission and
    execution counts on open. Every expected value is read from the pinned
    manifest and every observed value from the joined receipt, so a control
    that changes the receipt changes the verdict and no value is a literal.
    When ``zip_path`` names a real archive, the pinned entry names are
    checked against that archive and its embedded digests (R324.1), so a
    receipt cannot pass by listing entries the archive does not hold.
    """
    if not isinstance(pinned, dict):
        return ["missing_pinned_portability"]
    if not isinstance(recorded, dict):
        return ["missing_portability"]
    problems = _membership_problems(
        recorded.get("publication_media"),
        pinned.get("publication_media"),
        "publication_media",
        "publication_media_missing",
        "publication_media_extra",
    )
    zip_problems = _membership_problems(
        recorded.get("zip_entries"),
        pinned.get("zip_entries"),
        "zip_entries",
        "zip_entry_missing",
        "zip_entry_extra",
    )
    if zip_path:
        zip_problems += check_zip_entries(zip_path, pinned.get("zip_entries"))
    problems += list(dict.fromkeys(zip_problems))
    problems += _remap_problems(recorded.get("remaps"), pinned.get("remaps"))
    problems += _export_problems(
        recorded.get("project_pack_export"), pinned.get("project_pack_element")
    )
    problems += _descriptor_problems(recorded.get("descriptor"))
    problems += _binding_problems(recorded.get("binding"), pinned.get("declared_binding"))
    for field, code in (
        ("admissions_on_open", "admission_on_open"),
        ("executions_on_open", "execution_on_open"),
    ):
        seen = recorded.get(field)
        if seen != pinned.get(field):
            problems.append(f"{code}:{seen}")
    return problems


def compare_join(receipt, manifest, zip_path=None) -> dict:
    """Compare one joined receipt against the pinned manifest.

    ``zip_path`` names the real archive the receipt was read from; when it
    is omitted, a receipt that declares one (``portability.zip``) supplies
    its own, and the pinned entry names are then verified against the
    archive rather than trusted from the receipt's list.
    """
    report = {
        "build": [],
        "target": [],
        "transcripts": [],
        "comparisons": [],
        "portability": [],
        "copy": [],
        "pinned": [],
    }
    if not isinstance(receipt, dict):
        return {"ok": False, "problems": ["malformed_receipt"], **report}
    problems = []
    if receipt.get("schema") != JOIN_RECEIPT_SCHEMA:
        problems.append("unknown_receipt_schema")
    if not isinstance(manifest, dict):
        manifest = {}
        problems.append("missing_manifest")
    report["build"] = check_build(receipt.get("build"), manifest.get("build"))
    report["target"] = check_target(receipt.get("target"), manifest.get("target"))
    report["transcripts"] = check_transcripts(receipt, manifest)
    report["comparisons"] = check_comparisons(receipt, manifest)
    archive = zip_path if zip_path is not None else declared_zip_path(receipt)
    report["portability"] = check_portability(
        receipt.get("portability"), manifest.get("portability"), archive
    )
    if archive:
        report["portability"] += check_zip_documents(archive, manifest)
    report["copy"] = check_status(receipt.get("saved_identity"), receipt.get("copy"))
    report["pinned"] = check_pinned_identity(receipt, manifest)
    sections = ("build", "target", "transcripts", "comparisons", "portability", "copy", "pinned")
    for section in sections:
        problems.extend(report[section])
    return {"ok": not problems, "problems": problems, **report}



RECIPE = {
    "width": 16,
    "height": 12,
    "fps": 10,
    "frame_count": 6,
    "active_frames": [1, 2, 3, 4],
    "plate_step": 8,
    "square": {"x": 4, "y": 3, "width": 4, "height": 4},
}

TINT_A = [0, 0, 255, 128]
TINT_B = [255, 64, 0, 128]
TINT_REMOTION = [58, 123, 213, 128]


def _identity(renderer, clip, revision, params, inputs):
    return {
        "contract": "astrid.clip-copy.v1",
        "timeline": "pg4-timeline",
        "revision": revision,
        "clip": clip,
        "renderer": renderer,
        "snapshot": snapshot_digest(params, inputs, PROFILE_NAME),
        "checked_sources": ["pg4-plate", "synthetic-fonts"],
    }


def _timing(command, cache_state, cache_hits):
    return {
        "command": command,
        "host": "synthetic sample host (measured at TF-3)",
        "versions": {
            "producer": "synthetic sample, no producer ran",
            "python": "host-resolved at TF-3",
            "ffmpeg": "host-resolved at TF-3",
        },
        "cache_state": cache_state,
        "elapsed_s": 1.25,
        "cpu_s": 1.0,
        "setup_s": 0.4,
        "machine_wait_s": 0.0,
        "peak_rss_bytes": 16777216,
        "scratch_high_water_bytes": 8192,
        "retained_bytes": RECIPE["frame_count"] * RECIPE["width"] * RECIPE["height"] * 4,
        "cache_hits": cache_hits,
        "retries": 0,
    }


def _good_case(case_id, renderer, clip, revision, params, inputs, tint, command, cache_state, cache_hits):
    frames = render_expected(RECIPE, tint)
    records = [frame_record(data) for data in frames]
    identity = _identity(renderer, clip, revision, params, inputs)
    return {
        "id": case_id,
        "variant": renderer,
        "tint": tint,
        "schema": SAMPLE_SCHEMA,
        "profile": {
            "format": PROFILE_FORMAT,
            "conversion": "none",
            "tolerance": 0,
            "width": RECIPE["width"],
            "height": RECIPE["height"],
            "fps": RECIPE["fps"],
            "name": PROFILE_NAME,
        },
        "active_frames": list(RECIPE["active_frames"]),
        "expected": {"fps": RECIPE["fps"], "frames": records},
        "actual": {"fps": RECIPE["fps"], "frames": [dict(record) for record in records]},
        "saved_identity": identity,
        "copy": {"status": "current", "identity": dict(identity)},
        "timing": _timing(command, cache_state, cache_hits),
    }


def build_fixture() -> dict:
    """Build the committed synthetic fixture (samples.json)."""
    cases = [
        _good_case(
            "managed-file", "managed-file", "pg4-managed-clip", "rev-A", {},
            {"plate": "pg4-plate"}, TINT_A,
            "synthetic managed playback (no producer)", "cold", 0,
        ),
        _good_case(
            "py-fixture-rgba", "py-fixture-rgba", "pg4-py-fixture-clip", "rev-A",
            {"size": 20, "color": TINT_A}, {"plate": "pg4-plate"}, TINT_A,
            "synthetic py_fixture test-fixture RGBA render (no producer ran)", "cold", 0,
        ),
        _good_case(
            "remotion-js", "remotion-js", "pg4-remotion-clip", "rev-A",
            {"schemaVersion": 1, "initialColor": "#3A7BD5",
             "events": [{"frame": 1, "color": "#3A7BD5"}]},
            {"plate": "pg4-plate"}, TINT_REMOTION,
            "synthetic Remotion render (no producer ran)", "warm", 3,
        ),
        _good_case(
            "py-fixture-rgba-B", "py-fixture-rgba", "pg4-py-fixture-clip", "rev-B",
            {"size": 20, "color": TINT_B}, {"plate": "pg4-plate"}, TINT_B,
            "synthetic py_fixture test-fixture RGBA render B (no producer ran)", "warm", 1,
        ),
    ]
    return {
        "schema": FIXTURE_SCHEMA,
        "purpose": (
            "Synthetic PG-4 samples pinned by local.md. No product code ran; "
            "test_local.py re-derives every frame and checks the record."
        ),
        "recipe": RECIPE,
        "cases": cases,
    }


def fixture_problems(fixture: dict) -> list[str]:
    """Return every way a fixture disagrees with its recipe or its rules."""
    problems: list[str] = []
    if not isinstance(fixture, dict):
        return ["malformed_fixture"]
    if fixture.get("schema") != FIXTURE_SCHEMA:
        problems.append("unknown_fixture_schema")
    recipe = fixture.get("recipe")
    if not isinstance(recipe, dict):
        return problems + ["missing_recipe"]
    cases = fixture.get("cases")
    if not isinstance(cases, list) or not cases:
        return problems + ["missing_cases"]
    for case in cases:
        case_id = case.get("id", "?") if isinstance(case, dict) else "?"
        if not isinstance(case, dict):
            problems.append(f"fixture_case_malformed:{case_id}")
            continue
        expected_hex = [data.hex() for data in render_expected(recipe, case.get("tint"))]
        stored = case.get("expected", {}).get("frames") if isinstance(case.get("expected"), dict) else None
        stored_hex = [r.get("rgba_hex") for r in stored] if isinstance(stored, list) else []
        if stored_hex != expected_hex:
            problems.append(f"fixture_expected_mismatch:{case_id}")
        for code in compare_sample(case)["problems"]:
            problems.append(f"fixture_case_not_good:{case_id}:{code}")
    return problems


JOIN_PG4_CASES = ["managed-file", "py-fixture-rgba", "remotion-js", "py-fixture-rgba-B"]

# The SWN-7 fixed request samples (evidence/audio.md, remotion-mix.md):
# frames 71, 72 and 131 carry the picture; journey step 2 requires black
# picture throughout 132-143, so the manifest pins every one of them and a
# joined receipt that drops any of them fails (R1.16).
JOIN_BLACK_FRAMES = range(132, 144)
JOIN_FRAMES = {
    "71": [95, 95, 95],
    "72": [24, 24, 24],
    "131": [83, 83, 83],
    **{str(frame): [0, 0, 0] for frame in JOIN_BLACK_FRAMES},
}


# The ARC-6 timeline archive the product writer emits. fields.md:230 names
# `export_timeline`'s real entries: bare `manifest.json`, `timeline.json`,
# `media/<sha256>` and `transcripts/<sha256>.<source_id>.json`, with no
# `astrid.timeline/` prefix. A `media/<hex>` entry holds the bytes its name
# declares; a `transcripts/<hex>.<source_id>.json` entry is named after the
# media it transcribes (`timeline_export.py:353-359`), so its name is the
# plate's digest and its body declares that `media_id` — never its own
# bytes' digest. The pin is the archive, not a filename convention (R324.1).
ZIP_MANIFEST_BYTES = (
    b'{"format": "astrid.timeline/1", "timeline": "pg5-joined-timeline", '
    b'"elements": ['
    b'{"id": "pg5-graphic-a", "descriptor": "pg5-element-descriptor/v1"}, '
    b'{"id": "pg5-graphic-b", "descriptor": "pg5-element-descriptor/v1"}]}\n'
)
ZIP_TIMELINE_BYTES = b'{"timeline": "pg5-joined-timeline", "fps": 24}\n'
ZIP_PLATE_BYTES = b"pg5-plate media bytes\n"
ZIP_TRANSCRIPT_BYTES = (
    b'{"media_id": "sha256:'
    + hashlib.sha256(ZIP_PLATE_BYTES).hexdigest().encode("utf-8")
    + b'", "source_id": "pg5-transcript-main"}\n'
)


def zip_sha256(data: bytes) -> str:
    """The digest a writer entry name embeds for ``data``."""
    return hashlib.sha256(data).hexdigest()


# Entry name -> the bytes that entry holds, in the writer's order.
ZIP_ENTRY_PAYLOADS = {
    "manifest.json": ZIP_MANIFEST_BYTES,
    "timeline.json": ZIP_TIMELINE_BYTES,
    f"media/{zip_sha256(ZIP_PLATE_BYTES)}": ZIP_PLATE_BYTES,
    f"transcripts/{zip_sha256(ZIP_PLATE_BYTES)}.pg5-transcript-main.json": ZIP_TRANSCRIPT_BYTES,
}
ZIP_ENTRY_NAMES = list(ZIP_ENTRY_PAYLOADS)


# The landed receipts the manifest pins, read from their records rather than
# invented here: SWN-7 (1f30c185) fixed the request samples, ARC-6 (7ae3c7fd)
# the ZIP entry names and declared remaps, PG-4 (3503c16a) the case matrix,
# and the managed-copy binding is the PG-3 held binding (capabilities.md,
# Missing paths). The manifest pins these values and the joined receipt must
# reproduce them; neither is a literal in the checker.
def _landed_receipts() -> dict:
    return {
        "build": {
            "dev": "3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3",
            "agent": "e8b95bf337bc881d81394a96f32500a30a5999af",
            "app": "8847fa8acb1d92bcc893fbc35f2dcc37e6a31cec",
            "runtime": "889a4159bb84699a6be51a7e886291446d3bb938",
            "archive_format": "astrid.timeline/1",
            "rendering_pack": "1.0.0",
            "remotion_npm": "4.0.509",
            "timeline_composition_tgz": "0.0.19",
        },
        "target": {
            "project": "cafe-twice",
            "timeline": "pg5-joined-timeline",
            "graphic_ids": ["pg5-graphic-a", "pg5-graphic-b"],
        },
        "transcripts": {
            "declared": ["pg5-transcript-main"],
            "excluded": ["pg5-draft-transcript"],
        },
        "swn7": {
            "frames": {frame: list(pixel) for frame, pixel in JOIN_FRAMES.items()},
            "score_samples_per_channel": 288000,
            "fps": 24,
        },
        "arc6": {
            "zip_entries": list(ZIP_ENTRY_NAMES),
            "remaps": [
                {"from": "pg5-graphic-a", "to": "pg5-graphic-a"},
                {"from": "pg5-graphic-b", "to": "pg5-graphic-b"},
            ],
        },
        "pg4": {"cases": list(JOIN_PG4_CASES)},
        "binding": COPY_CONTRACT,
        "descriptor": "pg5-element-descriptor/v1",
        "project_pack": "project_stage",
        "publication_media": ["pg5-plate", "pg5-shot-text-binding"],
    }


def _portability_pins() -> dict:
    """The portability rules the joined receipt must satisfy (capabilities.md:440)."""
    landed = _landed_receipts()
    return {
        "publication_media": list(landed["publication_media"]),
        "zip_entries": list(landed["arc6"]["zip_entries"]),
        "remaps": [dict(remap) for remap in landed["arc6"]["remaps"]],
        "project_pack_element": landed["project_pack"],
        "descriptor": landed["descriptor"],
        "declared_binding": landed["binding"],
        "admissions_on_open": 0,
        "executions_on_open": 0,
    }


def _portability_observed() -> dict:
    """What the joined replay observed, read from the same landed receipts."""
    landed = _landed_receipts()
    return {
        "publication_media": list(landed["publication_media"]),
        "zip_entries": list(landed["arc6"]["zip_entries"]),
        "remaps": [dict(remap) for remap in landed["arc6"]["remaps"]],
        "project_pack_export": {
            "element": landed["project_pack"],
            "refused": True,
            "reason": "custom effects can't travel yet",
        },
        "descriptor": {"id": landed["descriptor"], "state": "matched", "imported": True},
        "binding": {"declared": landed["binding"], "copy": "pg5-graphic-b"},
        "admissions_on_open": 0,
        "executions_on_open": 0,
    }


def _join_identity():
    return {
        "contract": "astrid.clip-copy.v1",
        "timeline": "pg5-joined-timeline",
        "revision": "rev-B",
        "clip": "pg5-graphic-b",
        "renderer": "py-fixture-rgba",
        "snapshot": snapshot_digest(
            {"size": 20, "color": TINT_B}, {"plate": "pg5-plate"}, PROFILE_NAME
        ),
        "checked_sources": ["pg5-plate", "pg5-transcript-main"],
    }


def build_join_manifest() -> dict:
    """The pinned Plan 138 manifest the joined replay must run against.

    Every pin is read from the landed receipts, not written as a literal.
    """
    landed = _landed_receipts()
    return {
        "copy": dict(_join_identity()),
        "schema": JOIN_MANIFEST_SCHEMA,
        "note": (
            "Plan-tip pins, not the frozen Release 18 candidate: agent/app pins are "
            "release/18/plan-138, runtime is release/18/main (no Runtime plan-138 "
            "branch exists), dev is this plan branch's PG-4 tip."
        ),
        "build": dict(landed["build"]),
        "target": {
            "project": landed["target"]["project"],
            "timeline": landed["target"]["timeline"],
            "graphic_ids": list(landed["target"]["graphic_ids"]),
        },
        "transcripts": {
            "declared": list(landed["transcripts"]["declared"]),
            "excluded": list(landed["transcripts"]["excluded"]),
        },
        "comparisons": {
            "pg4_cases": list(landed["pg4"]["cases"]),
            "frames": {frame: list(pixel) for frame, pixel in landed["swn7"]["frames"].items()},
            "score_samples_per_channel": landed["swn7"]["score_samples_per_channel"],
            "fps": landed["swn7"]["fps"],
        },
        "portability": _portability_pins(),
        "receipts": {
            "swn7": "1f30c185ad84495d93b16b9ff82f10fdc69481b5",
            "swn10a": "3ae9ba471ce87e7a7782beffb805a838a78c809e",
            "arc6": "7ae3c7fdef16e64b14756defcb6ffc1ecfa8d25a",
            "pg4": "3503c16af0bbdfe029a8b8d5fe0c3494a6f47fc3",
        },
        "provenance": [dict(record) for record in JOIN_PROVENANCE],
    }


def _join_receipt() -> dict:
    """The observed joined replay, read from the landed receipts.

    The receipt is not copied from the manifest: both read the landed
    records, and every negative control changes the receipt alone.
    """
    landed = _landed_receipts()
    identity = _join_identity()
    return {
        "id": "joined-replay",
        "schema": JOIN_RECEIPT_SCHEMA,
        "build": dict(landed["build"]),
        "target": {
            "project": landed["target"]["project"],
            "timeline": landed["target"]["timeline"],
            "graphic_ids": list(landed["target"]["graphic_ids"]),
        },
        "transcripts": {
            "present": list(landed["transcripts"]["declared"]),
            "opaque": list(landed["transcripts"]["excluded"]),
        },
        "comparisons": {
            "pg4_cases": list(landed["pg4"]["cases"]),
            "frames": {frame: list(pixel) for frame, pixel in landed["swn7"]["frames"].items()},
            "score_samples_per_channel": landed["swn7"]["score_samples_per_channel"],
            "fps": landed["swn7"]["fps"],
        },
        "portability": _portability_observed(),
        "saved_identity": dict(identity),
        "copy": {"status": "current", "identity": dict(identity)},
    }


def _mutated(receipt: dict, mutate) -> dict:
    mutated = json.loads(json.dumps(receipt))
    mutate(mutated)
    return mutated


def _swapped_target(receipt: dict) -> None:
    receipt["target"]["project"] = "some-other-film"


def _stale_copy(receipt: dict) -> None:
    older = dict(receipt["copy"]["identity"])
    older["revision"] = "rev-A"
    older["snapshot"] = snapshot_digest(
        {"size": 20, "color": TINT_A}, {"plate": "pg5-plate"}, PROFILE_NAME
    )
    receipt["copy"] = {"status": "current", "identity": older}


def _extra_transcript(receipt: dict) -> None:
    receipt["transcripts"]["present"].append("pg5-extra-transcript")


def _excluded_draft(receipt: dict) -> None:
    receipt["transcripts"]["present"].append("pg5-draft-transcript")


def _opaque_lookalike(receipt: dict) -> None:
    receipt["transcripts"]["present"].append("pg5-opaque-lookalike")
    receipt["transcripts"]["opaque"].append("pg5-opaque-lookalike")


def _mismatched_build(receipt: dict) -> None:
    receipt["build"]["rendering_pack"] = "0.9.0"


def _null_identity(receipt: dict) -> None:
    nulls = {field: None for field in IDENTITY_FIELDS}
    receipt["saved_identity"] = dict(nulls)
    receipt["copy"] = {"status": "current", "identity": dict(nulls)}


def _unpinned_identity(receipt: dict) -> None:
    identity = dict(receipt["copy"]["identity"])
    identity["revision"] = "rev-C"
    receipt["saved_identity"] = dict(identity)
    receipt["copy"] = {"status": "current", "identity": identity}


def _admission_on_open(receipt: dict) -> None:
    receipt["portability"]["admissions_on_open"] = 1


def _execution_on_open(receipt: dict) -> None:
    receipt["portability"]["executions_on_open"] = 1


def _descriptor_missing_accepted(receipt: dict) -> None:
    receipt["portability"]["descriptor"]["state"] = "missing"


def _descriptor_mismatched_accepted(receipt: dict) -> None:
    receipt["portability"]["descriptor"]["state"] = "mismatched"


def _project_pack_export_not_refused(receipt: dict) -> None:
    export = receipt["portability"]["project_pack_export"]
    export["refused"] = False
    export["reason"] = None


def _copy_without_declared_binding(receipt: dict) -> None:
    receipt["portability"]["binding"]["declared"] = None


JOIN_NEGATIVE_CONTROLS = [
    ("swapped-target", "target_swapped:project", _swapped_target),
    ("stale-copy", "stale_presented_as_current", _stale_copy),
    ("extra-transcript", "extra_transcript:pg5-extra-transcript", _extra_transcript),
    ("excluded-draft", "excluded_transcript_present:pg5-draft-transcript", _excluded_draft),
    ("opaque-lookalike", "opaque_lookalike_counted:pg5-opaque-lookalike", _opaque_lookalike),
    ("mismatched-build", "build_mismatch:rendering_pack", _mismatched_build),
    ("null-identity", "identity_null:contract", _null_identity),
    ("unpinned-identity", "identity_not_pinned:revision", _unpinned_identity),
    ("admission-on-open", "admission_on_open:1", _admission_on_open),
    ("execution-on-open", "execution_on_open:1", _execution_on_open),
    (
        "descriptor-missing-accepted",
        "descriptor_accepted_without_match:missing",
        _descriptor_missing_accepted,
    ),
    (
        "descriptor-mismatched-accepted",
        "descriptor_accepted_without_match:mismatched",
        _descriptor_mismatched_accepted,
    ),
    (
        "project-pack-export-not-refused",
        "project_pack_export_not_refused:project_stage",
        _project_pack_export_not_refused,
    ),
    ("copy-without-declared-binding", "copy_without_declared_binding", _copy_without_declared_binding),
]


def build_join_fixture() -> dict:
    """Build the committed joined-replay fixture (join.json)."""
    manifest = build_join_manifest()
    receipt = _join_receipt()
    return {
        "schema": JOIN_FIXTURE_SCHEMA,
        "purpose": (
            "Synthetic PG-5 joined receipt pinned by join.md. No product command "
            "ran; test_local.py re-derives the landed receipts, the manifest, the "
            "good receipt and every negative control."
        ),
        "landed": _landed_receipts(),
        "manifest": manifest,
        "receipt": receipt,
        "negative_controls": [
            {"id": case_id, "rule": rule, "receipt": _mutated(receipt, mutate)}
            for case_id, rule, mutate in JOIN_NEGATIVE_CONTROLS
        ],
    }


def is_placeholder_pin(pin) -> bool:
    """Whether a 40-hex pin is a placeholder rather than a commit (R1.21).

    ``PIN_RE`` accepts ``ffff…`` and ``0000…`` as pins, but no run derives
    them: they are what a manifest still carries where a joined build has not
    been filled in, so a checker that treats them as pins grades a build that
    never existed.
    """
    return isinstance(pin, str) and bool(PIN_RE.fullmatch(pin)) and len(set(pin)) == 1


def check_join_provenance(manifest) -> list[str]:
    """R1.7: every pinned receipt must name the commit that joined it.

    A receipt pinned by length alone proves nothing, so an oracle built on it
    can accept a build that never joined it. Each receipt in ``receipts``
    must be a full lowercase commit sha and carry a ``provenance`` record
    naming the repository commit that contains it, and that record's
    ``ancestor`` must hold. A pin that is not a sha reports
    ``invalid_pinned_receipt:<name>`` (``invalid_build_pin:<repo>`` for a
    build pin), and a receipt whose pinned build lacks it reports
    ``unjoined_build:<repo>:<name>``.

    R1.21: a 40-hex placeholder is not a pin either, so a manifest carrying
    one reports ``placeholder_build_pin:<repo>`` for a build pin,
    ``placeholder_receipt_pin:<name>`` for a receipt pin and
    ``placeholder_provenance_build:<name>`` for a record's build. Nothing
    here ties a record's ``build`` to the manifest's ``build[repo]`` pin:
    that pin names a commit in a real repository, so it is re-derived by
    ``verify_join_provenance`` and never trusted from the file alone.
    """
    problems: list[str] = []
    receipts = manifest.get("receipts")
    if not isinstance(receipts, dict) or not receipts:
        return ["missing_pinned_receipts"]
    build = manifest.get("build")
    if not isinstance(build, dict):
        build = {}
    for name, commit in sorted(receipts.items()):
        if not isinstance(commit, str) or not PIN_RE.fullmatch(commit):
            problems.append(f"invalid_pinned_receipt:{name}")
        elif is_placeholder_pin(commit):
            problems.append(f"placeholder_receipt_pin:{name}")
    for field in JOIN_COMMIT_BUILD_FIELDS:
        commit = build.get(field)
        if not isinstance(commit, str) or not PIN_RE.fullmatch(commit):
            problems.append(f"invalid_build_pin:{field}")
        elif is_placeholder_pin(commit):
            problems.append(f"placeholder_build_pin:{field}")
    records = manifest.get("provenance")
    if not isinstance(records, list) or not records:
        return problems + ["missing_join_provenance"]
    covered = set()
    for record in records:
        if not isinstance(record, dict):
            problems.append("malformed_provenance_record")
            continue
        name = record.get("receipt")
        repo = record.get("repo")
        joined = record.get("build")
        covered.add(name)
        if name not in receipts:
            problems.append(f"unknown_receipt_pin:{name}")
        if repo not in build:
            problems.append(f"unknown_build_repo:{repo}")
        if not isinstance(joined, str) or not PIN_RE.fullmatch(joined):
            problems.append(f"invalid_build_pin:{repo}")
        elif is_placeholder_pin(joined):
            problems.append(f"placeholder_provenance_build:{name}")
        if record.get("ancestor") is not True:
            problems.append(f"unjoined_build:{repo}:{name}")
    for name in sorted(receipts):
        if name not in covered:
            problems.append(f"unjoined_receipt:{name}")
    return problems


def _git(checkout, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(checkout), *args], capture_output=True, text=True
    )


def _resolves(checkout, commit) -> bool:
    """Whether ``commit`` names a commit the checkout actually holds."""
    if not isinstance(commit, str) or not commit:
        return False
    return _git(checkout, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}").returncode == 0


def _contains(checkout, commit, joined) -> bool:
    """Whether ``joined`` contains ``commit`` (``commit`` an ancestor-or-equal)."""
    if not isinstance(commit, str) or not commit or not isinstance(joined, str) or not joined:
        return False
    return _git(checkout, "merge-base", "--is-ancestor", commit, joined).returncode == 0


def verify_join_provenance(repo_dir, manifest=None) -> list[str]:
    """Re-derive every provenance record from the real repositories (R1.7).

    ``repo_dir`` holds one checkout per repository name (``astrid-dev``,
    ``astrid-agent``, ``astrid-app``, ``astrid-runtime``). A receipt that its
    recorded commit does not contain reports ``unjoined_build:<repo>:<name>``
    and a missing checkout reports ``missing_repository:<repo>``.

    R1.21/R1.22: the frozen manifest is re-derived here too, and a
    caller-supplied one is additionally tied to its own pins along the honest
    chain ``receipt ⊂ joining commit ⊂ frozen build`` — the build the manifest
    pins for a record's repository must be a commit the checkout holds
    (``unresolved_build_pin:<repo>``, which is what a ``ffff…`` placeholder
    reports) and one that contains the record's ``build``
    (``provenance_build_mismatch:<repo>:<name>``). R1.21 asked this the other
    way round — whether the pin sat inside the joining commit — which fails
    every honest frozen run and passes one whose pin is an ancestor of the
    join. The built-in plan-tip manifest is this record's own evidence and
    keeps the R1.7 checks alone.
    """
    frozen = manifest is not None
    manifest = build_join_manifest() if manifest is None else manifest
    problems: list[str] = []
    for record in manifest.get("provenance", []):
        name = record.get("receipt")
        repo = record.get("repo")
        joined = record.get("build")
        commit = manifest.get("receipts", {}).get(name, "")
        pinned = manifest.get("build", {}).get(repo)
        checkout = Path(repo_dir) / f"astrid-{repo}"
        if not checkout.exists():
            problems.append(f"missing_repository:{repo}")
            continue
        if not _contains(checkout, commit, joined):
            problems.append(f"unjoined_build:{repo}:{name}")
        elif frozen and not _resolves(checkout, pinned):
            problems.append(f"unresolved_build_pin:{repo}")
        elif frozen and not _contains(checkout, joined, pinned):
            problems.append(f"provenance_build_mismatch:{repo}:{name}")
        elif record.get("ancestor") is not True:
            problems.append(f"stale_ancestry_record:{name}")
    return problems


def join_fixture_problems(fixture: dict) -> list[str]:
    """Return every way a joined-replay fixture disagrees with its rules."""
    problems: list[str] = []
    if not isinstance(fixture, dict):
        return ["malformed_join_fixture"]
    if fixture.get("schema") != JOIN_FIXTURE_SCHEMA:
        problems.append("unknown_join_fixture_schema")
    if not isinstance(fixture.get("landed"), dict) or not fixture["landed"]:
        problems.append("missing_landed_receipts")
    manifest = fixture.get("manifest")
    receipt = fixture.get("receipt")
    if not isinstance(manifest, dict):
        return problems + ["missing_manifest"]
    if manifest.get("schema") != JOIN_MANIFEST_SCHEMA:
        problems.append("unknown_manifest_schema")
    if not isinstance(receipt, dict):
        return problems + ["missing_receipt"]
    problems.extend(check_join_provenance(manifest))
    zip_path = fixture.get("zip")
    if zip_path is not None and not isinstance(zip_path, str):
        problems.append("malformed_fixture_zip")
        zip_path = None
    for problem in compare_join(receipt, manifest, zip_path)["problems"]:
        problems.append(f"join_receipt_not_good:{problem}")
    controls = fixture.get("negative_controls")
    if not isinstance(controls, list) or not controls:
        return problems + ["missing_negative_controls"]
    for control in controls:
        case_id = control.get("id", "?") if isinstance(control, dict) else "?"
        if not isinstance(control, dict):
            problems.append(f"negative_control_malformed:{case_id}")
            continue
        got = compare_join(control.get("receipt"), manifest, zip_path)["problems"]
        if control.get("rule") not in got:
            problems.append(f"negative_control_not_detected:{case_id}:{control.get('rule')}")
    return problems



# R1.22: the two producers TF-4 needs. `build_pinned_manifest` turns the Lead's
# frozen SHA tuple into a `pg5.pinned-manifest/v1`; `build_joined_receipt` turns
# a real export ZIP plus the render and import artifacts into a
# `pg5.joined-receipt/v1` that `compare_join` accepts against it. Both are
# reachable through the CLI (`--emit-pinned-manifest`, `--emit-receipt`), so the
# frozen comparator has a real receipt and manifest to grade.
JOIN_MANIFEST_SECTIONS = ("target", "comparisons", "transcripts", "portability", "copy")


def build_pinned_manifest(frozen) -> dict:
    """Build `pg5.pinned-manifest/v1` from the Lead's frozen SHA tuple.

    ``frozen`` carries the Lead's frozen pins: the four build commits
    (``dev``, ``agent``, ``app``, ``runtime``), either at the top level or
    under a ``build`` mapping, plus any frozen ``target``, ``comparisons``,
    ``transcripts``, ``portability`` or ``copy`` values. A pin the tuple does
    not name keeps the landed plan-tip value, so a manifest built from the bare
    four-commit tuple is still whole and gradeable and its joined-receipt and
    provenance records are the ones the records landed.

    ``frozen["receipts"]`` (a mapping merged over the landed receipt pins) and
    ``frozen["provenance"]`` (a list that replaces the built-in records) let the
    operator name the real main-reachable pins a frozen run needs: the built-in
    dev records name plan-branch commits the frozen ``main`` pin does not
    contain, so a frozen manifest supplies its own or the ancestry check fails
    closed rather than passing without one.
    """
    manifest = build_join_manifest()
    frozen = frozen if isinstance(frozen, dict) else {}
    pins = frozen.get("build")
    if not isinstance(pins, dict):
        pins = {
            field: frozen[field]
            for field in JOIN_COMMIT_BUILD_FIELDS
            if field in frozen
        }
    build = dict(manifest["build"])
    build.update(pins)
    manifest["build"] = build
    for section in JOIN_MANIFEST_SECTIONS:
        override = frozen.get(section)
        if isinstance(override, dict):
            merged = dict(manifest[section])
            merged.update(override)
            manifest[section] = merged
    receipts = frozen.get("receipts")
    if isinstance(receipts, dict):
        merged_receipts = dict(manifest["receipts"])
        merged_receipts.update(receipts)
        manifest["receipts"] = merged_receipts
    provenance = frozen.get("provenance")
    if isinstance(provenance, list):
        manifest["provenance"] = [dict(record) for record in provenance]
    return manifest


def _zip_entry_names(zip_path) -> list[str]:
    """The file entry names a real archive holds, in its own order."""
    with zipfile.ZipFile(zip_path) as archive:
        return [info.filename for info in archive.infolist() if not info.is_dir()]


def _zip_document(zip_path, name):
    """The parsed writer document ``name`` inside a real archive, else None."""
    try:
        with zipfile.ZipFile(zip_path) as archive:
            payload = archive.read(name)
    except (KeyError, OSError, EOFError, RuntimeError, zipfile.BadZipFile, zipfile.LargeZipFile):
        return None
    try:
        return json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None


def build_joined_receipt(export_zip, render_outputs, import_outputs) -> dict:
    """Build `pg5.joined-receipt/v1` from a real export ZIP and the artifacts.

    The archive is read, not trusted: its file entries become the receipt's
    ``portability.zip_entries`` and its name is recorded as ``portability.zip``,
    so ``compare_join`` checks the receipt against the bytes the writer
    produced rather than a list the receipt asserts. ``render_outputs`` carries
    the render-side sections (``build``, ``target``, ``comparisons``,
    ``saved_identity``, ``copy``), ``import_outputs`` the import-side ones
    (``transcripts`` and the portability observations apart from the archive
    itself), and the archive's own ``manifest.json`` supplies the
    ``archive_format`` build pin when it declares one.
    """
    path = Path(export_zip)
    render = render_outputs if isinstance(render_outputs, dict) else {}
    imports = import_outputs if isinstance(import_outputs, dict) else {}
    build = dict(render.get("build") or {})
    document = _zip_document(path, "manifest.json")
    if isinstance(document, dict) and isinstance(document.get("format"), str):
        build["archive_format"] = document["format"]
    portability = dict(imports.get("portability") or {})
    portability["zip_entries"] = _zip_entry_names(path)
    portability["zip"] = str(path)
    return {
        "id": "joined-replay",
        "schema": JOIN_RECEIPT_SCHEMA,
        "build": build,
        "target": dict(render.get("target") or {}),
        "transcripts": dict(imports.get("transcripts") or {}),
        "comparisons": dict(render.get("comparisons") or {}),
        "portability": portability,
        "saved_identity": dict(render.get("saved_identity") or {}),
        "copy": dict(render.get("copy") or {}),
    }


def _dump(data) -> str:
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) == 2 and args[0] == "--emit-fixture":
        Path(args[1]).write_text(_dump(build_fixture()), encoding="utf-8")
        print(f"Wrote {args[1]}")
        return 0
    if len(args) == 2 and args[0] == "--emit-join":
        Path(args[1]).write_text(_dump(build_join_fixture()), encoding="utf-8")
        print(f"Wrote {args[1]}")
        return 0
    if args[:1] == ["--emit-pinned-manifest"]:
        rest = list(args[1:])
        out_path = None
        frozen_path = None
        while rest:
            item = rest.pop(0)
            if item == "--frozen" and rest:
                frozen_path = rest.pop(0)
            elif out_path is None and not item.startswith("-"):
                out_path = item
            else:
                out_path = None
                break
        if out_path is None or frozen_path is None:
            print(
                "usage: compare_local.py --emit-pinned-manifest OUT.json --frozen FROZEN.json",
                file=sys.stderr,
            )
            return 2
        frozen = json.loads(Path(frozen_path).read_text(encoding="utf-8"))
        Path(out_path).write_text(_dump(build_pinned_manifest(frozen)), encoding="utf-8")
        print(f"Wrote {out_path}")
        return 0
    if args[:1] == ["--emit-receipt"]:
        rest = list(args[1:])
        out_path = None
        zip_path = render_path = import_path = None
        while rest:
            item = rest.pop(0)
            if item == "--zip" and rest:
                zip_path = rest.pop(0)
            elif item == "--render" and rest:
                render_path = rest.pop(0)
            elif item == "--import" and rest:
                import_path = rest.pop(0)
            elif out_path is None and not item.startswith("-"):
                out_path = item
            else:
                out_path = None
                break
        if None in (out_path, zip_path, render_path, import_path):
            print(
                "usage: compare_local.py --emit-receipt OUT.json --zip ARCHIVE.zip "
                "--render RENDER.json --import IMPORT.json",
                file=sys.stderr,
            )
            return 2
        render = json.loads(Path(render_path).read_text(encoding="utf-8"))
        imports = json.loads(Path(import_path).read_text(encoding="utf-8"))
        try:
            receipt = build_joined_receipt(zip_path, render, imports)
        except (OSError, EOFError, RuntimeError, zipfile.BadZipFile, zipfile.LargeZipFile) as exc:
            print(f"ERROR --emit-receipt: {exc}", file=sys.stderr)
            return 2
        Path(out_path).write_text(_dump(receipt), encoding="utf-8")
        print(f"Wrote {out_path}")
        return 0
    if len(args) == 2 and args[0] == "--fixture":
        fixture = json.loads(Path(args[1]).read_text(encoding="utf-8"))
        problems = fixture_problems(fixture)
        if problems:
            for problem in problems:
                print(f"FAIL {problem}")
            return 1
        for case in fixture["cases"]:
            print(f"OK {case['id']}")
        return 0
    if args[:1] == ["--frozen-manifest"]:
        manifest_path = None
        receipt_path = None
        zip_path = None
        repo_dir = None
        rest = list(args[1:])
        while rest:
            item = rest.pop(0)
            if item == "--receipt" and rest:
                receipt_path = rest.pop(0)
            elif item == "--zip" and rest:
                zip_path = rest.pop(0)
            elif item == "--repo-dir" and rest:
                repo_dir = rest.pop(0)
            elif manifest_path is None and not item.startswith("-"):
                manifest_path = item
            else:
                manifest_path = None
                break
        if (
            manifest_path is None
            or receipt_path is None
            or zip_path is None
            or repo_dir is None
        ):
            print(
                "usage: compare_local.py --frozen-manifest MANIFEST.json "
                "--receipt RECEIPT.json --zip ARCHIVE.zip --repo-dir DIR",
                file=sys.stderr,
            )
            return 2
        # The frozen manifest is read and never rebuilt or rewritten, and the
        # caller's receipt and archive are the evidence: falling back to this
        # script's own built receipt (or skipping the archive) would grade pins
        # the caller never produced.
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        receipt = json.loads(Path(receipt_path).read_text(encoding="utf-8"))
        problems = check_join_provenance(manifest) + compare_join(
            receipt, manifest, zip_path
        )["problems"]
        # R1.21/R1.22: the frozen manifest's own ancestry is re-derived from
        # the repositories rather than trusted from its `ancestor: true`
        # records, and each record's build is tied to the manifest's
        # `build[repo]` pin along the chain `receipt ⊂ joining commit ⊂ frozen
        # build`. R1.22 makes `--repo-dir` mandatory: without the repositories
        # the frozen mode could print `OK` on a manifest no build ever ran.
        problems += verify_join_provenance(repo_dir, manifest)
        if problems:
            for problem in problems:
                print(f"FAIL {problem}")
            return 1
        print(f"OK {receipt.get('id', manifest_path)} against {manifest_path}")
        return 0
    if len(args) == 2 and args[0] == "--join":
        fixture = json.loads(Path(args[1]).read_text(encoding="utf-8"))
        problems = join_fixture_problems(fixture)
        if problems:
            for problem in problems:
                print(f"FAIL {problem}")
            return 1
        print(f"OK {fixture['receipt']['id']}")
        for control in fixture["negative_controls"]:
            print(f"OK rejected {control['id']} ({control['rule']})")
        return 0
    if args[:1] == ["--verify-join-provenance"]:
        if len(args) != 3 or args[1] != "--repo-dir":
            print(
                "usage: compare_local.py --verify-join-provenance --repo-dir DIR",
                file=sys.stderr,
            )
            return 2
        problems = verify_join_provenance(args[2])
        for record in build_join_manifest()["provenance"]:
            if problems:
                break
            print(
                f"OK {record['receipt']} joined by {record['repo']} "
                f"{record['build'][:8]} ({record['source']})"
            )
        for problem in problems:
            print(f"FAIL {problem}")
        return 1 if problems else 0
    if len(args) == 1 and not args[0].startswith("-"):
        sample = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        result = compare_sample(sample)
        label = sample.get("id", args[0]) if isinstance(sample, dict) else args[0]
        if result["ok"]:
            print(f"OK {label}")
            return 0
        for problem in result["problems"]:
            print(f"FAIL {problem}")
        return 1
    print(
        "usage: compare_local.py SAMPLE.json | --fixture FIXTURE.json | "
        "--emit-fixture PATH | --join JOIN.json | --emit-join PATH | "
        "--emit-receipt OUT.json --zip ARCHIVE.zip --render RENDER.json "
        "--import IMPORT.json | --emit-pinned-manifest OUT.json --frozen FROZEN.json | "
        "--frozen-manifest MANIFEST.json --receipt RECEIPT.json "
        "--zip ARCHIVE.zip --repo-dir DIR | "
        "--verify-join-provenance --repo-dir DIR",
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
