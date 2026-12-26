"""Pin PG-4 local output comparisons (local.md) to synthetic samples.

Stdlib only: no product code runs. Run from the Dev root with
``python3 -m unittest discover -s plans/138-portable-producers-in-the-stage/evidence -p test_local.py``.
"""

import copy
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = json.loads((HERE / "samples.json").read_text(encoding="utf-8"))
RECORD = (HERE / "local.md").read_text(encoding="utf-8")
JOIN = json.loads((HERE / "join.json").read_text(encoding="utf-8"))
JOIN_RECORD = (HERE / "join.md").read_text(encoding="utf-8")

_spec = importlib.util.spec_from_file_location("compare_local", HERE / "compare_local.py")
assert _spec is not None and _spec.loader is not None
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

CASES = {case["id"]: case for case in FIXTURE["cases"]}
RECIPE = FIXTURE["recipe"]
WIDTH, HEIGHT = RECIPE["width"], RECIPE["height"]
SQUARE = RECIPE["square"]

# Exact tokens the record must carry for PG-5 and TF-3 to consume it.
REQUIRED_TOKENS = [
    "shifted_alpha@",
    "tint_change@",
    "flat_actual@",
    "frame_count_mismatch",
    "active_frame_mismatch@",
    "stale_presented_as_current",
    "copy_stale",
    "copy_unavailable",
    "copy_reopened",
    "identity_mismatch:revision",
    "identity_mismatch:snapshot",
    "missing_timing:",
    "invalid_timing:",
    "missing_measurement:",
    "undeclared_tolerance",
    "temporal_shift@",
    "fps_mismatch",
    "missing_fps:",
    "invalid_profile:fps",
    "py_fixture",
    "tests/packs/rendering/test_python_element_adapter.py",
    "No installed Python producer exists at the pinned shas",
    "astrid.clip-copy.v1",
    "lossless-rgba-v1",
    "elapsed_s",
    "cpu_s",
    "setup_s",
    "machine_wait_s",
    "peak_rss_bytes",
    "scratch_high_water_bytes",
    "retained_bytes",
    "cache_hits",
    "retries",
    "managed-file",
    "py-fixture-rgba",
    "remotion-js",
    "py-fixture-rgba-B",
    CASES["py-fixture-rgba"]["expected"]["frames"][1]["sha256"],
]

JOIN_CONTROLS = {control["id"]: control for control in JOIN["negative_controls"]}

# Tokens join.md must carry for TF-4 and R19 to replay it.
JOIN_REQUIRED_TOKENS = [
    "pg5.joined-receipt/v1",
    "pg5.pinned-manifest/v1",
    "target_swapped:",
    "build_mismatch:",
    "unpinned_build:",
    "extra_transcript:",
    "excluded_transcript_present:",
    "opaque_lookalike_counted:",
    "missing_transcript:",
    "missing_comparison:",
    "comparison_mismatch:",
    "invalid_pinned_receipt:",
    "invalid_build_pin:",
    "unjoined_build:",
    "unjoined_receipt:",
    "stale_presented_as_current",
    "copy_stale",
    "copy_reopened",
    "cafe-twice",
    "288000",
    JOIN["manifest"]["build"]["dev"],
    JOIN["manifest"]["build"]["agent"],
    JOIN["manifest"]["build"]["app"],
    JOIN["manifest"]["build"]["runtime"],
    JOIN["manifest"]["receipts"]["swn7"],
    JOIN["manifest"]["receipts"]["arc6"],
    "publication_media_missing:",
    "publication_media_extra:",
    "zip_entry_missing:",
    "zip_entry_extra:",
    "zip_entry_digest_mismatch:",
    "zip_unreadable:",
    "--frozen-manifest",
    *cl.ZIP_ENTRY_NAMES,
    "remap_missing:",
    "remap_undeclared:",
    "project_pack_export_not_refused:",
    "descriptor_accepted_without_match:",
    "copy_without_declared_binding",
    "admission_on_open:",
    "execution_on_open:",
]


def _case(case_id: str) -> dict:
    return copy.deepcopy(CASES[case_id])


def _pixels(record: dict) -> list[list[list[int]]]:
    data = bytes.fromhex(record["rgba_hex"])
    rows = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            offset = (y * WIDTH + x) * 4
            row.append(list(data[offset : offset + 4]))
        rows.append(row)
    return rows


def _record(rows) -> dict:
    data = bytes(channel for row in rows for pixel in row for channel in pixel)
    return cl.frame_record(data)


def _plate_pixel(x: int, y: int, frame_index: int) -> list[int]:
    step = RECIPE["plate_step"]
    return [
        (x + step * frame_index) % 256,
        (y + step * frame_index) % 256,
        (x + y + step * frame_index) % 256,
        0,
    ]


def _in_square(x: int, y: int, dx: int = 0) -> bool:
    return (
        SQUARE["x"] + dx <= x < SQUARE["x"] + dx + SQUARE["width"]
        and SQUARE["y"] <= y < SQUARE["y"] + SQUARE["height"]
    )


def _shifted_frame(record: dict, frame_index: int) -> dict:
    rows = _pixels(record)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if _in_square(x, y, dx=1):
                rows[y][x] = list(cl.TINT_A)
            elif _in_square(x, y):
                rows[y][x] = _plate_pixel(x, y, frame_index)
    return _record(rows)


def _tinted_frame(record: dict) -> dict:
    rows = _pixels(record)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if rows[y][x][3] == 128:
                rows[y][x] = list(cl.TINT_B)
    return _record(rows)


