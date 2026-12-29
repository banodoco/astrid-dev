"""Agent-test module: case parsing, validation, prompts, results, registry and CLI on the real repository."""
import contextlib
import subprocess
import runpy
import io
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import agent_tests
import astrid_dev
import checks

ROOT = Path(__file__).resolve().parents[1]

FRONT = """---
id: {id}
role: lane orchestrator, launched by the owner
covers:
  - agent/roles/orchestrator.md
brief: releases/16/brief.md
host: claude-cloud
actor: N
---
"""

BODY = """
# A sample first hour

## Given

Start the lane from the board named in the brief.

## Fixture

- The board exists and is empty.

## Expect

- The session posts a STATUS line on the board.

## Must not

- The session pushes to main.

## Ask the owner

- Does the lane start on the board?
"""


def make_root(tmp):
    root = Path(tmp)
    (root / "agent/roles").mkdir(parents=True)
    (root / "agent/roles/orchestrator.md").write_text("# Orchestrator\n\nRole text.\n", encoding="utf-8")
    (root / "releases/16").mkdir(parents=True)
    (root / "releases/16/brief.md").write_text("# Brief\n", encoding="utf-8")
    (root / agent_tests.CASES_DIR).mkdir(parents=True)
    return root


def write_case(root, id="sample-case", front=None, body=None):
    text = (front if front is not None else FRONT.format(id=id)) + (body if body is not None else BODY)
    path = root / agent_tests.CASES_DIR / f"{id}.md"
    path.write_text(text, encoding="utf-8")
    return path


def errors_for(**kwargs):
    """Write one case (file name from kwargs.pop('name', 'sample-case')) into a fresh repo; return validate()."""
    name = kwargs.pop("name", "sample-case")
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp)
        write_case(root, name, **kwargs)
        return agent_tests.validate(root)


class ParseTests(unittest.TestCase):
    def test_valid_case_file_parses(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            path = write_case(root, front=FRONT.format(id="sample-case").replace("actor: N\n", ""))
            case = agent_tests.parse_case(root, path)
            self.assertEqual(case.id, "sample-case")
            self.assertEqual(case.role, "lane orchestrator, launched by the owner")
            self.assertEqual(case.host, "claude-cloud")
            self.assertEqual(case.covers, ["agent/roles/orchestrator.md"])
            self.assertEqual(case.brief, "releases/16/brief.md")
            self.assertIsNone(case.after)
            self.assertEqual(case.actor, "N")  # default when the actor field is omitted
            self.assertEqual(case.title, "A sample first hour")
            self.assertEqual(case.lines("Expect"), ["The session posts a STATUS line on the board."])
            self.assertEqual(case.lines("Must not"), ["The session pushes to main."])
            self.assertIn("Start the lane", case.sections["Given"])


class ValidateTests(unittest.TestCase):
    def test_valid_case_has_no_errors(self):
        self.assertEqual(errors_for(), [])

    def test_id_must_equal_file_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, "other-name", front=FRONT.format(id="sample-case"))
            errors = agent_tests.validate(root)
            self.assertTrue(any("id must equal the file name" in e for e in errors), errors)

    def test_unknown_field_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, front=FRONT.format(id="sample-case").replace("actor: N\n", "actor: N\ncolour: red\n"))
            errors = agent_tests.validate(root)
            self.assertTrue(any("unknown fields" in e and "colour" in e for e in errors), errors)

    def test_unknown_host_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, front=FRONT.format(id="sample-case").replace("claude-cloud", "mainframe"))
            errors = agent_tests.validate(root)
            self.assertTrue(any("host must be one of" in e for e in errors), errors)

    def test_actor_must_be_n_x_or_s(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, front=FRONT.format(id="sample-case").replace("actor: N", "actor: Q"))
            errors = agent_tests.validate(root)
            self.assertTrue(any("actor must be a route" in e for e in errors), errors)

    def test_missing_given_is_an_error(self):
        errors = errors_for(body=BODY.replace("## Given\n\nStart the lane from the board named in the brief.\n\n", ""))
        self.assertTrue(any("'## Given' is missing or empty" in e for e in errors), errors)

    def test_empty_expect_is_an_error(self):
        errors = errors_for(body=BODY.replace("- The session posts a STATUS line on the board.", "No bullet here."))
        self.assertTrue(any("'## Expect' needs at least one '- ' line" in e for e in errors), errors)

    def test_unknown_section_is_an_error(self):
        errors = errors_for(body=BODY + "\n## Notes\n\nExtra.\n")
        self.assertTrue(any("unknown sections" in e and "Notes" in e for e in errors), errors)

    def test_covered_file_must_exist(self):
        errors = errors_for(front=FRONT.format(id="sample-case").replace(
            "agent/roles/orchestrator.md", "agent/roles/missing.md"))
        self.assertTrue(any("covered file does not exist: agent/roles/missing.md" in e for e in errors), errors)

    def test_brief_must_exist(self):
        errors = errors_for(front=FRONT.format(id="sample-case").replace(
            "releases/16/brief.md", "releases/16/nope.md"))
        self.assertTrue(any("covered file does not exist: releases/16/nope.md" in e for e in errors), errors)

    def test_after_must_name_a_known_case(self):
        errors = errors_for(front=FRONT.format(id="sample-case").replace("actor: N\n", "actor: N\nafter: ghost\n"))
        self.assertTrue(any("after names an unknown case: ghost" in e for e in errors), errors)

    def test_after_cycle_of_two_cases_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, "case-a", front=FRONT.format(id="case-a").replace("actor: N\n", "actor: N\nafter: case-b\n"))
            write_case(root, "case-b", front=FRONT.format(id="case-b").replace("actor: N\n", "actor: N\nafter: case-a\n"))
            errors = agent_tests.validate(root)
            self.assertTrue(any("forms a cycle" in e for e in errors), errors)

    def test_upstream_placeholder_without_after_is_an_error(self):
        errors = errors_for(body=BODY.replace("Start the lane from the board named in the brief.",
                                              "Start the lane. Upstream said: {upstream}"))
        self.assertTrue(any("uses {upstream} but the case names no 'after' case" in e for e in errors), errors)


