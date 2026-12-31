"""Offline policy and API-file adapter tests for planning auto-merge."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from auto_merge import eligibility_reason, main, required_checks_reason

ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 40
RULES = [{"type": "pull_request"}, {"type": "required_status_checks", "parameters": {"required_status_checks": [
    {"context": "documentation", "integration_id": 15368}, {"context": "legacy-status"}]}}]


def check_run(name, conclusion="success", status="completed", app=15368, started="2026-12-08T10:00:00Z", id=1):
    return {"id": id, "name": name, "head_sha": SHA, "status": status, "conclusion": conclusion,
            "started_at": started, "app": {"id": app}}


def check_pages(*runs):
    return [{"total_count": len(runs), "check_runs": list(runs)}]


GREEN_STATUS = {"sha": SHA, "statuses": [{"context": "legacy-status", "state": "success"}]}


class EligibilityTests(unittest.TestCase):
    def reason(self, **changes):
        inputs = dict(draft=False, author_association="MEMBER", labels=[], body=None,
                      changed_paths=["plans/01-example/plan.md"], file_entries=[])
        inputs.update(changes)
        return eligibility_reason(**inputs)

    def test_allowed_associations_and_paths(self):
        for association in ("OWNER", "MEMBER", "COLLABORATOR"):
            with self.subTest(association=association):
                self.assertIsNone(self.reason(author_association=association, changed_paths=[
                    "plans/a.md", "releases/13.md", "vision/gaps/a.md", "docs/guide.md",
                    "strategy.md", "README.md", "docs/nested/README.md"], file_entries=[
                        {"filename": "releases/13.md", "patch": "@@ -1 +1 @@\n-Approach: old\n+Approach: new"}]))

    def test_anchored_captured_ids_do_not_bypass_release_owner_guard(self):
        from test_workspace import assert_id_probe
        assert_id_probe(self, r"""
from auto_merge import eligibility_reason
path = "releases/0.md"
def reason(patch=None):
    files = [] if patch is None else [{"filename": path, "patch": patch}]
    return eligibility_reason(False, "MEMBER", [], "", [path], file_entries=files)
