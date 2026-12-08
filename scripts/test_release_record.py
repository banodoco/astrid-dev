"""Focused proof of the R16+ Final release record contract."""
import contextlib
import hashlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import checks
import release_record as rr
from records import release_brief

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "release-record"
RECORD = (FIXTURES / "16.md.txt").read_text(encoding="utf-8")
EXPECTED = (FIXTURES / "rendered-manifest.json").read_bytes()
SOURCE = json.loads(EXPECTED)["source"]["sha"]


def record_with(**changes):
    payload = rr._payload(release_brief(RECORD))
    payload.update(changes)
    start = RECORD.index("\x60\x60\x60json\n") + len("\x60\x60\x60json\n")
    end = RECORD.index("\n\x60\x60\x60", start)
    return RECORD[:start] + json.dumps(payload, indent=2) + RECORD[end:]


def step_record(kind, version):
    versions = rr._payload(release_brief(RECORD))["versions"]
    versions["16"] = version
    return record_with(kind=kind, version=version, versions=versions).replace(
        "**Kind:** minor", f"**Kind:** {kind}")


class FinalRecordTests(unittest.TestCase):
    def test_adopted_release_12_matches_original_manifest(self):
        # The digest is from the original publication/gate receipt, not from
        # the adopted record. Reconstruct the historical manifest, not an R16
        # render with newly added metadata.
        body = (rr.ROOT / "releases/12.md").read_text(encoding="utf-8")
        brief = release_brief(body)
        self.assertEqual(brief["state"], "Final")
        self.assertEqual(brief["number"], "12")
        p = rr._payload(brief)
        self.assertEqual(p["release"], 12)
        self.assertEqual(p["version"], 12)
        self.assertEqual(p["app"], "237b28be935af49c23464fa6ca1cf30db67ebaa0")
        self.assertIsNone(p["required"])
        expected_hash = "1f3cd5b0b06579a035adf42e62e953edca07042554fd7e8af6f357a3e0bc69f1"
        self.assertEqual(p["evidence"]["manifest_sha256"], expected_hash)
        self.assertEqual(p["evidence"]["manifest_blob"], "1148bd608f355465a9d4beb343fad4ba563825f0")
        self.assertEqual(p["evidence"]["canary"],
                         "https://github.com/banodoco/astrid-app/actions/runs/43155773142")
        original = {
            "schema_version": p["schema_version"],
            "release": p["release"],
            "agent": {"sha": p["agent"]},
            "runtime": {"sha": p["runtime"], "schema_digest": p["runtime_schema_digest"]},
            "tools": p["tools"],
            "vibecomfy": p["vibecomfy"],
            "lifecycle": p["lifecycle"],
        }
        raw = (json.dumps(original, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), expected_hash)

    def test_adopted_release_13_matches_original_manifest(self):
        body = (rr.ROOT / "releases/13.md").read_text(encoding="utf-8")
        brief = release_brief(body)
        self.assertEqual((brief["number"], brief["state"]), ("13", "Final"))
        p = rr._payload(brief)
        self.assertEqual((p["release"], p["version"], p["kind"]), (13, "0.0.13", "full"))
        self.assertEqual(p["app"], "d7d48cfe3891d490b740e017081ae558970cd56e")
        self.assertEqual(p["required"]["release"], 13)
        expected_hash = "29dc13cf7c8d9e7553b4fb8a3f357199bfc80885e55775c6aea6a91e0a163483"
        self.assertEqual(p["evidence"]["manifest_sha256"], expected_hash)
        self.assertEqual(p["evidence"]["manifest_blob"], "d1f7640c060ab60b7c8d5011b30f6278f1d3ae21")
        self.assertEqual(p["evidence"]["canary"],
                         "https://github.com/banodoco/astrid-app/actions/runs/43760624263")
        self.assertEqual(p["evidence"]["publication_receipt"],
                         "https://github.com/banodoco/astrid-dev/blob/8fe45c12044356916f430b1cca1ccbdbabb000a3/releases/13/decisions.md")
        original = {
            "schema_version": p["schema_version"],
            "release": p["release"],
            "agent": {"sha": p["agent"]},
            "runtime": {"sha": p["runtime"], "schema_digest": p["runtime_schema_digest"]},
            "tools": p["tools"],
            "vibecomfy": p["vibecomfy"],
            "lifecycle": p["lifecycle"],
            "required": p["required"],
        }
        raw = (json.dumps(original, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), expected_hash)
        self.assertEqual(rr.final_errors(13, body), [])
        self.assertEqual(rr.final_version(body), "0.0.13")

    def test_r15_historical_draft_disposition_is_exact_and_interior_only(self):
        def brief(n, state):
            return f"# Release {n} — Fixture\n\n**Release:** {n}\n**State:** {state}\n"

        actual = (rr.ROOT / "releases/15.md").read_text(encoding="utf-8")
        marker = ("**Historical Draft disposition:** No publication-time freeze receipt exists "
                  "([owner decision, 5 Dec 2026](https://github.com/banodoco/astrid-dev/pull/2941)).")
        self.assertEqual(rr.R15_HISTORICAL_DRAFT_DISPOSITION, marker)
        self.assertEqual(release_brief(actual)["state"], "Draft")
        self.assertEqual(release_brief(actual)["sections"]["Publication"].splitlines().count(marker), 1)
        self.assertFalse(release_brief(actual)["issues_frozen"])
        finals = {14: brief(14, "Final"), 16: brief(16, "Final")}
        self.assertEqual(rr.finalized_number_errors(finals | {15: actual}), [])
        gap = ["finalized release number gap: 15 must be Final between 14 and 16"]
        for invalid in (
            None,
            actual.replace(marker, ""),
            actual.replace(marker, marker + "\n" + marker),
            actual.replace("**Release:** 15", "**Release:** 14", 1),
            actual.replace("# Release 15", "# Release 14", 1),
            actual.replace("**State:** Draft", "**State:** Draft\n**State:** Final", 1),
            actual.replace(marker, "") + "\n## Notes\n\n" + marker + "\n",
            actual.replace("Not pinned. A Draft is a strategy document", "Pinned. A Draft is a strategy document", 1),
        ):
            with self.subTest(case=invalid is None):
                candidate = finals if invalid is None else finals | {15: invalid}
                self.assertEqual(rr.finalized_number_errors(candidate), gap)
        self.assertTrue(rr.finalized_number_errors({
            12: brief(12, "Final"), 13: brief(13, "Draft"), **finals, 15: actual,
        }))
        self.assertTrue(rr.finalized_number_errors({
            14: finals[14], 15: actual, 17: brief(17, "Final"),
        }))
        self.assertTrue(rr.finalized_number_errors({
            14: finals[14], 15: actual, 16: brief(16, "Draft"), 17: brief(17, "Final"),
        }))
        misplaced = brief(13, "Draft") + "\n## Publication\n\nNot pinned.\n\n" + marker + "\n"
        self.assertEqual(rr.finalized_number_errors({
            12: brief(12, "Final"), 13: misplaced, 14: finals[14], 15: actual,
            16: finals[16],
        }), ["finalized release number gap: 13 must be Final between 12 and 14"])
        self.assertEqual(rr.finalized_number_errors({12: brief(12, "Final"), 15: actual}), [])
        self.assertEqual(rr.finalized_number_errors({15: actual, 18: brief(18, "Final")}), [])

    def test_r15_disposition_does_not_bypass_draft_final_freshness(self):
        from check_docs import release_errors
        from release_status import validate_change

        actual = (rr.ROOT / "releases/15.md").read_text(encoding="utf-8")
        self.assertEqual(validate_change(rr.ROOT, 15, actual, actual), [])
        final = actual.replace("**State:** Draft", "**State:** Final", 1)
        self.assertIn("plan status snapshot is stale or edited; regenerate with release status --refresh while Draft",
                      validate_change(rr.ROOT, 15, actual, final))
        self.assertIn("releases/15.md: Final Issues block must be frozen",
                      release_errors("15.md", final, root=rr.ROOT))
        self.assertEqual(rr.final_version(actual), None)
        with self.assertRaisesRegex(ValueError, "Final record"):
            rr.render(15, actual, SOURCE)

    def test_finalized_number_continuity(self):
        def brief(n, state):
            return f"# Release {n} — Fixture\n\n**Release:** {n}\n**State:** {state}\n"
        self.assertEqual(rr.finalized_number_errors({}), [])
        self.assertEqual(rr.finalized_number_errors({12: brief(12, "Draft")}), [])
        self.assertEqual(rr.finalized_number_errors({12: brief(12, "Draft"),
                                                     13: brief(13, "Final"),
                                                     14: brief(14, "Final"),
                                                     15: brief(15, "Draft")}), [])
        self.assertEqual(rr.finalized_number_errors({14: brief(14, "Final"),
                                                     12: brief(12, "Final"),
                                                     13: brief(13, "Draft")}),
                         ["finalized release number gap: 13 must be Final between 12 and 14"])
        self.assertEqual(rr.finalized_number_errors({12: brief(12, "Final"),
                                                     15: brief(15, "Final"),
                                                     17: brief(17, "Final")}),
                         ["finalized release number gap: 13-14 must be Final between 12 and 15",
                          "finalized release number gap: 16 must be Final between 15 and 17"])

    def test_fixture_and_exact_render_bytes(self):
        from check_docs import release_errors

        self.assertEqual(release_errors("16.md", RECORD), [])
        self.assertEqual(rr.final_errors(16, RECORD, "0.0.15"), [])
        self.assertEqual(rr.render(16, RECORD, SOURCE, "0.0.15").encode("utf-8"), EXPECTED)

    def test_non_semver_version(self):
        for value in (16, "0.1", "01.1.0", "0.1.0-beta", "0.1.0+build"):
            with self.subTest(value=value):
                self.assertTrue(any("version must be x.y.z" in e for e in
                                    rr.final_errors(16, record_with(version=value))))

    def test_kind_steps(self):
        for kind, valid, invalid in (
            ("patch", "0.0.16", "0.0.17"),
            ("minor", "0.1.0", "0.2.0"),
            ("major", "1.0.0", "2.0.0"),
        ):
            with self.subTest(kind=kind):
                self.assertEqual(rr.final_errors(16, step_record(kind, valid), "0.0.15"), [])
                errors = rr.final_errors(16, step_record(kind, invalid), "0.0.15")
                self.assertTrue(any(f"for {kind} after" in e for e in errors), errors)
        self.assertEqual(rr.final_errors(16, step_record("major", "3.0.0"), "2.4.9"), [])
        self.assertEqual(rr.final_errors(16, step_record("minor", "2.5.0"), "2.4.9"), [])

    def test_kind_must_match_explicit_header(self):
        self.assertIn("kind must match **Kind**", rr.final_errors(16, record_with(kind="patch")))
        self.assertIn("kind must match **Kind**", rr.final_errors(
            16, RECORD.replace("**Kind:** minor\n", "")))

    def test_pins(self):
        for key in ("app", "agent", "runtime"):
            for value in ("a" * 39, "A" * 40, "g" * 40, 1):
                with self.subTest(key=key, value=value):
                    self.assertTrue(any(e.startswith(key + " must") for e in
                                        rr.final_errors(16, record_with(**{key: value}))))
        for digest in ("sha256:" + "a" * 63, "sha256:" + "g" * 64, "a" * 64):
            self.assertTrue(any(e.startswith("runtime_schema_digest") for e in
                                rr.final_errors(16, record_with(runtime_schema_digest=digest))))

    def test_required(self):
        self.assertEqual(rr.final_errors(16, record_with(required=None)), [])
        zero = {"release": 0, "reason": "No floor yet"}
        self.assertEqual(rr.final_errors(16, record_with(required=zero)), [])
        # Use the actual renderer for every floor representation, retaining the D3
        # fixture byte-for-byte. Null is a record-only spelling, not a manifest value.
        expected = json.loads(EXPECTED)
        no_floor = rr.render(16, record_with(required=None), SOURCE)
        self.assertEqual(json.loads(no_floor), {k: v for k, v in expected.items() if k != "required"})
        self.assertEqual(json.loads(rr.render(16, record_with(required=zero), SOURCE)),
                         dict(expected, required=zero))
        # Pin the complete rendered representations consumed by the App readers.
        # The D3 fixture is shared byte-for-byte with the App; the variants change
        # only the required field and must preserve every other rendered byte.
        for floor, manifest in ((None, {k: v for k, v in expected.items() if k != "required"}),
                                (zero, dict(expected, required=zero))):
            with self.subTest(floor=floor):
                expected_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False,
                                             allow_nan=False) + "\n").encode("utf-8")
                self.assertEqual(rr.render(16, record_with(required=floor), SOURCE).encode("utf-8"),
                                 expected_bytes)
        self.assertEqual(rr.render(16, RECORD, SOURCE).encode(), EXPECTED)
        for required in ({"release": -1, "reason": "fix"}, {"release": 17, "reason": "fix"}, {"release": 15, "reason": ""},
                         {"release": 15, "reason": "  "}, {"release": True, "reason": "fix"},
                         {"release": "15", "reason": "fix"}, 15):
            with self.subTest(required=required):
                self.assertTrue(any(e.startswith("required") for e in
                                    rr.final_errors(16, record_with(required=required))))
                with self.assertRaisesRegex(ValueError, "required must be"):
                    rr.render(16, record_with(required=required), SOURCE)
        for required in ([], {}, {"reason": "fix"}, {"release": 15}):
            with self.subTest(required=required):
                with self.assertRaisesRegex(ValueError, "required must be"):
                    rr.render(16, record_with(required=required), SOURCE)
        # Omitted required is a legacy manifest spelling, not a valid Final record.
        missing = record_with(required=None).replace('  "required": null,\n', '', 1)
        self.assertNotEqual(missing, record_with(required=None))
        self.assertIn("Final payload missing fields: required", rr.final_errors(16, missing))
        with self.assertRaisesRegex(ValueError, "Final payload missing fields: required"):
            rr.render(16, missing, SOURCE)

    def test_tuple_sources_are_required_and_valid_before_final(self):
        payload = rr._payload(release_brief(RECORD))
        for name in ("vibecomfy", "lifecycle"):
            with self.subTest(name=name):
                missing = dict(payload)
                del missing[name]
                start = RECORD.index("\x60\x60\x60json\n") + len("\x60\x60\x60json\n")
                end = RECORD.index("\n\x60\x60\x60", start)
                body = RECORD[:start] + json.dumps(missing) + RECORD[end:]
                self.assertTrue(any(name in e for e in rr.final_errors(16, body)))
                with self.assertRaisesRegex(ValueError, name):
                    rr.render(16, body, SOURCE)
                for invalid in (None, {}, dict(payload[name], sha="short")):
                    self.assertTrue(any(name in e for e in rr.final_errors(
                        16, record_with(**{name: invalid}))))
        for field in ("repo", "version"):
            self.assertTrue(any("lifecycle" in e for e in rr.final_errors(
                16, record_with(lifecycle=dict(payload["lifecycle"], **{field: " "})))))

    def test_runtime_digest_case_normalizes_to_exact_render(self):
        payload = rr._payload(release_brief(RECORD))
        digest = payload["runtime_schema_digest"]
        upper = "sha256:" + digest.split(":")[1].upper()
        self.assertEqual(rr.render(16, record_with(runtime_schema_digest=upper), SOURCE).encode(), EXPECTED)

    def test_version_map_gap_decrease_equality_and_numeric_order(self):
        original = rr._payload(release_brief(RECORD))["versions"]
        gap = dict(original)
        del gap["4"]
        decrease = dict(original, **{"10": "0.0.8"})
        equal = dict(original, **{"10": "0.0.9"})
        mismatch = dict(original, **{"16": "0.0.16"})
        invalid = dict(original, **{"9": "nine"})
        for values, message in ((gap, "keys"), (decrease, "increasing"),
                                (equal, "increasing"), (mismatch, "equal version"),
                                (invalid, "semver")):
            with self.subTest(message=message):
                self.assertTrue(any(message in e for e in
                                    rr.final_errors(16, record_with(versions=values))))
        reversed_map = dict(reversed(list(original.items())))
        self.assertEqual(rr.render(16, record_with(versions=reversed_map), SOURCE).encode(), EXPECTED)

    def test_missing_fields_tools_and_duplicate_json(self):
        self.assertTrue(rr.final_errors(16, RECORD.replace('"version": "0.1.0",', "", 1)))
        self.assertTrue(rr.final_errors(16, record_with(tools=[])))
        duplicate = RECORD.replace('"version": "0.1.0",', '"version": "0.1.0",\n  "version": "0.1.0",', 1)
        self.assertTrue(any("duplicate JSON key" in e for e in rr.final_errors(16, duplicate)))

    def test_draft_not_validated_or_rendered(self):
        draft = RECORD.replace("**State:** Final", "**State:** Draft")
        self.assertEqual(rr.final_errors(16, draft), [])
        with self.assertRaisesRegex(ValueError, "Final record"):
            rr.render(16, draft, SOURCE)
        with self.assertRaisesRegex(ValueError, "source"):
            rr.render(16, RECORD, "A" * 40)

    def test_exact_r16_correction_and_legacy_anchor(self):
        actual = (rr.ROOT / "releases/16.md").read_text(encoding="utf-8")
        self.assertEqual(rr._git_blob(actual), rr.R16_CORRECTION_AFTER)
        self.assertEqual(rr.final_errors(16, actual, "0.0.13"), [])
        # Scratch path relocation may change prose links, but not the publication payload.
        relocated = actual.replace("../plans/", "../dd4-plans/")
        self.assertNotEqual(rr._git_blob(relocated), rr.R16_CORRECTION_AFTER)
        self.assertEqual(rr.final_errors(16, relocated, "0.0.13"), [])
        self.assertTrue(rr.change_errors(16, actual, relocated))
        altered_payload = actual.replace('"agent": "d6e0ef6334ec20598eb9a6d9c290989dde7bd727"', '"agent": "' + "a" * 40 + '"')
        self.assertNotEqual(altered_payload, actual)
        self.assertTrue(any("version must be" in error for error in rr.final_errors(16, altered_payload, "0.0.13")))
        self.assertEqual(rr.final_errors(16, actual, "0.0.15"), [])
        self.assertEqual(rr.final_version(actual), "0.0.16")
        self.assertEqual(release_brief(actual)["kind"], "patch")
        self.assertTrue(rr.final_errors(16, actual, "0.1.0"))
        expected = json.loads(rr.render(16, actual, SOURCE, "0.0.13"))
        old = json.loads(json.dumps(expected))
        old["version"] = "0.1.0"
        old["versions"]["16"] = "0.1.0"
        old["source"]["sha"] = "0b92279147d42f8d3b9300cbf0fef6534d54db63"
        raw = json.dumps(old, indent=2, ensure_ascii=False) + "\n"
        self.assertEqual(rr._git_blob(raw), rr.R16_ORIGINAL_MANIFEST)
        rr._require_r16_manifest_correction(raw, expected)
        for tampered in (
            dict(expected, agent={"sha": "a" * 40}),
            dict(expected, required={"release": 16, "reason": "changed"}),
            dict(expected, versions=dict(expected["versions"], **{"15": "0.0.14"})),
            dict(expected, version="0.1.0"),
        ):
            with self.assertRaises(ValueError):
                rr._require_r16_manifest_correction(raw, tampered)
        with self.assertRaises(ValueError):
            rr._require_r16_manifest_correction(raw + "\n", expected)

    def test_one_way_blob_bound_exception(self):
        corrected = step_record("patch", "0.0.16")
        # A small fixture exercises the exact-byte exception without copying
        # the historical R16 record into a second maintained source.
        with patch.object(rr, "R16_CORRECTION_BEFORE", rr._git_blob(RECORD)), \
                patch.object(rr, "R16_CORRECTION_AFTER", rr._git_blob(corrected)):
            self.assertTrue(rr.is_r16_version_correction(RECORD, corrected))
            self.assertEqual(rr.change_errors(16, RECORD.encode(), corrected.encode()), [])
            self.assertTrue(rr.change_errors(17, RECORD, corrected))
            self.assertTrue(rr.change_errors(16, corrected, RECORD))
            self.assertTrue(rr.change_errors(16, RECORD, corrected + "\n"))
            self.assertTrue(rr.change_errors(16, RECORD, None))

    def test_final_immutability_including_legacy_boundary(self):
        draft = RECORD.replace("**State:** Final", "**State:** Draft")
        self.assertEqual(rr.change_errors(16, draft, RECORD), [])
        self.assertEqual(rr.change_errors(16, RECORD, RECORD), [])
        for candidate in (None, draft, RECORD + "\n", RECORD.replace("0.1.0", "0.1.1"),
                          RECORD.replace("Fixture for", "Changed fixture for")):
            self.assertTrue(rr.change_errors(16, RECORD, candidate))
        for n in range(12, 16):
            old = record_with(version=n, kind="PENDING")
            self.assertEqual(rr.final_errors(n, old), [])
            self.assertEqual(rr.change_errors(n, old, None), [])
            self.assertIsNone(rr.final_version(old))


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="release-record-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.root / "releases").mkdir()
        (self.root / "releases/TEMPLATE.md").write_text("template\n", encoding="utf-8")
        self.path = self.root / "releases/16.md"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def commit_record(self, body):
        self.path.write_text(body, encoding="utf-8")
        self.git("add", "releases")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def cli(self, args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            status = rr.main(args, root=self.root)
        return status, stdout.getvalue(), stderr.getvalue()

    def test_cli_uses_exact_source_not_working_tree_and_refuses_draft(self):
        draft = self.commit_record(RECORD.replace("**State:** Final", "**State:** Draft"))
        final = self.commit_record(RECORD)
        self.path.write_text(RECORD.replace("**State:** Final", "**State:** Draft"), encoding="utf-8")
        status, output, _ = self.cli(["render", "16", "--source", final])
        self.assertEqual(status, 0)
        self.assertEqual(output, rr.render(16, RECORD, final))
        self.assertNotEqual(self.cli(["render", "16", "--source", draft])[0], 0)
        out = self.root / "manifest.json"
        self.assertEqual(self.cli(["render", "16", "--source", final, "--out", str(out)])[0], 0)
        self.assertEqual(out.read_bytes(), output.encode("utf-8"))
        self.path.write_text(record_with(version="not-semver"), encoding="utf-8")
        self.assertNotEqual(self.cli(["check", "16"])[0], 0)
        self.path.write_text(RECORD, encoding="utf-8")
        self.assertEqual(self.cli(["check", "16"])[0], 0)

    def test_cli_rejects_missing_or_draft_interior_and_accepts_unpinned_tail(self):
        def legacy(n):
            return (record_with(version=n, kind="PENDING")
                    .replace("# Release 16", f"# Release {n}")
                    .replace("**Release:** 16", f"**Release:** {n}"))

        def draft(n):
            return (f"# Release {n} — Fixture\n\n**Release:** {n}\n**State:** Draft\n"
                    "\n## Publication\n\nNot pinned.\n")

        self.path.write_text(RECORD, encoding="utf-8")
        (self.root / "releases/14.md").write_text(legacy(14), encoding="utf-8")
        middle = self.root / "releases/15.md"
        for state in ("absent", "Draft"):
            with self.subTest(state=state):
                if state == "Draft":
                    middle.write_text(draft(15), encoding="utf-8")
                status, _, error = self.cli(["check", "16"])
                self.assertEqual(status, 1)
                self.assertIn("finalized release number gap: 15", error)
        middle.write_text(legacy(15), encoding="utf-8")
        (self.root / "releases/17.md").write_text(draft(17), encoding="utf-8")
        self.assertEqual(self.cli(["check", "16"])[0], 0)
        self.assertEqual(self.cli(["check", "17"])[0], 0)

    def test_cli_and_registered_check_accept_only_disposed_r15(self):
        legacy14 = (rr.ROOT / "releases/14.md").read_text(encoding="utf-8")
        disposed15 = (rr.ROOT / "releases/15.md").read_text(encoding="utf-8")
        self.path.write_text(RECORD, encoding="utf-8")
        (self.root / "releases/14.md").write_text(legacy14, encoding="utf-8")
        middle = self.root / "releases/15.md"
        gap = "finalized release number gap: 15 must be Final between 14 and 16"
        with patch.object(checks, "_catalog_ready", return_value=True):
            for body, expected in (
                (disposed15, False),
                (disposed15.replace(rr.R15_HISTORICAL_DRAFT_DISPOSITION, ""), True),
                (None, True),
            ):
                if body is None:
                    middle.unlink()
                else:
                    middle.write_text(body, encoding="utf-8")
                status, _, error = self.cli(["check", "16"])
                self.assertEqual(status, int(expected))
                self.assertEqual(gap in error, expected)
                errors = checks._release_documents(SimpleNamespace(root=self.root, base=None))
                self.assertEqual(gap in errors, expected)

    def test_registered_check_catches_changed_and_deleted_base_final(self):
        base = self.commit_record(RECORD)
        with patch.object(checks, "_catalog_ready", return_value=True):
            for candidate in (RECORD + "\n", None):
                if candidate is None:
                    self.path.unlink()
                else:
                    self.path.write_text(candidate, encoding="utf-8")
                errors = checks._release_documents(SimpleNamespace(root=self.root, base=base))
                self.assertIn("releases/16.md: Final release record cannot be changed or deleted", errors)
            self.path.write_text(RECORD, encoding="utf-8")
            errors = checks._release_documents(SimpleNamespace(root=self.root, base=base))
            self.assertNotIn("releases/16.md: Final release record cannot be changed or deleted", errors)

    def test_registered_check_uses_previous_final_semver_skipping_legacy_and_draft(self):
        previous = (step_record("patch", "0.0.14")
                    .replace("# Release 16", "# Release 14").replace("**Release:** 16", "**Release:** 14"))
        (self.root / "releases/14.md").write_text(previous, encoding="utf-8")
        (self.root / "releases/15.md").write_text(RECORD.replace("**State:** Final", "**State:** Draft"),
                                                 encoding="utf-8")
        (self.root / "releases/13.md").write_text(record_with(version=13), encoding="utf-8")
        self.path.write_text(step_record("patch", "0.0.16"), encoding="utf-8")
        with patch.object(checks, "_catalog_ready", return_value=True):
            errors = checks._release_documents(SimpleNamespace(root=self.root, base=None))
        self.assertTrue(any("releases/16.md: version must be 0.0.15 for patch" in e for e in errors), errors)


    def app_fixture(self):
        temp = tempfile.TemporaryDirectory(prefix="release-app-")
        self.addCleanup(temp.cleanup)
        app = Path(temp.name)

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=app, text=True).strip()

        git("init", "-q")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "fixture@example.invalid")
        (app / "public").mkdir()
        manifest = app / rr.MANIFEST_PATH
        manifest.write_text("{}\n", encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "initial")
        initial = git("rev-parse", "HEAD")
        (app / "product.txt").write_text("qualified\n", encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "qualified App")
        pin = git("rev-parse", "HEAD")
        body = record_with(app=pin)
        source = self.commit_record(body)
        rendered = rr.render(16, body, source)
        return app, git, manifest, initial, source, rendered

    def app_verify_args(self, app, source, ref="HEAD"):
        return ["verify", "16", "--source", source, "--app", str(app), "--ref", ref]

    def test_verify_matching_app_copy_and_served_json(self):
        app, git, manifest, _, source, rendered = self.app_fixture()
        # Equivalent JSON, deliberately not byte-for-byte identical to render.
        manifest.write_text(json.dumps(json.loads(rendered), sort_keys=True), encoding="utf-8")
        git("commit", "-qam", "generated copy")
        ref = git("rev-parse", "HEAD")
        manifest.write_text("{}", encoding="utf-8")  # working tree is not the requested ref
        args = self.app_verify_args(app, source, ref)
        self.assertEqual(self.cli(args)[0], 0)
        with patch.object(rr, "urlopen", return_value=io.BytesIO(rendered.encode())) as get:
            self.assertEqual(self.cli(args + ["--served-url", "https://example.invalid/manifest"])[0], 0)
            get.assert_called_once_with("https://example.invalid/manifest", timeout=30)

    def test_verify_tuple_representations_and_real_changes(self):
        app, git, manifest, _, source, rendered = self.app_fixture()
        expected = json.loads(rendered)
        digest = expected["runtime"]["schema_digest"]
        upper = "sha256:" + digest[7:].upper()
        variants = (
            dict(expected, required=dict(reversed(list(expected["required"].items())))),
            dict(expected, lifecycle=dict(reversed(list(expected["lifecycle"].items())))),
            dict(expected, runtime=dict(expected["runtime"], schema_digest=upper)),
            dict(expected, required=dict(reversed(list(expected["required"].items()))),
                 lifecycle=dict(reversed(list(expected["lifecycle"].items()))),
                 runtime=dict(expected["runtime"], schema_digest=upper)),
        )
        args = self.app_verify_args(app, source)
        served = ["--served-url", "https://example.invalid/manifest"]
        for candidate in variants:
            with self.subTest(candidate=candidate):
                raw = json.dumps(candidate)
                manifest.write_text(raw, encoding="utf-8")
                git("commit", "-qam", "equivalent tuple")
                with patch.object(rr, "urlopen", return_value=io.BytesIO(raw.encode())):
                    self.assertEqual(self.cli(args + served)[0], 0)
        changed = [
            dict(expected, required=dict(expected["required"], reason=expected["required"]["reason"].upper())),
            dict(expected, lifecycle=dict(expected["lifecycle"], sha="0" * 40)),
            dict(expected, vibecomfy=dict(expected["vibecomfy"], sha="0" * 40)),
            dict(expected, runtime=dict(expected["runtime"], schema_digest="sha256:" + "0" * 64)),
            dict(expected, runtime=dict(expected["runtime"], schema_digest=upper + "\\n")),
            dict(expected, runtime=dict(expected["runtime"], sha=expected["runtime"]["sha"].upper())),
            *({key: value for key, value in expected.items() if key != name}
              for name in ("vibecomfy", "lifecycle")),
        ]
        for candidate in changed:
            with self.subTest(candidate=candidate):
                raw = json.dumps(candidate)
                manifest.write_text(raw, encoding="utf-8")
                git("commit", "-qam", "changed tuple")
                status, _, error = self.cli(args)
                self.assertEqual(status, 1)
                self.assertIn("App manifest differs from render", error)
                with patch.object(rr, "urlopen", return_value=io.BytesIO(raw.encode())):
                    status, _, error = self.cli(["verify", "16", "--source", source, *served])
                self.assertEqual(status, 1)
                self.assertIn("served manifest differs from render", error)

    def test_verify_refuses_hand_edited_app_copy(self):
        app, git, manifest, _, source, rendered = self.app_fixture()
        edited = json.loads(rendered)
        edited["version"] = "0.1.1"
        manifest.write_text(json.dumps(edited), encoding="utf-8")
        git("commit", "-qam", "hand edit")
        status, _, error = self.cli(self.app_verify_args(app, source))
        self.assertEqual(status, 1)
        self.assertIn("App manifest differs from render", error)

    def test_verify_refuses_extra_changed_app_file(self):
        app, git, manifest, _, source, rendered = self.app_fixture()
        manifest.write_text(rendered, encoding="utf-8")
        (app / "product.txt").write_text("unqualified\n", encoding="utf-8")
        git("commit", "-qam", "copy plus product change")
        status, _, error = self.cli(self.app_verify_args(app, source))
        self.assertEqual(status, 1)
        self.assertIn("App diff must change only", error)

    def test_verify_refuses_nonancestor_app(self):
        app, git, manifest, initial, source, rendered = self.app_fixture()
        git("checkout", "--detach", initial)
        # Recreate identical qualified product bytes on a divergent commit.
        (app / "product.txt").write_text("qualified\n", encoding="utf-8")
        manifest.write_text(rendered, encoding="utf-8")
        git("add", ".")
        git("commit", "-qm", "divergent copy")
        status, _, error = self.cli(self.app_verify_args(app, source))
        self.assertEqual(status, 1)
        self.assertIn("not an ancestor", error)

    def test_verify_served_floor_and_exact_json(self):
        source = self.commit_record(RECORD)
        expected = json.loads(rr.render(16, RECORD, source))
        args = ["verify", "16", "--source", source, "--served-url", "https://example.invalid/manifest"]

        def served(value):
            with patch.object(rr, "urlopen", return_value=io.BytesIO(json.dumps(value).encode())):
                return self.cli(args)

        self.assertEqual(served(expected)[0], 0)
        for required in (None, dict(expected["required"], release=14)):
            status, _, error = served(dict(expected, required=required))
            self.assertEqual(status, 1)
            self.assertIn("served required.release", error)
        for edited in (dict(expected, version="0.1.1"), dict(expected, schema_version=True),
                       dict(expected, required=dict(expected["required"], release=16))):
            status, _, error = served(edited)
            self.assertEqual(status, 1)
            self.assertIn("served manifest differs from render", error)

    def test_verify_served_no_floor_and_zero_floor(self):
        for required in (None, {"release": 0, "reason": "No floor yet"}):
            with self.subTest(required=required):
                body = record_with(required=required)
                source = self.commit_record(body)
                rendered = rr.render(16, body, source)
                with patch.object(rr, "urlopen", return_value=io.BytesIO(rendered.encode())):
                    self.assertEqual(self.cli(["verify", "16", "--source", source,
                                               "--served-url", "https://example.invalid/manifest"])[0], 0)

    def test_verify_requires_targets_and_paired_app_ref(self):
        source = self.commit_record(RECORD)
        args = ["verify", "16", "--source", source]
        for extra in ([], ["--app", str(self.root)], ["--ref", "HEAD"]):
            with self.subTest(extra=extra):
                self.assertEqual(self.cli(args + extra)[0], 1)

    def test_verify_refuses_invalid_served_json_and_read_failure(self):
        source = self.commit_record(RECORD)
        args = ["verify", "16", "--source", source, "--served-url", "https://example.invalid/manifest"]
        for raw in (b"not json", b'{"release": 16, "release": 16}'):
            with patch.object(rr, "urlopen", return_value=io.BytesIO(raw)):
                self.assertEqual(self.cli(args)[0], 1)
        with patch.object(rr, "urlopen", side_effect=OSError("unavailable")):
            self.assertEqual(self.cli(args)[0], 1)


if __name__ == "__main__":
    unittest.main()