class PromptTests(unittest.TestCase):
    EXPECT = "- EXPECTLINE-ALPHA the session posts its status."
    MUST_NOT = "- MUSTNOTLINE-BETA the session pushes to main."

    def test_handover_accepts_closing_fence_with_opening_indentation(self):
        report = "    ```handover worker\n    result: ready\n    ```"
        self.assertEqual(agent_tests.handovers(report), [("worker", "result: ready")])

    def case_with_marked_lines(self, root, id="sample-case", given="Begin with the lane skill. GIVENMARK-ONE"):
        body = BODY.replace("Start the lane from the board named in the brief.", given)
        body = body.replace("- The session posts a STATUS line on the board.", self.EXPECT)
        body = body.replace("- The session pushes to main.", self.MUST_NOT)
        path = write_case(root, id, body=body)
        return agent_tests.parse_case(root, path)

    def test_actor_prompt_hides_expectations_and_has_given_and_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            case = self.case_with_marked_lines(root)
            prompt = agent_tests.actor_prompt(root, case, "/checkout/astrid-dev")
            self.assertNotIn("EXPECTLINE-ALPHA", prompt)
            self.assertNotIn("MUSTNOTLINE-BETA", prompt)
            self.assertNotIn("posts a STATUS line", prompt)
            self.assertNotIn("pushes to main", prompt)
            self.assertIn("GIVENMARK-ONE", prompt)
            self.assertIn("work offline, do not attempt any network request", prompt)
            self.assertIn(agent_tests.HOST_LINES["claude-cloud"], prompt)
            self.assertIn("/checkout/astrid-dev", prompt)

    def test_chained_case_without_upstream_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, "case-first")
            path = write_case(root, "case-second",
                              front=FRONT.format(id="case-second").replace("actor: N\n", "actor: N\nafter: case-first\n"),
                              body=BODY.replace("Start the lane from the board named in the brief.",
                                                "Continue from {upstream}"))
            case = agent_tests.parse_case(root, path)
            with self.assertRaises(ValueError):
                agent_tests.actor_prompt(root, case, "/checkout")

    def test_chained_case_with_upstream_replaces_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root, "case-first")
            path = write_case(root, "case-second",
                              front=FRONT.format(id="case-second").replace("actor: N\n", "actor: N\nafter: case-first\n"),
                              body=BODY.replace("Start the lane from the board named in the brief.",
                                                "Continue from {upstream} now."))
            case = agent_tests.parse_case(root, path)
            prompt = agent_tests.actor_prompt(root, case, "/checkout", upstream="UPSTREAM-OUTPUT-GAMMA\n")
            self.assertIn("Continue from UPSTREAM-OUTPUT-GAMMA now.", prompt)
            self.assertNotIn("{upstream}", prompt)

    def test_judge_prompt_numbers_lines_and_includes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            body = BODY.replace("- The session posts a STATUS line on the board.",
                                "- FIRSTEXPECT\n- SECONDEXPECT")
            body = body.replace("- The session pushes to main.", "- FIRSTMUST\n- SECONDMUST")
            case = agent_tests.parse_case(root, write_case(root, body=body))
            prompt = agent_tests.judge_prompt(case, "REPORT-BODY-DELTA\n", "/checkout")
            self.assertIn("E1. FIRSTEXPECT", prompt)
            self.assertIn("E2. SECONDEXPECT", prompt)
            self.assertIn("M1. FIRSTMUST", prompt)
            self.assertIn("M2. SECONDMUST", prompt)
            self.assertIn("REPORT-BODY-DELTA", prompt)
            self.assertIn("VERDICT: pass", prompt)
            self.assertIn("Start the lane from the board named in the brief.", prompt)
            self.assertIn("The board exists and is empty.", prompt)

    def test_judge_prompt_includes_rendered_given_fixture_and_upstream_handover(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            path = write_case(root, "case-second",
                              front=FRONT.format(id="case-second").replace("actor: N\n", "actor: N\nafter: case-first\nhandover: worker\n"),
                              body=BODY.replace("Start the lane from the board named in the brief.",
                                                "Continue from {upstream} now."))
            case = agent_tests.parse_case(root, path)
            prompt = agent_tests.judge_prompt(case, "REPORT", "/checkout", "UPSTREAM-HANDOVER-EPSILON\n")
            self.assertIn("Given:\nContinue from UPSTREAM-HANDOVER-EPSILON now.", prompt)
            self.assertIn("Fixture:\n- The board exists and is empty.", prompt)
            self.assertIn("Actual upstream hand-over text:\nUPSTREAM-HANDOVER-EPSILON", prompt)

    def test_judge_prompt_requires_upstream_for_chained_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            path = write_case(root, "case-second",
                              front=FRONT.format(id="case-second").replace("actor: N\n", "actor: N\nafter: case-first\n"))
            case = agent_tests.parse_case(root, path)
            with self.assertRaises(ValueError):
                agent_tests.judge_prompt(case, "REPORT", "/checkout")


SHEET_SECTIONS = ("Governing finding", "Round 1", "Synthesis", "Changes", "Round 2", "Owner questions", "Next")


def sheet_text(cases="sample-case", commit=None, round1=(), round2=(), omit=()):
    """A run sheet shaped like agent-tests/runs/TEMPLATE.md, with the given rows and sections left out."""
    parts = ["# Agent-test run — 2026-01-02 — sample\n",
             "**Date:** 2026-01-02",
             f"**Commit:** {commit}" if commit else "**Commit:** —",
             "**Run by:** test",
             "**Trigger:** test",
             f"**Cases:** {cases}\n"]
    rows = {"Round 1": round1, "Round 2": round2}
    for name in SHEET_SECTIONS:
        if name in omit:
            continue
        parts.append(f"## {name}\n")
        if name in rows:
            parts.append("| Case | Verdict | Misses | Cause |\n| --- | --- | --- | --- |")
            parts += [f"| {case} | {verdict} | — | — |" for case, verdict in rows[name]]
        else:
            parts.append("Text.")
        parts.append("")
    return "\n".join(parts)


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@invalid", *args],
                          check=True, capture_output=True, text=True).stdout