assert reason() == "release brief patch unavailable"
assert reason("+**State:** Final") == "release brief changes **State:**"
assert reason("+- [Plan 40](../plans/40-alpha/plan.md)") == "release brief changes ## Included plans"
assert reason("+- [Plan 1](../plans/1-alpha/plan.md)") == "release brief changes ## Included plans"
assert reason("+Approach: New wording") is None
""")

    def test_planning_roots_and_release_id_come_from_workspace(self):
        roots = {kind: Path("renamed") / kind
                 for kind in ("projects", "releases", "vision", "gaps")}
        path = "renamed/releases/R13.md"
        with patch("auto_merge.get_workspace") as settings:
            settings.return_value.relative_path.side_effect = roots.__getitem__
            settings.return_value.id_pattern.side_effect = {
                "release": r"R\d+", "project": r"P\d+",
            }.__getitem__
            self.assertIsNone(self.reason(changed_paths=["renamed/projects/25-cloud/plan.md",
                                                        "renamed/gaps/a.md"]))
            self.assertEqual(self.reason(changed_paths=["plans/a.md"]),
                             "changed path outside planning content")
            self.assertEqual(self.reason(changed_paths=["renamed/projects-other/a.md"]),
                             "changed path outside planning content")
            self.assertEqual(self.reason(changed_paths=[path]), "release brief patch unavailable")
            for patch_text in ("+**Kind:** Major", "+- [Plan P7](../projects/P7-new/plan.md)",
                               "+- [Plan 1](../projects/1-new/plan.md)"):
                with self.subTest(patch=patch_text):
                    self.assertIsNotNone(self.reason(changed_paths=[path], file_entries=[
                        {"filename": path, "patch": patch_text}]))
            self.assertIsNone(self.reason(changed_paths=[path], file_entries=[
                {"filename": path, "patch": "+Approach: New wording"}]))

    def test_release_zero_has_the_same_owner_guard_as_other_declared_releases(self):
        path = "releases/0.md"
        self.assertEqual(self.reason(changed_paths=[path]), "release brief patch unavailable")
        self.assertEqual(self.reason(changed_paths=[path], file_entries=[
            {"filename": path, "patch": "+**State:** Final"}]),
            "release brief changes **State:**")

    def test_draft(self):
        self.assertEqual(self.reason(draft=True), "draft pull request")

    def test_untrusted_associations(self):
        for association in ("CONTRIBUTOR", "FIRST_TIMER", "FIRST_TIME_CONTRIBUTOR",
                            "NONE", "MANNEQUIN", "member", "", None):
            with self.subTest(association=association):
                self.assertIsNotNone(self.reason(author_association=association))

    def test_hold_label_is_exact(self):
        self.assertEqual(self.reason(labels=["needs-review", "hold"]), "hold label")
        self.assertIsNone(self.reason(labels=["Hold", "hold-off", "needs-review"]))

    def test_body_phrase_is_exact_and_anywhere(self):
        for body in ("Owner decision needed", "Before\nOwner decision needed: scope\nAfter"):
            self.assertEqual(self.reason(body=body), "Owner decision needed in body")
        for body in (None, "", "owner decision needed", "Owner Decision Needed"):
            self.assertIsNone(self.reason(body=body))

    def test_empty_file_list(self):
        self.assertEqual(self.reason(changed_paths=[]), "empty file list")

    def test_disallowed_paths_and_case_differences(self):
        for path in ("scripts/x.py", ".github/workflows/docs.yml", "skills/x.md",
                     "templates/x.md", "env/x", "src/x", "other.md", "plans-other/x",
                     "plans", "Plans/x", "DOCS/x", "readme.md", "Strategy.md",
                     "README.md/extra", "strategy.md.bak"):
            with self.subTest(path=path):
                self.assertIsNotNone(self.reason(changed_paths=["docs/ok.md", path]))

    def test_noncanonical_paths(self):
        for path in ("plans/../scripts/x", "plans/../docs/x", "../plans/x", "./docs/x",
                     "/docs/x", "docs//x", "docs/./x", "docs/", "", "docs\\x",
                     "docs/a/../../scripts/x", None):
            with self.subTest(path=path):
                self.assertEqual(self.reason(changed_paths=[path]), "non-canonical changed path")

    def test_rename_sources_must_also_be_planning(self):
        self.assertIsNotNone(self.reason(changed_paths=["plans/new.md", "scripts/old.py"]))
        self.assertIsNone(self.reason(changed_paths=["plans/new.md", "docs/old.md"]))

    def test_release_kind_and_state_changes_are_not_eligible(self):
        for field in ("Kind", "State"):
            for change, diff in (
                ("addition", f"+**{field}:** Final"),
                ("removal", f"-**{field}:** Draft"),
                ("change", f"-**{field}:** Draft\n+**{field}:** Final"),
            ):
                with self.subTest(field=field, change=change):
                    reason = self.reason(changed_paths=["releases/13.md"], file_entries=[{
                        "filename": "releases/13.md", "patch": f"@@ -1 +1 @@\n{diff}",
                    }])
                    self.assertEqual(reason, f"release brief changes **{field}:**")

    def test_release_included_plans_change_is_not_eligible(self):
        plan = "- [Plan 40](../plans/40-x/plan.md) — Included."
        for change, diff in (("addition", f"+{plan}"), ("removal", f"-{plan}"),
                             ("heading", "-## Included plans\n+## Plans")):
            with self.subTest(change=change):
                self.assertEqual(self.reason(changed_paths=["releases/13.md"], file_entries=[{
                    "filename": "releases/13.md", "patch": f"@@ -1 +1 @@\n{diff}",
                }]), "release brief changes ## Included plans")

    def test_release_branches_and_issues_changes_are_eligible(self):
        diff = ("+| astrid-agent | `release/14/x` | fix #5 | not yet cut | open |\n"
                "+| [#5](https://github.com/banodoco/astrid-dev/issues/5) | bug | open | release:14 |")
        self.assertIsNone(self.reason(changed_paths=["releases/14.md"], file_entries=[{
            "filename": "releases/14.md", "patch": f"@@ -1 +1 @@\n{diff}"}]))

    def test_release_approach_change_is_eligible(self):
        self.assertIsNone(self.reason(changed_paths=["releases/13.md"], file_entries=[{
            "filename": "releases/13.md",
            "patch": "@@ -1 +1 @@\n-Approach: old\n+Approach: new",
        }]))

    def test_release_brief_without_patch_is_not_eligible(self):
        for file_entries in ([], [{"filename": "releases/13.md"}],
                             [{"filename": "releases/13.md", "patch": None}]):
            with self.subTest(file_entries=file_entries):
                self.assertEqual(self.reason(changed_paths=["releases/13.md"], file_entries=file_entries),
                                 "release brief patch unavailable")

    def test_release_rename_source_patch_is_guarded(self):
        self.assertEqual(self.reason(changed_paths=["docs/new.md", "releases/13.md"], file_entries=[{
            "filename": "docs/new.md", "previous_filename": "releases/13.md",
            "patch": "@@ -1 +1 @@\n-**State:** Draft\n+**State:** Final",
        }]), "release brief changes **State:**")

    def test_hidden_line_breaks_in_release_patch_are_refused(self):
        for character in ("\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
            for field, value in (("Kind", "major"), ("State", "Final")):
                for line in (f"+x{character}**{field}:** {value}", f"+**{field}:** {value}{character}"):
                    with self.subTest(character=repr(character), line=line):
                        self.assertEqual(self.reason(changed_paths=["releases/13.md"], file_entries=[{
                            "filename": "releases/13.md", "patch": f"@@ -1 +1 @@\n{line}",
                        }]), "release brief patch has an unusual line break")

    def test_carriage_return_in_release_patch_is_refused(self):
        self.assertEqual(self.reason(changed_paths=["releases/13.md"], file_entries=[{
            "filename": "releases/13.md",
            "patch": "@@ -1 +1 @@\n-Approach: old\r\n+Approach: new\r",
        }]), "release brief patch has an unusual line break")

    def test_empty_release_patch_is_not_eligible(self):
        self.assertEqual(self.reason(changed_paths=["releases/13.md"], file_entries=[{
            "filename": "releases/13.md", "patch": "",
        }]), "release brief patch unavailable")

    def test_rename_out_of_releases_needs_a_patch(self):
        for entry in ({"patch": ""}, {}):
            with self.subTest(entry=entry):
                self.assertEqual(self.reason(changed_paths=["plans/13.md", "releases/13.md"], file_entries=[{
                    "filename": "plans/13.md", "previous_filename": "releases/13.md",
                    "status": "renamed", **entry,
                }]), "release brief patch unavailable")

    def test_renamed_release_brief_is_not_eligible(self):
        patch = "@@ -14,1 +14,1 @@\n-An old approach line.\n+A new approach line.\n"
        for old, new in (("releases/next.md", "releases/18.md"), ("releases/17.md", "releases/18.md"),
                         ("releases/13.md", "plans/13.md")):
            with self.subTest(old=old, new=new):
                self.assertEqual(self.reason(changed_paths=[new, old], file_entries=[{
                    "filename": new, "previous_filename": old, "status": "renamed", "patch": patch,
                }]), "release brief renamed")

    def test_realistic_approach_paragraph_patch_is_eligible(self):
        patch = ("@@ -8,7 +8,7 @@ # Release 13 — Example\n"
                 " **Kind:** minor\n"
                 " **State:** Draft\n"
                 " \n"
                 " ## Approach\n"
                 "-The old paragraph describes the change.\n"
                 "+The new paragraph describes the change in more detail.\n"
                 " \n"
                 " ## Included plans\n")
        self.assertIsNone(self.reason(changed_paths=["releases/13.md"], file_entries=[{
            "filename": "releases/13.md", "patch": patch,
        }]))

    def test_markdown_horizontal_rule_lines_are_eligible(self):
        for patch in ("@@ -3,0 +4,1 @@\n+---",
                      "@@ -4,1 +3,0 @@\n----",
                      "@@ -4,3 +4,3 @@\n Intro text\n----\n+---\n Outro text"):
            with self.subTest(patch=patch):
                self.assertIsNone(self.reason(changed_paths=["releases/13.md"], file_entries=[{
                    "filename": "releases/13.md", "patch": patch,
                }]))

    def test_state_in_non_brief_release_files_is_eligible(self):
        for path in ("releases/12/decisions.md",):
            with self.subTest(path=path):
                self.assertIsNone(self.reason(changed_paths=[path], file_entries=[{
                    "filename": path, "patch": "@@ -1 +1 @@\n-**State:** Draft\n+**State:** Final",
                }]))

    def test_state_in_a_lane_brief_is_a_lane_authority_change(self):
        path = "releases/17/briefs/green.md"
        self.assertEqual(self.reason(changed_paths=[path], file_entries=[{
            "filename": path, "patch": "@@ -1 +1 @@\n-**State:** Draft\n+**State:** Final",
        }]), "lane brief changes its authority")


class JsonInputTests(unittest.TestCase):
    def decide(self, pages, **changes):
        pr = dict(draft=False, author_association="OWNER", labels=[], body=None,
                  changed_files=sum(len(page) for page in pages))
        pr.update(changes)
        with tempfile.TemporaryDirectory() as directory:
            pr_path = Path(directory) / "pr.json"
            files_path = Path(directory) / "files.json"
            pr_path.write_text(json.dumps(pr), encoding="utf-8")
            files_path.write_text(json.dumps(pages), encoding="utf-8")
            output = io.StringIO()
            with patch("sys.argv", ["auto_merge.py", "--pr", str(pr_path), "--files", str(files_path)]):
                with contextlib.redirect_stdout(output):
                    main()
            return output.getvalue().strip()

    def test_all_pages_are_inspected(self):
        first = [{"filename": f"docs/{i}.md"} for i in range(100)]
        self.assertEqual(self.decide([first, [{"filename": "plans/x.md"}]]), "eligible")
        self.assertEqual(self.decide([first, [{"filename": "scripts/x.py"}]]),
                         "changed path outside planning content")

    def test_rename_source_from_later_page_is_inspected(self):
        pages = [[{"filename": "docs/ok.md"}], [{"filename": "plans/new.md",
                  "status": "renamed", "previous_filename": "scripts/old.py"}]]
        self.assertEqual(self.decide(pages), "changed path outside planning content")
        pages[1][0]["previous_filename"] = "docs/old.md"
        self.assertEqual(self.decide(pages), "eligible")
        del pages[1][0]["previous_filename"]
        self.assertEqual(self.decide(pages), "missing rename source")

    def test_incomplete_or_duplicate_file_lists(self):
        self.assertEqual(self.decide([[{"filename": "docs/x.md"}]], changed_files=3001),
                         "incomplete file list")
        self.assertEqual(self.decide([[{"filename": "docs/x.md"}] for _ in range(2)]),
                         "incomplete file list")

    def test_empty_pages(self):
        for pages in ([], [[]]):
            self.assertEqual(self.decide(pages), "empty file list")

    def test_metadata_is_passed_to_policy(self):
        pages = [[{"filename": "README.md"}]]
        self.assertEqual(self.decide(pages, draft=True), "draft pull request")
        self.assertEqual(self.decide(pages, labels=[{"name": "hold"}]), "hold label")
        self.assertEqual(self.decide(pages, body="Owner decision needed"), "Owner decision needed in body")
        self.assertNotEqual(self.decide(pages, author_association="NONE"), "eligible")

    def test_release_patch_guard_normalizes_field_whitespace(self):
        for field, value in (("Kind", "minor"), ("State", "Final")):
            for key in (f"{field} ", f" {field}", f" \t{field} \t"):
                with self.subTest(field=field, key=key):
                    diff = (f"+**{key}:** {value}" if field == "Kind" else
                            f"-**{key}:** Draft\n+**{key}:** {value}")
                    pages = [[{"filename": "releases/14.md", "patch": f"@@ -1 +1 @@\n{diff}"}]]
                    self.assertEqual(self.decide(pages), f"release brief changes **{field}:**")

    def test_release_patch_guard_uses_files_json(self):
        changed = [[{"filename": "releases/13.md",
                     "patch": "@@ -1 +1 @@\n-**Kind:** patch\n+**Kind:** minor"}]]
        self.assertEqual(self.decide(changed), "release brief changes **Kind:**")
        approach = [[{"filename": "releases/13.md",
                      "patch": "@@ -1 +1 @@\n-Approach: old\n+Approach: new"}]]
        self.assertEqual(self.decide(approach), "eligible")
        missing_patch = [[{"filename": "releases/13.md"}]]
        self.assertEqual(self.decide(missing_patch), "release brief patch unavailable")


class RequiredChecksTests(unittest.TestCase):
    def test_all_required_checks_green_on_the_sha(self):
        self.assertIsNone(required_checks_reason(RULES, check_pages(check_run("documentation")), GREEN_STATUS, SHA))

    def test_latest_rerun_decides(self):
        failed = check_run("documentation", "failure", started="2026-12-08T09:00:00Z", id=1)
        passed = check_run("documentation", started="2026-12-08T10:00:00Z", id=2)
        self.assertIsNone(required_checks_reason(RULES, check_pages(failed, passed), GREEN_STATUS, SHA))
        self.assertIsNotNone(required_checks_reason(RULES, check_pages(
            check_run("documentation", started="2026-12-08T09:00:00Z", id=1),
            check_run("documentation", None, "in_progress", started="2026-12-08T10:00:00Z", id=2)), GREEN_STATUS, SHA))

    def test_not_green(self):
        for runs, status, sha in (
            (check_pages(check_run("documentation", "failure")), GREEN_STATUS, SHA),
            (check_pages(check_run("documentation", "neutral")), GREEN_STATUS, SHA),
            (check_pages(check_run("documentation", None, "queued")), GREEN_STATUS, SHA),
            (check_pages(check_run("documentation", app=1)), GREEN_STATUS, SHA),
            (check_pages(), GREEN_STATUS, SHA),
            (check_pages(check_run("documentation")), {"sha": SHA, "statuses": []}, SHA),
            (check_pages(check_run("documentation")), {"sha": "b" * 40, "statuses": GREEN_STATUS["statuses"]}, SHA),
            (check_pages(check_run("documentation")), GREEN_STATUS, "b" * 40),
            (check_pages(check_run("documentation")), GREEN_STATUS, None),
            ([{"total_count": 2, "check_runs": [check_run("documentation")]}], GREEN_STATUS, SHA),
        ):
            with self.subTest(runs=runs, status=status, sha=sha):
                self.assertIsNotNone(required_checks_reason(RULES, runs, status, sha))

    def test_no_required_checks_is_not_green(self):
        self.assertEqual(required_checks_reason([{"type": "pull_request"}], check_pages(), GREEN_STATUS, SHA),
                         "no required status checks")


class DirectMergeWorkflowTests(unittest.TestCase):
    """Checks finished before eligibility: the workflow merges the pinned head directly."""

    def run_workflow(self, runs):
        import os
        import subprocess
        import textwrap

        from workspace import get_workspace

        workflow = (ROOT / ".github/workflows/auto-merge.yml").read_text(encoding="utf-8")
        script = textwrap.dedent(workflow.split("        run: |\n", 1)[1])
        path = (get_workspace().relative_path("projects") / "121-example" / "tasks.md").as_posix()
        user = {"id": 123, "login": "trusted"}
        pr = {"number": 1, "user": user, "state": "open", "node_id": "PR_TEST", "draft": False,
              "author_association": "CONTRIBUTOR", "labels": [], "body": "", "changed_files": 1,
              "auto_merge": None, "head": {"sha": SHA}, "base": {"sha": "b" * 40, "ref": "main"},
              "updated_at": "2026-12-08T10:00:00Z"}
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            for name, value in (("pr", pr), ("files", [[{"filename": path, "status": "modified"}]]),
                                ("permission", {"permission": "write", "user": user}), ("rules", RULES),
                                ("runs", runs), ("status", GREEN_STATUS)):
                (directory / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
            stub = directory / "gh"
            stub.write_text("""#!/bin/sh
