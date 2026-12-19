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

Exit status is 0 only when every compared sample passes.

The Python RGBA variant (case ids py-fixture-rgba, py-fixture-rgba-B) is
the py_fixture adapter test fixture (Agent
tests/packs/rendering/test_python_element_adapter.py): no installed Python
producer exists at the pinned shas (capabilities.md, Missing paths; Lead
RULING on astrid-dev#4341).
"""

import hashlib
import json
import sys
from pathlib import Path

SAMPLE_SCHEMA = "pg4.local-sample/v1"
FIXTURE_SCHEMA = "pg4.local-fixture/v1"
PROFILE_FORMAT = "rgba8"
PROFILE_NAME = "lossless-rgba-v1"

IDENTITY_FIELDS = [
    "contract",
    "timeline",
    "revision",
    "clip",
    "renderer",
    "snapshot",
    "checked_sources",
]
STATUSES = {"current", "stale", "unavailable"}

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

    The copy is final-ready only when its status is current and every
    identity field equals the saved revision. A late-finishing older
    revision therefore reports stale_presented_as_current when it is
    labelled current, and copy_stale when it is labelled stale.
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
        if field not in identity or identity.get(field) != saved_identity.get(field):
            mismatched.append(field)
            problems.append(f"identity_mismatch:{field}")
    if status == "current" and mismatched:
        problems.append("stale_presented_as_current")
    elif status == "stale":
        problems.append("copy_stale")
    elif status == "unavailable":
        problems.append("copy_unavailable")
    elif status == "current" and not mismatched:
        pass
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


def _dump(data) -> str:
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) == 2 and args[0] == "--emit-fixture":
        Path(args[1]).write_text(_dump(build_fixture()), encoding="utf-8")
        print(f"Wrote {args[1]}")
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
        "usage: compare_local.py SAMPLE.json | --fixture FIXTURE.json | --emit-fixture PATH",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