def _problems(sample: dict) -> list[str]:
    return cl.compare_sample(sample)["problems"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HERE / "compare_local.py"), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        [
            "git", "-C", str(repo),
            "-c", "user.name=pg5.r121",
            "-c", "user.email=pg5.r121@astrid.local",
            "-c", "commit.gpgsign=false",
            *args,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def _commit(repo: Path, message: str) -> str:
    _git(repo, "commit", "--quiet", "--allow-empty", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


def _git_checkout(repo: Path, *messages: str) -> list[str]:
    """A throwaway checkout holding one empty commit per message (R1.21)."""
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "--quiet")
    return [_commit(repo, message) for message in messages]


def _orphan_commit(repo: Path, message: str) -> str:
    """An empty commit sharing no history with the checkout's other commits."""
    _git(repo, "checkout", "--quiet", "--orphan", "r121-side")
    return _commit(repo, message)


def _repinned(first: str, joined: str, pin: str) -> tuple[dict, dict]:
    """The committed manifest and receipt, re-pinned onto a throwaway repo (R1.22).

    R1.22 makes `--repo-dir` mandatory, and the landed plan-tip dev records name
    commits no frozen `main` pin contains, so a frozen test re-pins the dev
    receipt, record and pin onto commits it creates itself rather than trusting
    the plan-tip pins.
    """
    manifest = copy.deepcopy(JOIN["manifest"])
    manifest["receipts"] = {"r": first}
    manifest["provenance"] = [
        {"receipt": "r", "repo": "dev", "build": joined, "source": "throwaway", "ancestor": True}
    ]
    manifest["build"]["dev"] = pin
    receipt = copy.deepcopy(JOIN["receipt"])
    receipt["build"]["dev"] = pin
    return manifest, receipt


def _repinned_repo(tmp: str, name: str = "astrid-dev") -> tuple[str, str, str]:
    """A throwaway checkout where ``first ⊂ joined ⊂ pin``, as three full shas.

    The honest chain `receipt ⊂ joining commit ⊂ frozen build` holds for these
    commits, so a frozen run against this checkout resolves.
    """
    return tuple(_git_checkout(Path(tmp) / name, "receipt", "joined", "frozen build"))


class FixturePinTest(unittest.TestCase):
    def test_fixture_matches_record_and_recipe(self) -> None:
        self.assertEqual(cl.fixture_problems(FIXTURE), [])
        self.assertEqual(cl.build_fixture(), FIXTURE)
        for token in REQUIRED_TOKENS:
            self.assertIn(token, RECORD, token)

    def test_python_variant_is_the_py_fixture_test_fixture(self) -> None:
        # Lead RULING (astrid-dev#4341): the Python variant is the py_fixture
        # adapter test fixture, never an installed example.
        flat = " ".join(RECORD.split())
        self.assertIn(
            "No installed Python producer exists at the pinned shas; the adapter is "
            "proven on a test fixture only (Lead RULING). TF-3 replays the file and "
            "Remotion examples and the fixture.",
            flat,
        )
        sources = {
            name: " ".join((HERE / name).read_text(encoding="utf-8").split()).lower()
            for name in ("local.md", "compare_local.py", "samples.json")
        }
        for name, text in sources.items():
            start = 0
            while (at := text.find("installed python", start)) != -1:
                self.assertTrue(text[:at].endswith("no "), (name, text[at - 40 : at + 40]))
                start = at + 1
            self.assertNotIn("installed examples", text, name)
        for case in FIXTURE["cases"]:
            if "py-fixture" in case["id"]:
                self.assertIn("py_fixture", case["timing"]["command"])

    def test_good_cases_pass(self) -> None:
        for case_id, case in CASES.items():
            with self.subTest(case=case_id):
                result = cl.compare_sample(case)
                self.assertEqual(result["problems"], [])
                self.assertTrue(result["ok"])

    def test_hand_probes_first_interior_last(self) -> None:
        frames = CASES["py-fixture-rgba"]["expected"]["frames"]
        decoded = [_pixels(record) for record in frames]
        # Inactive frame 0 and 5: plate only, alpha 0 everywhere.
        for index in (0, 5):
            self.assertTrue(all(p[3] == 0 for row in decoded[index] for p in row))
        # First active frame 1: tint inside, plate at the square edges.
        self.assertEqual(decoded[1][3][4], cl.TINT_A)
        self.assertEqual(decoded[1][3][3], _plate_pixel(3, 3, 1))
        self.assertEqual(decoded[1][3][8], _plate_pixel(8, 3, 1))
        self.assertEqual(decoded[1][3][4], [0, 0, 255, 128])
        self.assertEqual(decoded[1][3][3], [11, 11, 14, 0])
        # Interior frame 2: the plate has moved under the same square.
        self.assertEqual(decoded[2][3][4], cl.TINT_A)
        self.assertEqual(decoded[2][0][0], [16, 16, 16, 0])
        # Last active frame 4, and the plate keeps moving to frame 5.
        self.assertEqual(decoded[4][6][7], cl.TINT_A)
        self.assertEqual(decoded[4][11][15], [47, 43, 58, 0])
        self.assertEqual(decoded[5][0][0], [40, 40, 40, 0])
        # Alpha population: 16 square pixels at 128 on active frames only.
        for index in RECIPE["active_frames"]:
            self.assertEqual(sum(p[3] == 128 for row in decoded[index] for p in row), 16)

    def test_tampered_fixture_is_detected(self) -> None:
        fixture = copy.deepcopy(FIXTURE)
        fixture["cases"][1]["expected"]["frames"][1]["sha256"] = "0" * 64
        self.assertTrue(cl.fixture_problems(fixture))
        fixture = copy.deepcopy(FIXTURE)
        record = fixture["cases"][0]["expected"]["frames"][2]
        record["rgba_hex"] = ("00" if not record["rgba_hex"].startswith("00") else "ff") + record["rgba_hex"][2:]
        problems = cl.fixture_problems(fixture)
        self.assertTrue(any(p.startswith("fixture_expected_mismatch") for p in problems), problems)


class PixelTamperTest(unittest.TestCase):
    def test_shifted_alpha_is_detected(self) -> None:
        sample = _case("py-fixture-rgba")
        for index in RECIPE["active_frames"]:
            sample["actual"]["frames"][index] = _shifted_frame(
                sample["actual"]["frames"][index], index
            )
        problems = _problems(sample)
        for index in RECIPE["active_frames"]:
            self.assertIn(f"shifted_alpha@{index}", problems)
            self.assertIn(f"active_frame_mismatch@{index}", problems)
        self.assertFalse(any(p.endswith("@0") or p.endswith("@5") for p in problems))

    def test_shifted_alpha_on_interior_frame_is_detected(self) -> None:
        sample = _case("py-fixture-rgba")
        sample["actual"]["frames"][2] = _shifted_frame(sample["actual"]["frames"][2], 2)
        problems = _problems(sample)
        self.assertIn("shifted_alpha@2", problems)
        self.assertIn("active_frame_mismatch@2", problems)
        self.assertNotIn("shifted_alpha@1", problems)

    def test_alpha_offset_by_one_frame_is_detected(self) -> None:
        # The square starts and ends one frame late; the plate stays correct.
        sample = _case("py-fixture-rgba")
        late = [dict(record) for record in sample["actual"]["frames"]]
        for index in range(len(late)):
            rows = _pixels(late[index])
            active_late = (index - 1) in RECIPE["active_frames"]
            for y in range(HEIGHT):
                for x in range(WIDTH):
                    if _in_square(x, y):
                        rows[y][x] = list(cl.TINT_A) if active_late else _plate_pixel(x, y, index)
            late[index] = _record(rows)
        sample["actual"]["frames"] = late
        problems = _problems(sample)
        for index in (1, 5):
            self.assertIn(f"temporal_shift@{index}", problems)
            self.assertIn(f"pixel_mismatch@{index}", problems)
        self.assertIn("active_frame_mismatch@1", problems)
        self.assertNotIn("frame_count_mismatch", problems)
        self.assertFalse(any(p.startswith("shifted_alpha") for p in problems), problems)
        for index in (0, 2, 3, 4):
            self.assertFalse(any(p.endswith(f"@{index}") for p in problems), problems)
        # Negative control: a spatial shift is not reported as temporal.
        sample = _case("py-fixture-rgba")
        sample["actual"]["frames"][2] = _shifted_frame(sample["actual"]["frames"][2], 2)
        self.assertFalse(any(p.startswith("temporal_shift") for p in _problems(sample)))

    def test_changed_tint_is_detected(self) -> None:
        sample = _case("py-fixture-rgba")
        for index in RECIPE["active_frames"]:
            sample["actual"]["frames"][index] = _tinted_frame(sample["actual"]["frames"][index])
        problems = _problems(sample)
        for index in RECIPE["active_frames"]:
            self.assertIn(f"tint_change@{index}", problems)
        self.assertFalse(any(p.startswith("shifted_alpha") for p in problems))

    def test_flat_and_extra_frames_are_detected(self) -> None:
        sample = _case("py-fixture-rgba")
        sample["actual"]["frames"][2] = cl.frame_record(bytes([9, 9, 9, 255]) * (WIDTH * HEIGHT))
        self.assertIn("flat_actual@2", _problems(sample))
        sample = _case("py-fixture-rgba")
        sample["actual"]["frames"].append(dict(sample["actual"]["frames"][-1]))
        self.assertIn("frame_count_mismatch", _problems(sample))
        sample = _case("py-fixture-rgba")
        sample["actual"]["frames"].pop()
        self.assertIn("frame_count_mismatch", _problems(sample))

    def test_tolerance_must_be_declared(self) -> None:
        sample = _case("py-fixture-rgba")
        rows = _pixels(sample["actual"]["frames"][2])
        rows[0][0][0] += 1
        sample["actual"]["frames"][2] = _record(rows)
        self.assertTrue(_problems(sample))
        sample["profile"]["tolerance"] = 1
        self.assertEqual(_problems(sample), [])
        sample = _case("py-fixture-rgba")
        del sample["profile"]["tolerance"]
        self.assertIn("undeclared_tolerance", _problems(sample))


class FpsTest(unittest.TestCase):
    def test_good_cases_record_the_declared_fps(self) -> None:
        for case in FIXTURE["cases"]:
            fps_problems = [p for p in _problems(case) if "fps" in p]
            self.assertEqual(fps_problems, [], case["id"])
            self.assertEqual(case["actual"]["fps"], RECIPE["fps"])

    def test_wrong_fps_with_same_frame_count_is_detected(self) -> None:
        sample = _case("py-fixture-rgba")
        sample["actual"]["fps"] = 25
        problems = _problems(sample)
        self.assertEqual(problems, ["fps_mismatch"])
        sample = _case("py-fixture-rgba")
        sample["expected"]["fps"] = 12
        self.assertEqual(_problems(sample), ["fps_mismatch"])
        sample = _case("py-fixture-rgba")
        sample["profile"]["fps"] = 25
        self.assertEqual(_problems(sample), ["fps_mismatch"])

    def test_missing_or_invalid_fps_is_detected(self) -> None:
        for side in ("expected", "actual"):
            sample = _case("py-fixture-rgba")
            del sample[side]["fps"]
            self.assertIn(f"missing_fps:{side}", _problems(sample))
        for bad in (None, 0, -10, True, "10"):
            sample = _case("py-fixture-rgba")
            sample["profile"]["fps"] = bad
            self.assertIn("invalid_profile:fps", _problems(sample), bad)


class StatusTest(unittest.TestCase):
    def test_late_copy_presented_as_current_is_stale(self) -> None:
        # Saved revision B; the revision A copy finishes late.
        sample = _case("py-fixture-rgba-B")
        sample["copy"] = copy.deepcopy(CASES["py-fixture-rgba"]["copy"])
        problems = _problems(sample)
        self.assertIn("stale_presented_as_current", problems)
        self.assertIn("identity_mismatch:revision", problems)
        self.assertIn("identity_mismatch:snapshot", problems)

    def test_labelled_stale_and_unavailable_deny_final(self) -> None:
        sample = _case("py-fixture-rgba-B")
        sample["copy"] = copy.deepcopy(CASES["py-fixture-rgba"]["copy"])
        sample["copy"]["status"] = "stale"
        problems = _problems(sample)
        self.assertIn("copy_stale", problems)
        self.assertNotIn("stale_presented_as_current", problems)
        sample = _case("py-fixture-rgba")
        sample["copy"]["status"] = "unavailable"
        self.assertEqual(_problems(sample), ["copy_unavailable"])
        sample = _case("py-fixture-rgba")
        sample["copy"]["status"] = "rendering"
        self.assertIn("unknown_status", _problems(sample))

    def test_a_reopened_copy_denies_final_with_its_own_code(self) -> None:
        # R319.2: the App's copy vocabulary is current/stale/reopened
        # (`clipCopyClient.ts` CLIP_COPY_STATUSES), and a reopened copy is the
        # last approved copy denied at reopen — visible, but never final-ready.
        sample = _case("py-fixture-rgba")
        sample["copy"]["status"] = "reopened"
        self.assertEqual(_problems(sample), ["copy_reopened"])
        self.assertNotIn("unknown_status", _problems(sample))

    def test_snapshot_catches_parameter_change_at_same_revision(self) -> None:
        sample = _case("py-fixture-rgba")
        changed = dict(sample["copy"]["identity"])
        changed["snapshot"] = cl.snapshot_digest(
            {"size": 20, "color": cl.TINT_B}, {"plate": "pg4-plate"}, cl.PROFILE_NAME
        )
        sample["copy"]["identity"] = changed
        problems = _problems(sample)
        self.assertIn("identity_mismatch:snapshot", problems)
        self.assertIn("stale_presented_as_current", problems)
        self.assertNotIn("identity_mismatch:revision", problems)


class TimingTest(unittest.TestCase):
    def test_every_missing_timing_field_is_detected(self) -> None:
        for field in cl.TIMING_FIELDS:
            with self.subTest(field=field, mode="absent"):
                sample = _case("py-fixture-rgba")
                del sample["timing"][field]
                self.assertIn(f"missing_timing:{field}", _problems(sample))
            with self.subTest(field=field, mode="null"):
                sample = _case("py-fixture-rgba")
                sample["timing"][field] = None
                self.assertIn(f"missing_timing:{field}", _problems(sample))

    def test_measured_zero_is_not_missing(self) -> None:
        sample = _case("py-fixture-rgba")
        sample["timing"].update(
            {"elapsed_s": 0.0, "machine_wait_s": 0.0, "cache_hits": 0, "retries": 0}
        )
        self.assertEqual(_problems(sample), [])

    def test_invalid_timing_values_are_detected(self) -> None:
        mutations = [
            ("retries", True),
            ("elapsed_s", -1.0),
            ("cache_hits", 1.5),
            ("peak_rss_bytes", "16MiB"),
        ]
        for field, value in mutations:
            with self.subTest(field=field):
                sample = _case("py-fixture-rgba")
                sample["timing"][field] = value
                self.assertIn(f"invalid_timing:{field}", _problems(sample))
        sample = _case("py-fixture-rgba")
        del sample["timing"]["command"]
        self.assertIn("missing_measurement:command", _problems(sample))
        sample = _case("py-fixture-rgba")
        sample["timing"]["cache_state"] = "lukewarm"
        self.assertIn("invalid_timing:cache_state", _problems(sample))


def _control(case_id: str) -> dict:
    return copy.deepcopy(JOIN_CONTROLS[case_id]["receipt"])


class JoinedReplayTest(unittest.TestCase):
    def test_join_fixture_matches_record(self) -> None:
        self.assertEqual(cl.join_fixture_problems(JOIN), [])
        self.assertEqual(cl.build_join_fixture(), JOIN)
        for token in JOIN_REQUIRED_TOKENS:
            self.assertIn(token, JOIN_RECORD, token)

    def test_good_joined_receipt_passes(self) -> None:
        result = cl.compare_join(JOIN["receipt"], JOIN["manifest"])
        self.assertEqual(result["problems"], [])
        self.assertTrue(result["ok"])

    def test_swapped_target_is_rejected(self) -> None:
        problems = cl.compare_join(_control("swapped-target"), JOIN["manifest"])["problems"]
        self.assertIn("target_swapped:project", problems)
        self.assertNotIn("target_swapped:timeline", problems)

    def test_stale_copy_is_rejected(self) -> None:
        problems = cl.compare_join(_control("stale-copy"), JOIN["manifest"])["problems"]
        self.assertIn("stale_presented_as_current", problems)
        self.assertIn("identity_mismatch:revision", problems)
        self.assertIn("identity_mismatch:snapshot", problems)

    def test_extra_transcript_is_rejected(self) -> None:
        problems = cl.compare_join(_control("extra-transcript"), JOIN["manifest"])["problems"]
        self.assertIn("extra_transcript:pg5-extra-transcript", problems)

    def test_excluded_draft_and_opaque_lookalike_are_named(self) -> None:
        excluded = cl.compare_join(_control("excluded-draft"), JOIN["manifest"])["problems"]
        self.assertIn("excluded_transcript_present:pg5-draft-transcript", excluded)
        opaque = cl.compare_join(_control("opaque-lookalike"), JOIN["manifest"])["problems"]
        self.assertIn("opaque_lookalike_counted:pg5-opaque-lookalike", opaque)
        # The cause is named once: an opaque payload is not an extra reference.
        self.assertNotIn("extra_transcript:pg5-opaque-lookalike", opaque)

    def test_mismatched_build_is_rejected(self) -> None:
        problems = cl.compare_join(_control("mismatched-build"), JOIN["manifest"])["problems"]
        self.assertIn("build_mismatch:rendering_pack", problems)

    def test_a_missing_frame_sample_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        del receipt["comparisons"]["frames"]["132"]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("missing_comparison:frames:132", problems)

    def test_a_different_frame_sample_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["comparisons"]["frames"]["131"] = [0, 0, 0]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("comparison_mismatch:frames:131", problems)

    def test_every_black_frame_in_the_journey_range_is_pinned_and_required(self) -> None:
        # R1.16: journey step 2 requires black picture throughout 132-143, so the
        # manifest pins every one of them and a receipt that drops any single frame
        # fails on its own code.
        self.assertEqual(
            [frame for frame in cl.JOIN_FRAMES if int(frame) >= 132],
            [str(frame) for frame in cl.JOIN_BLACK_FRAMES],
        )
        self.assertEqual(
            sorted(JOIN["manifest"]["comparisons"]["frames"], key=int),
            sorted(cl.JOIN_FRAMES, key=int),
        )
        for frame in cl.JOIN_BLACK_FRAMES:
            receipt = copy.deepcopy(JOIN["receipt"])
            del receipt["comparisons"]["frames"][str(frame)]
            problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
            self.assertIn(f"missing_comparison:frames:{frame}", problems, frame)

    def test_undetected_control_fails_the_fixture(self) -> None:
        fixture = copy.deepcopy(JOIN)
        fixture["negative_controls"][0]["rule"] = "never_reported"
        problems = cl.join_fixture_problems(fixture)
        self.assertTrue(
            any(p.startswith("negative_control_not_detected") for p in problems), problems
        )

    def test_manifest_pins_the_joined_receipts_and_the_pg4_matrix(self) -> None:
        self.assertEqual(
            sorted(JOIN["manifest"]["receipts"]), ["arc6", "pg4", "swn10a", "swn7"]
        )
        for commit in JOIN["manifest"]["receipts"].values():
            self.assertEqual(len(commit), 40)
            self.assertEqual(commit, commit.lower())
        self.assertEqual(
            JOIN["manifest"]["comparisons"]["pg4_cases"], [case["id"] for case in FIXTURE["cases"]]
        )

    def test_a_missing_declared_transcript_is_rejected(self) -> None:
        # check_transcripts: a declared reference the receipt never presented.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["transcripts"]["present"] = []
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("missing_transcript:pg5-transcript-main", problems)

    def test_a_missing_pg4_case_is_rejected(self) -> None:
        # check_comparisons: a pinned PG-4 case the receipt does not carry.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["comparisons"]["pg4_cases"] = [
            case for case in receipt["comparisons"]["pg4_cases"] if case != "remotion-js"
        ]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("missing_comparison:pg4_cases:remotion-js", problems)

    def test_a_mismatched_score_sample_count_is_rejected(self) -> None:
        # check_comparisons: the pinned per-channel score sample count must match.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["comparisons"]["score_samples_per_channel"] += 1
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("comparison_mismatch:score_samples_per_channel", problems)

    def test_a_mismatched_fps_is_rejected(self) -> None:
        # check_comparisons: the pinned fps must match.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["comparisons"]["fps"] += 1
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("comparison_mismatch:fps", problems)

    def test_an_unpinned_build_field_is_rejected(self) -> None:
        # check_build: a build field the manifest never pinned.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["build"]["ffmpeg"] = "7.1"
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("unpinned_build:ffmpeg", problems)

    def test_a_swapped_graphic_is_rejected(self) -> None:
        # check_target: a graphic the receipt ran on that the manifest never pinned.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["target"]["graphic_ids"] = [
            *receipt["target"]["graphic_ids"], "pg5-graphic-z"
        ]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("target_swapped:graphic:pg5-graphic-z", problems)

    def test_a_missing_graphic_is_rejected(self) -> None:
        # check_target: a pinned graphic the receipt never ran on.
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["target"]["graphic_ids"] = ["pg5-graphic-a"]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("missing_target:graphic:pg5-graphic-b", problems)

    def test_an_invalid_pinned_receipt_is_rejected(self) -> None:
        # join_fixture_problems: a manifest receipt that is not a full commit sha.
        fixture = copy.deepcopy(JOIN)
        fixture["manifest"]["receipts"]["swn7"] = "not-a-sha"
        problems = cl.join_fixture_problems(fixture)
        self.assertIn("invalid_pinned_receipt:swn7", problems)

    def test_a_non_hex_pinned_receipt_is_rejected(self) -> None:
        # R1.7: a pin of the right length but not hex is still not a commit.
        fixture = copy.deepcopy(JOIN)
        fixture["manifest"]["receipts"]["swn7"] = "z" * 40
        problems = cl.join_fixture_problems(fixture)
        self.assertIn("invalid_pinned_receipt:swn7", problems)

    def test_a_non_hex_build_pin_is_rejected(self) -> None:
        # R1.7: the pinned build itself must be a full lowercase commit sha.
        fixture = copy.deepcopy(JOIN)
        fixture["manifest"]["build"]["agent"] = "e8b95bf337bc881d81394a96f32500a30a5999ag"
        problems = cl.join_fixture_problems(fixture)
        self.assertIn("invalid_build_pin:agent", problems)

    def test_a_receipt_whose_pinned_build_lacks_it_is_rejected(self) -> None:
        # R1.7: the oracle must refuse a build that never joined the receipt,
        # instead of accepting a receipt pinned only by its own length.
        fixture = copy.deepcopy(JOIN)
        for record in fixture["manifest"]["provenance"]:
            if record["receipt"] == "swn7":
                record["ancestor"] = False
        problems = cl.join_fixture_problems(fixture)
        self.assertIn("unjoined_build:agent:swn7", problems)

    def test_a_receipt_no_build_declares_is_rejected(self) -> None:
        # R1.7: a pinned receipt that no provenance record covers is unjoined.
        fixture = copy.deepcopy(JOIN)
        fixture["manifest"]["provenance"] = [
            record
            for record in fixture["manifest"]["provenance"]
            if record["receipt"] != "arc6"
        ]
        problems = cl.join_fixture_problems(fixture)
        self.assertIn("unjoined_receipt:arc6", problems)

    def test_every_pinned_receipt_names_the_commit_that_joined_it(self) -> None:
        # R1.7: the committed fixture ties each receipt to its own commit.
        provenance = {record["receipt"]: record for record in JOIN["manifest"]["provenance"]}
        self.assertEqual(sorted(provenance), sorted(JOIN["manifest"]["receipts"]))
        for name, record in provenance.items():
            self.assertTrue(cl.PIN_RE.fullmatch(record["build"]), name)
            self.assertIs(record["ancestor"], True, name)
            self.assertIn(record["repo"], cl.JOIN_COMMIT_BUILD_FIELDS, name)


