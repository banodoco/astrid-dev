"""Focused tests for the primary/supporting gap relationship grammar."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

from gap_relationships import gap_metadata, parse_gap_aspirations, parse_gap_relationships

PRIMARY = "[Live tool composition](../pillars/liquid-software.md#live-tool-composition) (primary)"
SUPPORT = "[Explicit permissions and privacy](../principles/in-the-creators-control.md#explicit-permissions-and-privacy) (supporting)"


class GapRelationshipTests(unittest.TestCase):
    def test_real_ca005_in_independently_declared_gaps_root(self):
        # The reviewer's actual reproduction, not a gapless or synthetic record.
        source = Path(__file__).resolve().parents[1]
        name = "CA-005-parallel-contribution.md"
        original = (source / "vision/gaps" / name).read_text(encoding="utf-8")
        ids = ["pillar:shared-endeavour/many-hands-one-clear-way-in",
               "principle:open-by-design/open-decisions-and-working-knowledge"]
        self.assertEqual(parse_gap_aspirations(gap_metadata(original)), (ids, ids[0]))
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory)
            shutil.copytree(source / "scripts", checkout / "scripts",
                            ignore=shutil.ignore_patterns("__pycache__"))
            from test_workspace import copy_declared_overlays
            copy_declared_overlays(checkout)
            declaration = (source / "otto.toml").read_text(encoding="utf-8")
            self.assertIn('gaps = "vision/gaps"', declaration)
            declaration = declaration.replace('gaps = "vision/gaps"', 'gaps = "outcomes"', 1)
            (checkout / "otto.toml").write_text(declaration, encoding="utf-8")
            for path in tomllib.loads(declaration)["paths"].values():
                (checkout / path).mkdir(parents=True, exist_ok=True)
            for relative in ("pillars/shared-endeavour.md", "principles/open-by-design.md"):
                target = checkout / "vision" / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / "vision" / relative, target)
                # Same content in a wrong root must not be accepted.
                decoy = checkout / relative
                decoy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(target, decoy)
            moved = (original.replace("](../pillars/", "](../vision/pillars/")
                     .replace("](../principles/", "](../vision/principles/")
                     .replace("](../../", "](../"))
            (checkout / "outcomes" / name).write_text(moved, encoding="utf-8")
            self.assertFalse((checkout / "vision/gaps").exists())
            result = subprocess.run([sys.executable, "-c", r"""
import sys
import unittest
sys.path.insert(0, "scripts")
from gap_relationships import gap_metadata, parse_gap_aspirations, parse_gap_relationships
from workspace import get_workspace

settings = get_workspace()
assert settings.relative_path("gaps").as_posix() == "outcomes"
assert settings.relative_path("vision").as_posix() == "vision"
metadata = gap_metadata((settings.paths["gaps"] / "CA-005-parallel-contribution.md").read_text(encoding="utf-8"))
ids = ["pillar:shared-endeavour/many-hands-one-clear-way-in",
       "principle:open-by-design/open-decisions-and-working-knowledge"]
case = unittest.TestCase()
case.assertEqual(parse_gap_aspirations(metadata), (ids, ids[0]))
case.assertEqual(parse_gap_relationships(metadata),
                 (["pillar:shared-endeavour", "principle:open-by-design"], "pillar:shared-endeavour"))
primary, supporting = metadata.split("**Assessment:**", 1)[0].removeprefix("**Aspiration:**").strip().removesuffix("·").strip().split(" · ")
for invalid, reason in [
    (metadata.replace("../vision/pillars/", "../pillars/"), "invalid gap aspiration or role"),
    (metadata.replace("../vision/principles/", "../principles/"), "invalid gap aspiration or role"),
    (metadata.replace("../vision/pillars/", "../vision/../vision/pillars/"), "invalid gap aspiration or role"),
    (metadata.replace("#many-hands-one-clear-way-in", "#missing"), "unknown aspiration anchor"),
    (metadata.replace("#many-hands-one-clear-way-in", ""), "invalid gap aspiration or role"),
    (metadata.replace("[Many hands, one clear way in]", "[Wrong title]"), "aspiration link text"),
    ("**Aspiration:** " + primary + " · " + supporting + " · " + supporting + " · **Assessment:** Open", "duplicate gap aspiration"),
    ("**Aspiration:** " + supporting + " · " + primary + " · **Assessment:** Open", "put the primary aspiration first"),
    (metadata.replace("(supporting)", "(primary)"), "exactly one primary"),
    (metadata.replace("(primary)", "(supporting)"), "exactly one primary"),
]:
    with case.assertRaisesRegex(ValueError, reason):
        parse_gap_aspirations(invalid)