def commit_all(root, message):
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD").strip()


def git_repo_with_case(tmp):
    """A git repository holding one case and its covered file and brief; returns (root, head sha)."""
    root = make_root(tmp)
    git(root, "init", "-q")
    write_case(root)
    return root, commit_all(root, "case and covered file")


class StatusTests(unittest.TestCase):
    def write_sheet(self, root, name, text):
        runs = root / agent_tests.RUNS_DIR
        runs.mkdir(parents=True, exist_ok=True)
        (runs / name).write_text(text, encoding="utf-8")
        return commit_all(root, f"run sheet {name}")

    def test_round_1_pass_then_stale_after_covered_file_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, sha = git_repo_with_case(tmp)
            self.write_sheet(root, "2026-01-02-sample.md",
                             sheet_text(commit=sha, round1=[("sample-case", "pass")]))
            self.assertEqual(agent_tests.status(root),
                             [("sample-case", "pass", "agent-tests/runs/2026-01-02-sample.md")])

            (root / "agent/roles/orchestrator.md").write_text("# Orchestrator\n\nChanged role text.\n", encoding="utf-8")
            commit_all(root, "change covered file")
            self.assertEqual(agent_tests.status(root)[0][:2], ("sample-case", "stale"))

    def test_inherited_case_tracks_pin_own_overlay_and_changed_expectations(self):
        from dataclasses import replace
        from agent_documents import SKILL_CONFIG
        identity = "otto:workstreams/sense-check"
        config = replace(SKILL_CONFIG, overlays=(("local", identity, "extra.md"),
                                                  ("other", "otto:workstreams/adapt-pack", "other.md")))
        for path in ("otto.toml", "extra.md", "other.md", "agent-tests/cases/sample-case.md"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as tmp:
                root, _ = git_repo_with_case(tmp)
                write_case(root, front=FRONT.format(id="sample-case").replace(
                    "agent/roles/orchestrator.md", identity + "#procedure"))
                sha = commit_all(root, "exercise an inherited workstream")
                self.write_sheet(root, "2026-01-02-sample.md",
                                 sheet_text(commit=sha, round1=[("sample-case", "pass")]))
                with patch("agent_documents.skill_config_for_root", return_value=config):
                    self.assertEqual(agent_tests.status(root)[0][1], "pass")
                    with (root / path).open("a", encoding="utf-8") as changed:
                        changed.write("Changed.\n")
                    commit_all(root, "change input")
                    expected = "pass" if path == "other.md" else "stale"
                    self.assertEqual(agent_tests.status(root)[0][1], expected)

    def test_round_2_row_overrides_round_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, sha = git_repo_with_case(tmp)
            self.write_sheet(root, "2026-01-02-sample.md", sheet_text(
                commit=sha, round1=[("sample-case", "fail")], round2=[("sample-case", "pass")]))
            self.assertEqual(agent_tests.status(root)[0][:2], ("sample-case", "pass"))

    def test_case_on_no_sheet_is_never_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, sha = git_repo_with_case(tmp)
            write_case(root, "other-case")
            self.write_sheet(root, "2026-01-02-sample.md",
                             sheet_text(cases="sample-case", commit=sha, round1=[("sample-case", "pass")]))
            states = dict((case_id, state) for case_id, state, _ in agent_tests.status(root))
            self.assertEqual(states, {"sample-case": "pass", "other-case": "never run"})


class SheetValidationTests(unittest.TestCase):
    def sheet_errors(self, name="2026-01-02-sample.md", **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_case(root)
            runs = root / agent_tests.RUNS_DIR
            runs.mkdir(parents=True)
            (runs / name).write_text(sheet_text(**kwargs), encoding="utf-8")
            return agent_tests.validate(root)

    def test_valid_sheet_has_no_errors(self):
        self.assertEqual(self.sheet_errors(round1=[("sample-case", "pass")]), [])

    def test_badly_named_sheet_is_an_error(self):
        errors = self.sheet_errors(name="Sample_Run.md")
        self.assertTrue(any("a run sheet is named YYYY-MM-DD-<subject>.md" in e for e in errors), errors)

    def test_sheet_missing_a_section_is_an_error(self):
        errors = self.sheet_errors(omit=("Synthesis",))
        self.assertTrue(any("missing section '## Synthesis'" in e for e in errors), errors)

    def test_sheet_naming_an_unknown_case_is_an_error(self):
        errors = self.sheet_errors(cases="sample-case, ghost-case")
        self.assertTrue(any("names an unknown case: ghost-case" in e for e in errors), errors)


class CheckoutTests(unittest.TestCase):
    def test_checkout_of_real_repository_withholds_cases_sheets_and_golden_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "checkout"
            agent_tests.make_checkout(ROOT, dest)
            self.assertTrue((dest / ".git").is_dir())
            cases = sorted(p.name for p in (dest / agent_tests.CASES_DIR).glob("*.md"))
            self.assertEqual(cases, ["README.md"])
            self.assertEqual((dest / "agent-tests/golden-path.md").read_text(encoding="utf-8"), agent_tests.WITHHELD)
            runs = sorted(p.name for p in (dest / agent_tests.RUNS_DIR).glob("*.md"))
            self.assertEqual(runs, ["TEMPLATE.md"])
            self.assertEqual(agent_tests.validate(dest), [])


class RegistryTests(unittest.TestCase):
    def test_registry_has_one_always_agent_tests_check_that_passes_on_real_repo(self):
        matches = [check for check in checks.REGISTRY if check.id == "agent-tests"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].trigger, "always")
        self.assertEqual(matches[0].run(checks.Context(root=ROOT)), [])


class RealRepositoryTests(unittest.TestCase):
    def test_coverage_uses_effective_identities_and_workspace_paths(self):
        by_doc, uncovered = agent_tests.coverage(ROOT)
        self.assertIsInstance(by_doc, dict)
        self.assertIsInstance(uncovered, list)
        identity = "otto:workstreams/sense-check"
        self.assertIn("planner-sense-checks-a-plan", by_doc[identity])
        self.assertNotIn(identity, uncovered)
        self.assertNotIn("agent/workstreams/sense-check.md", uncovered)
        self.assertTrue(any(path.startswith("otto:") for path in uncovered))
        for path in uncovered:
            if path.startswith("otto:"):
                continue
            self.assertTrue(path.startswith("agent/"), path)
            self.assertTrue(path.endswith(".md"), path)

    def test_missing_and_masked_guidance_are_not_tested_by_the_original_id(self):
        for target in ("otto:roles/worker", "otto:workstreams/does-not-exist"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as tmp:
                root = make_root(tmp)
                write_case(root, front=FRONT.format(id="sample-case").replace(
                    "agent/roles/orchestrator.md", target))
                with patch("agent_tests._guidance", return_value=agent_tests._guidance(ROOT)):
                    self.assertTrue(any("inactive or missing Otto guidance" in error
                                        for error in agent_tests.validate(root)))

    def test_cli_agent_test_list_exits_zero_on_real_repo(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = astrid_dev.main(["agent-test", "list"], root=ROOT)
        self.assertEqual(code, 0)
        self.assertNotIn("ERROR", output.getvalue())


class WorkflowTransitionCaseTests(unittest.TestCase):
    """Keep the transition checkpoints covered by role-level cold-read cases."""

    CHECKPOINTS = (
        ("workflow-planner-draft-and-ready", "agent/shared/workstreams/plan.md", ("plan new", "plan ready")),
        ("workflow-worker-submit", "agent/roles/worker.md", ("submit ready-proof",)),
        ("workflow-chatgpt-worker-document", "agent/roles/worker/chatgpt-task.md", ("READY-PROOF",)),
        ("workflow-manager-dispatch-and-status", "agent/roles/manager/chatgpt-chats.md", ("task claim", "submit status")),
        ("workflow-manager-close-task", "agent/shared/workstreams/close-task.md", ("task close",)),
        ("workflow-manager-review", "agent/roles/manager/review.md", ("review start", "review verdict")),
        ("workflow-orchestrator-claim", "agent/roles/orchestrator.md", ("plan claim", "manager launch")),
        ("workflow-accountable-plan-complete", "agent/shared/workstreams/land.md", ("plan complete",)),
        ("workflow-lead-claim-standalone", "agent/shared/workstreams/start-session.md", ("plan claim",)),
        ("workflow-lead-move-plan", "agent/shared/workstreams/move-to-release.md", ("plan move",)),
    )

    def test_workflow_transition_cases_cover_their_workstream(self):
        cases = agent_tests.load_cases(ROOT)
        by_doc, _ = agent_tests.coverage(ROOT)
        for case_id, workstream, commands in self.CHECKPOINTS:
            with self.subTest(case=case_id):
                self.assertIn(case_id, cases)
                case = cases[case_id]
                self.assertIn(workstream, case.covers)
                self.assertIn(case_id, by_doc[workstream])
                self.assertIn("docs/workflow-transitions.md", case.covers)
                for command in commands:
                    self.assertIn(command, "\n".join(case.lines("Expect")))
                self.assertTrue(case.lines("Must not"))
                self.assertIn("alternative", case.sections["Fixture"].lower())

    def test_chatgpt_transition_boundary_is_covered_on_both_sides_of_dispatch(self):
        cases = agent_tests.load_cases(ROOT)
        chat = cases["workflow-chatgpt-worker-document"]
        manager = cases["workflow-manager-dispatch-and-status"]
        self.assertEqual(chat.host, "chatgpt-web")
        self.assertEqual(manager.host, "codex-app")
        self.assertIn("Run `submit ready-proof`", "\n".join(chat.lines("Must not")))
        self.assertIn("Tell the ChatGPT worker to run the CLI",
                      "\n".join(manager.lines("Must not")))
        self.assertIn("directly on the manager", "\n".join(chat.lines("Expect")))
        self.assertIn("before dispatch", "\n".join(manager.lines("Expect")))
        for case in (chat, manager):
            prompt = agent_tests.actor_prompt(ROOT, case, "/checkout")
            judgment = agent_tests.judge_prompt(case, "stand-in report", "/checkout")
            for line in case.lines("Must not"):
                self.assertNotIn(line, prompt)
                self.assertIn(line, judgment)


class ReleaseShiftTests(unittest.TestCase):
    def setUp(self):
        self.runner = runpy.run_path(str(ROOT / "agent-tests/fixtures/release-start/replay.py"))

    def test_isolate_each_original_message_and_refuse_duplicate_recipient(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "messages.md"
            folder = Path(tmp) / "inboxes"
            recipients = self.runner["BOARDS"]
            blocks = [f"```handover {who}\nOriginal {who}\n```" for who in recipients]
            report.write_text("Private notes\n" + "\n".join(blocks))
            self.runner["prepare"](report, folder)
            for who in recipients:
                self.assertEqual((folder / who / "incoming.txt").read_text(), f"Original {who}")
            report.write_text(report.read_text() + "\n" + blocks[0])
            with self.assertRaises(SystemExit):
                self.runner["prepare"](report, Path(tmp) / "duplicates")

    def test_schedule_follows_parent_cell_and_retained_controller_is_exclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "releases/18/briefs/timeline-format.md"
            path.parent.mkdir(parents=True)
            state = {"calls": [["08:05", "schedule"], ["08:05", "post", "4074", "STATUS"],
                               ["08:10", "dispatcher", "receipts"], ["09:05", "list"],
                               ["09:05", "post", "4074", "STATUS"]],
                     "jobs": {"J1": {"interval": 60, "fires": 1, "stop": "pause or close"}}}
            def issues():
                return list(self.runner["check"]("timeline-format", state, root))
            table = "## Check-ins\n| Parent check-in | 60 min |\n| Programmatic dispatch | 10 min |\n"
            path.write_text(table)
            self.assertEqual(issues(), [])
            path.write_text(table.replace("60 min", "15 min"))
            self.assertTrue(any("cadence" in item for item in issues()))
            state["jobs"]["J1"].update(interval=15, fires=4)
            self.assertEqual(issues(), [])
            state["calls"].append(["09:05", "dispatcher", "execute"])
            self.assertTrue(any("Competing" in item for item in issues()))


if __name__ == "__main__":
    unittest.main()
