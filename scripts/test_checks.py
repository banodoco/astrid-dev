"""Contract and legacy-rule coverage for the check command."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import astrid_dev
import checks
import golden
from test_check_completion import PLAN
from test_check_gap_boundaries import ORIGINAL
from test_check_project_planning import DRAFT


def invoke(args, **kwargs):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = astrid_dev.main(args, **kwargs)
    return code, output.getvalue()


class ContractTests(unittest.TestCase):
    def test_check_selection_messages_and_context(self):
        calls = []
        def run(name, messages):
            def check(context):
                calls.append((name, context))
                return messages
            return check
        entries = [checks.Check("a", "always", "First check", run("a", ["old message", "second"])),
                   checks.Check("b", "pr", "PR check", run("b", ["PR message"])),
                   checks.Check("c", "always", "Last check", run("c", []))]
        root = Path("/fixture")
        code, output = invoke(["check"], root=root, registry=entries)
        self.assertEqual((code, output), (1, "ERROR a: old message\nERROR a: second\n"))
        self.assertEqual([name for name, _ in calls], ["a", "c"])
        for option in ("--body-file", "--event"):
            calls.clear()
            code, output = invoke(["check", "--base", "abc", option, "input"], root=root, registry=entries)
            self.assertEqual(code, 1)
            self.assertEqual(output, "ERROR a: old message\nERROR a: second\nERROR b: PR message\n")
            self.assertEqual([name for name, _ in calls], ["a", "b", "c"])
            self.assertEqual(calls[1][1].root, root)
            self.assertEqual(calls[1][1].base, "abc")
            self.assertEqual(getattr(calls[1][1], "body_file" if option == "--body-file" else "event"), Path("input"))

    def test_success_list_and_invalid_arguments(self):
        entries = [checks.Check("one", "always", "A check", lambda _: []),
                   checks.Check("two", "pr", "Another check", lambda _: [])]
        self.assertEqual(invoke(["list"], registry=entries), (0, "one always A check\ntwo pr Another check\n"))
        self.assertEqual(invoke(["check"], registry=entries), (0, ""))
        for args in (["check", "--base", "abc"], ["check", "--event", "e"],
                     ["check", "--base", "abc", "--event", "e", "--body-file", "b"]):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                invoke(args, registry=entries)
            self.assertEqual(exc.exception.code, 2)

    def test_definition_validation(self):
        for args in (("", "always", "description", lambda _: []),
                     ("id", "other", "description", lambda _: []),
                     ("id", "pr", "two\nlines", lambda _: []),
                     ("id", "pr", "description", None)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                checks.Check(*args)


class RegisteredRuleTests(unittest.TestCase):
    def test_empty_and_missing_workspace_reports_without_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            golden._copy_tree(root)
            for name in ("plans", "releases", "vision"):
                shutil.rmtree(root / name)
                (root / name).mkdir()
            # Keep the declared nested root so the registry itself runs.
            (root / "vision/gaps").mkdir()

            def run():
                result = subprocess.run(
                    [sys.executable, str(root / "scripts/astrid_dev.py"), "check"],
                    cwd=root, text=True, capture_output=True)
                output = result.stdout + result.stderr
                self.assertEqual(result.returncode, 1, output)
                self.assertNotIn("Traceback", output)
                return output

            output = run()
            self.assertIn("ERROR workspace-roots: plans: empty directory", output)
            self.assertIn("ERROR workspace-roots: releases: empty directory", output)
            self.assertIn("vision/README.md: missing Markdown source", output)

            # A missing declared directory fails during declaration loading,
            # before the checks are assembled.
            shutil.rmtree(root / "vision")
            output = run()
            self.assertIn("ERROR workspace:", output)
            self.assertIn("must name a directory", output)

    def test_otto_declared_link_policy_and_clean_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            golden._copy_tree(root)
            guide = root / "docs/dd3-policy-guide.md"
            guide.write_text("# Guide\n\n## Present\n", encoding="utf-8")
            authored = root / "docs/dd3-policy-live.md"
            authored.write_text("[file](absent.md)\n[heading](dd3-policy-guide.md#absent)\n",
                                encoding="utf-8")
            for folder in ("handoffs", "ledger"):
                frozen = root / "docs" / folder / "dd3-policy-frozen.md"
                frozen.parent.mkdir(parents=True, exist_ok=True)
                frozen.write_text("[file](absent.md)\n[heading](../dd3-policy-guide.md#absent)\n",
                                  encoding="utf-8")
            # Exercise the actual generic registrations on the copy, with no
            # Dev wrapper or substituted check registry. A required source
            # disappears while its declared root remains present.
            result = subprocess.run([sys.executable, "-c", """
import json
from pathlib import Path
try:
    import otto.bootstrap  # noqa: F401  -- the one composition root (post-R1.1)
except ModuleNotFoundError:
    pass  # pre-R1.1 installs wire the seams on `import otto`
