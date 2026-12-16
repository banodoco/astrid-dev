"""Policies shared by Markdown and Git record readers."""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from records import (
    PLACEHOLDERS_ACTIVE_OWNER,
    PLACEHOLDERS_COMPLETION,
    PLACEHOLDERS_GAP,
    PLACEHOLDERS_PLANNING,
    RUN_START_FIELDS,
    release_brief,
    run_start_errors,
)
from otto.git import git_output, git_result, git_show
from otto.markdown import (
    field_match,
    heading,
    is_placeholder,
    key_value_lines,
    matching_sections,
    named_field_matches,
    read_text,
    section_by_heading as section,
    section_after_match,
    split_table_row,
)


class MarkdownRecordTests(unittest.TestCase):
    def test_run_start_pending_lane_and_complete_declarations(self):
        pending = "**Run start:** Pending — no run is authorized.\n"
        self.assertEqual(run_start_errors(pending, "plans/01-x/inputs.md"), [])
        self.assertIn("Pending", run_start_errors(pending, "plans/01-x/inputs.md", require_authorized=True)[0])
        lane = "**Run start:** Lane [h3](../../releases/16/briefs/h3.md): the brief records the owner's go, authority and limits.\n"
        self.assertEqual(run_start_errors(lane, "plans/01-x/inputs.md"), [])
        self.assertTrue(run_start_errors(lane.replace("../../releases/16/briefs/h3.md", "../../releases/16/briefs/wrong.md"),
                                         "plans/01-x/inputs.md"))
        fields = ["**Run start:** Accepted by owner. "] + [f"- **{label}:** value" for label in RUN_START_FIELDS]
        self.assertEqual(run_start_errors("\n".join(fields), "plans/01-x/inputs.md"), [])

    def test_run_start_reports_each_missing_field(self):
        fields = ["**Run start:** Accepted by owner. "] + [f"- **{label}:** value" for label in RUN_START_FIELDS]
        for missing in RUN_START_FIELDS:
            with self.subTest(missing=missing):
                declaration = "\n".join(line for line in fields if f"**{missing}:**" not in line)
                errors = run_start_errors(declaration, "plans/01-x/inputs.md")
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(f"**{missing}:**", errors[0])

    def test_run_start_supports_existing_inline_form_and_rejects_no_go_or_blank_values(self):
        root = Path(__file__).resolve().parents[1]
        current_plan = (root / "plans/111-outside-lane-run-start/inputs.md").read_text(encoding="utf-8")
        self.assertEqual(run_start_errors(current_plan, "plans/111-outside-lane-run-start/inputs.md"), [])
        for no_go in ("No run is authorized", "No-go", "Not authorized", "None", "No", "No."):
            with self.subTest(no_go=no_go):
                declaration = "**Run start:** Go: " + no_go + " " + " ".join(
                    f"{label}: value." for label in RUN_START_FIELDS if label != "Go")
                errors = run_start_errors(declaration, "plans/01-x/inputs.md", require_authorized=True)
                self.assertTrue(any("affirmative authorization" in error for error in errors), errors)
        blank_go = "**Run start:** Go: \n- **Covers:** value\n"
        self.assertTrue(any("**Go:**" in error for error in
                            run_start_errors(blank_go, "plans/01-x/inputs.md")))

    def test_complete_run_start_rejects_bare_no_and_no_period(self):
        for go in ("No", "No."):
            with self.subTest(go=go):
                declaration = "**Run start:** owner-authorized.\n" + "\n".join(
                    f"- **{label}:** {go if label == 'Go' else 'recorded value'}"
                    for label in RUN_START_FIELDS)
                errors = run_start_errors(declaration, "plans/01-x/inputs.md", require_authorized=True)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("affirmative authorization", errors[0])

    def test_complete_run_start_rejects_explicit_refusal_sentences(self):
        for go in ('The owner says “Do not start this run.”',
                   "I have not authorized this run."):
            with self.subTest(go=go):
                declaration = "**Run start:** owner-authorized.\n" + "\n".join(
                    f"- **{label}:** {go if label == 'Go' else 'recorded value'}"
                    for label in RUN_START_FIELDS)
                errors = run_start_errors(declaration, "plans/01-x/inputs.md", require_authorized=True)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("affirmative authorization", errors[0])

    def test_strict_run_start_rejects_template_and_refusal_but_accepts_restrictions(self):
        root = Path(__file__).resolve().parents[1]
        template = (root / "templates/project/inputs.md").read_text(encoding="utf-8")
        template = template.replace("Pending — No run is authorized.", "owner-authorized.")
        self.assertTrue(run_start_errors(template, "plans/01-x/inputs.md", require_authorized=True))
        def declaration(go):
            return "**Run start:** " + " ".join(
                f"{label}: {go if label == 'Go' else 'value'}." for label in RUN_START_FIELDS)
        for go in ("<owner's words, date, link>", "The owner refused permission to start"):
            with self.subTest(go=go):
                self.assertTrue(run_start_errors(declaration(go), "plans/01-x/inputs.md", require_authorized=True))
        self.assertEqual(run_start_errors(declaration("Start now. No paid work. [Owner](source.md)"),
                                          "plans/01-x/inputs.md", require_authorized=True), [])

    def test_strict_run_start_preserves_real_paths_links_and_scope_restrictions(self):
        root = Path(__file__).resolve().parents[1]
        plan = (root / "plans/111-outside-lane-run-start/inputs.md").read_text(encoding="utf-8")
        self.assertEqual(run_start_errors(plan, "plans/111-outside-lane-run-start/inputs.md", require_authorized=True), [])
        def declaration(go):
            return "**Run start:** " + " ".join(
                f"{label}: {go if label == 'Go' else 'value'}." for label in RUN_START_FIELDS)
        for go in ("Owner 29 Nov: Start now. <https://example.org>",
                   "Owner 29 Nov: Start now; paid work is not authorized.",
                   "Owner 29 Nov: Start the run, no paid work."):
            with self.subTest(go=go):
                self.assertEqual(run_start_errors(declaration(go), "plans/01-x/inputs.md", require_authorized=True), [])
        for go in ('Owner 29 Nov: “No.”', 'Owner 29 Nov: "No"', "The run is not authorized"):
            with self.subTest(go=go):
                self.assertTrue(run_start_errors(declaration(go), "plans/01-x/inputs.md", require_authorized=True))

    def test_strict_run_start_accepts_plan_110_inline_reference_but_rejects_duplicate_field(self):
        root = Path(__file__).resolve().parents[1]
        path = "plans/110-app-demo-primitive/inputs.md"
        text = (root / path).read_text(encoding="utf-8")
        self.assertEqual(run_start_errors(text, path, require_authorized=True), [])
        duplicate = text.replace(
            "the run ends at the completion PR, or sooner if the owner stops it.",
            "the run ends at the completion PR, or sooner if the owner stops it. Plan SHA: duplicate.",
            1)
        self.assertNotEqual(duplicate, text)
        errors = run_start_errors(duplicate, path, require_authorized=True)
        self.assertTrue(any("**Plan SHA:**" in error and "found 2" in error for error in errors), errors)
        spaced_duplicate = text.replace(
            "Plan SHA: astrid-dev `main`",
            "Plan SHA: duplicate Plan SHA: astrid-dev `main`",
            1)
        self.assertNotEqual(spaced_duplicate, text)
        errors = run_start_errors(spaced_duplicate, path, require_authorized=True)
        self.assertTrue(any("**Plan SHA:**" in error and "found 2" in error for error in errors), errors)

    def test_run_start_strict_mode_rejects_missing_and_duplicate_after_heading(self):
        self.assertIn("missing", run_start_errors("# Inputs\n", "plans/01-x/inputs.md",
                                                   require_authorized=True)[0])
        duplicate = ("**Run start:** Pending — no run is authorized.\n\n## Later\n"
                     "**Run start:** Pending — no run is authorized.\n")
        self.assertIn("duplicated", run_start_errors(duplicate, "plans/01-x/inputs.md")[0])

    def test_heading_missing_policy_and_exact_prefix(self):
        text = "# Main\n## Sub\n"
        self.assertEqual(heading(text), "Main")
        self.assertEqual(heading(text, "## "), "Sub")
        self.assertIsNone(heading(text, "### ", missing="none"))
        self.assertEqual(heading(text, "### ", missing="empty"), "")
        with self.assertRaisesRegex(ValueError, "missing heading: ### "):
            heading(text, "### ")

    def test_section_missing_and_empty_policies(self):
        text = "## Present\n   \n## Next\nvalue\n"
        self.assertEqual(section(text, "Present", boundary=r"^## "), "")
        self.assertEqual(section(text, "Absent"), "")
        self.assertIsNone(section(text, "Absent", missing="none"))
        with self.assertRaisesRegex(ValueError, "missing section: Absent"):
            section(text, "Absent", missing="error")

    def test_section_boundary_and_strip_are_caller_policies(self):
        text = "## Start\n  keep\n### Nested\ninside\n#### Deeper\nend\n## Next\nstop\n"
        # check_docs/exporter stop at any line beginning with H2 syntax; H3 is included.
        self.assertEqual(section(text, "Start", boundary=r"^## "), "keep\n### Nested\ninside\n#### Deeper\nend")
        # completion stops at H1-H3, but returns raw whitespace/content.
        match = matching_sections(text, r"^## Start\s*$")[0]
        self.assertEqual(section_after_match(text, match, boundary=r"^#{1,3}\s+\S"), "\n  keep\n")
        # planning evidence uses a narrower H2 boundary and strips the result.
        self.assertEqual(section(text, "Start", boundary=r"^## \S"), "keep\n### Nested\ninside\n#### Deeper\nend")

    def test_plain_and_bold_fields_preserve_key_and_value_policies(self):
        text = "Evidence: https://example.test\n**Prior art:**  a source  \nEvidence: second\n"
        self.assertEqual(field_match(text, "Evidence").group(1), "https://example.test")
        self.assertEqual(field_match(text, "Prior art", style="bold").group(1), "a source  ")
        self.assertIsNone(field_match(text, "Missing"))
        self.assertEqual(field_match("completion: Yes — reason", "Completion",
                                     value_pattern=r"(Yes|Met)\s*[—:-]\s*(.+)",
                                     flags=re.I | re.M).groups(), ("Yes", "reason"))
        with self.assertRaisesRegex(ValueError, "unknown field style"):
            field_match(text, "Evidence", style="table")

    def test_named_bold_fields_keep_exact_labels_and_duplicate_order(self):
        text = "**Prior art:** first\n**Approach:** do this\n**Prior art:** second\n"
        matches = named_field_matches(text, ("Prior art", "Approach"))
        self.assertEqual([match.groups() for match in matches],
                         [("Prior art", "first"), ("Approach", "do this"), ("Prior art", "second")])

    def test_header_lines_keep_malformed_and_duplicate_entries_visible(self):
        self.assertEqual(key_value_lines("Date: 2026-11-11\nKind: fix\n"),
                         [("Date", ":", "2026-11-11"), ("Kind", ":", "fix")])
        self.assertEqual(key_value_lines("**Owner:** Ada\n", style="bold"), [("Owner", ":", "Ada")])
        self.assertEqual(key_value_lines("No separator\n"), [("No separator", "", "")])
        self.assertEqual(key_value_lines("Date: a\nDate: b\n")[0][0], "Date")

    def test_table_split_matches_simple_pipe_table_rules(self):
        self.assertEqual(split_table_row(" | First | Second | "), ["First", "Second"])
        self.assertEqual(split_table_row(r"| a\|b | c |"), ["a\\", "b", "c"])