class PinnedCopyIdentityTest(unittest.TestCase):
    """R1.6: the joined oracle pins the copy and refuses a null or foreign identity.

    Each case isolates one defect, so it fails when only that code is reverted.
    """

    def test_a_stale_copy_with_a_stale_saved_identity_is_still_rejected(self) -> None:
        # Both the copy and the receipt's own saved_identity are the older
        # revision, so check_status alone sees them agree; only comparing the
        # copy with the manifest's pinned copy catches it.
        receipt = copy.deepcopy(JOIN["receipt"])
        older = dict(receipt["copy"]["identity"])
        older["revision"] = "rev-A"
        older["snapshot"] = "sha256:" + "0" * 64
        receipt["copy"] = {"status": "current", "identity": dict(older)}
        receipt["saved_identity"] = dict(older)
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("identity_not_pinned:revision", problems)
        self.assertIn("identity_not_pinned:snapshot", problems)
        # check_status on its own passes: the two identities agree.
        self.assertNotIn("stale_presented_as_current", problems)

    def test_a_null_identity_is_never_current(self) -> None:
        # No saved_identity and all-null copy fields must not pass as (None == None).
        problems = cl.compare_join(_control("null-identity"), JOIN["manifest"])["problems"]
        self.assertIn("identity_null:contract", problems)

    def test_an_absent_copy_identity_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        del receipt["saved_identity"]
        receipt["copy"] = {"status": "current", "identity": {}}
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        for field in cl.IDENTITY_FIELDS:
            self.assertIn(f"identity_mismatch:{field}", problems)

    def test_an_unpinned_identity_is_rejected(self) -> None:
        problems = cl.compare_join(_control("unpinned-identity"), JOIN["manifest"])["problems"]
        self.assertIn("identity_not_pinned:revision", problems)

    def test_a_foreign_contract_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        foreign = dict(receipt["copy"]["identity"])
        foreign["contract"] = "astrid.clip-copy.v2"
        receipt["copy"] = {"status": "current", "identity": dict(foreign)}
        receipt["saved_identity"] = dict(foreign)
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("contract_not_astrid_clip_copy_v1", problems)

    def test_a_pinned_copy_off_the_target_timeline_is_rejected(self) -> None:
        manifest = copy.deepcopy(JOIN["manifest"])
        manifest["copy"]["timeline"] = "some-other-timeline"
        problems = cl.compare_join(JOIN["receipt"], manifest)["problems"]
        self.assertIn("pinned_copy_off_target:timeline", problems)

    def test_a_pinned_copy_off_the_target_graphics_is_rejected(self) -> None:
        manifest = copy.deepcopy(JOIN["manifest"])
        manifest["copy"]["clip"] = "not-a-target-graphic"
        problems = cl.compare_join(JOIN["receipt"], manifest)["problems"]
        self.assertIn("pinned_copy_off_target:clip", problems)


