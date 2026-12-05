"""CI-4 shadow receipt, exact Git inputs, and conservative App comparison."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import astrid_dev
import ci_selection as selection
from otto.cli import main as otto_main
from otto.impact import Snapshot


class ShadowReceiptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.scratch = Path(temporary.name).resolve()
        self.root = self.scratch / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.write("otto.toml", """version = 1
[workspace]
name = "orchard"
skill_namespace = "orchard-"
[paths]
agent = "handbook"
skills_output = "packages"
pipelines = "channels"
templates = "layouts/project"
pack_templates = "layouts/project"
projects = "chapters"
vision = "goals"
gaps = "goals/gaps"
releases = "delivery"

[ids.project]
policy = "slug"
source = "stem"

[[record_kinds]]
name = "project"
root = "projects"
files = ["*.md"]
reader = "headers"

[ids.goal]
policy = "slug"
source = "stem"

[[record_kinds]]
name = "goal"
root = "vision"
files = ["*.md"]
reader = "headers"

[ids.gap]
policy = "slug"
source = "stem"

[[record_kinds]]
name = "gap"
root = "gaps"
files = ["*.md"]
reader = "headers"

[ids.release]
policy = "slug"
source = "stem"

[[record_kinds]]
name = "release"
root = "releases"
files = ["*.md"]
reader = "headers"

[adapters]
module = "adapter.py"
[checks]
register = "register_checks"
[views]
register = "register_views"
""")
        self.write("adapter.py", """from otto.checks import Check
from otto.views import View

def register_checks(workspace):
    return (Check("local-sentinel", "always", "Local sentinel",
                  lambda context: ["deliberate ordinary-check failure"]),)

def register_views(workspace):
    def render(root):
        raise AssertionError("shadow must not invoke a view renderer")
    return ((View("summary", ("notes/*.md",), "rendered/index.md", render),), [])
""")
        self.write("notes/a.md", "# Notes\n\n## Step\n\nBefore.\n")
        for path in ("handbook/a.md", "channels/a.md", "layouts/project/a.md",
                     "chapters/a.md", "goals/a.md", "goals/gaps/a.md", "delivery/a.md",
                     "rendered/index.md", "scripts/runner.txt", "scripts/test_fixture.py"):
            self.write(path, "# Fixture\n")
        self.case("first", "notes/a.md#step")
        self.case("second", "chapters/a.md", after="first")
        self.policy = {
            "version": 1, "complete": True, "policy_inputs": ["otto.toml"],
            "case_inputs": {"runner": ["scripts/runner.txt"],
                            "guidance": ["handbook/**"], "artifacts": ["chapters/**"]},
            "groups": {
                "records": {"inputs": ["chapters/**", "delivery/**", "goals/**",
                                       "layouts/**", "channels/**", "handbook/**",
                                       "scripts/test_fixture.py"]},
                "notes": {"inputs": ["notes/**"]},
                "views": {"inputs": ["rendered/**"]},
                "case-infrastructure": {"inputs": ["agent-tests/**", "scripts/runner.txt"]},
                "workspace-wide": {"inputs": ["scripts/test_fixture.py"], "always": True},
            },
        }
        self.write(selection.DECLARATION, json.dumps(self.policy))
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args],
                                       text=True, stderr=subprocess.PIPE).strip()

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")

    def case(self, name, covers, *, after=None):
        self.write(f"agent-tests/cases/{name}.md", f"""---
id: {name}
role: manager
covers: {covers}
brief: chapters/a.md
host: chatgpt-web
""" + (f"after: {after}\n" if after else "") + """---
# Fixture

## Given
A case.

## Expect
- One expectation.