class ReleaseBriefTests(unittest.TestCase):
    def test_equivalent_declared_ids_preserve_title_membership_and_issue_rows(self):
        from test_workspace import assert_id_probe
        assert_id_probe(self, r"""
from records import (release_brief, release_issue_block, release_branch_errors,
                     release_fix_issue_errors, lane_brief, LANE_PLAN_FILE,
                     LANE_TASKS_LINK, LANE_BRIEF_PATH, _go_has_refusal)
from release_issues import render
from pathlib import Path
from tempfile import TemporaryDirectory
rows = [{"number": 23, "type": "bug", "state": "open", "via": ["plan:40", "release:0"]}]
ledger = render(rows, "2026-11-20", True, repository="fork/workspace")
text = ("# Release 0 — Example title\n\n**Release:** 0\n**State:** Draft\n"
        "\n## Included plans\n- [Plan 40](../plans/40-alpha/plan.md) — A result.\n"
        "\n## Issues\n\n" + ledger + "\n")
with TemporaryDirectory() as directory:
    root = Path(directory)
    brief = release_brief(text, root=root)
    assert (brief["number"], brief["title_number"], brief["title"]) == ("0", "0", "Example title"), brief
    assert brief["plans"] == [{"number": "40", "folder": "40-alpha", "sentence": "A result."}], brief
    assert brief["plan_links"] == [("40", "40-alpha")]
    assert brief["issues"] == rows
    block = release_issue_block(text, root=root)
    assert render(block["rows"], block["date"], block["frozen"], repository="fork/workspace") == ledger
    for bad in (text.replace("fork/workspace", "other/workspace"),
                text.replace("/issues/23", "/issues/24"),
                text.replace("#23", "#0").replace("/issues/23", "/issues/0"),
                text.replace("plan:40", "plan:4"), text.replace("release:0", "release:x")):
        try:
            release_issue_block(bad, root=root)
        except ValueError as exc:
            assert "invalid row" in str(exc), exc
        else:
            raise AssertionError(bad)
    assert release_brief(text.replace("# Release 0", "# Release x"), root=root)["title_number"] is None
    branches = ("\n## Branches\n\n| Repository | Branch | Role | Cut at | State |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| astrid-dev | " + chr(96) + "release/0/main" + chr(96) + " | release | not yet cut | open |\n"
                "| astrid-dev | " + chr(96) + "release/0/plan-40" + chr(96) + " | plan 40 | not yet cut | open |\n"
                "| astrid-dev | " + chr(96) + "release/0/bug" + chr(96) + " | fix #23 | not yet cut | open |\n")
    assert release_branch_errors(branches, "0", ["40"]) == []
    assert release_fix_issue_errors(text + branches, "0", root=root) == []
    assert release_branch_errors(branches.replace("fix #23", "fix #0"), "0", ["40"])
    assert release_fix_issue_errors(text + branches.replace("fix #23", "fix #24"), "0", root=root)
assert lane_brief("**Lane:** work\n**Releases:** 16, continuing in 17\n",
                  "releases/16/briefs/work.md")["releases"] == [16, 17]
assert LANE_BRIEF_PATH.fullmatch("releases/16/briefs/work.md")
assert not LANE_BRIEF_PATH.fullmatch("releases/x/briefs/work.md")
assert LANE_PLAN_FILE.fullmatch("plans/40-alpha/plan.md")
assert LANE_TASKS_LINK.search("[Tasks](../../../plans/40-alpha/tasks.md)")
assert not _go_has_refusal("Go ahead. Do not start Plan 41.", "plans/40-alpha/inputs.md")
assert _go_has_refusal("Do not start Plan 40.", "plans/40-alpha/inputs.md")
""")

    def test_release_zero_and_fork_ledger_round_trip(self):
        from records import release_issue_block
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)  # partial tree: no otto.toml and no origin
            text = (
                "# Release 0 — Example title\n\n**Release:** 0\n**State:** Draft\n"
                "\n## Included plans\nNone yet\n"
                "\n## Issues\n\n<!-- release-issues:start -->\n"
                "Frozen on 2026-11-20.\n\n"
                "| Issue | Type | State | Via |\n| --- | --- | --- | --- |\n"
                "| [#23](https://github.com/fork/workspace/issues/23) | bug | open | release:0 |\n"
                "<!-- release-issues:end -->\n"
            )
            with patch.dict(os.environ, {"ASTRID_DEV_REPOSITORY": "Fork/Workspace"}):
                brief = release_brief(text, root=root)
                self.assertEqual((brief["number"], brief["title_number"]), ("0", "0"))
                self.assertTrue(brief["issues_frozen"])
                self.assertEqual(brief["issues"], [
                    {"number": 23, "type": "bug", "state": "open", "via": ["release:0"]}])
                for changed in (
                    text.replace("fork/workspace", "other/workspace"),
                    text.replace("/issues/23", "/issues/24"),
                    text.replace("#23", "#0").replace("/issues/23", "/issues/0"),
                ):
                    with self.assertRaisesRegex(ValueError, "invalid row"):
                        release_issue_block(changed, root=root)
                self.assertFalse((root / "otto.toml").exists())

    def test_real_briefs_parse(self):
        # Shape only: the wording, kind and plans of a real brief are its author's to change.
        root = Path(__file__).resolve().parents[1]
        paths = sorted(p for p in (root / "releases").glob("[0-9]*.md") if p.stem.isdigit())
        self.assertTrue(paths)
        for path in paths:
            brief = release_brief(path.read_text(encoding="utf-8"))
            self.assertEqual(brief["number"], path.stem)
            self.assertIn(brief["kind"], {"patch", "minor", "major"})
            self.assertTrue(brief["title"] and brief["state"] and brief["highlight"], path.name)

    def test_brief_fields_are_read_from_a_literal_brief(self):
        text = (
            "# Release 7 — A title\n\n**Release:** 7\n**State:** Draft\n**Kind:** minor\n\n"
            "## Highlight\n\nA creator sees one clear change.\n\n## Intent\n\nWhy.\n\n## Approach\n\nHow.\n\n"
            "## Included plans\n\n- [Plan 19](../plans/19-first-principles-documentation/plan.md) — documentation from purpose to finished work.\n\n"
            "## Publication\n\nNot pinned.\n"
        )
        brief = release_brief(text)
        self.assertEqual((brief["number"], brief["title"], brief["state"], brief["kind"]), ("7", "A title", "Draft", "minor"))
        self.assertEqual(brief["plans"], [{"number": "19", "folder": "19-first-principles-documentation", "sentence": "documentation from purpose to finished work."}])
        self.assertEqual(release_brief(text.replace("**Kind:** minor\n", ""))["kind"], "patch")

    def test_release_field_duplicated_is_refused_even_with_valid_first_value(self):
        text = ("# Release 15 — Demo\n\n**Release:** 15\n**State:** Draft\n"
                "## Highlight\nA substantive description of the work.\n\n"
                "## Intent\nShow a valid brief.\n\n"
                "## Approach\nKeep the existing rules.\n\n"
                "## Included plans\nNone yet\n\n## Publication\nNot pinned.\n")
        for second in ("15", "16"):
            with self.subTest(second=second):
                duplicate = text.replace("**Release:** 15\n",
                                         "**Release:** 15\n**Release:** " + second + "\n")
                with self.assertRaisesRegex(ValueError, "Release.*duplicat"):
                    release_brief(duplicate)
                raw = release_brief(duplicate, strict=False)
                self.assertTrue(any("Release" in e and "duplicat" in e
                                    for e in raw["errors"]), raw)

    def test_kind_rejects_duplicate_empty_and_invalid_without_consuming_next_line(self):
        for header in ("**Kind:** patch\n**Kind:** minor", "**Kind:**\n**State:** Draft", "**Kind:** giant"):
            with self.subTest(header=header):
                text = f"# Release 1 — Example title\n\n**Release:** 1\n{header}\n\n## Included plans\n\nNone yet\n"
                with self.assertRaisesRegex(ValueError, "Kind"):
                    release_brief(text)
                if "**Kind:**\n" in header:
                    self.assertEqual(release_brief(text, strict=False)["kind"], "")
                    self.assertEqual(release_brief(text, strict=False)["state"], "Draft")