class PortabilityTest(unittest.TestCase):
    """R1.8: the portability rules capabilities.md:440 routes to PG-5.

    Each control is the good receipt with one change and must fail on its own
    code. The manifest pins and the receipt observations are read from the
    landed receipts, so changing a pin changes the verdict.
    """

    def test_the_fixture_carries_the_landed_receipts(self) -> None:
        landed = JOIN["landed"]
        self.assertEqual(landed["swn7"]["frames"], JOIN["manifest"]["comparisons"]["frames"])
        self.assertEqual(
            landed["arc6"]["zip_entries"], JOIN["manifest"]["portability"]["zip_entries"]
        )
        self.assertEqual(
            JOIN["receipt"]["portability"]["zip_entries"], landed["arc6"]["zip_entries"]
        )

    def test_a_nonzero_admission_on_open_is_rejected(self) -> None:
        problems = cl.compare_join(_control("admission-on-open"), JOIN["manifest"])["problems"]
        self.assertIn("admission_on_open:1", problems)

    def test_a_nonzero_execution_on_open_is_rejected(self) -> None:
        problems = cl.compare_join(_control("execution-on-open"), JOIN["manifest"])["problems"]
        self.assertIn("execution_on_open:1", problems)

    def test_a_missing_descriptor_accepted_at_import_is_rejected(self) -> None:
        problems = cl.compare_join(
            _control("descriptor-missing-accepted"), JOIN["manifest"]
        )["problems"]
        self.assertIn("descriptor_accepted_without_match:missing", problems)

    def test_a_mismatched_descriptor_accepted_at_import_is_rejected(self) -> None:
        problems = cl.compare_join(
            _control("descriptor-mismatched-accepted"), JOIN["manifest"]
        )["problems"]
        self.assertIn("descriptor_accepted_without_match:mismatched", problems)

    def test_a_project_pack_export_not_refused_is_rejected(self) -> None:
        problems = cl.compare_join(
            _control("project-pack-export-not-refused"), JOIN["manifest"]
        )["problems"]
        self.assertIn("project_pack_export_not_refused:project_stage", problems)

    def test_a_copy_without_a_declared_binding_is_rejected(self) -> None:
        problems = cl.compare_join(
            _control("copy-without-declared-binding"), JOIN["manifest"]
        )["problems"]
        self.assertIn("copy_without_declared_binding", problems)

    def test_the_declared_binding_is_the_product_copy_contract(self) -> None:
        # R319.2: the product declares `astrid.clip-copy.v1` — Agent
        # `task_adapter.CLIP_COPY_CONTRACT` and App `clipCopyClient.CLIP_COPY_CONTRACT`
        # — so the oracle must pin that contract, never one no component emits.
        self.assertEqual(
            JOIN["manifest"]["portability"]["declared_binding"], "astrid.clip-copy.v1"
        )
        self.assertNotIn(
            "copy_without_declared_binding",
            cl.compare_join(JOIN["receipt"], JOIN["manifest"])["problems"],
        )
        # A manifest pinned to the old, unemitted binding rejects the product's
        # own receipt, so the pin and not the checker decides the verdict.
        manifest = copy.deepcopy(JOIN["manifest"])
        manifest["portability"]["declared_binding"] = "astrid.managed-copy-binding.v1"
        problems = cl.compare_join(JOIN["receipt"], manifest)["problems"]
        self.assertIn("copy_without_declared_binding", problems)

    def test_an_undeclared_publication_media_id_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["portability"]["publication_media"].append("pg5-private-draft")
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("publication_media_extra:pg5-private-draft", problems)

    def test_a_missing_publication_media_id_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["portability"]["publication_media"] = ["pg5-plate"]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("publication_media_missing:pg5-shot-text-binding", problems)

    def test_a_missing_zip_entry_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        entry = cl.ZIP_ENTRY_NAMES[3]
        self.assertTrue(entry.startswith("transcripts/"), entry)
        receipt["portability"]["zip_entries"] = [
            name for name in receipt["portability"]["zip_entries"] if name != entry
        ]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn(f"zip_entry_missing:{entry}", problems)

    def test_an_undeclared_zip_entry_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["portability"]["zip_entries"].append("scratch.tmp")
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("zip_entry_extra:scratch.tmp", problems)
        self.assertNotIn("zip_entry_digest_mismatch:scratch.tmp", problems)

    def test_an_undeclared_remap_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["portability"]["remaps"].append({"from": "pg5-graphic-z", "to": "pg5-graphic-a"})
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("remap_undeclared:pg5-graphic-z", problems)

    def test_a_missing_declared_remap_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        receipt["portability"]["remaps"] = [{"from": "pg5-graphic-a", "to": "pg5-graphic-a"}]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("remap_missing:pg5-graphic-b", problems)

    def test_the_pins_are_read_from_the_manifest_not_the_checker(self) -> None:
        # Changing a pin changes the verdict: the checker holds no literal.
        manifest = copy.deepcopy(JOIN["manifest"])
        manifest["portability"]["declared_binding"] = "astrid.managed-copy-binding.v2"
        problems = cl.compare_join(JOIN["receipt"], manifest)["problems"]
        self.assertIn("copy_without_declared_binding", problems)

    def test_an_export_of_a_different_element_is_rejected(self) -> None:
        manifest = copy.deepcopy(JOIN["manifest"])
        manifest["portability"]["project_pack_element"] = "other_pack"
        problems = cl.compare_join(JOIN["receipt"], manifest)["problems"]
        self.assertIn("project_pack_export_wrong_element:project_stage", problems)

    def test_a_missing_portability_section_is_rejected(self) -> None:
        receipt = copy.deepcopy(JOIN["receipt"])
        del receipt["portability"]
        problems = cl.compare_join(receipt, JOIN["manifest"])["problems"]
        self.assertIn("missing_portability", problems)

    def test_the_cli_reports_every_portability_control(self) -> None:
        result = subprocess.run(
            [sys.executable, str(HERE / "compare_local.py"), "--join", str(HERE / "join.json")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for code in (
            "admission_on_open:1",
            "descriptor_accepted_without_match:missing",
            "project_pack_export_not_refused:project_stage",
            "copy_without_declared_binding",
        ):
            self.assertIn(code, result.stdout, code)


class WriterZipTest(unittest.TestCase):
    """R324.1: a real `export_timeline` archive, built with stdlib `zipfile`.

    `fields.md:230` names the writer's entries — bare `manifest.json`,
    `timeline.json`, `media/<sha256>` and
    `transcripts/<sha256>.<source_id>.json` — so the pin is those bare
    names, the two digest families carry the real SHA-256 of their own
    bytes, and a good archive passes while each tampered archive fails on
    its own code. No product code runs; the archive is built here.
    """

    def _write(self, tmp: str, payloads: dict) -> Path:
        path = Path(tmp) / "pg5-timeline.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in payloads.items():
                archive.writestr(name, data)
        return path

    def test_the_pinned_names_are_the_writers_bare_digest_names(self) -> None:
        names = cl.ZIP_ENTRY_NAMES
        self.assertEqual(names, JOIN["landed"]["arc6"]["zip_entries"])
        self.assertEqual(names, JOIN["manifest"]["portability"]["zip_entries"])
        self.assertEqual(names, JOIN["receipt"]["portability"]["zip_entries"])
        self.assertEqual(names[:2], ["manifest.json", "timeline.json"])
        for name in names:
            self.assertNotIn("astrid.timeline/", name)
        digests = {
            name: hashlib.sha256(data).hexdigest()
            for name, data in cl.ZIP_ENTRY_PAYLOADS.items()
        }
        self.assertEqual(cl.entry_digest("manifest.json"), None)
        self.assertEqual(cl.entry_digest("timeline.json"), None)
        self.assertEqual(cl.entry_digest(names[2]), digests[names[2]])
        self.assertTrue(names[2].startswith("media/"), names[2])
        self.assertTrue(names[3].endswith(".pg5-transcript-main.json"), names[3])
        # A transcript entry is named after the media it transcribes, not its
        # own bytes (`timeline_export.py:353-359`), so its name carries the
        # plate's digest and its body declares that `media_id`.
        self.assertEqual(cl.entry_digest(names[3]), digests[names[2]])
        self.assertNotEqual(cl.entry_digest(names[3]), digests[names[3]])
        self.assertEqual(
            json.loads(cl.ZIP_ENTRY_PAYLOADS[names[3]])["media_id"],
            "sha256:" + digests[names[2]],
        )

    def test_a_real_writer_zip_passes_and_its_digests_verify(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, cl.ZIP_ENTRY_PAYLOADS)
            self.assertEqual(cl.check_zip_entries(path, cl.ZIP_ENTRY_NAMES), [])
            # The digests are re-derived here from the archive itself, so the
            # pin and the checker cannot agree on a name nothing hashed.
            with zipfile.ZipFile(path) as archive:
                self.assertEqual(set(archive.namelist()), set(cl.ZIP_ENTRY_NAMES))
                for name in cl.ZIP_ENTRY_NAMES:
                    declared = cl.entry_digest(name)
                    if declared is None:
                        self.assertIn(name, ("manifest.json", "timeline.json"))
                        continue
                    self.assertIn(declared, name)
                    if name.startswith("media/"):
                        self.assertEqual(
                            declared, hashlib.sha256(archive.read(name)).hexdigest(), name
                        )
                    else:
                        # A transcript name carries its media's digest, not its
                        # own bytes, and that media entry must hold bytes
                        # hashing to it.
                        self.assertEqual(
                            json.loads(archive.read(name))["media_id"],
                            "sha256:" + declared,
                            name,
                        )
                        self.assertEqual(
                            declared,
                            hashlib.sha256(archive.read(f"media/{declared}")).hexdigest(),
                        )
            receipt = copy.deepcopy(JOIN["receipt"])
            receipt["portability"]["zip"] = str(path)
            result = cl.compare_join(receipt, JOIN["manifest"])
            self.assertEqual(result["problems"], [])
            self.assertTrue(result["ok"])

    def test_a_wrong_digest_in_a_media_name_is_rejected_on_its_own_code(self) -> None:
        pinned_media = cl.ZIP_ENTRY_NAMES[2]
        wrong = "media/" + "0" * 64
        payloads = {
            (wrong if name == pinned_media else name): data
            for name, data in cl.ZIP_ENTRY_PAYLOADS.items()
        }
        with tempfile.TemporaryDirectory() as tmp:
            problems = cl.check_zip_entries(self._write(tmp, payloads), cl.ZIP_ENTRY_NAMES)
        self.assertIn(f"zip_entry_digest_mismatch:{wrong}", problems)
        self.assertIn(f"zip_entry_missing:{pinned_media}", problems)
        self.assertNotIn(f"zip_entry_digest_mismatch:{pinned_media}", problems)

    def test_a_mutated_entry_is_rejected_on_its_own_code(self) -> None:
        pinned_transcript = cl.ZIP_ENTRY_NAMES[3]
        payloads = dict(cl.ZIP_ENTRY_PAYLOADS)
        payloads[pinned_transcript] = json.dumps(
            {"media_id": "sha256:" + "0" * 64, "source_id": "pg5-transcript-main"}
        ).encode("utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            problems = cl.check_zip_entries(self._write(tmp, payloads), cl.ZIP_ENTRY_NAMES)
        self.assertIn(f"zip_entry_digest_mismatch:{pinned_transcript}", problems)
        self.assertNotIn(f"zip_entry_missing:{pinned_transcript}", problems)

    def test_a_transcript_named_by_its_own_bytes_is_rejected(self) -> None:
        # The reader this card replaced accepted a transcript named after its
        # own bytes, so it passed a name the real `export_timeline` never
        # writes and would have rejected the archive it does write.
        pinned_transcript = cl.ZIP_ENTRY_NAMES[3]
        own_digest = hashlib.sha256(cl.ZIP_TRANSCRIPT_BYTES).hexdigest()
        wrong = f"transcripts/{own_digest}.pg5-transcript-main.json"
        payloads = {
            (wrong if name == pinned_transcript else name): data
            for name, data in cl.ZIP_ENTRY_PAYLOADS.items()
        }
        with tempfile.TemporaryDirectory() as tmp:
            problems = cl.check_zip_entries(self._write(tmp, payloads), cl.ZIP_ENTRY_NAMES)
        self.assertIn(f"zip_entry_digest_mismatch:{wrong}", problems)
        self.assertIn(f"zip_entry_missing:{pinned_transcript}", problems)

    def test_a_missing_manifest_is_rejected_on_its_own_code(self) -> None:
        payloads = {
            name: data
            for name, data in cl.ZIP_ENTRY_PAYLOADS.items()
            if name != "manifest.json"
        }
        with tempfile.TemporaryDirectory() as tmp:
            problems = cl.check_zip_entries(self._write(tmp, payloads), cl.ZIP_ENTRY_NAMES)
        self.assertIn("zip_entry_missing:manifest.json", problems)
        self.assertEqual([code for code in problems if "digest" in code], [])

    def test_an_undeclared_extra_entry_is_rejected_on_its_own_code(self) -> None:
        payloads = dict(cl.ZIP_ENTRY_PAYLOADS)
        payloads["scratch.tmp"] = b"undeclared\n"
        with tempfile.TemporaryDirectory() as tmp:
            problems = cl.check_zip_entries(self._write(tmp, payloads), cl.ZIP_ENTRY_NAMES)
        self.assertIn("zip_entry_extra:scratch.tmp", problems)
        self.assertNotIn("zip_entry_digest_mismatch:scratch.tmp", problems)

    def test_an_unreadable_archive_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "not-a-zip.zip"
            path.write_bytes(b"not a zip at all\n")
            self.assertEqual(
                cl.check_zip_entries(path, cl.ZIP_ENTRY_NAMES), [f"zip_unreadable:{path}"]
            )


class FrozenManifestHoleTest(unittest.TestCase):
    """R1.21/R1.22: the frozen-manifest comparator needs the product run to matter.

    Each control is the committed plan-tip manifest with one deliberate change,
    run through `--frozen-manifest`, and must fail on its own code: a
    placeholder build pin set on both sides (`ffff…`), a provenance record whose
    `build` the manifest's own `build[repo]` pin does not contain, an archive
    whose writer documents are garbage, and an archive whose element descriptor
    is not the pinned one. None of the four is caught by the R1.7/R324.1 codes,
    so each names the hole it closes rather than a neighbour's. R1.22 makes
    `--repo-dir` mandatory, so every run here supplies a throwaway `astrid-dev`
    checkout re-pinned under the honest chain `receipt ⊂ joining commit ⊂
    frozen build`.
    """

    def _write(self, path: Path, payloads: dict) -> Path:
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in payloads.items():
                archive.writestr(name, data)
        return path

    def _frozen(self, tmp: str, manifest: dict, receipt: dict, archive: Path, *extra: str):
        manifest_path = Path(tmp) / "manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        receipt_path = Path(tmp) / "receipt.json"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        return _run_cli(
            "--frozen-manifest", str(manifest_path),
            "--receipt", str(receipt_path),
            "--zip", str(archive), *extra,
        )

    def _repinned(self, tmp: str, name: str = "astrid-dev") -> tuple[dict, dict]:
        """The committed manifest and receipt, re-pinned onto a throwaway repo."""
        first, joined, pin = _repinned_repo(tmp, name)
        return _repinned(first, joined, pin)

    def test_a_placeholder_build_pin_is_rejected_on_its_own_code(self) -> None:
        placeholder = "f" * 40
        with tempfile.TemporaryDirectory() as tmp:
            archive = self._write(Path(tmp) / "writer.zip", cl.ZIP_ENTRY_PAYLOADS)
            manifest, receipt = self._repinned(tmp)
            # The placeholder is set on both sides, so the receipt and the
            # manifest still agree: only the pin itself can be wrong.
            manifest["build"]["agent"] = placeholder
            receipt["build"]["agent"] = placeholder
            result = self._frozen(tmp, manifest, receipt, archive, "--repo-dir", tmp)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL placeholder_build_pin:agent", result.stdout)
            self.assertNotIn("build_mismatch:agent", result.stdout)
            self.assertNotIn("provenance_build_mismatch", result.stdout)

    def test_a_record_whose_build_does_not_reach_the_pin_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp) / "astrid-dev"
            first, joined, pin = _repinned_repo(tmp)
            elsewhere = _orphan_commit(checkout, "a build the record's own does not reach")
            archive = self._write(Path(tmp) / "writer.zip", cl.ZIP_ENTRY_PAYLOADS)
            manifest, receipt = _repinned(first, joined, elsewhere)
            # The record's build is reached from the receipt pin, but the pin
            # does not contain the build the record joined.
            result = self._frozen(tmp, manifest, receipt, archive, "--repo-dir", tmp)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL provenance_build_mismatch:dev:r", result.stdout)
            self.assertNotIn("FAIL unjoined_build", result.stdout)
            # With a pin that contains the record's build, the same run passes.
            manifest, receipt = _repinned(first, joined, pin)
            result = self._frozen(tmp, manifest, receipt, archive, "--repo-dir", tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_a_zip_with_garbage_documents_is_rejected_on_its_own_code(self) -> None:
        payloads = dict(cl.ZIP_ENTRY_PAYLOADS)
        payloads["manifest.json"] = b"not json at all\n"
        payloads["timeline.json"] = b"{ truncated"
        with tempfile.TemporaryDirectory() as tmp:
            archive = self._write(Path(tmp) / "writer.zip", payloads)
            manifest, receipt = self._repinned(tmp)
            result = self._frozen(tmp, manifest, receipt, archive, "--repo-dir", tmp)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL zip_entry_invalid_json:manifest.json", result.stdout)
            self.assertIn("FAIL zip_entry_invalid_json:timeline.json", result.stdout)
            self.assertNotIn("zip_entry_missing:", result.stdout)
            self.assertNotIn("zip_entry_extra:", result.stdout)

    def test_a_zip_whose_descriptor_is_not_the_pin_is_rejected_on_its_own_code(self) -> None:
        other = "pg5-element-descriptor/v2"
        payloads = dict(cl.ZIP_ENTRY_PAYLOADS)
        payloads["manifest.json"] = json.dumps(
            {
                "format": "astrid.timeline/1",
                "timeline": "pg5-joined-timeline",
                "elements": [{"id": "pg5-graphic-a", "descriptor": other}],
            }
        ).encode("utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            archive = self._write(Path(tmp) / "writer.zip", payloads)
            manifest, receipt = self._repinned(tmp)
            result = self._frozen(tmp, manifest, receipt, archive, "--repo-dir", tmp)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"FAIL zip_descriptor_not_pinned:{other}", result.stdout)
            self.assertNotIn("zip_entry_content_mismatch:", result.stdout)
            self.assertNotIn("zip_entry_invalid_json:", result.stdout)

    def test_a_good_frozen_run_still_passes_every_hole(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            archive = self._write(Path(tmp) / "writer.zip", cl.ZIP_ENTRY_PAYLOADS)
            manifest, receipt = self._repinned(tmp)
            result = self._frozen(tmp, manifest, receipt, archive, "--repo-dir", tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK joined-replay against", result.stdout)

    def test_a_frozen_run_without_a_repo_dir_is_bad_usage(self) -> None:
        # R1.22: without the repositories the mode could print OK on a manifest
        # no build ever ran, so --repo-dir is mandatory, not optional.
        with tempfile.TemporaryDirectory() as tmp:
            archive = self._write(Path(tmp) / "writer.zip", cl.ZIP_ENTRY_PAYLOADS)
            manifest, receipt = self._repinned(tmp)
            result = self._frozen(tmp, manifest, receipt, archive)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)


# R1.22: the Lead's frozen Release 18 SHA tuple — `agent`, `app` and `runtime`
# resolved from the read-only local checkouts, `dev` from astrid-dev
# `origin/main`. A frozen manifest pins exactly these.
R18_TUPLE = {
    "agent": "db6f9b3532d120a35468609df3f115cf074de4bb",
    "app": "c319703525bb47373c358bc7a9cc2cf9e80bd677",
    "runtime": "ee56b544d1cee829fd08758c72971372826c29fa",
    "dev": "fdb2802ef75f5afe1ac6ebf76fa80a0b777ee4fd",
}


def _with_r18(manifest: dict, receipt: dict) -> tuple[dict, dict]:
    """Pin the real frozen Release 18 agent/app/runtime builds on both sides."""
    for field in ("agent", "app", "runtime"):
        manifest["build"][field] = R18_TUPLE[field]
        receipt["build"][field] = R18_TUPLE[field]
    return manifest, receipt


class FrozenR18TupleTest(unittest.TestCase):
    """R1.22: the frozen Release 18 tuple, and the honest ancestry direction.

    `verify_join_provenance` must ask whether the manifest's own `build[repo]`
    pin *contains* the record's build (`receipt ⊂ joining commit ⊂ frozen
    build`). R1.21 asked the reverse — whether the pin sat inside the joining
    commit — which fails every honest frozen run and accepts one whose pin is an
    ancestor of the join. The dev ancestry is exercised on throwaway
    repositories because `origin/main` cannot be materialised in a tmp dir, so
    the real dev pin is asserted as data and the chain is re-pinned onto commits
    this test creates itself.
    """

    def test_the_frozen_tuple_is_a_full_hex_pin_set(self) -> None:
        manifest = _film_manifest({**R18_TUPLE, "copy": {"revision": FILM_REVISION}})
        for field, commit in R18_TUPLE.items():
            self.assertRegex(commit, r"^[0-9a-f]{40}$")
            self.assertEqual(manifest["build"][field], commit)
        # The manifest is whole: the landed receipts and provenance records are
        # carried, so the R1.7 checks have something to run against.
        self.assertEqual(cl.check_join_provenance(manifest), [])

    def test_frozen_json_may_supply_the_receipts_and_provenance(self) -> None:
        # Defect 3a: the operator names the real main-reachable receipts and
        # provenance, so a frozen manifest can be honest about them.
        repo_of = {"swn7": "agent", "arc6": "agent", "pg4": "dev", "swn10a": "dev"}
        frozen = {**R18_TUPLE, "copy": {"revision": FILM_REVISION}}
        frozen["receipts"] = {name: R18_TUPLE[repo] for name, repo in repo_of.items()}
        frozen["provenance"] = [
            {"receipt": name, "repo": repo, "build": R18_TUPLE[repo], "source": "main", "ancestor": True}
            for name, repo in sorted(repo_of.items())
        ]
        manifest = _film_manifest(frozen)
        self.assertEqual(manifest["receipts"]["pg4"], R18_TUPLE["dev"])
        self.assertEqual(manifest["receipts"]["swn7"], R18_TUPLE["agent"])
        self.assertEqual(manifest["provenance"], frozen["provenance"])
        self.assertEqual(cl.check_join_provenance(manifest), [])

    def test_the_record_build_must_be_contained_in_the_frozen_pin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first, joined, pin = _repinned_repo(tmp)
            honest, _ = _repinned(first, joined, pin)
            self.assertEqual(cl.verify_join_provenance(tmp, honest), [])
            # A pin the record's build does not reach is a mismatch; R1.21's
            # reversed guard accepted this exact run.
            reversed_pin, _ = _repinned(first, joined, first)
            self.assertEqual(
                cl.verify_join_provenance(tmp, reversed_pin),
                ["provenance_build_mismatch:dev:r"],
            )

    def test_a_frozen_run_grades_the_r18_pins_on_a_throwaway_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first, joined, pin = _repinned_repo(tmp)
            archive = _writer_zip(tmp, cl.ZIP_ENTRY_PAYLOADS)
            manifest_path = Path(tmp) / "manifest.json"
            receipt_path = Path(tmp) / "receipt.json"

            def run(frozen_manifest: dict, frozen_receipt: dict) -> subprocess.CompletedProcess:
                manifest_path.write_text(json.dumps(frozen_manifest), encoding="utf-8")
                receipt_path.write_text(json.dumps(frozen_receipt), encoding="utf-8")
                return _run_cli(
                    "--frozen-manifest", str(manifest_path),
                    "--receipt", str(receipt_path), "--zip", str(archive),
                    "--repo-dir", tmp,
                )

            manifest, receipt = _with_r18(*_repinned(first, joined, pin))
            result = run(manifest, receipt)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK joined-replay against", result.stdout)
            # A pin that is an ancestor of the record's build is rejected on its
            # own code; R1.21's reversed guard would have accepted this run.
            manifest, receipt = _with_r18(*_repinned(first, joined, first))
            result = run(manifest, receipt)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL provenance_build_mismatch:dev:r", result.stdout)
            self.assertNotIn("FAIL unjoined_build", result.stdout)


def _writer_zip(tmp: str, payloads: dict, name: str = "pg5-timeline.zip") -> Path:
    """A real `export_timeline` archive built with stdlib `zipfile`."""
    path = Path(tmp) / name
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in payloads.items():
            archive.writestr(name, data)
    return path


FILM_REVISION = "tf4-saved-revision-0001"
_FILM_CACHE: dict = {}


def _film_recipe() -> dict:
    return cl.load_recipe()


def _film() -> dict:
    """The recipe-derived TF-4 film: plate, expected sections and archive bytes."""
    if not _FILM_CACHE:
        recipe = _film_recipe()
        derived = cl.derive_film(recipe)
        digest = derived["plate_sha256"]
        timeline = recipe["timeline"]
        descriptor = derived["portability"]["descriptor"]
        payloads = {
            "manifest.json": json.dumps(
                {
                    "format": "astrid.timeline/1",
                    "timeline": timeline,
                    "elements": [
                        {"id": graphic, "descriptor": descriptor}
                        for graphic in derived["target"]["graphic_ids"]
                    ],
                }
            ).encode("utf-8"),
            "timeline.json": json.dumps({"timeline": timeline, "fps": recipe["fps"]}).encode("utf-8"),
            f"media/{digest}": derived["plate"],
        }
        for source in derived["transcripts"]["declared"]:
            payloads[f"transcripts/{digest}.{source}.json"] = json.dumps(
                {"media_id": f"sha256:{digest}", "source_id": source}
            ).encode("utf-8")
        _FILM_CACHE.update(derived=derived, payloads=payloads)
    return _FILM_CACHE


def _film_payloads() -> dict:
    return dict(_film()["payloads"])


def _film_entry_names() -> list:
    return list(_film()["derived"]["portability"]["zip_entries"])


def _film_identity() -> dict:
    return {**_film()["derived"]["copy"], "revision": FILM_REVISION}


def _render_inputs() -> dict:
    """The render-side artifacts a joined replay of the TF-4 film writes."""
    derived = _film()["derived"]
    identity = _film_identity()
    return {
        "build": dict(cl._landed_receipts()["build"]),
        "target": copy.deepcopy(derived["target"]),
        "comparisons": {"pg4_cases": list(cl.JOIN_PG4_CASES), **copy.deepcopy(derived["comparisons"])},
        "saved_identity": dict(identity),
        "copy": {"status": "current", "identity": dict(identity)},
    }


def _import_inputs() -> dict:
    """The import-side artifacts of the same film, observed on the second install."""
    derived = _film()["derived"]
    pins = derived["portability"]
    return {
        "transcripts": {
            "present": list(derived["transcripts"]["declared"]),
            "opaque": list(derived["transcripts"]["excluded"]),
        },
        "portability": {
            "publication_media": list(pins["publication_media"]),
            "remaps": copy.deepcopy(pins["remaps"]),
            "project_pack_export": {
                "element": pins["project_pack_element"],
                "refused": True,
                "reason": "custom effects can't travel yet",
            },
            "descriptor": {"id": pins["descriptor"], "state": "matched", "imported": True},
            "binding": {"declared": cl.COPY_CONTRACT, "copy": derived["copy"]["clip"]},
            "admissions_on_open": 0,
            "executions_on_open": 0,
        },
    }


def _frozen_tuple() -> dict:
    """The Lead's frozen SHA tuple plus the one value the run generates."""
    build = cl._landed_receipts()["build"]
    frozen = {field: build[field] for field in ("dev", "agent", "app", "runtime")}
    frozen["copy"] = {"revision": FILM_REVISION}
    return frozen


def _film_manifest(frozen: dict | None = None) -> dict:
    return cl.build_pinned_manifest(frozen or _frozen_tuple(), _film_recipe())


def _explicit_frozen() -> dict:
    """FROZEN.json carrying every film value itself, with no recipe behind it."""
    derived = _film()["derived"]
    frozen = _frozen_tuple()
    for section in cl.FROZEN_FILM_FIELDS:
        frozen.setdefault(section, {}).update(copy.deepcopy(derived[section]))
    return frozen


def _frozen_problems(frozen, recipe=None) -> list:
    try:
        cl.build_pinned_manifest(frozen, recipe)
    except cl.FrozenPinError as exc:
        return exc.problems
    return []


class ReceiptProducerTest(unittest.TestCase):
    """R1.22: the receipt and frozen-manifest producers TF-4 was blocked on.

    `--frozen-manifest` had no real receipt or manifest to grade. The two
    builders turn the frozen SHA tuple into a `pg5.pinned-manifest/v1` and a
    real export ZIP plus the render and import artifacts into a
    `pg5.joined-receipt/v1`; each negative control is the good artifact with
    exactly one field changed and must fail on its own code, so removing that
    one guard makes its test fail and no other.
    """

    def test_a_frozen_tuple_yields_a_pinned_manifest(self) -> None:
        frozen = _frozen_tuple()
        manifest = _film_manifest(frozen)
        self.assertEqual(manifest["schema"], cl.JOIN_MANIFEST_SCHEMA)
        for field in ("dev", "agent", "app", "runtime"):
            self.assertEqual(manifest["build"][field], frozen[field])
        # The manifest is whole: the landed receipts and provenance records are
        # carried, so the R1.7 provenance guard has something to check.
        self.assertEqual(cl.check_join_provenance(manifest), [])
        # The film sections are the recipe's, not the synthetic film's.
        recipe = _film_recipe()
        self.assertEqual(manifest["target"]["project"], recipe["project"])
        self.assertEqual(manifest["target"]["timeline"], recipe["timeline"])
        self.assertEqual(manifest["copy"]["revision"], FILM_REVISION)
        self.assertEqual(manifest["copy"]["renderer"], "remotion-js")

    def test_a_real_export_zip_yields_a_joined_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            imports = _import_inputs()
            # The archive is the source of the entry list: a bogus list the
            # import artifacts assert is overwritten by what the ZIP holds.
            imports["portability"]["zip_entries"] = ["bogus.json"]
            receipt = cl.build_joined_receipt(archive, _render_inputs(), imports)
            self.assertEqual(receipt["schema"], cl.JOIN_RECEIPT_SCHEMA)
            self.assertEqual(receipt["portability"]["zip_entries"], _film_entry_names())
            self.assertEqual(receipt["portability"]["zip"], str(archive))
            # `archive_format` is read from the archive's own `manifest.json`,
            # not taken on trust from the render artifacts.
            self.assertEqual(receipt["build"]["archive_format"], "astrid.timeline/1")

    def test_the_built_receipt_round_trips_through_compare_join(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            manifest = _film_manifest()
            receipt = cl.build_joined_receipt(archive, _render_inputs(), _import_inputs())
            result = cl.compare_join(receipt, manifest, archive)
            self.assertEqual(result["problems"], [])
            self.assertTrue(result["ok"])
            # The receipt names its archive, so the comparison verifies the
            # pinned entries against the real ZIP even without `zip_path`.
            self.assertTrue(cl.compare_join(receipt, manifest)["ok"])

    def test_a_tampered_receipt_is_rejected_on_its_own_code(self) -> None:
        # Guard: `check_build`. Only the receipt's own build field moves, so
        # this fails on `build_mismatch:app` alone; the manifest stays whole.
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            manifest = _film_manifest()
            receipt = cl.build_joined_receipt(archive, _render_inputs(), _import_inputs())
            self.assertEqual(cl.compare_join(receipt, manifest, archive)["problems"], [])
            tampered = copy.deepcopy(receipt)
            tampered["build"]["app"] = "0" * 40
            problems = cl.compare_join(tampered, manifest, archive)["problems"]
            self.assertIn("build_mismatch:app", problems)
            self.assertNotIn(
                "build_mismatch:app", cl.compare_join(receipt, manifest, archive)["problems"]
            )
            self.assertNotIn("invalid_pinned_receipt:swn7", problems)

    def test_a_tampered_manifest_is_rejected_on_its_own_code(self) -> None:
        # Guard: `check_join_provenance`, which reads the manifest alone. The
        # receipt is untouched, and `compare_join` cannot see this fault.
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            manifest = _film_manifest()
            receipt = cl.build_joined_receipt(archive, _render_inputs(), _import_inputs())
            self.assertEqual(cl.check_join_provenance(manifest), [])
            tampered = copy.deepcopy(manifest)
            tampered["receipts"]["swn7"] = "not-a-commit"
            problems = cl.check_join_provenance(tampered)
            self.assertIn("invalid_pinned_receipt:swn7", problems)
            self.assertNotIn("invalid_pinned_receipt:swn7", cl.check_join_provenance(manifest))
            self.assertEqual(cl.compare_join(receipt, tampered, archive)["problems"], [])

    def test_a_manifest_build_pin_change_is_rejected_on_its_own_code(self) -> None:
        # Guard: `check_build`, seen from the manifest side: the manifest pins a
        # different pack, so the good receipt no longer matches it.
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            manifest = _film_manifest()
            receipt = cl.build_joined_receipt(archive, _render_inputs(), _import_inputs())
            tampered = copy.deepcopy(manifest)
            tampered["build"]["rendering_pack"] = "0.9.0"
            problems = cl.compare_join(receipt, tampered, archive)["problems"]
            self.assertIn("build_mismatch:rendering_pack", problems)
            self.assertNotIn(
                "build_mismatch:rendering_pack",
                cl.compare_join(receipt, manifest, archive)["problems"],
            )

    def test_the_receipt_is_verified_against_the_archive_it_names(self) -> None:
        # Guard: `check_zip_entries`. A receipt whose entries came from the real
        # archive is rejected when the bytes no longer hash to their names.
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            manifest = _film_manifest()
            receipt = cl.build_joined_receipt(archive, _render_inputs(), _import_inputs())
            media = _film_entry_names()[2]
            payloads = _film_payloads()
            payloads[media] = b"mutated\n"
            tampered = _writer_zip(tmp, payloads, "tampered.zip")
            problems = cl.compare_join(receipt, manifest, tampered)["problems"]
            self.assertIn(f"zip_entry_digest_mismatch:{media}", problems)
            self.assertEqual(cl.compare_join(receipt, manifest, archive)["problems"], [])


def _avi_walk(data: bytes) -> dict:
    """Read a RIFF AVI back with stdlib `struct`: streams, frame count and chunks."""
    import struct

    assert data[:4] == b"RIFF" and data[8:12] == b"AVI "
    assert struct.unpack("<I", data[4:8])[0] == len(data) - 8
    found = {"video": [], "audio": 0, "index": 0, "main": None, "strh": []}

    def walk(start: int, end: int) -> None:
        pos = start
        while pos < end:
            tag = data[pos:pos + 4]
            size = struct.unpack("<I", data[pos + 4:pos + 8])[0]
            body = data[pos + 8:pos + 8 + size]
            if tag == b"LIST":
                walk(pos + 12, pos + 8 + size)
            elif tag == b"avih":
                found["main"] = struct.unpack("<14I", body)
            elif tag == b"strh":
                found["strh"].append(body[:4])
            elif tag == b"00db":
                found["video"].append(body)
            elif tag == b"01wb":
                found["audio"] += len(body) // 2
            elif tag == b"idx1":
                found["index"] = size // 16
            pos += 8 + size + (size & 1)

    walk(12, len(data))
    return found


class RealFilmRecipeTest(unittest.TestCase):
    """R1.24: the committed TF-4 recipe fixes the expected film before the run."""

    def test_the_plate_is_a_real_numbered_avi_with_a_pinned_digest(self) -> None:
        recipe = _film_recipe()
        plate = cl.build_plate_avi(recipe)
        self.assertEqual(plate, cl.build_plate_avi(recipe))
        self.assertEqual(hashlib.sha256(plate).hexdigest(), recipe["plate"]["sha256"])
        walked = _avi_walk(plate)
        self.assertEqual(walked["strh"], [b"vids", b"auds"])
        self.assertEqual(walked["main"][4], 144)
        self.assertEqual(len(walked["video"]), 144)
        self.assertEqual(walked["audio"], 288000)
        self.assertEqual(walked["index"], 288)
        # Frame N is gray level N: the SWN-7 source frames read their own number.
        for frame in (24, 83, 95):
            self.assertEqual(set(walked["video"][frame]), {frame})

    def test_a_changed_plate_spec_no_longer_matches_the_pinned_digest(self) -> None:
        recipe = copy.deepcopy(_film_recipe())
        recipe["plate"]["width"] = 20
        with self.assertRaises(cl.FrozenPinError) as caught:
            cl.derive_film(recipe)
        self.assertTrue(caught.exception.problems[0].startswith("recipe_plate_digest_mismatch:"))

    def test_the_expected_film_is_derived_from_the_recipe_alone(self) -> None:
        recipe = _film_recipe()
        derived = _film()["derived"]
        digest = derived["plate_sha256"]
        self.assertEqual(derived["target"]["graphic_ids"], ["tf4-graphic-a", "tf4-graphic-b"])
        self.assertEqual(
            derived["portability"]["zip_entries"],
            [
                "manifest.json",
                "timeline.json",
                f"media/{digest}",
                f"transcripts/{digest}.tf4-transcript-main.json",
            ],
        )
        self.assertEqual(
            derived["copy"]["snapshot"],
            cl.snapshot_digest(
                recipe["remotion"]["props"], {"plate": "tf4-plate"}, cl.PROFILE_NAME
            ),
        )
        self.assertEqual(derived["comparisons"]["frames"]["71"], [95, 95, 95])
        self.assertEqual(derived["comparisons"]["frames"]["143"], [0, 0, 0])
        self.assertEqual(derived["comparisons"]["score_samples_per_channel"], 288000)
        # Nothing the film pins is the synthetic film's.
        synthetic = cl.build_join_manifest()
        self.assertNotEqual(derived["copy"]["snapshot"], synthetic["copy"]["snapshot"])
        self.assertNotEqual(derived["copy"]["renderer"], synthetic["copy"]["renderer"])
        self.assertTrue(set(derived["portability"]["zip_entries"][2:]).isdisjoint(cl.ZIP_ENTRY_NAMES))

    def test_the_synthetic_film_cannot_stand_in_for_the_real_one(self) -> None:
        # The real film's manifest rejects the plan-tip archive and receipt.
        manifest = _film_manifest()
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, cl.ZIP_ENTRY_PAYLOADS)
            result = cl.compare_join(cl._join_receipt(), manifest, archive)
        self.assertFalse(result["ok"])
        self.assertIn("target_swapped:timeline", result["problems"])
        self.assertIn("identity_not_pinned:renderer", result["problems"])

    def test_a_receipt_off_the_saved_revision_fails_on_the_pinned_revision(self) -> None:
        # The run-generated revision is pinned from the saved copy: a later or
        # older render cannot be graded against it.
        manifest = _film_manifest()
        with tempfile.TemporaryDirectory() as tmp:
            archive = _writer_zip(tmp, _film_payloads())
            receipt = cl.build_joined_receipt(archive, _render_inputs(), _import_inputs())
            self.assertEqual(cl.compare_join(receipt, manifest, archive)["problems"], [])
            receipt["copy"]["identity"]["revision"] = "tf4-older-revision"
            problems = cl.compare_join(receipt, manifest, archive)["problems"]
        self.assertIn("identity_not_pinned:revision", problems)
        self.assertIn("stale_presented_as_current", problems)


class FrozenFilmFailClosedTest(unittest.TestCase):
    """R1.24: `build_pinned_manifest` never grades the synthetic film.

    Each case changes one thing in an otherwise whole FROZEN.json and must
    raise exactly its own code, so removing one guard fails one test.
    """

    def test_a_bare_commit_tuple_names_every_missing_film_value(self) -> None:
        build = cl._landed_receipts()["build"]
        bare = {field: build[field] for field in ("dev", "agent", "app", "runtime")}
        expected = [
            f"frozen_pin_missing:{section}.{field}"
            for section, fields in cl.FROZEN_FILM_FIELDS.items()
            for field in fields
        ]
        self.assertEqual(_frozen_problems(bare), expected)
        # With the recipe only the run-generated revision is left to supply.
        self.assertEqual(_frozen_problems(bare, _film_recipe()), ["frozen_pin_missing:copy.revision"])

    def test_the_cli_refuses_a_bare_tuple_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            frozen_path = Path(tmp) / "frozen.json"
            bare = _frozen_tuple()
            del bare["copy"]
            frozen_path.write_text(json.dumps(bare), encoding="utf-8")
            out = Path(tmp) / "manifest.json"
            result = _run_cli("--emit-pinned-manifest", str(out), "--frozen", str(frozen_path))
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL frozen_pin_missing:target.project", result.stdout)
            self.assertFalse(out.exists())

    def test_an_explicit_frozen_film_builds_without_a_recipe(self) -> None:
        self.assertEqual(_frozen_problems(_explicit_frozen()), [])
        manifest = cl.build_pinned_manifest(_explicit_frozen())
        self.assertEqual(manifest["target"]["project"], _film_recipe()["project"])
        self.assertNotIn("pg5-graphic-a", json.dumps(manifest["target"]))

    def test_each_synthetic_value_is_refused_on_its_own_code(self) -> None:
        synthetic = cl.build_join_manifest()
        cases = {
            "target.project": ("target", "project", synthetic["target"]["project"]),
            "target.timeline": ("target", "timeline", synthetic["target"]["timeline"]),
            "target.graphic_ids": ("target", "graphic_ids", ["tf4-graphic-a", "pg5-graphic-b"]),
            "copy.revision": ("copy", "revision", "rev-B"),
            "copy.renderer": ("copy", "renderer", "py-fixture-rgba"),
            "copy.snapshot": ("copy", "snapshot", synthetic["copy"]["snapshot"]),
            "copy.checked_sources": ("copy", "checked_sources", ["tf4-plate", "pg5-transcript-main"]),
            "transcripts.declared": ("transcripts", "declared", ["pg5-transcript-main"]),
            "transcripts.excluded": ("transcripts", "excluded", ["pg5-draft-transcript"]),
            "portability.zip_entries": (
                "portability", "zip_entries", [*_film_entry_names()[:3], cl.ZIP_ENTRY_NAMES[3]],
            ),
            "portability.publication_media": (
                "portability", "publication_media", ["pg5-plate"],
            ),
            "portability.descriptor": ("portability", "descriptor", "pg5-element-descriptor/v1"),
        }
        for label, (section, field, value) in cases.items():
            with self.subTest(label):
                for recipe in (None, _film_recipe()):
                    frozen = _explicit_frozen()
                    frozen[section][field] = value
                    got = _frozen_problems(frozen, recipe)
                    if recipe is None or (section, field) == ("copy", "revision"):
                        self.assertEqual(got, [f"frozen_pin_synthetic:{label}"])
                    else:
                        # The recipe derives this value, so a frozen one that
                        # differs is refused as contradicting it.
                        self.assertEqual(got, [f"frozen_pin_contradicts_recipe:{label}"])

    def test_the_synthetic_plate_digest_is_refused(self) -> None:
        frozen = _explicit_frozen()
        digest = cl.zip_sha256(cl.ZIP_PLATE_BYTES)
        frozen["portability"]["zip_entries"] = ["manifest.json", "timeline.json", f"media/{digest}"]
        self.assertEqual(_frozen_problems(frozen), ["frozen_pin_synthetic:portability.zip_entries"])

    def test_each_omitted_value_is_refused_on_its_own_code(self) -> None:
        for section, fields in cl.FROZEN_FILM_FIELDS.items():
            for field in fields:
                with self.subTest(f"{section}.{field}"):
                    frozen = _explicit_frozen()
                    del frozen[section][field]
                    self.assertEqual(
                        _frozen_problems(frozen), [f"frozen_pin_missing:{section}.{field}"]
                    )
        frozen = _explicit_frozen()
        frozen["copy"]["checked_sources"] = []
        self.assertEqual(_frozen_problems(frozen), ["frozen_pin_missing:copy.checked_sources"])
        frozen = _explicit_frozen()
        del frozen["target"]
        self.assertEqual(
            _frozen_problems(frozen),
            [f"frozen_pin_missing:target.{field}" for field in cl.FROZEN_FILM_FIELDS["target"]],
        )

    def test_a_build_commit_may_not_fall_back_to_the_plan_tip(self) -> None:
        frozen = _explicit_frozen()
        del frozen["agent"]
        self.assertEqual(_frozen_problems(frozen), ["frozen_pin_missing:build.agent"])

    def test_the_contract_fixed_values_are_not_synthetic(self) -> None:
        manifest = cl.build_pinned_manifest(_explicit_frozen())
        self.assertEqual(manifest["copy"]["contract"], cl.COPY_CONTRACT)
        self.assertEqual(manifest["portability"]["admissions_on_open"], 0)
        self.assertEqual(manifest["portability"]["project_pack_element"], "project_stage")


class CliTest(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return _run_cli(*args)

    def test_cli_good_and_bad_sample(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.json"
            good.write_text(json.dumps(_case("py-fixture-rgba")), encoding="utf-8")
            result = self._run(str(good))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK py-fixture-rgba", result.stdout)
            bad_sample = _case("py-fixture-rgba")
            bad_sample["actual"]["frames"][2] = _shifted_frame(
                bad_sample["actual"]["frames"][2], 2
            )
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps(bad_sample), encoding="utf-8")
            result = self._run(str(bad))
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL shifted_alpha@2", result.stdout)

    def test_cli_fixture_and_emit_round_trip(self) -> None:
        result = self._run("--fixture", str(HERE / "samples.json"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            emitted = Path(tmp) / "samples.json"
            result = self._run("--emit-fixture", str(emitted))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(emitted.read_text(encoding="utf-8")), FIXTURE)

    def test_cli_join_and_emit_round_trip(self) -> None:
        result = self._run("--join", str(HERE / "join.json"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("OK joined-replay", result.stdout)
        self.assertIn(
            "OK rejected mismatched-build (build_mismatch:rendering_pack)", result.stdout
        )
        with tempfile.TemporaryDirectory() as tmp:
            emitted = Path(tmp) / "join.json"
            result = self._run("--emit-join", str(emitted))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(emitted.read_text(encoding="utf-8")), JOIN)

    def test_cli_rejects_a_tampered_join(self) -> None:
        fixture = copy.deepcopy(JOIN)
        fixture["receipt"]["build"]["app"] = "0" * 40
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "join.json"
            path.write_text(json.dumps(fixture), encoding="utf-8")
            result = self._run("--join", str(path))
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL join_receipt_not_good:build_mismatch:app", result.stdout)

    def test_cli_frozen_manifest_judges_a_receipt_and_leaves_the_file_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest, receipt = _repinned(*_repinned_repo(tmp))
            frozen = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
            manifest_path = Path(tmp) / "manifest.json"
            manifest_path.write_text(frozen, encoding="utf-8")
            receipt_path = Path(tmp) / "receipt.json"
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")

            archive_path = Path(tmp) / "writer.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                for name, data in cl.ZIP_ENTRY_PAYLOADS.items():
                    archive.writestr(name, data)

            def run() -> subprocess.CompletedProcess:
                return self._run(
                    "--frozen-manifest", str(manifest_path),
                    "--receipt", str(receipt_path),
                    "--zip", str(archive_path),
                    "--repo-dir", tmp,
                )

            result = run()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK joined-replay against", result.stdout)
            # The manifest is read, never rebuilt: the file is unchanged and a
            # manifest the checker would never write still decides the verdict.
            self.assertEqual(manifest_path.read_text(encoding="utf-8"), frozen)

            tampered = copy.deepcopy(receipt)
            tampered["build"]["app"] = "0" * 40
            receipt_path.write_text(json.dumps(tampered), encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL build_mismatch:app", result.stdout)

            drifted = copy.deepcopy(manifest)
            drifted["build"]["rendering_pack"] = "0.9.0"
            manifest_path.write_text(json.dumps(drifted), encoding="utf-8")
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            result = run()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("FAIL build_mismatch:rendering_pack", result.stdout)

            # --receipt, --zip and --repo-dir are all mandatory: without the
            # caller's own receipt or archive the mode would grade this script's
            # built pins or skip the entries the archive actually holds, and
            # without the repositories it could accept a manifest no build ran.
            manifest_path.write_text(frozen, encoding="utf-8")
            result = self._run("--frozen-manifest", str(manifest_path))
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            result = self._run(
                "--frozen-manifest", str(manifest_path), "--receipt", str(receipt_path)
            )
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            result = self._run(
                "--frozen-manifest", str(manifest_path), "--zip", str(archive_path)
            )
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            result = self._run(
                "--frozen-manifest", str(manifest_path),
                "--receipt", str(receipt_path), "--zip", str(archive_path),
            )
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

            result = self._run("--frozen-manifest")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            result = self._run("--frozen-manifest", str(manifest_path), "--receipt")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_cli_frozen_manifest_verifies_a_real_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest, receipt = _repinned(*_repinned_repo(tmp))
            manifest_path = Path(tmp) / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            receipt_path = Path(tmp) / "receipt.json"
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            good = Path(tmp) / "good.zip"
            with zipfile.ZipFile(good, "w") as archive:
                for name, data in cl.ZIP_ENTRY_PAYLOADS.items():
                    archive.writestr(name, data)

            result = self._run(
                "--frozen-manifest", str(manifest_path),
                "--receipt", str(receipt_path),
                "--zip", str(good),
                "--repo-dir", tmp,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            bad = Path(tmp) / "bad.zip"
            media = cl.ZIP_ENTRY_NAMES[2]
            with zipfile.ZipFile(bad, "w") as archive:
                for name, data in cl.ZIP_ENTRY_PAYLOADS.items():
                    archive.writestr(name, b"mutated\n" if name == media else data)

            result = self._run(
                "--frozen-manifest", str(manifest_path),
                "--receipt", str(receipt_path),
                "--zip", str(bad),
                "--repo-dir", tmp,
            )
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"FAIL zip_entry_digest_mismatch:{media}", result.stdout)

    def test_cli_emits_the_receipt_and_manifest_then_the_frozen_comparator_accepts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dev_first, dev_joined, dev_pin = _repinned_repo(tmp)
            agent_first, agent_joined, agent_pin = _repinned_repo(tmp, "astrid-agent")
            archive = _writer_zip(tmp, _film_payloads())
            render = _render_inputs()
            render["build"]["dev"] = dev_pin
            render["build"]["agent"] = agent_pin
            render_path = Path(tmp) / "render.json"
            render_path.write_text(json.dumps(render), encoding="utf-8")
            import_path = Path(tmp) / "import.json"
            import_path.write_text(json.dumps(_import_inputs()), encoding="utf-8")
            # FROZEN.json names the real main-reachable receipts and provenance
            # (R1.22), so the emitted manifest is gradeable on the frozen build
            # rather than carrying this script's plan-tip dev records.
            frozen = _frozen_tuple()
            frozen["dev"] = dev_pin
            frozen["agent"] = agent_pin
            frozen["receipts"] = {
                "pg4": dev_first, "swn10a": dev_first, "swn7": agent_first, "arc6": agent_first,
            }
            frozen["provenance"] = [
                {"receipt": "pg4", "repo": "dev", "build": dev_joined, "source": "throwaway", "ancestor": True},
                {"receipt": "swn10a", "repo": "dev", "build": dev_joined, "source": "throwaway", "ancestor": True},
                {"receipt": "swn7", "repo": "agent", "build": agent_joined, "source": "throwaway", "ancestor": True},
                {"receipt": "arc6", "repo": "agent", "build": agent_joined, "source": "throwaway", "ancestor": True},
            ]
            frozen_path = Path(tmp) / "frozen.json"
            frozen_path.write_text(json.dumps(frozen), encoding="utf-8")
            manifest_path = Path(tmp) / "manifest.json"
            receipt_path = Path(tmp) / "receipt.json"

            result = self._run(
                "--emit-pinned-manifest", str(manifest_path), "--frozen", str(frozen_path),
                "--recipe", str(HERE / "tf4_recipe.json"),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(f"Wrote {manifest_path}", result.stdout)
            result = self._run(
                "--emit-receipt", str(receipt_path), "--zip", str(archive),
                "--render", str(render_path), "--import", str(import_path),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema"], cl.JOIN_MANIFEST_SCHEMA)
            self.assertEqual(receipt["schema"], cl.JOIN_RECEIPT_SCHEMA)

            # The produced pair is exactly what the frozen comparator grades.
            result = self._run(
                "--frozen-manifest", str(manifest_path),
                "--receipt", str(receipt_path), "--zip", str(archive),
                "--repo-dir", tmp,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK joined-replay against", result.stdout)

            # A missing argument is bad usage, not a silent green run.
            for args in (
                ("--emit-pinned-manifest", str(manifest_path)),
                ("--emit-receipt", str(receipt_path), "--zip", str(archive)),
            ):
                result = self._run(*args)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