## Must not
- One refusal.
""")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def merge_change(self, path="notes/a.md", text="# Notes\n\n## Step\n\nAfter.\n"):
        self.git("checkout", "-qb", "candidate")
        self.write(path, text)
        head = self.commit()
        self.git("checkout", "--detach", self.base)
        self.git("merge", "--no-ff", "--no-edit", head)
        candidate = self.git("rev-parse", "HEAD")
        event = self.scratch / "event.json"
        event.write_text(json.dumps({"pull_request": {"base": {"sha": self.base},
                                                      "head": {"sha": head},
                                                      "body": "Fixture"}}))
        return candidate, event

    def receipt(self, candidate, event):
        out = io.StringIO()
        with redirect_stdout(out):
            code = astrid_dev.main(["impact", "--base", self.base, "--candidate",
                                    candidate, "--event", str(event)], root=self.root)
        self.assertEqual(code, 0)
        report = json.loads(out.getvalue())
        self.assertIs(report["authoritative"], False)
        self.assertEqual(report["proof"], "not-run")
        self.assertIs(report["full_check_required"], True)
        self.assertEqual(report["required_jobs"], list(selection.REQUIRED_JOBS))
        self.assertEqual(report["required_jobs_skipped"], [])
        self.assertIs(report["consumer_proof_required"], True)
        return report

    def test_exact_otto_receipt_and_downstream_cases_with_unverified_consumer(self):
        candidate, event = self.merge_change()
        report = self.receipt(candidate, event)
        out = io.StringIO()
        with redirect_stdout(out):
            code = otto_main(["--root", str(self.root), "impact", "--base", self.base,
                              "--candidate", candidate, "--groups", selection.DECLARATION])
        self.assertEqual(code, 0)
        self.assertEqual(report["otto"], json.loads(out.getvalue()))
        raw = report["otto"]
        self.assertEqual(raw["mode"], "affected", raw)
        self.assertEqual(raw["candidate_tree"], self.git("rev-parse", "HEAD^{tree}"))
        self.assertEqual({row["id"] for row in raw["views"]}, {"summary"})
        self.assertEqual({row["id"] for row in raw["cases"]}, {"first", "second"})
        self.assertTrue(all(row["proof"] == "not-run" for row in raw["cases"]))
        self.assertIn("workspace-wide", {row["id"] for row in raw["groups"]})
        self.assertEqual(report["configured_roots"]["projects"], "chapters")
        self.assertEqual(report["module_group_family_union"]["scripts/test_fixture.py"],
                         ["records", "workspace-wide"])
        self.assertEqual(report["consumer"]["status"], "invalid")
        self.assertIn("App consumer equivalence unavailable or invalid", report["fallback_reasons"])
        self.assertEqual(report["mode"], "full")
        self.assertEqual(report["applicable_otto"]["mode"], "full")
        self.assertEqual({row["id"] for row in report["applicable_otto"]["groups"]},
                         set(self.policy["groups"]))

    def test_unknown_mapping_forces_full_without_consumer_comparison(self):
        candidate, event = self.merge_change("unknown.bin", "unmapped")
        with patch.object(selection, "_consumer", side_effect=AssertionError("not applicable")):
            report = self.receipt(candidate, event)
        self.assertEqual(report["mode"], "full")
        self.assertEqual(report["otto"]["mode"], "full")
        self.assertTrue(any("unknown or incomplete test-group mapping: unknown.bin" in reason
                            for reason in report["fallback_reasons"]), report)
        self.assertEqual(report["selected_modules"], ["scripts/test_fixture.py"])

    def test_adoption_without_base_declaration_forces_full(self):
        self.git("rm", selection.DECLARATION)
        self.base = self.commit()
        candidate, event = self.merge_change(selection.DECLARATION, json.dumps(self.policy))
        report = self.receipt(candidate, event)
        self.assertEqual(report["mode"], "full")
        self.assertTrue(any("base group inventory" in reason
                            for reason in report["fallback_reasons"]), report)

    def test_invalid_event_and_new_unmapped_module_keep_full(self):
        candidate, event = self.merge_change("scripts/test_unknown.py", "# New test\n")
        event.write_text(json.dumps({"pull_request": {"base": {"sha": "0" * 40},
                                                      "head": {"sha": "1" * 40}}}))
        report = self.receipt(candidate, event)
        self.assertEqual(report["mode"], "full")
        self.assertIn("scripts/test_unknown.py", report["selected_modules"])
        self.assertTrue(any("event identity unavailable" in reason
                            for reason in report["fallback_reasons"]))
        self.assertTrue(any("unmapped unittest modules" in reason
                            for reason in report["fallback_reasons"]))

    def payload(self, sha, *, link="chapters/a.md", extension=None):
        repository = "banodoco/astrid-dev"
        url = f"https://github.com/{repository}/blob/{sha}/{link}"
        return {"schemaVersion": 1, "source": {"repository": repository, "revision": sha},
                "vision": {"introMarkdown": f"[Fixture]({url})"},
                "pillars": [], "principles": [], "gaps": [],
                "projects": [{"githubUrl": url, "id": "one"}], "extension": extension}

    def compare(self, candidate, **options):
        old = Snapshot.read(self.root, self.base)
        head = Snapshot.read(self.root, candidate)
        return selection.compare_payloads(self.payload(self.base, **options),
                                          self.payload(candidate, **options),
                                          old, head, "banodoco/astrid-dev")

    def test_exact_payload_and_link_target_comparison(self):
        candidate, _ = self.merge_change()
        self.assertEqual(self.compare(candidate)["status"], "equivalent")
        self.assertEqual(self.compare(candidate, link="notes/a.md")["status"], "different")
        old, head = (Snapshot.read(self.root, sha) for sha in (self.base, candidate))
        before, after = self.payload(self.base), self.payload(candidate)
        before["extension"], after["extension"] = [1, 2], [2, 1]
        self.assertEqual(selection.compare_payloads(before, after, old, head,
                                                    "banodoco/astrid-dev")["status"], "different")
        before["extension"], after["extension"] = True, 1
        self.assertEqual(selection.compare_payloads(before, after, old, head,
                                                    "banodoco/astrid-dev")["status"], "different")

    def test_feed_wire_keys_are_independent_of_relocated_roots(self):
        candidate, _ = self.merge_change()
        old, head = (Snapshot.read(self.root, sha) for sha in (self.base, candidate))
        before, after = self.payload(self.base), self.payload(candidate)
        # The fixture uses chapters, goals and delivery as directory names,
        # but the public feed still has its fixed vision/roadmap schema.
        for feed in (before, after):
            url = feed["projects"][0]["githubUrl"]
            link = f"[Fixture]({url})"
            feed["vision"]["contributeMarkdown"] = link
            for kind in ("pillars", "principles"):
                feed[kind] = [{"explanationMarkdown": link, "bodyMarkdown": link,
                               "characteristics": [{"detailsMarkdown": link}]}]
            feed["gaps"] = [{"githubUrl": url, "desiredMarkdown": link,
                             "currentMarkdown": link, "missingMarkdown": link,
                             "closureEvidenceMarkdown": link}]
            feed["roadmap"] = [{"githubUrl": url, "aimMarkdown": link,
                                "proofMarkdown": link, "releases": [
                                    {"githubUrl": url, "highlightMarkdown": link}]}]
        self.assertEqual(selection.compare_payloads(before, after, old, head,
                                                    "banodoco/astrid-dev")["status"], "equivalent")
        # A revision-looking value at an unknown wire field must stay exact.
        for feed in (before, after):
            release = feed["roadmap"][0]["releases"][0]
            release["unknownUrl"] = release["githubUrl"]
        self.assertEqual(selection.compare_payloads(before, after, old, head,
                                                    "banodoco/astrid-dev")["status"], "different")

    def test_wrong_revision_or_unresolved_link_is_invalid_and_forces_full(self):
        candidate, event = self.merge_change()
        old, head = (Snapshot.read(self.root, sha) for sha in (self.base, candidate))
        before, after = self.payload(self.base), self.payload(candidate)
        after["projects"][0]["githubUrl"] = before["projects"][0]["githubUrl"]
        with self.assertRaisesRegex(ValueError, "unverified revision-bound"):
            selection.compare_payloads(before, after, old, head, "banodoco/astrid-dev")
        with self.assertRaisesRegex(ValueError, "unresolved source blob"):
            self.compare(candidate, link="missing.md")
        # Inject invalid producer output at the comparison seam, not a fake
        # result receipt. The real comparator refuses it; the wrapper must
        # retain full applicability rather than trust the affected raw report.
        with patch.object(selection, "_consumer",
                          side_effect=lambda *args: selection.compare_payloads(
                              before, after, old, head, "banodoco/astrid-dev")):
            report = self.receipt(candidate, event)
        self.assertEqual(report["otto"]["mode"], "affected")
        self.assertEqual(report["mode"], "full")
        self.assertEqual(report["consumer"]["status"], "invalid")
        self.assertIn("unverified revision-bound", report["consumer"]["reason"])

    def test_equivalent_comparison_still_never_authorizes_skips(self):
        candidate, event = self.merge_change()
        # Isolated comparison control; no live App, installed-pin or parser
        # execution is claimed by this fixture.
        compared = {**self.compare(candidate), "proof": "not-run"}
        with patch.object(selection, "_consumer", return_value=compared):
            report = self.receipt(candidate, event)
        self.assertEqual(report["mode"], "affected")
        self.assertEqual(report["consumer"]["status"], "equivalent")
        self.assertEqual(report["consumer"]["proof"], "not-run")


class WorkflowShadowContractTests(unittest.TestCase):
    def test_required_aggregate_and_consumer_remain_full(self):
        workflow = (Path(__file__).resolve().parents[1] /
                    ".github/workflows/docs.yml").read_text(encoding="utf-8")
        self.assertIn("needs: [workspace-validation, documentation-tests, vision-consumer-contract]", workflow)
        self.assertIn('if [ "$result" != success ]; then', workflow)
        self.assertIn('loader.discover("scripts", pattern="test_*.py")', workflow)
        self.assertIn("Require exact, successful and complete shard census", workflow)
        consumer = workflow.split("  vision-consumer-contract:\n", 1)[1].split(
            "  publish-vision:\n", 1)[0]
        self.assertIn("Emit non-authoritative Otto impact receipt", consumer)
        self.assertIn("Export exactly the candidate content", consumer)
        self.assertIn("npm ci --legacy-peer-deps", consumer)
        self.assertIn("run: npm run vision:check", consumer)
        self.assertLess(consumer.index("run: npm run vision:check"),
                        consumer.index("Emit non-authoritative Otto impact receipt"))
        self.assertIn("worktree add --detach", consumer)
        self.assertIn("--consumer-feed", consumer)