class PlaceholderPolicyTests(unittest.TestCase):
    def test_caller_token_sets_and_normalization_remain_distinct(self):
        self.assertTrue(is_placeholder(" pending. ", PLACEHOLDERS_COMPLETION))
        self.assertTrue(is_placeholder(" because ", PLACEHOLDERS_GAP))
        self.assertFalse(is_placeholder(" because ", PLACEHOLDERS_COMPLETION))
        self.assertFalse(is_placeholder("pending", PLACEHOLDERS_PLANNING, trim=" .", empty=False))
        self.assertTrue(is_placeholder("TBD.", PLACEHOLDERS_PLANNING, trim=" .", empty=False))
        self.assertTrue(is_placeholder(" Unassigned ", PLACEHOLDERS_ACTIVE_OWNER, trim=None))
        self.assertFalse(is_placeholder("unassigned.", PLACEHOLDERS_ACTIVE_OWNER, trim=None))
        self.assertFalse(is_placeholder("   ", PLACEHOLDERS_PLANNING, trim=" .", empty=False))


class GitRecordTests(unittest.TestCase):
    def test_working_tree_read_uses_utf8_and_keeps_missing_file_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            (root / "docs/source.md").write_text("café\n", encoding="utf-8")
            self.assertEqual(read_text(root, Path("docs/source.md")), "café\n")
            with self.assertRaises(FileNotFoundError):
                read_text(root, Path("missing.md"))

    def test_git_show_has_required_and_optional_failure_policies(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "PM-1 test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "pm1-test@example.invalid"], cwd=root, check=True)
            (root / "record.md").write_text("first\n", encoding="utf-8")
            subprocess.run(["git", "add", "record.md"], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "fixture"], cwd=root, check=True)
            revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
            self.assertEqual(git_show(root, revision, "record.md"), "first\n")
            self.assertIsNone(git_show(root, revision, "absent.md", missing="none"))
            with self.assertRaisesRegex(ValueError, "does not exist"):
                git_show(root, revision, "absent.md")
            self.assertEqual(git_result(root, "status", "--short").returncode, 0)

    def test_git_output_raises_check_output_style_error(self):
        failure = subprocess.CalledProcessError(128, ["git", "rev-parse", "HEAD"])
        with patch("records.subprocess.check_output", side_effect=failure):
            with self.assertRaises(subprocess.CalledProcessError):
                git_output(Path("."), "rev-parse", "HEAD")