from otto.checks import Context, workspace_registry
from otto.config import load_workspace
root = Path.cwd()
workspace = load_workspace(root, validate_registrations=False)
entries = {entry.id: entry for entry in workspace_registry(workspace)}
context = Context(root)
skills_missing = entries["skill-packages-current"].run(context)
workspace.paths["skills_output"].mkdir(parents=True)
skills_empty = entries["skill-packages-current"].run(context)
(root / "vision/README.md").unlink()
print(json.dumps({
    "links": entries["markdown-links"].run(context),
    "anchors": entries["link-anchors"].run(context),
    "skills_missing": skills_missing,
    "skills_empty": skills_empty,
    "triggers": {key: entries[key].trigger for key in ("generated-views", "pack-shape")},
}))
"""], cwd=root, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            actual = json.loads(result.stdout)
            self.assertIn("vision/README.md: missing Markdown source", actual["links"])
            self.assertIn("docs/dd3-policy-live.md: missing link target absent.md", actual["links"])
            self.assertIn(
                "docs/dd3-policy-live.md: link to docs/dd3-policy-guide.md#absent matches no heading in that file; "
                "point the link at a heading that exists", actual["anchors"])
            for key in ("links", "anchors"):
                for folder in ("handoffs", "ledger"):
                    self.assertFalse(any(line.startswith(f"docs/{folder}/dd3-policy-frozen.md:")
                                         for line in actual[key]), actual[key])
            self.assertEqual(actual["skills_missing"], [])
            self.assertTrue(actual["skills_empty"], "existing empty skill output must not pass")
            self.assertEqual(actual["triggers"], {"generated-views": "pr", "pack-shape": "pr"})

    def test_generated_views_is_a_pr_check(self):
        entry = next(entry for entry in checks.REGISTRY if entry.id == "generated-views")
        self.assertEqual(entry.trigger, "pr")

    # Inventory covered by the golden fixture comparisons: catalog parsing and
    # order, owners and paths; release/strategy; gaps, routes and backlinks;
    # project files; subjects; obsolete paths, ledger, links; public vision.
    # The PR fixture covers completion and strategy, boundary, and planning.
    # IDs and prose are intentionally editorial; reported IDs must be listed.
    def test_all_golden_fixture_errors_are_discoverable_and_unchanged(self):
        # The frozen oracle inventories documentation and public-vision rule verdicts.
        for overlay_path in sorted(golden.FIXTURES.glob("*/overlay.json")):
            with self.subTest(fixture=overlay_path.parent.name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "repo"
                golden._copy_tree(root)
                for relative, contents in json.loads(overlay_path.read_text()).items():
                    target = root / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(contents, encoding="utf-8")
                expected = golden._errors(root)
                code, output = invoke(["check"], root=root)
                messages = [line.split(": ", 1)[1] for line in output.splitlines() if line.startswith("ERROR ")]
                _, listing = invoke(["list"], root=root)
                listed = {line.split()[0] for line in listing.splitlines()}
                for line in output.splitlines():
                    if line.startswith("ERROR "):
                        self.assertIn(line[6:].split(": ", 1)[0], listed)
                self.assertEqual(sorted(messages), sorted(expected))
                self.assertEqual(code, bool(expected))

    def test_pr_rules_and_uncommitted_planning_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            golden._copy_tree(root)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, text=True).strip()
            git("init", "-q")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.com")
            project = root / "plans/20-zero-to-first-image"
            project.mkdir(parents=True, exist_ok=True)
            from test_records import ProjectRecordTests as Records
            active = Records.plan(Project="First image", Status="active") + PLAN.split("\n\n", 1)[1]
            (project / "plan.md").write_text(active)
            (project / "inputs.md").write_text(DRAFT)
            (root / "plans/index.md").write_text("| Project | Goal | Status | Owner | Estimate | Waiting on | Plan |\n"
                "|---|---|---|---|---:|---|---|\n"
                "| First image | Build a flow | active | Owner | TBD | — | [Plan 20](20-zero-to-first-image/plan.md) |\n")
            gap = root / "vision/gaps/F-005-local-files-cloud-assist.md"
            gap.parent.mkdir(parents=True, exist_ok=True)
            gap_text = ORIGINAL.replace("**Applies to:** [Local-first](../principles/local-first-cloud-capable.md)", "**Aspiration:** [Everything local or cloud, by choice](../principles/local-first-cloud-capable.md#everything-local-or-cloud-by-choice) (primary)")
            gap.write_text(gap_text)
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            body = root / "body.txt"
            body.write_text("")
            # All three rules must inspect current content, including unstaged edits.
            (project / "plan.md").write_text(active.replace("**Status:** active", "**Status:** done"))
            gap_text = gap_text.replace("An outcome is not yet available", "A changed outcome")
            gap.write_text(gap_text)
            (project / "inputs.md").write_text(DRAFT.replace("**Approach:**", "**Missing approach:**"))
            code, output = invoke(["check", "--base", base, "--body-file", str(body)], root=root)
            for expected in ("Plan 20: missing '## Completion assessment", "F-005: missing '## Gap boundary assessment", "20-zero-to-first-image: missing 'Approach' planning evidence"):
                with self.subTest(expected=expected):
                    self.assertEqual(code, 1, output)
                    self.assertIn(expected, output)
            malformed = gap_text.replace(" (primary)", "")
            gap.write_text(malformed)
            code, output = invoke(["check", "--base", base, "--body-file", str(body)], root=root)
            self.assertEqual(code, 1, output)
            self.assertRegex(output, r"ERROR [^:]+: gap boundary gate: invalid gap aspiration or role:")


class ProjectCatalogContractTests(unittest.TestCase):
    def errors(self, root, rule):
        entry = next(entry for entry in checks.REGISTRY if entry.id == rule)
        self.assertEqual(entry.trigger, "always")
        return entry.run(checks.Context(root))

    def test_synthetic_fixture_essential_errors(self):
        expected = {
            "bad-status": ("plan-catalog", ("plans/99-fixture/plan.md: invalid status 'maybe'",)),
            "unnamed-active-owner": ("catalog-paths", ("active project needs a named accountable owner: Synthetic fixture",)),
            "missing-project-field": ("plan-catalog", ("plans/99-fixture/plan.md:", "Status", "missing")),
            "duplicate-project-field": ("plan-catalog", ("plans/99-fixture/plan.md:", "Status", "duplicat")),
            "priority-unknown-id": ("plan-catalog", ("plans/priority.md", "98-no-such-folder")),
        }
        for name, (rule, fragments) in expected.items():
            with self.subTest(fixture=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory) / "repo"
                golden._copy_tree(root)
                overlay = json.loads((golden.FIXTURES / name / "overlay.json").read_text(encoding="utf-8"))
                self.assertIn("plans/99-fixture/plan.md", overlay)
                self.assertFalse(any(path.startswith("plans/") and path.endswith("/plan.md")
                                     and path != "plans/99-fixture/plan.md" for path in overlay))
                for relative, text in overlay.items():
                    target = root / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(text, encoding="utf-8")
                errors = self.errors(root, rule)
                self.assertTrue(any(all(part in line for part in fragments) for line in errors), errors)

    def test_catalog_aggregates_bad_folder_fields_and_priority_errors(self):
        from test_records import ProjectRecordTests as Records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Records.write(root, "bad-folder", Records.plan())
            Records.write(root, "01-alpha", Records.plan().replace("**Goal:** Build **one** thing\n", ""))
            Records.write(root, "02-beta", Records.plan(Status="maybe"))
            (root / "plans/priority.md").write_text(
                "## Order\n- 02-beta\n- 02-beta\n- 98-unknown\n", encoding="utf-8")
            errors = self.errors(root, "plan-catalog")
            self.assertEqual(len(errors), 5, errors)
            for fragments in (("bad-folder",), ("plans/01-alpha/plan.md:", "Goal", "missing"),
                              ("plans/02-beta/plan.md: invalid status 'maybe'",),
                              ("plans/priority.md", "02-beta", "duplicat"),
                              ("plans/priority.md", "98-unknown")):
                with self.subTest(fragments=fragments):
                    self.assertTrue(any(all(part in line for part in fragments) for line in errors), errors)
            self.assertTrue(all("\n" not in line for line in errors))

    def test_active_plans_must_be_in_an_unpublished_brief(self):
        from test_records import ProjectRecordTests as Records
        brief = ("# Release 14 — Local speed\n\n**Release:** 14\n**State:** {state}\n\n## Highlight\n\nA sentence.\n\n"
                 "## Included plans\n\n- [Plan 01](../plans/01-alpha/plan.md) — Alpha.\n")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Records.write(root, "01-alpha", Records.plan(Status="active"))
            Records.write(root, "02-beta", Records.plan(Status="active"))
            Records.write(root, "03-gamma", Records.plan(Status="queued"))
            (root / "releases").mkdir()
            (root / "releases/14.md").write_text(brief.format(state="Draft"), encoding="utf-8")
            errors = self.errors(root, "active-plans-in-releases")
            self.assertEqual(len(errors), 1, errors)
            for part in ("plans/02-beta/plan.md", "active", "in no unpublished release brief",
                         "line under a brief's Included plans", "owner's decision", "does not run until then"):
                self.assertIn(part, errors[0])
            (root / "releases/14.md").write_text(brief.format(state="Final"), encoding="utf-8")
            self.assertEqual(len(self.errors(root, "active-plans-in-releases")), 2)

    def test_review_limits_need_a_maximum_and_an_agreed_number(self):
        from test_records import ProjectRecordTests as Records
        entry = next(entry for entry in checks.REGISTRY if entry.id == "review-limits")
        self.assertEqual(entry.trigger, "always")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Records.write(root, "01-alpha", Records.plan(Status="active"))
            Records.write(root, "02-beta", Records.plan(Status="queued"))
            for name, rows, rounds in (
                    ("01-alpha", "| RS1 Review stop after the contract | S | a | read-only | x | [ ]; rounds used: 0 of 1 |\n"
                                 "| RS1.1 A finding row | N | a | b | c | [ ] |\n"
                                 "| R `tests/x.py` | n | o |\n| R Final review (at most 2 rounds) | S | b | r | x | [ ]; rounds used: 0 of 2 |\n",
                     "**Review rounds:** Recommend 1. Next: the owner confirms.\n"),
                    ("02-beta", "| R Final review | S | b | r | x | [ ]; rounds used: 0 of 1 |\n", "**Review rounds:** Pending\n")):
                (root / "plans" / name / "tasks.md").write_text(rows, encoding="utf-8")
                (root / "plans" / name / "inputs.md").write_text(rounds, encoding="utf-8")
            errors = entry.run(checks.Context(root))
            self.assertEqual(len(errors), 2, errors)
            self.assertIn("plans/01-alpha/tasks.md", errors[0])
            self.assertIn("review row RS1 states no maximum", errors[0])
            self.assertIn("plans/01-alpha/inputs.md", errors[1])
            self.assertIn("not agreed", errors[1])
            (root / "plans/01-alpha/tasks.md").write_text("| RS1 Review stop (at most 1 round) | S | rounds used: 0 of 1 |\n| R Final (at most two rounds) | S | rounds used: 0 of 2 |\n", encoding="utf-8")
            (root / "plans/01-alpha/inputs.md").write_text("**Review rounds:** One round. Agreed by the Lead.\n", encoding="utf-8")
            self.assertEqual(entry.run(checks.Context(root)), [])
            (root / "plans/01-alpha/tasks.md").write_text(
                "| RS1 Review stop (at most 1 round) | S | a | b | rounds used: 2 of 1 |\n"
                "| R Final review (at most 2 rounds) | S | b | r | rounds used: 1 of 3 |\n", encoding="utf-8")
            errors = entry.run(checks.Context(root))
            self.assertEqual(len(errors), 2, errors)
            self.assertIn("rounds used: 2 of 1", errors[0])
            self.assertIn("rounds used: 1 of 3", errors[1])
            (root / "plans/01-alpha/tasks.md").write_text(
                "| R Final review (at most 2 rounds) | S | b | r | rounds used: 2 of 2 |\n", encoding="utf-8")
            self.assertEqual(entry.run(checks.Context(root)), [])
            (root / "plans/01-alpha/tasks.md").write_text(
                "| RS1 Review stop (at most 1 round) | S | a | b | [ ] |\n"
                "| R Final review (at most 2 rounds) | S | b | r | [x] done |\n"
                "| R `tests/x.py` | n | o |\n| RS1.1 A finding row | N | a | b | c | [ ] |\n", encoding="utf-8")
            errors = entry.run(checks.Context(root))
            self.assertEqual(len(errors), 2, errors)
            self.assertIn("review row RS1 has no 'rounds used: <k> of <n>'", errors[0])
            self.assertIn("review row R has no 'rounds used: <k> of <n>'", errors[1])

    def test_active_plan_numbers_are_the_whole_folder_prefix(self):
        from test_records import ProjectRecordTests as Records
        brief = ("# Release 14 — Local speed\n\n**Release:** 14\n**State:** Draft\n\n## Highlight\n\nA sentence.\n\n"
                 "## Included plans\n\n- [Plan 110](../plans/110-alpha/plan.md) — Alpha.\n")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Records.write(root, "110-alpha", Records.plan(Status="active"))
            Records.write(root, "111-beta", Records.plan(Status="active"))
            (root / "releases").mkdir()
            (root / "releases/14.md").write_text(brief, encoding="utf-8")
            errors = self.errors(root, "active-plans-in-releases")
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("plans/111-beta/plan.md", errors[0])
            self.assertIn("plan 111 ", errors[0])

    def test_dev_only_release_exception_needs_authorized_run_start(self):
        from test_records import ProjectRecordTests as Records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            body = Records.plan(Status="active") + "\n**Run route:** astrid-dev-only\n"
            Records.write(root, "73-docs", body)
            path = root / "plans/73-docs/inputs.md"
            path.write_text("# Inputs\n\n**Run start:** owner-authorized for only astrid-dev on 20 Nov 2026.\n",
                            encoding="utf-8")
            self.assertEqual(self.errors(root, "active-plans-in-releases"), [])
            path.write_text("# Inputs\n\n**Run start:** Pending — no go.\n", encoding="utf-8")
            errors = self.errors(root, "active-plans-in-releases")
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("requires an explicit owner-authorized Run start", errors[0])
            Records.write(root, "73-docs", Records.plan(Status="active"))
            self.assertIn("in no unpublished release brief",
                          str(self.errors(root, "active-plans-in-releases")))

    def test_task_table_integrity_checks_edited_task_files(self):
        from unittest.mock import patch
        entry = next(entry for entry in checks.REGISTRY if entry.id == "task-table-integrity")
        self.assertEqual(entry.trigger, "pr")
        header = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                  "| --- | --- | --- | --- | --- | --- |\n")
        good = "| A-1 First | N | — | a.py | t | [ ] |\n| A-2 Second | N | A-1 | b.py | t | [ ] |\n"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / "plans/01-alpha"
            folder.mkdir(parents=True)
            plan = folder / "plan.md"
            tasks = folder / "tasks.md"
            plan.write_text("# Alpha\n\n**Status:** active\n", encoding="utf-8")
            context = checks.Context(root, base="base")
            self.assertEqual(checks._task_table_integrity(checks.Context(root)), [])
            cases = (
                (header + good, None),
                # A note inside the table hides the rows after it.
                (header + "| A-1 First | N | — | a.py | t | [ ] |\n\n- REVIEW: a note\n\n"
                 "| A-2 Second | N | A-1 | b.py | t | [ ] |\n", "outside any task table"),
                # An escaped pipe adds a cell the parser cannot read.
                (header + "| A-1 First | N | — | `a \\| b` | t | [ ] |\n", "escaped pipes"),
                (header + "| #12 First without id | N | — | a.py | t | [ ] |\n", "no task id"),
                (header + good + "| A-1 Again | N | — | c.py | t | [ ] |\n", "repeats line"),
                # Tables inside fenced code are examples, not tasks.
                (header + good + "\n```text\n| A-9 Example | N | — | x | t | [ ] |\n```\n", None),
            )
            with patch("records.git_show", return_value=""):
                for text, expected in cases:
                    tasks.write_text(text, encoding="utf-8")
                    errors = checks._task_table_integrity(context)
                    if expected is None:
                        self.assertEqual(errors, [], text)
                    else:
                        self.assertEqual(len(errors), 1, (text, errors))
                        self.assertIn(expected, errors[0])
                        self.assertIn("plans/01-alpha/tasks.md:", errors[0])
                tasks.write_text(header + "| #12 First without id | N | — | a.py | t | [ ] |\n", encoding="utf-8")
                plan.write_text("# Alpha\n\n**Status:** done\n", encoding="utf-8")
                self.assertEqual(checks._task_table_integrity(context), [])
            # An untouched historical file is not judged.
            plan.write_text("# Alpha\n\n**Status:** active\n", encoding="utf-8")
            with patch("records.git_show", return_value=tasks.read_text(encoding="utf-8")):
                self.assertEqual(checks._task_table_integrity(context), [])

    def test_run_start_structure_checks_only_new_or_edited_declarations(self):
        from unittest.mock import patch
        fields = ["**Run start:** Accepted by owner. "] + [f"- **{label}:** value" for label in (
            "Go", "Covers", "Plan SHA", "Accountable", "Workers", "Release and landing",
            "May do alone", "Needs the owner", "Advisor", "Check-ins")]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "plans/99-test/inputs.md"
            path.parent.mkdir(parents=True)
            path.write_text("\n".join(fields), encoding="utf-8")
            context = checks.Context(root, base="base")
            # A new complete declaration is accepted, and each omitted field is found.
            with patch("records.git_show", return_value=None):
                self.assertEqual(checks._run_start_structure(context), [])
                for missing in ("Go", "Covers", "Plan SHA", "Accountable", "Workers",
                                "Release and landing", "May do alone", "Needs the owner",
                                "Advisor", "Check-ins"):
                    path.write_text("\n".join(line for line in fields if f"**{missing}:**" not in line),
                                    encoding="utf-8")
                    errors = checks._run_start_structure(context)
                    self.assertEqual(len(errors), 1, errors)
                    self.assertIn(f"**{missing}:**", errors[0])
            # An unchanged historical declaration is not retroactively rewritten.
            historical = "**Run start:** owner-authorized for only astrid-dev on 20 Nov 2026.\n"
            path.write_text(historical, encoding="utf-8")
            with patch("records.git_show", return_value=historical):
                self.assertEqual(checks._run_start_structure(context), [])

    def test_run_start_scope_ignores_side_note_but_rejects_deletion_and_later_duplicate(self):
        from unittest.mock import patch
        root = Path(__file__).resolve().parents[1]
        existing = (root / "plans/111-outside-lane-run-start/inputs.md").read_text(encoding="utf-8")
        declaration = next(line for line in existing.splitlines() if line.startswith("**Run start:**"))
        with tempfile.TemporaryDirectory() as directory:
            temp = Path(directory)
            plan = temp / "plans/111-test/inputs.md"
            plan.parent.mkdir(parents=True)
            prior = "# Inputs\n\n" + declaration + "\n\n## Owner decisions\n\nPending.\n"
            plan.write_text(prior.replace("**Run start:**", "**Run start:**", 1) +
                            "\n**Check-in update:** Separate note.\n", encoding="utf-8")
            context = checks.Context(temp, base="base")
            with patch("records.git_show", return_value=prior):
                self.assertEqual(checks._run_start_structure(context), [])
                plan.write_text("# Inputs\n\n## Owner decisions\n\nPending.\n", encoding="utf-8")
                self.assertTrue(any("was removed" in error for error in checks._run_start_structure(context)))
                plan.write_text(prior + "\n## Later\n\n" + declaration + "\n", encoding="utf-8")
                self.assertTrue(any("duplicated" in error for error in checks._run_start_structure(context)))

    def test_selected_run_start_validates_lane_target_type_membership_and_state(self):
        from test_lane_briefs import brief
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs = "plans/66-alpha/inputs.md"
            pointer = ("# Inputs\n\n**Run start:** Lane [alpha](../../releases/16/briefs/alpha.md): "
                       "the brief records the owner's go, authority and limits.\n")
            target = root / "releases/16/briefs/alpha.md"
            target.parent.mkdir(parents=True)
            errors = checks.run_start_record_errors(root, inputs, pointer, require_authorized=True)
            self.assertTrue(any("does not exist" in error for error in errors), errors)
            target.write_text("# Not a lane brief\n", encoding="utf-8")
            errors = checks.run_start_record_errors(root, inputs, pointer, require_authorized=True)
            self.assertTrue(any("not a lane brief" in error for error in errors), errors)
            target.write_text(brief(lane="alpha", state="prepared", go="Owner go"), encoding="utf-8")
            errors = checks.run_start_record_errors(root, inputs, pointer, require_authorized=True)
            self.assertTrue(any("must be running" in error for error in errors), errors)
            target.write_text(brief(lane="alpha", state="running", go="Owner go", rows=(("66-alpha", "16"),)),
                              encoding="utf-8")
            self.assertEqual(checks.run_start_record_errors(root, inputs, pointer, require_authorized=True), [])
            target.write_text(brief(lane="alpha", state="running", go="Owner go", rows=(("67-beta", "16"),)),
                              encoding="utf-8")
            errors = checks.run_start_record_errors(root, inputs, pointer, require_authorized=True)
            self.assertTrue(any("does not include plans/66-alpha/plan.md" in error for error in errors), errors)

    def test_selected_lane_checks_whitespace_extra_links_and_exact_identity(self):
        from test_lane_briefs import brief
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "releases/16/briefs/alpha.md"
            target.parent.mkdir(parents=True)
            inputs = "plans/66-alpha/inputs.md"
            pointer = ("**Run start:**{space}Lane [alpha](../../releases/16/briefs/alpha.md): "
                       "the brief records the owner's go, authority and limits. "
                       "[Source](source.md) and [tasks](tasks.md).\n")
            good = brief(lane="alpha", state="running", go="Owner go", rows=(("66-alpha", "16"),))
            target.write_text(good, encoding="utf-8")
            for space in (" ", "  ", "\t", "\u00a0"):
                self.assertEqual(checks.run_start_record_errors(root, inputs, pointer.format(space=space),
                                                                require_authorized=True), [])
                target.unlink()
                self.assertTrue(checks.run_start_record_errors(root, inputs, pointer.format(space=space),
                                                                require_authorized=True))
                target.write_text(good, encoding="utf-8")
            for replacement in ("../../../wrong/66-alpha/plan.md", "../../../plans/66-alpha/tasks.md"):
                target.write_text(good.replace("../../../plans/66-alpha/plan.md", replacement), encoding="utf-8")
                self.assertTrue(checks.run_start_record_errors(root, inputs, pointer.format(space=" "),
                                                                require_authorized=True))
            target.write_text(brief(lane="other", state="running", go="Owner go", rows=(("66-alpha", "16"),)),
                              encoding="utf-8")
            self.assertTrue(checks.run_start_record_errors(root, inputs, pointer.format(space=" "),
                                                            require_authorized=True))

    def test_selected_lane_rejects_malformed_fragment_without_exception(self):
        pointer = ("**Run start:** Lane [alpha](../../releases/16/briefs/alpha.md#bad fragment): "
                   "the brief records the owner's go, authority and limits.\n")
        with tempfile.TemporaryDirectory() as directory:
            self.assertTrue(checks.run_start_record_errors(Path(directory), "plans/66-alpha/inputs.md", pointer,
                                                            require_authorized=True))

    def test_historical_lane_members_pass_structural_validation(self):
        root = Path(__file__).resolve().parents[1]
        for path in root.glob("plans/*/inputs.md"):
            text = path.read_text(encoding="utf-8")
            # These plans were closed and removed from their former lane.
            if "**Run start:** Lane " not in text or path.parent.name in {
                    "29-update-and-release", "87-render-works", "11-threejs-pack"}:
                continue
            with self.subTest(path=path):
                self.assertEqual(checks.run_start_record_errors(root, path.relative_to(root).as_posix(), text), [])

    def test_catalog_reports_each_malformed_priority_line(self):
        from test_records import ProjectRecordTests as Records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Records.write(root, "30-update-everywhere", Records.plan())
            Records.write(root, "38-one-process-identity", Records.plan())
            (root / "plans/priority.md").write_text(
                "# Priority\n## Order\n* 30-update-everywhere\n"
                "- 38-one-process-identity  (owner: keep high)\n", encoding="utf-8")
            self.assertEqual(self.errors(root, "plan-catalog"), [
                "plans/priority.md: invalid line 3 under ## Order; fix it to - <folder-id>",
                "plans/priority.md: invalid line 4 under ## Order; fix it to - <folder-id>",
            ])

    def test_every_other_documentation_rule_skips_a_bad_record(self):
        from test_records import ProjectRecordTests as Records
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            Records.write(root, "01-alpha", Records.plan().replace("**Status:** queued\n", ""))
            context = checks.Context(root)
            self.assertTrue(self.errors(root, "plan-catalog"))
            # These are the eleven legacy documentation guards named by PM-6b.
            # Public-vision and generated-view diagnostics have separate ownership.
            documentation = {"release-documents", "strategy-consistency", "catalog-paths",
                             "gap-structure", "plan-files", "subjects", "obsolete-sources",
                             "canonical-principles", "obsolete-templates", "ledger", "markdown-links"}
            self.assertEqual({entry.id for entry in checks.REGISTRY} & documentation, documentation)
            for entry in checks.REGISTRY:
                if entry.id in documentation:
                    with self.subTest(rule=entry.id):
                        self.assertEqual(entry.run(context), [])

    def test_unique_project_numbers_reports_duplicates_and_is_registered(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plans = root / "plans"
            (plans / "40-a").mkdir(parents=True)
            (plans / "40-b").mkdir()
            entry = next(entry for entry in checks.REGISTRY if entry.id == "unique-project-numbers")
            self.assertEqual(entry.trigger, "always")
            self.assertEqual(entry.run(checks.Context(root)), [
                "duplicate project number 40: 40-a, 40-b"])
            (plans / "40-b").rmdir()
            self.assertEqual(entry.run(checks.Context(root)), [])
            _, listing = invoke(["list"])
            self.assertIn("unique-project-numbers always", listing)


class ProjectDeliveryCheckTests(unittest.TestCase):
    """Exercise the actual registered rule through the check command."""

    def setUp(self):
        import gap_relationships as goal_links
        from test_project_delivery import GAP, PLAN, PILLAR, RELEASE
        from vision_subject import SECTIONS

        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.plan_path = "plans/72-demo/plan.md"
        self.gap_path = "vision/gaps/CA-001-finish-work.md"
        self.plan = PLAN
        self.gap = (GAP.replace("**Aspiration:**", "**Goal:**")
                    if hasattr(goal_links, "parse_gap_goals") else GAP)
        self.write("vision/pillars/shared.md",
                   PILLAR.replace("## Aspirations", f"## {SECTIONS[2]}"))
        self.write(self.gap_path, self.gap)
        self.write(self.plan_path, self.plan)
        self.write("releases/15.md", RELEASE)
        entries = [entry for entry in checks.REGISTRY if entry.id == "project-delivery"]
        self.assertEqual(len(entries), 1)
        self.entry = entries[0]

    def write(self, relative, contents):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")

    def assert_delivery_failure(self, *fragments):
        code, output = invoke(["check"], root=self.root, registry=(self.entry,))
        self.assertEqual(code, 1, output)
        lines = output.splitlines()
        self.assertEqual(len(lines), 1, output)
        self.assertTrue(lines[0].startswith("ERROR project-delivery: "), output)
        for fragment in fragments:
            self.assertIn(fragment, lines[0])

    def test_registered_once_as_always_and_listed(self):
        self.assertEqual(self.entry.trigger, "always")
        code, listing = invoke(["list"])
        self.assertEqual(code, 0)
        self.assertEqual(
            [line for line in listing.splitlines() if line.startswith("project-delivery ")],
            ["project-delivery always Validate authored project-delivery relationships"])

    def test_valid_authored_delivery_passes(self):
        self.assertEqual(invoke(["check"], root=self.root, registry=(self.entry,)),
                         (0, ""))

    def test_real_repository_passes_delivery_check(self):
        root = Path(__file__).resolve().parent.parent
        self.assertEqual(invoke(["check"], root=root, registry=(self.entry,)), (0, ""))

    def test_duplicate_project_identity_fails_at_both_sources(self):
        self.write("plans/72-copy/plan.md", self.plan)
        self.assert_delivery_failure("plans/72-copy/plan.md", self.plan_path,
                                     "duplicate project number 72")

    def test_unknown_gap_target_fails_at_plan_source(self):
        self.write(self.plan_path, self.plan.replace("CA-001", "CA-999"))
        self.assert_delivery_failure(self.plan_path, "unknown gap:CA-999")

    def test_wrong_endpoint_kind_fails_at_gap_source(self):
        # The link names a real gap, not an aspiration in a pillar/principle.
        self.write(self.gap_path, self.gap.replace(
            "../pillars/shared.md#finish-work",
            "../gaps/CA-001-finish-work.md#desired-state"))
        self.assert_delivery_failure(self.gap_path, "invalid gap",
                                     "../gaps/CA-001-finish-work.md#desired-state")

    def test_two_distinct_primary_goals_fail_at_gap_source(self):
        supporting = self.gap.replace(
            "(primary) · **Assessment:**",
            "(primary) · [Keep edits](../pillars/shared.md#keep-edits) (supporting)"
            " · **Assessment:**")
        # Both endpoints are valid; only the second primary makes it fail.
        self.write(self.gap_path, supporting)
        self.assertEqual(invoke(["check"], root=self.root, registry=(self.entry,)),
                         (0, ""))
        self.write(self.gap_path, supporting.replace("(supporting)", "(primary)"))
        self.assert_delivery_failure(self.gap_path, "exactly one primary", "found 2")

    def test_contradictory_roles_fail_at_plan_source(self):
        self.write(self.plan_path, self.plan.replace("(primary)", "(supporting) (primary)"))
        self.assert_delivery_failure(self.plan_path, "gap CA-001",
                                     "contradictory primary/supporting roles")


class LinkAnchorTests(unittest.TestCase):
    def run_rule(self, files):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative, text in files.items():
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                (root / relative).write_text(text, encoding="utf-8")
            entry = next(entry for entry in checks.REGISTRY if entry.id == "link-anchors")
            self.assertEqual(entry.trigger, "always")
            return entry.run(checks.Context(root))

    def test_good_link_passes_and_missing_heading_fails(self):
        self.assertEqual(self.run_rule({
            "docs/guide.md": "# Guide\n\n## Set up\n",
            "skills/a/SKILL.md": "See [setup](../../docs/guide.md#set-up).\n"}), [])
        self.assertEqual(self.run_rule({
            "docs/guide.md": "## Set up\n",
            "skills/a/SKILL.md": "See [setup](../../docs/guide.md#install).\n"}), [
            "skills/a/SKILL.md: link to docs/guide.md#install matches no heading in that file; point the link at a heading that exists"])
        self.assertEqual(self.run_rule({
            "templates/t.md": "## Set up\n\n[bad](#install)\n"}), [
            "templates/t.md: link to templates/t.md#install matches no heading in that file; point the link at a heading that exists"])

    def test_repeated_heading_resolves_with_numeric_suffix(self):
        self.assertEqual(self.run_rule({
            "docs/guide.md": "## Step\n\n## Step\n\n## Step\n",
            "skills/a/SKILL.md": "[a](../../docs/guide.md#step) [b](../../docs/guide.md#step-1) "
                                 "[c](../../docs/guide.md#step-2)\n"}), [])
        self.assertEqual(self.run_rule({
            "docs/guide.md": "## Step\n",
            "skills/a/SKILL.md": "[d](../../docs/guide.md#step-1)\n"}), [
            "skills/a/SKILL.md: link to docs/guide.md#step-1 matches no heading in that file; point the link at a heading that exists"])

    def test_heading_with_link_or_backticks_resolves(self):
        self.assertEqual(self.run_rule({
            "docs/guide.md": "## Use `check` and [sync](sync.md)\n",
            "skills/a/SKILL.md": "[x](../../docs/guide.md#use-check-and-sync)\n"}), [])

    def test_canonical_agent_fragments_are_checked_and_derived_packages_excluded(self):
        files = {
            "agent/roles/manager.md": "# Manager\n\n## Steps\n",
            "agent/start.md": "[steps](roles/manager.md#steps)\n",
            ".generated/skills/astrid-dev-manager/SKILL.md":
                "[stale](../../../agent/roles/manager.md#missing)\n",
        }
        self.assertEqual(self.run_rule(files), [])
        files["agent/start.md"] = "[missing](roles/manager.md#missing)\n"
        self.assertEqual(self.run_rule(files), [
            "agent/start.md: link to agent/roles/manager.md#missing matches no heading in that file; point the link at a heading that exists"])

    def test_fragment_into_plans_is_not_reported(self):
        self.assertEqual(self.run_rule({
            "plans/20-x/plan.md": "## Real\n",
            "docs/guide.md": "[p](../plans/20-x/plan.md#missing)\n",
            "skills/a/SKILL.md": "[p](../../plans/20-x/plan.md#missing)\n"}), [])



class CanonicalAgentGateTests(unittest.TestCase):
    def test_workstream_structure_checks_agent_document_errors(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "agent").mkdir()
            (root / "agent/bad.md").write_text("# Missing frontmatter\n", encoding="utf-8")
            problems = checks._workstream_structure(checks.Context(root))
            self.assertTrue(any("agent documents:" in issue for issue in problems), problems)

    def test_missing_mandatory_sources_are_reported_without_hiding_live_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'plans').mkdir()
            (root / 'vision').mkdir()
            (root / 'releases').mkdir()
            (root / 'README.md').write_text('[broken](missing.md)\n', encoding='utf-8')
            errors = checks._markdown_links(checks.Context(root))
            self.assertIn('plans/index.md: missing Markdown source', errors)
            self.assertIn('vision/README.md: missing Markdown source', errors)
            self.assertIn('README.md: missing link target missing.md', errors)

    def test_derived_skill_markdown_is_not_a_source_link(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            golden._copy_tree(root)
            context = checks.Context(root)
            baseline = checks._markdown_links(context)
            package = root / ".generated/skills/astrid-dev-test/SKILL.md"
            package.parent.mkdir(parents=True)
            package.write_text("# Derived\n\n[bad](missing.md)\n", encoding="utf-8")
            self.assertEqual(checks._markdown_links(context), baseline)

    def test_relocated_generated_skill_links_and_headings_are_not_authored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            golden._copy_tree(root)
            output = "relocated/skills"
            declaration = root / "otto.toml"
            text = declaration.read_text(encoding="utf-8")
            old = 'skills_output = ".generated/skills"'
            self.assertIn(old, text)
            declaration.write_text(text.replace(old, f'skills_output = "{output}"'),
                                   encoding="utf-8")
            guide = root / "docs/rs1-3-guide.md"
            guide.write_text("# Guide\n\n## Present\n", encoding="utf-8")
            generated = f"{output}/example/SKILL.md"
            authored = "relocated/authored/example/SKILL.md"
            broken = ("[file](missing.md)\n\n"
                      "[heading](../../../docs/rs1-3-guide.md#missing)\n")
            for relative in (generated, authored):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(broken, encoding="utf-8")

            # The declaration is loaded once per checkout/process. Import the
            # copied scripts, not this process's default workspace settings.
            probe = subprocess.run(
                [sys.executable, "-c",
                 "import json, checks; from pathlib import Path; "
                 "context = checks.Context(Path.cwd().parent); "
                 "print(json.dumps([checks.SKILLS_OUTPUT.as_posix(), "
                 "checks._markdown_links(context), checks._link_anchors(context)]))"],
                cwd=root / "scripts", text=True, capture_output=True)
            self.assertEqual(probe.returncode, 0, probe.stdout + probe.stderr)
            actual_output, links, anchors = json.loads(probe.stdout)
            self.assertEqual(actual_output, output)
            self.assertEqual([line for line in links if line.startswith(generated + ":")], [])
            self.assertEqual([line for line in anchors if line.startswith(generated + ":")], [])
            self.assertIn(f"{authored}: missing link target missing.md", links)
            self.assertIn(
                f"{authored}: link to docs/rs1-3-guide.md#missing matches no heading in that file; "
                "point the link at a heading that exists", anchors)


class RetiredAgentSourcesTests(unittest.TestCase):
    def test_restored_authored_skills_or_sync_script_is_refused(self):
        from unittest.mock import patch
        gate = next(entry for entry in checks.REGISTRY if entry.id == "obsolete-sources")
        for name in ("skills", "sync.sh"):
            for kind in ("authored", "dangling-symlink"):
                with self.subTest(name=name, kind=kind), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    path = root / name
                    if kind == "dangling-symlink":
                        path.symlink_to(root / "absent", target_is_directory=name == "skills")
                    elif name == "skills":
                        (path / "astrid-dev").mkdir(parents=True)
                        (path / "astrid-dev/SKILL.md").write_text("Old authoring source.\n", encoding="utf-8")
                    else:
                        path.write_text("#!/bin/sh\n", encoding="utf-8")
                    with patch.object(checks, "_catalog_ready", return_value=True):
                        self.assertEqual(gate.run(checks.Context(root)), [f"obsolete source must be removed: {name}"])

    def test_canonical_sources_and_generated_skills_are_not_retired_paths(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "agent").mkdir()
            generated = root / ".generated/skills/astrid-dev-start"
            generated.mkdir(parents=True)
            (generated / "SKILL.md").write_text("Generated output.\n", encoding="utf-8")
            with patch.object(checks, "_catalog_ready", return_value=True):
                self.assertEqual(checks._obsolete_sources(checks.Context(root)), [])


class PackDispatchCheckTests(unittest.TestCase):
    """`pack-pr-dispatch`: on 16 Dec 2026 Steerable Motion lost 14 of 42 cards to a brief whose venue
    line named its pack repositories in prose and to plans recording no pack pin, while every check
    passed and the lane saw only "nothing to start"."""
    PIN = "1b18a647f70528076156d6b9867d4684bab0e148"
    PINS = (f"[pin](https://github.com/banodoco/Steerable-Motion/tree/{PIN})\n"
            f"| poms_packs | `{'d' * 40}` |\n")
    HEADER = ("| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
              "| --- | --- | --- | --- | --- | --- |\n")
    VENUE = "- **Pack-PR proof venue:** `Steerable-Motion` and `poms_packs`, each proving on its own PR checks."
    PACKS = "astrid-dev `main`, Steerable-Motion and poms_packs by pack PR"
    CARDS = ("| RT-1 Stage a standalone workflow | N | — | poms_packs retake/pack.yaml | `python -m pytest -q tests/t.py` | [ ] |\n"
             "| RT-3 Switch installed ownership | X | — | poms_packs retake/ and Steerable-Motion docs | `x` | [ ] |\n"
             "| RT-9 Landed and routed rows | N | — | poms_packs x | `x` | [x] landed |\n"
             "| RT-8 Routed elsewhere | N | — | Steerable-Motion x | `x` | [~] routed to 91 |\n"
             "| RT-7 Deferred | N | — | Steerable-Motion x | `x` | deferred to Release 19 |\n")
    # Each names an unpinned pack repository, yet `task ready` offers none of them to a pass.
    UNOFFERED = ("| RS1 Review the stage | S | — | Steerable-Motion docs | `x` | [ ] waiting on SM-2 (rounds used: 0 of 1) |\n"
                 "| RT-4 Carried | N | — | Steerable-Motion docs | `x` | [ ] waiting on Release 19: carried |\n"
                 "| RT-5 Recorded hold | N | — | Steerable-Motion docs | `x` | [ ] waiting on RT-1 |\n"
                 "| RT-6 Owner computer | N | — | Steerable-Motion docs; it runs on the owner's computer | `x` | [ ] |\n"
                 "| RT-2 Tester | N | — | Steerable-Motion docs, run by a tester | `x` | [ ] |\n")
    NO_VENUE = ("releases/18/briefs/packs.md: no **Pack-PR proof venue:** line under ## Roles names "
                "`Steerable-Motion` and `poms_packs` in backticks, which Plan 90 routes by pack PR, so the dispatcher "
                "refuses every card writing there (missing focused proof workflow or repository access); name each "
                "repository in backticks on a Roles line, e.g. - **Pack-PR proof venue:** `Steerable-Motion` and "
                "`poms_packs`, each proving on its own PR checks.")

    def setUp(self):
        from types import SimpleNamespace
        # _pack_pr_dispatch imports this lazily. Bind the real loader before
        # patching it, or later tests inherit a deleted temporary workspace.
        import task_dispatch  # noqa: F401
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        env = mock.patch.dict(os.environ, {"ASTRID_DEV_REPOSITORY": "banodoco/astrid-dev"})
        env.start()
        self.addCleanup(env.stop)
        # `_dev_context` reads a workspace's root and declared paths only.
        workspace = SimpleNamespace(root=self.root, paths={"projects": self.root / "plans"})
        load = mock.patch("otto.config.load_workspace", return_value=workspace)
        load.start()
        self.addCleanup(load.stop)
        self.entry = next(entry for entry in checks.REGISTRY if entry.id == "pack-pr-dispatch")

    def write(self, venue=VENUE, pins="", cards=CARDS, status="active", heading="## Roles\n", lane=True):
        """A lane whose one plan routes two pack repositories by pack PR; `pins` is what its inputs.md
        records beside the Run start, and `venue` is written under `heading`. `lane=False` gives the
        plan no lane of its own: its inputs.md records the route and the brief's Dispatcher line
        lists the plan."""
        from test_lane_briefs import brief, plan_text, release_text
        text = brief(lane="packs", releases="18", state="running", go="owner go", rows=(("90-pack", "18"),))
        text = text.replace("astrid-dev `main` |", self.PACKS + " |")
        if venue is not None:
            text = text.replace(heading, f"{heading}\n{venue}\n", 1)
        inputs = "# Inputs\n\n**Run start:** Lane [packs](../../releases/18/briefs/packs.md): go.\n"
        if not lane:
            text = text.replace("## Roles\n", "## Roles\n\n- **Dispatcher:** `deploy`. Plans: 90.\n", 1)
            inputs = "# Inputs\n\n**Run start:** Records go.\n**Release and landing:** astrid-dev `main`, poms_packs by pack PR\n"
        brief_path = self.root / "releases/18/briefs/packs.md"
        brief_path.parent.mkdir(parents=True, exist_ok=True)
        brief_path.write_text(text, encoding="utf-8")
        if not lane:
            # A lane-less plan takes its release from the one open release page that links it.
            (self.root / "releases/18.md").write_text(
                release_text(18, "- [Plan 90](../plans/90-pack/plan.md) — Fixture plan."), encoding="utf-8")
        plan = self.root / "plans/90-pack"
        plan.mkdir(parents=True, exist_ok=True)
        (plan / "plan.md").write_text(plan_text(status), encoding="utf-8")
        (plan / "inputs.md").write_text(inputs + pins, encoding="utf-8")
        (plan / "tasks.md").write_text("# Tasks\n\n" + self.HEADER + cards, encoding="utf-8")

    def errors(self):
        return self.entry.run(checks.Context(self.root))

    def reported(self):
        """The cards of plans/90-pack/tasks.md the check reports."""
        return [error.split(": ")[1].split(" ")[0] for error in self.errors()
                if error.startswith("plans/90-pack/tasks.md")]

    def test_registered_once_as_an_always_check(self):
        entries = [entry for entry in checks.REGISTRY if entry.id == "pack-pr-dispatch"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].trigger, "always")

    def test_pinned_pack_cards_and_a_backticked_venue_line_pass(self):
        self.write(pins=self.PINS)
        self.assertEqual(self.errors(), [])
        # Prose around the backticked names that names no repository the workspace knows faults nothing.
        self.write(venue=self.VENUE + " These repositories have no release branch.", pins=self.PINS)
        self.assertEqual(self.errors(), [])

    def test_an_open_card_naming_an_unpinned_pack_repository_fails_with_plan_card_and_fix(self):
        self.write()
        self.assertEqual(self.errors(), [
            "plans/90-pack/tasks.md: RT-1 names `poms_packs`, which the plan routes by pack PR, but "
            "plans/90-pack/inputs.md records no single pinned revision for it, so a grant_ready pass refuses "
            "the card; record one there: a link such as "
            "https://github.com/banodoco/poms_packs/tree/<40-character commit>, or a table row "
            "| poms_packs | `<40-character commit>` |",
            "plans/90-pack/tasks.md: RT-3 names `Steerable-Motion`, `poms_packs`, which the plan routes by "
            "pack PR, but plans/90-pack/inputs.md records no single pinned revision for them, so a grant_ready "
            "pass refuses the card; record one for each there: a link such as "
            "https://github.com/banodoco/steerable-motion/tree/<40-character commit>, or a table row "
            "| Steerable-Motion | `<40-character commit>` |"])
        # The same records pass once every offered card's pack repository has its single pin.
        self.write(pins=self.PINS)
        self.assertEqual(self.errors(), [])
        # Two pins of one repository are no single pin either.
        self.write(cards=self.CARDS.split("\n")[0] + "\n",
                   pins=f"[one](https://github.com/banodoco/poms_packs/tree/{'d' * 40}) "
                        f"[two](https://github.com/banodoco/poms_packs/tree/{'e' * 40})\n")
        self.assertEqual(len(self.errors()), 1)
        # A done plan's cards are no cards to dispatch.
        self.write(status="done")
        self.assertEqual(self.errors(), [])

    def test_only_cards_the_ready_reader_offers_are_reported(self):
        """A review, a card carried to a later release, one on a recorded hold and one that runs on the
        owner's computer or by a tester are never offered to a pass, so no pass refuses them."""
        self.write(cards=self.UNOFFERED + self.CARDS)
        self.assertEqual(self.reported(), ["RT-1", "RT-3"])

    def test_a_misplaced_or_missing_venue_line_fails_as_no_venue_is_read(self):
        # The dispatcher reads the line under ## Roles only: under another heading it is as good as
        # absent, and every pack card is refused though its pin is recorded.
        for venue, heading in ((self.VENUE, "## How it runs\n"), (None, "## Roles\n")):
            with self.subTest(venue=venue, heading=heading):
                self.write(venue=venue, heading=heading, pins=self.PINS)
                self.assertEqual(self.errors(), [self.NO_VENUE])

    def test_a_venue_line_the_dispatcher_cannot_read_fails_naming_the_brief_and_its_fix(self):
        # Steerable Motion's brief named its pack repositories in prose and a workflow file in backticks.
        self.write(venue="- **Pack-PR proof venue:** the pack PR. Steerable-Motion and poms_packs have no "
                         "release branch and no `focused-proof.yml` to dispatch.", pins=self.PINS)
        self.assertEqual(self.errors(), [self.NO_VENUE])
        # A repository the line leaves out is the lane's fault as much as one named unreadably.
        self.write(venue="- **Pack-PR proof venue:** `poms_packs` proves on its own PR checks.", pins=self.PINS)
        errors = self.errors()
        self.assertEqual(len(errors), 1)
        self.assertIn("names `Steerable-Motion` in backticks, which Plan 90 routes by pack PR", errors[0])

    def test_a_repository_name_outside_backticks_on_the_venue_line_fails(self):
        """The dispatcher reads backticks only. A plain name it could resolve records no venue, so the
        line is refused rather than read."""
        self.write(venue="- **Pack-PR proof venue:** `Steerable-Motion` and `poms_packs`; Dev, App and Runtime "
                         "keep the dispatched focused proof, and astrid-pinokio proves on its own.",
                   pins=self.PINS)
        self.assertEqual(self.errors(), [
            "releases/18/briefs/packs.md: **Pack-PR proof venue:** names Dev, App, Runtime and astrid-pinokio "
            "outside backticks, where the dispatcher reads no repository; put repository names in backticks"])
        # A word that names no repository the workspace knows is prose.
        self.write(venue=self.VENUE + " Every app and the runtime prove on their own checks.", pins=self.PINS)
        self.assertEqual(self.errors(), [])

    def test_a_lane_less_plan_is_checked_under_the_brief_whose_dispatcher_line_lists_it(self):
        """A plan with no lane of its own is deployed under the one lane brief whose Dispatcher line
        lists it, so that brief's Roles line is where the dispatcher reads its venue."""
        self.write(lane=False, venue="- **Pack-PR proof venue:** `Steerable-Motion` proves on its own PR checks.")
        self.assertEqual(self.errors(), [
            "plans/90-pack/tasks.md: RT-1 names `poms_packs`, which the plan routes by pack PR, but "
            "plans/90-pack/inputs.md records no single pinned revision for it, so a grant_ready pass refuses "
            "the card; record one there: a link such as "
            "https://github.com/banodoco/poms_packs/tree/<40-character commit>, or a table row "
            "| poms_packs | `<40-character commit>` |",
            "plans/90-pack/tasks.md: RT-3 names `poms_packs`, which the plan routes by pack PR, but "
            "plans/90-pack/inputs.md records no single pinned revision for it, so a grant_ready pass refuses "
            "the card; record one there: a link such as "
            "https://github.com/banodoco/poms_packs/tree/<40-character commit>, or a table row "
            "| poms_packs | `<40-character commit>` |",
            "releases/18/briefs/packs.md: no **Pack-PR proof venue:** line under ## Roles names `poms_packs` in "
            "backticks, which Plan 90 routes by pack PR, so the dispatcher refuses every card writing there "
            "(missing focused proof workflow or repository access); name each repository in backticks on a "
            "Roles line, e.g. - **Pack-PR proof venue:** `poms_packs`, each proving on its own PR checks."])
        # Named in backticks and pinned, the same lane passes.
        self.write(lane=False, pins=self.PINS)
        self.assertEqual(self.errors(), [])


