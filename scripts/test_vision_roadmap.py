"""Roadmap is a projection of strategy and release records, not another catalog."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from export_public_vision import build_roadmap
from records import release_brief
from views import release_membership

SHA = "a" * 40
VERSIONS = [*(f"0.{n}" for n in range(1, 10)), "1.0"]
ROOT = Path(__file__).resolve().parents[1]


def strategy():
    return "## Versions\n\n" + "\n\n".join(
        f"### Version {version}\n\n**Aim:** Focus {version} — Outcome {version}.\n\n"
        f"Proof {version}.\n\n<!-- strategy-{version}:start -->\n"
        f"<!-- strategy-{version}:end -->" for version in VERSIONS
    )


class VisionRoadmapTests(unittest.TestCase):
    def test_release_intervals_and_unallocated_targets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "strategy.md").write_text(strategy(), encoding="utf-8")
            (root / "releases").mkdir()
            for number, kind, state in ((12, "patch", "Final"), (13, "patch", "Draft"),
                                        (14, "minor", "Draft"), (15, "patch", "Draft"),
                                        (16, "minor", "Draft")):
                (root / "releases" / f"{number}.md").write_text(
                    f"# Release {number} — Release title {number}\n\n**Release:** {number}\n"
                    f"**Kind:** {kind}\n**State:** {state}\n\n## Highlight\n\nHighlight {number}.\n\n"
                    "## Included plans\n\nNone yet\n", encoding="utf-8")
            targets = [
                {"folder": "27-example", "status": "queued", "target_milestone": "0.2",
                 "target_source": "explicit", "draft_releases": []},
                {"folder": "28-allocated", "status": "queued", "target_milestone": "0.2",
                 "target_source": "explicit", "draft_releases": [16]},
            ]
            with patch("project_query.load_projects", return_value=targets):
                roadmap = build_roadmap(root, SHA)
            self.assertEqual([item["version"] for item in roadmap], VERSIONS)
            self.assertEqual([r["number"] for r in roadmap[0]["releases"]], [12, 13, 14])
            self.assertEqual([r["number"] for r in roadmap[1]["releases"]], [15, 16])
            self.assertEqual(roadmap[0]["releases"][-1]["kind"], "minor")
            self.assertEqual(roadmap[0]["releases"][0]["state"], "Final")
            self.assertEqual(roadmap[0]["releases"][0]["highlightMarkdown"], "Highlight 12.")
            self.assertEqual(roadmap[0]["title"], "Focus 0.1")
            self.assertEqual(roadmap[0]["aimMarkdown"], "Outcome 0.1.")
            self.assertEqual(roadmap[0]["proofMarkdown"], "Proof 0.1.")
            self.assertTrue(roadmap[0]["githubUrl"].endswith("/strategy.md#version-01"))
            self.assertEqual(roadmap[1]["targetedProjectIds"], ["27-example"])
            self.assertEqual(roadmap[2]["releases"], [])

    def test_current_strategy_and_release_membership(self):
        roadmap = build_roadmap(ROOT, SHA)
        self.assertEqual([item["version"] for item in roadmap], VERSIONS)
        briefs = [release_brief(path.read_text(encoding="utf-8"))
                  for path in (ROOT / "releases").glob("[0-9]*.md") if path.stem.isdigit()]
        groups = release_membership(briefs)
        for milestone in roadmap:
            self.assertEqual([r["number"] for r in milestone["releases"]],
                             [int(b["number"]) for b in groups.get(milestone["version"], [])])
            for release in milestone["releases"]:
                self.assertIn(f"/blob/{SHA}/releases/", release["githubUrl"])