case "$*" in
  *graphql*) exit 1 ;;
  *"-X PUT"*) printf '%s\\n' "$*" > "$RUNNER_TEMP/merged"; printf '{}' ;;
  *collaborators*) cat "$RUNNER_TEMP/permission.json" ;;
  *rules/branches/main*) cat "$RUNNER_TEMP/rules.json" ;;
  *commits/*/check-runs*) cat "$RUNNER_TEMP/runs.json" ;;
  *commits/*/status*) cat "$RUNNER_TEMP/status.json" ;;
  *pulls/*/files*) cat "$RUNNER_TEMP/files.json" ;;
  *pulls/*) cat "$RUNNER_TEMP/pr.json" ;;
  *) exit 2 ;;
esac
""", encoding="utf-8")
            stub.chmod(0o755)
            env = {**os.environ, "PATH": temp + os.pathsep + os.environ["PATH"], "RUNNER_TEMP": temp,
                   "PR_NUMBER": "1", "GITHUB_REPOSITORY": "org/repo", "APP_SLUG": "automerge",
                   "CHECKS_TOKEN": "read-only"}
            result = subprocess.run(["bash", "-c", script], cwd=ROOT, env=env, text=True, capture_output=True)
            merged = directory / "merged"
            return result, merged.read_text(encoding="utf-8") if merged.exists() else None

    def test_eligible_after_green_checks_merges_the_pinned_head(self):
        result, merged = self.run_workflow(check_pages(check_run("documentation")))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIsNotNone(merged, result.stdout + result.stderr)
        self.assertIn("repos/org/repo/pulls/1/merge", merged)
        self.assertIn(f"sha={SHA}", merged)
        self.assertIn("merge_method=squash", merged)

    def test_eligible_with_unfinished_checks_does_not_merge(self):
        result, merged = self.run_workflow(check_pages(check_run("documentation", None, "in_progress")))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIsNone(merged)
        self.assertIn("did not merge directly: required check documentation is not green", result.stdout)


if __name__ == "__main__":
    unittest.main()