"""], cwd=checkout, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_one_primary_and_optional_supporting_entries(self):
        refs, primary = parse_gap_relationships(
            "**Aspiration:** " + PRIMARY + " · " + SUPPORT + " · **Assessment:** Open")
        self.assertEqual(refs, ["pillar:liquid-software", "principle:in-the-creators-control"])
        self.assertEqual(primary, "pillar:liquid-software")
        self.assertEqual(
            parse_gap_relationships("**Aspiration:** " + PRIMARY + " · **Assessment:** Open"),
            (["pillar:liquid-software"], "pillar:liquid-software"))

    def test_rejects_missing_or_multiple_primary_relationships(self):
        for metadata in [
            "**Aspiration:** " + PRIMARY.replace("(primary)", "(supporting)") + " · **Assessment:** Open",
            "**Aspiration:** " + PRIMARY + " · " + SUPPORT.replace("(supporting)", "(primary)") + " · **Assessment:** Open",
            "**Aspiration:** " + PRIMARY.replace(" (primary)", "") + " · **Assessment:** Open",
        ]:
            with self.subTest(metadata=metadata), self.assertRaises(ValueError):
                parse_gap_relationships(metadata)

    def test_rejects_duplicate_or_malformed_connections(self):
        for metadata in [
            "**Aspiration:** " + PRIMARY + " · " + PRIMARY + " · **Assessment:** Open",
            "**Aspiration:** " + SUPPORT + " · " + PRIMARY + " · **Assessment:** Open",
            "**Aspiration:** " + PRIMARY + " · [Other](https://example.com) (supporting) · **Assessment:** Open",
        ]:
            with self.subTest(metadata=metadata), self.assertRaises(ValueError):
                parse_gap_relationships(metadata)


    def test_anchor_is_githubs_but_reference_uses_the_parser_id(self):
        metadata = "**Aspiration:** [Shared human–agent work](../pillars/liquid-software.md#shared-humanagent-work) (primary) · **Assessment:** Open"
        self.assertEqual(parse_gap_aspirations(metadata),
                         (["pillar:liquid-software/shared-human-agent-work"], "pillar:liquid-software/shared-human-agent-work"))
        with self.assertRaisesRegex(ValueError, "anchor"):
            parse_gap_aspirations(metadata.replace("#shared-humanagent-work", "#shared-human-agent-work"))

    def test_supporting_aspirations_have_no_cap_and_elements_are_deduplicated(self):
        entries = [PRIMARY, SUPPORT,
            "[Control at every layer](../principles/in-the-creators-control.md#control-at-every-layer) (supporting)",
            "[A small, dependable foundation](../pillars/liquid-software.md#a-small-dependable-foundation) (supporting)",
            "[Artistic agency](../pillars/artistic-ambition.md#artistic-agency) (supporting)"]
        metadata = "**Aspiration:** " + " · ".join(entries) + " · **Assessment:** Open"
        self.assertEqual(len(parse_gap_aspirations(metadata)[0]), 5)
        self.assertEqual(parse_gap_relationships(metadata)[0],
            ["pillar:liquid-software", "principle:in-the-creators-control", "pillar:artistic-ambition"])

    def test_missing_anchor_unknown_heading_wrong_label_and_old_line_fail(self):
        metadata = "**Aspiration:** " + PRIMARY + " · **Assessment:** Open"
        cases = [
            metadata.replace("#live-tool-composition", ""),
            metadata.replace("#live-tool-composition", "#does-not-exist"),
            metadata.replace("[Live tool composition]", "[Wrong title]"),
            metadata.replace("**Aspiration:**", "**Applies to:**"),
            metadata + "\n" + metadata,
        ]
        for source in cases:
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_gap_aspirations(source)
        with self.assertRaises(ValueError):
            gap_metadata(metadata + "\n" + metadata.replace("**Aspiration:**", "**Applies to:**"))
        with self.assertRaises(ValueError):
            gap_metadata(metadata + "\n" + metadata)


if __name__ == "__main__":
    unittest.main()