class GeneratedSkillsUntrackedTests(unittest.TestCase):
    def run_rule(self, root):
        entry = next(entry for entry in checks.REGISTRY if entry.id == "generated-skills-untracked")
        self.assertEqual(entry.trigger, "always")
        return entry.run(checks.Context(root))

    def repo(self, files, tracked):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        for name in files:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")
        for name in tracked:
            subprocess.run(["git", "-C", str(root), "add", "-f", name], check=True)
        return root

    def test_passes_when_no_skill_or_generated_file_is_tracked(self):
        # An untracked, ignored-style generated package does not count.
        root = self.repo(["agent/start.md", ".generated/skills/astrid-dev-start/SKILL.md"],
                         tracked=["agent/start.md"])
        self.assertEqual(self.run_rule(root), [])

    def test_fails_for_tracked_generated_and_skill_files(self):
        root = self.repo(["agent/start.md", ".generated/skills/astrid-dev-start/SKILL.md",
                          "docs/tools/SKILL.md"],
                         tracked=["agent/start.md", ".generated/skills/astrid-dev-start/SKILL.md",
                                  "docs/tools/SKILL.md"])
        errors = self.run_rule(root)
        self.assertEqual(len(errors), 2)
        self.assertTrue(any(error.startswith(".generated/skills/astrid-dev-start/SKILL.md:") for error in errors))
        self.assertTrue(any(error.startswith("docs/tools/SKILL.md:") for error in errors))


if __name__ == "__main__":
    unittest.main()