class ProjectRecordTests(unittest.TestCase):
    """Project rows retain the legacy seven-cell shape for existing consumers."""
    FIELDS = ("Project", "Goal", "Status", "Owner", "Estimate", "Waiting on")

    @staticmethod
    def plan(**changes):
        values = dict(zip(ProjectRecordTests.FIELDS,
                          ("Catalog name", "Build **one** thing", "queued", "Ada", "TBD", "—")))
        values.update(changes)
        return "# A different title\n\n" + "\n\n".join(
            f"**{key}:** {value}" for key, value in values.items()) + "\n\n"

    @staticmethod
    def write(root, folder, text):
        target = root / "plans" / folder / "plan.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    @staticmethod
    def git(root, *args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    def test_six_fields_preserve_values_and_ignore_body_fields(self):
        import records
        self.assertEqual(records.PROJECT_FIELDS, self.FIELDS)
        text = self.plan() + "## Design\n**Goal:** Body goal\n**Status:** done\n"
        self.assertEqual(records.project_fields(text), dict(zip(self.FIELDS,
                         ("Catalog name", "Build **one** thing", "queued", "Ada", "TBD", "—"))))

    def test_each_missing_field_names_the_field_and_reason(self):
        import records
        for field in self.FIELDS:
            lines = self.plan().splitlines()
            text = "\n".join(line for line in lines if not line.startswith(f"**{field}:**"))
            text += f"\n## Body\n**{field}:** Not a header\n"
            with self.subTest(field=field):
                pattern = rf"(?is)(?=.*{re.escape(field)})(?=.*missing)"
                with self.assertRaisesRegex(ValueError, pattern):
                    records.project_fields(text)

    def test_each_duplicate_field_is_refused_even_when_values_match(self):
        import records
        for field in self.FIELDS:
            original = next(line for line in self.plan().splitlines() if line.startswith(f"**{field}:**"))
            with self.subTest(field=field):
                pattern = rf"(?is)(?=.*{re.escape(field)})(?=.*duplicat)"
                with self.assertRaisesRegex(ValueError, pattern):
                    records.project_fields(self.plan() + original + "\n")

    def test_empty_field_cannot_swallow_the_next_paragraph(self):
        import records
        for field in self.FIELDS:
            for whitespace in ("", " \t "):
                with self.subTest(field=field, whitespace=whitespace):
                    pattern = rf"(?is)(?=.*{re.escape(field)})(?=.*empty)"
                    with self.assertRaisesRegex(ValueError, pattern):
                        records.project_fields(self.plan(**{field: whitespace}))

    def test_pipe_in_any_field_is_malformed(self):
        import records
        for field in self.FIELDS:
            with self.subTest(field=field):
                pattern = rf"(?is)(?=.*{re.escape(field)})(?=.*malformed)"
                with self.assertRaisesRegex(ValueError, pattern):
                    records.project_fields(self.plan(**{field: "left | right"}))

    def test_priority_is_only_the_order_section_and_keeps_duplicates_for_validation(self):
        import records
        text = "# Priority\n- 99-ignore\n\n## Order\n\n- 02-beta\n- 01-alpha\n- 02-beta\n\n## Notes\n- 98-ignore\n"
        self.assertEqual(records.priority_order(text), ["02-beta", "01-alpha", "02-beta"])
        self.assertEqual(records.priority_order(None), [])
        self.assertEqual(records.priority_order("# Priority\n"), [])

    def test_projects_partition_open_and_terminal_then_use_priority_and_folder_order(self):
        import records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder, status in (("01-alpha", "queued"), ("02-beta", "paused"),
                                   ("03-gamma", "active"), ("04-delta", "blocked"),
                                   ("05-epsilon", "done"), ("06-zeta", "cancelled"),
                                   ("07-eta", "done"), ("100-later", "queued")):
                self.write(root, folder, self.plan(Project=folder, Status=status))
            self.write(root, "not-a-plan", self.plan())
            (root / "plans/08-no-pack").mkdir()
            (root / "plans/priority.md").write_text(
                "## Order\n- 06-zeta\n- 02-beta\n- 05-epsilon\n- 04-delta\n", encoding="utf-8")
            rows = records.projects(root)
            folders = [records.PLAN_CELL.fullmatch(row[6]).group(1).removesuffix("/plan.md") for row in rows]
            self.assertEqual(folders, ["02-beta", "04-delta", "01-alpha", "03-gamma", "100-later",
                                       "06-zeta", "05-epsilon", "07-eta"])
            self.assertEqual(rows[0], ["02-beta", "Build **one** thing", "paused", "Ada", "TBD", "—",
                                       "[Plan 02](02-beta/plan.md)"])
            (root / "plans/priority.md").unlink()
            rows = records.projects(root)
            self.assertEqual([row[0] for row in rows], ["01-alpha", "02-beta", "03-gamma", "04-delta",
                                                        "100-later", "05-epsilon", "06-zeta", "07-eta"])

    def test_revision_reads_git_blobs_and_priority_instead_of_working_tree(self):
        import records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.git(root, "init", "-q")
            self.git(root, "config", "user.name", "Contract test")
            self.git(root, "config", "user.email", "contract@example.invalid")
            self.write(root, "01-alpha", self.plan(Project="Old alpha", Status="active"))
            self.write(root, "02-beta", self.plan(Project="Old beta"))
            (root / "plans/priority.md").write_text("## Order\n- 02-beta\n- 01-alpha\n", encoding="utf-8")
            self.git(root, "add", ".")
            self.git(root, "commit", "-qm", "record base")
            revision = self.git(root, "rev-parse", "HEAD")
            self.write(root, "01-alpha", self.plan(Project="New alpha", Status="done"))
            (root / "plans/02-beta/plan.md").unlink()
            self.write(root, "03-gamma", self.plan(Project="New gamma"))
            (root / "plans/priority.md").write_text("## Order\n- 03-gamma\n", encoding="utf-8")
            self.assertEqual([row[0] for row in records.projects(root, revision)], ["Old beta", "Old alpha"])
            self.assertEqual([row[0] for row in records.projects(root)], ["New gamma", "New alpha"])

    def test_projects_invalid_record_raises_value_error_naming_folder(self):
        import records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write(root, "01-alpha", self.plan().replace("**Status:** queued\n", ""))
            with self.assertRaisesRegex(ValueError, r"(?is)(?=.*01-alpha)(?=.*Status)(?=.*missing)"):
                records.projects(root)


class LaneDirectModeTests(unittest.TestCase):
    def test_only_the_exact_value_direct_records_direct_mode(self):
        from records import lane_direct_mode

        def roles(value):
            return f"## Roles\n\n- **Execution mode:** {value}\n\n## Standing rulings\n"

        self.assertTrue(lane_direct_mode(roles("direct — the orchestrator holds the manager duties.")))
        self.assertTrue(lane_direct_mode(roles("direct.")))
        self.assertFalse(lane_direct_mode(roles("direct-dispatch — via a dispatcher.")))
        self.assertFalse(lane_direct_mode(roles("directly.")))


if __name__ == "__main__":
    unittest.main()
