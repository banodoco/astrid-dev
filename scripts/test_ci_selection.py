"""CI-4 shadow receipt, exact Git inputs, and conservative App comparison."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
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
    def test_validation_jobs_verify_the_pin_even_when_the_wheel_is_cached(self):
        github = Path(__file__).resolve().parents[1] / ".github"
        workflow = (github / "workflows/docs.yml").read_text(encoding="utf-8")
        for job in ("workspace-validation", "project-validation", "documentation-tests", "documentation",
                    "vision-consumer-contract"):
            start = workflow.split(f"\n  {job}:\n", 1)[1]
            block = re.split(r"(?m)^  [\w-]+:$", start, maxsplit=1)[0]
            checkout = "astrid-dev/" if job == "vision-consumer-contract" else ""
            self.assertIn(f"uses: ./{checkout}.github/actions/setup-otto", block)
        action = (github / "actions/setup-otto/action.yml").read_text(encoding="utf-8")
        self.assertIn("sha256sum otto.toml env/otto-setup.sh", action)
        restore, save = action.split("- uses: actions/cache/save@v4")
        self.assertIn("actions/cache/restore@v4", restore)
        self.assertIn("bash env/otto-setup.sh", restore)
        self.assertNotIn("cache-hit", restore)
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/main'", save)
        self.assertIn("github.job == 'workspace-validation'", save)

    def test_required_aggregate_and_consumer_remain_full(self):
        workflow = (Path(__file__).resolve().parents[1] /
                    ".github/workflows/docs.yml").read_text(encoding="utf-8")
        self.assertIn("needs: [classify, workspace-validation, documentation-tests, vision-consumer-contract, project-validation]", workflow)
        self.assertIn('if [ "$result" != success ]; then', workflow)
        self.assertIn('loader.discover("scripts", pattern="test_*.py")', workflow)
        self.assertIn("Require exact, successful and complete shard census", workflow)
        consumer = workflow.split("  vision-consumer-contract:\n", 1)[1].split(
            "  publish-vision:\n", 1)[0]
        self.assertIn("Emit non-authoritative Otto impact receipt", consumer)
        self.assertIn("Export exactly the candidate content", consumer)
        self.assertIn("npm ci --legacy-peer-deps", consumer)
        self.assertIn("run: npm run vision:check", consumer)
        self.assertIn("steps.app-identity.outputs.tree", consumer)
        self.assertIn("if: steps.modules.outputs.cache-hit != 'true'", consumer)
        self.assertIn("if: github.event_name == 'push' && github.ref == 'refs/heads/main'", consumer)
        parser = consumer.split("- name: Require the App parser", 1)[1].split("run: npm run vision:check", 1)[0]
        self.assertNotIn("if:", parser)
        self.assertLess(consumer.index("run: npm run vision:check"),
                        consumer.index("Emit non-authoritative Otto impact receipt"))
        self.assertIn("worktree add --detach", consumer)
        self.assertIn("--consumer-feed", consumer)

    def test_partial_rerun_census_names_the_whole_rerun(self):
        workflow = (Path(__file__).resolve().parents[1] /
                    ".github/workflows/docs.yml").read_text(encoding="utf-8")
        census = workflow.split("Require exact, successful and complete shard census", 1)[1]
        census = census.split("  refresh-generated:\n", 1)[0]
        # Receipts stay pinned to the current attempt ("wrong attempt" is a control) ...
        self.assertIn('receipt["attempt"] != attempt', census)
        self.assertIn("pattern: docs-shard-${{ github.run_attempt }}-*", workflow)
        # ... so a failed-jobs-only re-run is refused with the step that fixes it.
        self.assertIn('if missing and attempt != "1":', census)
        self.assertIn("re-run all jobs", census)
        self.assertIn("without --failed", census)
        self.assertLess(census.index("Partial re-run"), census.index("combined = validate(receipts)"))


# CI-5's isolated parity experiment. This is not a CI runner or a gate.
# The scratch tests are executed in fresh processes from the same committed
# merge tree, using the stock unittest discovery/flattening contract.
_SCRATCH_CAPTURE = r'''
import inspect, json, subprocess, sys, unittest
from pathlib import Path
kind, run, module_json, runner_dir = sys.argv[1:]
sys.path.insert(0, runner_dir)
from run_tests_parallel import _ids
root = Path.cwd().resolve()

def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], text=True).strip()

def identity():
    if git("status", "--porcelain=v1", "--untracked-files=all", "--ignored"):
        raise ValueError("dirty scratch checkout")
    return {"commit": git("rev-parse", "HEAD"), "tree": git("rev-parse", "HEAD^{tree}")}

before = identity()
loader = unittest.TestLoader()
suite = loader.discover("scripts", pattern="test_*.py")
tests = list(_ids(suite))
ids = [test.id() for test in tests]
if loader.errors or not ids or len(ids) != len(set(ids)):
    raise ValueError(f"invalid discovery: {loader.errors}")
inventory = [[test.id(), Path(inspect.getfile(type(test))).resolve().relative_to(root).as_posix()]
             for test in tests]
receipt = dict(before, kind=kind, run=run, inventory=inventory)
if kind == "census":
    if identity() != before:
        raise ValueError("census tree changed")
    print(json.dumps(receipt, sort_keys=True))
    sys.exit(0)
modules = json.loads(module_json)
selected = [test for test, (_, module) in zip(tests, inventory)
            if kind == "full" or module in modules]
expected = [test.id() for test in selected]

class ReceiptResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.started, self.passed = [], []

    def startTest(self, test):
        self.started.append(test.id())
        super().startTest(test)

    def addSuccess(self, test):
        self.passed.append(test.id())
        super().addSuccess(test)

result = unittest.TextTestRunner(verbosity=0, resultclass=ReceiptResult).run(
    suite if kind == "full" else unittest.TestSuite(selected))
verdicts = {test_id: [] for test_id in result.started}

def record(test, status, detail=""):
    parent = getattr(test, "test_case", test).id()
    verdicts.setdefault(parent, []).append([status, test.id(), detail])

for test_id in result.passed:
    verdicts[test_id].append(["pass", test_id, ""])
for test, reason in result.skipped:
    record(test, "skip", reason)
for test, _ in result.expectedFailures:
    record(test, "expected-failure")
for test, _ in result.failures:
    record(test, "fail")
for test, _ in result.errors:
    record(test, "error")
for test in result.unexpectedSuccesses:
    record(test, "unexpected-success")
ok = (bool(expected) and result.wasSuccessful() and result.testsRun == len(expected)
      and result.started == expected and set(verdicts) == set(expected)
      and all(verdicts.values()) and identity() == before)
receipt.update(ok=ok, started=result.started,
               verdicts={key: sorted(value) for key, value in verdicts.items()})
print(json.dumps(receipt, sort_keys=True))
sys.exit(0 if ok else 1)
'''


def _capture_scratch(root, kind, run, modules=()):
    process = subprocess.run([sys.executable, "-B", "-c", _SCRATCH_CAPTURE,
                              kind, run, json.dumps(list(modules)),
                              str(Path(__file__).resolve().parent)], cwd=root,
                             capture_output=True, text=True)
    if not process.stdout:
        raise AssertionError(f"scratch {kind}: exit {process.returncode}: {process.stderr}")
    return dict(json.loads(process.stdout), exit=process.returncode)


def _require_scratch_parity(census, full, affected, *, commit, tree, run, modules):
    """Evidence-only comparison against an independently collected census."""
    for kind, receipt in (("census", census), ("full", full), ("affected", affected)):
        if (not isinstance(receipt, dict) or receipt.get("kind") != kind
                or receipt.get("run") != run or receipt.get("commit") != commit
                or receipt.get("tree") != tree or receipt.get("exit") != 0):
            raise ValueError(f"missing, failed or mismatched {kind} receipt")
    inventory = census["inventory"]
    ids = [row[0] for row in inventory]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("empty or duplicate census")
    selected = [test_id for test_id, module in inventory if module in modules]
    for kind, receipt, expected in (("full", full, ids), ("affected", affected, selected)):
        if (not expected or receipt.get("ok") is not True or receipt.get("inventory") != inventory
                or receipt.get("started") != expected or set(receipt.get("verdicts", {})) != set(expected)):
            raise ValueError(f"incomplete, duplicate or unexecuted {kind} IDs")
        for test_id, events in receipt["verdicts"].items():
            if not events or any(len(event) != 3 or event[0] not in
                                 ("pass", "skip", "expected-failure") for event in events):
                raise ValueError(f"missing or nonpassing {kind} verdict: {test_id}")
    if affected["verdicts"] != {key: full["verdicts"][key] for key in selected}:
        raise ValueError("full/affected verdict mismatch (including skips)")


# Methods below belong to a separate fixture class, which reuses only setup
# helpers from ShadowReceiptTests, not its test methods.
class ScratchParityTests(unittest.TestCase):
    setUp = ShadowReceiptTests.setUp
    git = ShadowReceiptTests.git
    write = ShadowReceiptTests.write
    case = ShadowReceiptTests.case
    commit = ShadowReceiptTests.commit
    payload = ShadowReceiptTests.payload
    compare = ShadowReceiptTests.compare

    def prepare(self):
        self.write("scripts/test_fixture.py", '''import unittest
class Control(unittest.TestCase):
    def test_always(self):
        self.assertTrue(True)
    @unittest.skip("fixture expected skip")
    def test_skip(self):
        self.fail("must remain skipped")
    @unittest.expectedFailure
    def test_expected_failure(self):
        self.fail("fixture expected failure")
''')
        self.write("scripts/test_ci5_notes.py", '''import unittest
from pathlib import Path
class Notes(unittest.TestCase):
    def test_note(self):
        for path in Path("notes").glob("*.md"):
            self.assertNotIn("BROKEN", path.read_text())
''')
        self.write("scripts/test_ci5_records.py", '''import unittest
from pathlib import Path
class Records(unittest.TestCase):
    def test_records(self):
        for path in Path("chapters").glob("*.md"):
            self.assertTrue(path.read_text().startswith("# "))
''')
        self.write("scripts/test_ci5_spare.py", '''import unittest
from pathlib import Path
class Spare(unittest.TestCase):
    def test_spare(self):
        self.assertNotIn("BROKEN", Path("spare/a.md").read_text())
''')
        self.write("spare/a.md", "# Spare\n")
        groups = self.policy["groups"]
        groups["notes"]["inputs"].append("scripts/test_ci5_notes.py")
        groups["records"]["inputs"].append("scripts/test_ci5_records.py")
        groups["spare"] = {"inputs": ["spare/**", "scripts/test_ci5_spare.py"]}
        self.write(selection.DECLARATION, json.dumps(self.policy))
        self.base = self.commit()

    def pair(self, label, changes):
        self.git("checkout", "--detach", self.base)
        self.git("checkout", "-qb", f"pair-{label}")
        for path, content in changes.items():
            if content is None:
                self.git("rm", path)
            else:
                self.write(path, content)
        head = self.commit()
        self.git("checkout", "--detach", self.base)
        self.git("merge", "--no-ff", "--no-edit", head)
        candidate = self.git("rev-parse", "HEAD")
        event = self.scratch / f"{label}.json"
        event.write_text(json.dumps({"pull_request": {"base": {"sha": self.base},
                                                       "head": {"sha": head}}}))
        return candidate, event

    def report(self, candidate, event, **options):
        # The real comparator evaluates exact committed fixture payloads. No
        # live App, installed-pin or parser claim is made by this substitution.
        with patch.object(selection, "_consumer", side_effect=lambda *args: {
                **self.compare(candidate), "proof": "not-run"}):
            receipt = selection.report(self.root, candidate=candidate, event=event, **options)
        self.assertFalse(receipt["authoritative"])
        self.assertTrue(receipt["full_check_required"])
        self.assertEqual(receipt["required_jobs_skipped"], [])
        self.assertTrue(receipt["consumer_proof_required"])
        self.assertEqual(receipt["proof"], "not-run")
        return receipt

    def execute_pair(self, label, candidate, receipt):
        tree = self.git("rev-parse", "HEAD^{tree}")
        self.assertEqual(receipt["otto"]["candidate"], candidate)
        self.assertEqual(receipt["otto"]["candidate_tree"], tree)
        modules = receipt["selected_modules"]
        census = _capture_scratch(self.root, "census", label)
        full = _capture_scratch(self.root, "full", label)
        affected = _capture_scratch(self.root, "affected", label, modules)
        # Keep the actual IDs and verdict events, including failing controls.
        print("CI5 SCRATCH " + json.dumps({"scenario": label, "selection": receipt,
              "census": census, "full": full, "affected": affected}, sort_keys=True))
        return census, full, affected, dict(commit=candidate, tree=tree, run=label, modules=modules)

    def test_scratch_pr_pair_matrix(self):
        self.prepare()
        case_path = "agent-tests/cases/first.md"
        original_case = (self.root / case_path).read_text()
        original_note = (self.root / "notes/a.md").read_text()
        cases = (
            ("notes", {"notes/a.md": "# Notes\n\n## Step\n\nAfter.\n"}, "affected", "scripts/test_ci5_notes.py"),
            ("pack", {"chapters/new.md": "# New pack\n"}, "affected", "scripts/test_ci5_records.py"),
            ("progress", {"chapters/a.md": "# Progress\n"}, "full", "scripts/test_ci5_records.py"),
            ("guidance", {"handbook/a.md": "# Revised guidance\n"}, "full", "scripts/test_fixture.py"),
            ("case", {case_path: original_case.replace("A case.", "A revised case.")}, "affected", "scripts/test_fixture.py"),
            ("rename", {"notes/a.md": None, "notes/b.md": original_note,
                        case_path: original_case.replace("notes/a.md", "notes/b.md")}, "affected", "scripts/test_ci5_notes.py"),
            ("removed-cover", {"notes/a.md": None}, "full", "scripts/test_ci5_notes.py"),
            ("template", {"layouts/project/a.md": "# Revised template\n"}, "affected", "scripts/test_ci5_records.py"),
            ("pipeline", {"channels/a.md": "# Revised pipeline\n"}, "affected", "scripts/test_ci5_records.py"),
            ("mixed", {"notes/a.md": "# Notes\n\n## Step\n\nAfter.\n", "spare/a.md": "# Mixed\n"}, "affected", "scripts/test_ci5_notes.py"),
            ("unknown", {"unknown.bin": "unmapped"}, "full", "scripts/test_ci5_spare.py"),
            ("policy", {selection.DECLARATION: json.dumps(self.policy, indent=2)}, "full", "scripts/test_ci5_spare.py"),
            ("python", {"scripts/test_ci5_notes.py": (self.root / "scripts/test_ci5_notes.py").read_text() + "\n# edit\n"}, "full", "scripts/test_ci5_notes.py"),
        )
        for label, changes, mode, required_module in cases:
            with self.subTest(scenario=label):
                candidate, event = self.pair(label, changes)
                receipt = self.report(candidate, event)
                self.assertEqual(receipt["mode"], mode, receipt["fallback_reasons"])
                self.assertIn(required_module, receipt["selected_modules"])
                if mode == "affected" and label != "mixed":
                    self.assertNotIn("scripts/test_ci5_spare.py", receipt["selected_modules"])
                if label == "mixed":
                    self.assertIn("scripts/test_ci5_spare.py", receipt["selected_modules"])
                if label in {"notes", "case", "rename"}:
                    self.assertEqual({row["id"] for row in receipt["otto"]["cases"]}, {"first", "second"})
                    self.assertTrue(all(row["proof"] == "not-run" for row in receipt["otto"]["cases"]))
                if label == "rename":
                    self.assertIn({"path": "notes/a.md", "status": "deleted"}, receipt["otto"]["changes"])
                    self.assertIn({"path": "notes/b.md", "status": "added"}, receipt["otto"]["changes"])
                census, full, affected, identity = self.execute_pair(label, candidate, receipt)
                _require_scratch_parity(census, full, affected, **identity)

    def test_scratch_faults_and_exact_identity(self):
        self.prepare()
        candidate, event = self.pair("faults", {"notes/a.md": "# Notes\n\n## Step\n\nAfter.\n"})
        receipt = self.report(candidate, event)
        self.assertEqual(receipt["mode"], "affected")
        self.assertEqual(receipt["otto"]["base"], self.base)
        self.assertEqual(receipt["event_sha256"], hashlib.sha256(event.read_bytes()).hexdigest())
        census, full, affected, identity = self.execute_pair("faults", candidate, receipt)
        _require_scratch_parity(census, full, affected, **identity)
        key = affected["started"][0]
        faults = {"missing receipt": None}
        for field, value in (("ok", False), ("exit", 1), ("tree", "0" * 40),
                             ("commit", "1" * 40), ("run", "other"), ("kind", "full"),
                             ("started", [])):
            faults[field] = {**affected, field: value}
        faults["duplicate ID"] = {**affected, "started": affected["started"] + [key]}
        faults["missing ID"] = {**affected, "started": affected["started"][1:]}
        for label, rows in (("missing verdict", []), ("failed verdict", [["fail", key, ""]]),
                            ("unexpected skip", [["skip", key, "injected"]])):
            faults[label] = {**affected, "verdicts": {**affected["verdicts"], key: rows}}
        for label, broken in faults.items():
            with self.subTest(fault=label), self.assertRaises(ValueError):
                _require_scratch_parity(census, full, broken, **identity)
        self.assertEqual(self.report(candidate, event, full=True)["mode"], "full")
        # Bad event identity and full controls never authorize an exemption.
        for label, obj in (("stale-base", {"pull_request": {"base": {"sha": "0" * 40},
                                                          "head": {"sha": candidate}}}),
                           ("non-pr", {"before": self.base})):
            event.write_text(json.dumps(obj))
            with self.subTest(fault=label):
                self.assertEqual(self.report(candidate, event)["mode"], "full")
        self.assertEqual(self.report(candidate, None)["mode"], "full")

    def test_selected_fixture_detects_real_defect(self):
        self.prepare()
        candidate, event = self.pair("bad-note", {"notes/a.md": "# Notes\n\n## Step\n\nBROKEN\n"})
        receipt = self.report(candidate, event)
        self.assertEqual(receipt["mode"], "affected")
        self.assertIn("scripts/test_ci5_notes.py", receipt["selected_modules"])
        census, full, affected, identity = self.execute_pair("bad-note", candidate, receipt)
        key = "test_ci5_notes.Notes.test_note"
        for result in (full, affected):
            self.assertEqual(result["exit"], 1)
            self.assertFalse(result["ok"])
            self.assertEqual(result["verdicts"][key], [["fail", key, ""]])
        with self.assertRaises(ValueError):
            _require_scratch_parity(census, full, affected, **identity)

    def test_unmapped_module_and_duplicate_registry_remain_full(self):
        self.prepare()
        self.write("scripts/test_unmapped_ci5.py", "# intentionally unmapped\n")
        self.base = self.commit()
        candidate, event = self.pair("unmapped-module", {"notes/a.md": "# Notes\n\n## Step\n\nAfter.\n"})
        receipt = self.report(candidate, event)
        self.assertEqual(receipt["mode"], "full")
        self.assertIn("scripts/test_unmapped_ci5.py", receipt["selected_modules"])
        self.assertTrue(any("unmapped unittest modules" in reason for reason in receipt["fallback_reasons"]))
        self.git("checkout", "--detach", self.base)
        self.git("rm", "scripts/test_unmapped_ci5.py")
        adapter = self.root / "adapter.py"
        self.write("adapter.py", adapter.read_text() + "\n_original = register_views\ndef register_views(workspace):\n    rows, errors = _original(workspace)\n    return rows + rows, errors\n")
        self.base = self.commit()
        candidate, event = self.pair("duplicate-registry", {"notes/a.md": "# Notes\n\n## Step\n\nAfter.\n"})
        receipt = self.report(candidate, event)
        self.assertEqual(receipt["mode"], "full")
        self.assertEqual(receipt["consumer"]["proof"], "not-run")
        self.assertTrue(any("registry metadata unavailable" in reason for reason in receipt["fallback_reasons"]))

    def test_f1_incomplete_dependency_edge_is_flagged_by_full_control(self):
        """F1: a VALID registry that omits a real dependency edge is caught.

        The hidden module reads layouts/project/a.md but its group lists only
        its own file, so the registry validates and a template edit would skip
        it. The shadow parity check must refuse because the full control fails
        in a module the affected selection would have skipped.
        """
        self.prepare()
        hidden = "scripts/test_ci5_hidden.py"
        self.write(hidden, """import unittest
from pathlib import Path
class Hidden(unittest.TestCase):
    def test_hidden(self):
        self.assertNotIn("BROKEN", Path("layouts/project/a.md").read_text())
""")
        self.policy["groups"]["hidden"] = {"inputs": [hidden]}  # omits layouts/**
        self.write(selection.DECLARATION, json.dumps(self.policy))
        self.base = self.commit()
        key = "test_ci5_hidden.Hidden.test_hidden"

        # Control: a harmless template edit passes parity with hidden skipped.
        candidate, event = self.pair("f1-control", {"layouts/project/a.md": "# Fine\n"})
        receipt = self.report(candidate, event)
        self.assertEqual(receipt["mode"], "affected", receipt["fallback_reasons"])
        census, full, affected, identity = self.execute_pair("f1-control", candidate, receipt)
        _require_scratch_parity(census, full, affected, **identity)

        candidate, event = self.pair("f1-hidden", {"layouts/project/a.md": "# BROKEN\n"})
        receipt = self.report(candidate, event)
        self.assertEqual(receipt["mode"], "affected", receipt["fallback_reasons"])
        would_skip = set(receipt["module_group_family_union"]) - set(receipt["selected_modules"])
        self.assertIn(hidden, would_skip)
        census, full, affected, identity = self.execute_pair("f1-hidden", candidate, receipt)
        self.assertEqual(full["exit"], 1)
        self.assertEqual(full["verdicts"][key], [["fail", key, ""]])
        self.assertNotIn(key, affected["started"])
        self.assertEqual(affected["exit"], 0)  # the selection alone would look green
        with self.assertRaises(ValueError):
            _require_scratch_parity(census, full, affected, **identity)

    def test_f2_selector_and_registry_edits_cannot_exempt_tests(self):
        """F2: editing the registry or selector forces mode=full, never an exemption.

        The candidate both breaks a note and tries to drop that note's test
        module (or its whole group) from the registry, or edits the selector.
        Policy inputs must force the full inventory, not a candidate-defined skip.
        """
        live = json.loads((Path(__file__).resolve().parent / "ci_selection_groups.json").read_text())
        self.assertIn("scripts/ci_selection_groups.json", live["policy_inputs"])
        self.assertIn("scripts/ci_selection.py", live["policy_inputs"])
        self.prepare()
        selector = "scripts/ci_selection.py"
        self.write(selector, "# trusted selector\n")
        self.policy["policy_inputs"].append(selector)
        self.write(selection.DECLARATION, json.dumps(self.policy))
        self.base = self.commit()
        notes_module = "scripts/test_ci5_notes.py"
        broken = {"notes/a.md": "# Notes\n\n## Step\n\nBROKEN\n"}

        def edited(mutate):
            policy = json.loads(json.dumps(self.policy))
            mutate(policy)
            return {selection.DECLARATION: json.dumps(policy), **broken}

        scenarios = {
            "drop-module": edited(lambda p: p["groups"]["notes"]["inputs"].remove(notes_module)),
            "drop-group": edited(lambda p: p["groups"].pop("notes")),
            "selector": {selector: "# selector now exempts everything\n", **broken},
        }
        for label, changes in scenarios.items():
            with self.subTest(scenario=label):
                candidate, event = self.pair(f"f2-{label}", changes)
                receipt = self.report(candidate, event)
                self.assertEqual(receipt["mode"], "full", receipt["fallback_reasons"])
                self.assertIn(notes_module, receipt["selected_modules"])
                self.assertTrue(receipt["fallback_reasons"])

    def test_actual_fixture_export_and_consumer_input_binding(self):
        # Exercise the real _consumer export/worktree/identity/comparator path
        # with small fixture repositories. Only the installed dependency and
        # Node-version probes are substituted; this is NOT live App proof.
        self.git("remote", "add", "origin", "https://github.com/banodoco/astrid-dev")
        self.write("scripts/export_public_vision.py", '''import argparse, json
from pathlib import Path
parser = argparse.ArgumentParser()
parser.add_argument("--revision", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()
repo = "banodoco/astrid-dev"
url = f"https://github.com/{repo}/blob/{args.revision}/chapters/a.md"
Path(args.output).write_text(json.dumps({
    "schemaVersion": 1, "source": {"repository": repo, "revision": args.revision},
    "vision": {"introMarkdown": f"[Fixture]({url})"},
    "pillars": [], "principles": [], "gaps": [],
    "projects": [{"githubUrl": url, "id": "one"}],
    "extension": Path("chapters/a.md").read_text(),
}))
''')
        self.base = self.commit()
        app = self.scratch / "app"
        app.mkdir()

        def app_git(*args):
            return subprocess.check_output(["git", "-C", str(app), *args],
                                           text=True, stderr=subprocess.PIPE).strip()

        app_git("init", "-q")
        app_git("config", "user.name", "Fixture")
        app_git("config", "user.email", "fixture@example.invalid")
        app_git("remote", "add", "origin", "https://github.com/banodoco/astrid-app")
        for name in ("package.json", "package-lock.json"):
            (app / name).write_text("{}\n")
        app_git("add", "-A")
        app_git("commit", "-qm", "fixture App")
        real_output = subprocess.check_output

        def node_probe(command, *args, **kwargs):
            if command == ["node", "--version"]:
                return "v20.19.0\n"
            return real_output(command, *args, **kwargs)

        for label, changes, status in (
                ("equivalent", {"notes/a.md": "# Notes\n\n## Step\n\nAfter.\n"}, "equivalent"),
                ("semantic-delta", {"chapters/a.md": "# Changed source\n"}, "different")):
            with self.subTest(scenario=label):
                candidate, event = self.pair(label, changes)
                head = Snapshot.read(self.root, candidate)
                feed = self.scratch / "consumer-input.json"
                payload = selection._export(self.root, head, feed)
                with patch.object(selection, "_installed_pin", return_value={"fixture": True}), \
                        patch.object(selection.subprocess, "check_output", side_effect=node_probe):
                    def observe():
                        return selection.report(self.root, candidate=candidate, event=event,
                                                app_root=app, consumer_feed=feed)

                    report = observe()
                    comparison = report["consumer"]
                    self.assertEqual(comparison["status"], status, report["fallback_reasons"])
                    self.assertEqual(comparison["proof"], "not-run")
                    self.assertEqual(comparison["app_commit"], app_git("rev-parse", "HEAD"))
                    self.assertEqual(comparison["app_tree"], app_git("rev-parse", "HEAD^{tree}"))
                    self.assertEqual(comparison["actual_consumer_payload_sha256"], selection._digest(payload))
                    self.assertEqual(report["mode"], "affected" if status == "equivalent" else "full")
                    self.assertEqual(report["required_jobs_skipped"], [])
                    feed.write_text(json.dumps({**payload, "extension": "tampered feed"}))
                    report = observe()
                    self.assertEqual(report["mode"], "full")
                    self.assertEqual(report["consumer"]["status"], "invalid")
                    self.assertIn("candidate re-export differs", report["consumer"]["reason"])
                    feed.write_text(json.dumps(payload))
                    app_git("remote", "set-url", "origin", "https://github.com/fixture/wrong")
                    try:
                        report = observe()
                        self.assertEqual(report["mode"], "full")
                        self.assertIn("unverified banodoco/astrid-app", report["consumer"]["reason"])
                    finally:
                        app_git("remote", "set-url", "origin", "https://github.com/banodoco/astrid-app")


class DevViewAdapterTests(unittest.TestCase):
    def test_live_strict_registry_has_one_owner_for_each_agent_index(self):
        from otto import views as otto_views
        from otto.config import load_workspace
        import views as dev_views

        root = Path(__file__).resolve().parents[1]
        workspace = load_workspace(root, validate_registrations=False)
        dev, dev_errors = dev_views.views_for(root)
        indexes, index_errors = otto_views.workstream_index_views(
            root, workspace.skill_config, marker_prefix=workspace.config.views.marker_prefix)
        self.assertEqual(dev_errors, [])
        self.assertEqual(index_errors, [])
        names = {view.name for view in indexes}
        self.assertEqual(len(names), 2 * len(dev_views.ROLE_INDEX_TARGETS) + 1)
        self.assertEqual(len(names), len(indexes))
        self.assertTrue(names.issubset({view.name for view in dev}))

        # Use the actual pinned strict loader and the actual adapter, without
        # substituting either registry or either set of renderers.
        loaded, errors = otto_views.load_views(workspace)
        self.assertEqual(errors, [])
        loaded_names = [view.name for view in loaded]
        self.assertEqual(len(loaded_names), len(set(loaded_names)))
        self.assertTrue({view.name for view in dev}.issubset(loaded_names))
        by_name = {view.name: view for view in loaded}
        for view in dev:
            with self.subTest(view=view.name):
                registered = by_name[view.name]
                self.assertEqual((registered.target, registered.sources, registered.region,
                                  registered.marker),
                                 (view.target, view.sources, view.region, view.marker))
                if view.name in names:
                    self.assertEqual(otto_views.expected(registered, root),
                                     otto_views.expected(view, root))

    def test_adapter_refuses_divergence_and_preserves_preflight_and_unowned_views(self):
        from dataclasses import replace
        from types import SimpleNamespace
        from otto import views as otto_views
        from otto_dev import register_dev_views
        import views as dev_views

        root = Path(__file__).resolve().parents[1]
        workspace = SimpleNamespace(
            root=root, skill_config=object(),
            config=SimpleNamespace(views=SimpleNamespace(marker_prefix="<!-- Fixture: ")))
        builtin = otto_views.View(
            "fixture-index", ("input.md",), "target.md", lambda root: "same",
            region="fixture", marker_prefix=workspace.config.views.marker_prefix)
        def fail_render(root):
            raise ValueError("fixture render failure")

        unowned = replace(builtin, name="workstream-index-not-declared", render=fail_render)
        preflight = ["original Dev preflight error"]
        variants = (
            ("equivalent", builtin, None),
            ("target", replace(builtin, target="other.md"), "target"),
            ("sources", replace(builtin, sources=("other.md",)), "sources"),
            ("region", replace(builtin, region="other"), "region"),
            ("marker", replace(builtin, marker_prefix="<!-- Other: "), "marker"),
            ("rendered output", replace(builtin, render=lambda root: "different"), "rendered output"),
            ("render failure", replace(builtin, render=fail_render), "fixture render failure"),
        )
        with patch.object(otto_views, "workstream_index_views",
                          return_value=((builtin,), [])) as registry:
            for label, local, diagnostic in variants:
                with self.subTest(case=label), patch.object(
                        dev_views, "views_for", return_value=((local, unowned), preflight)):
                    retained, errors = register_dev_views(workspace)
                    self.assertEqual(retained, (unowned,))
                    self.assertEqual(errors[:1], preflight)
                    self.assertEqual(preflight, ["original Dev preflight error"])
                    if diagnostic is None:
                        self.assertEqual(errors, preflight)
                    else:
                        self.assertEqual(len(errors), 2)
                        self.assertIn(builtin.name, errors[1])
                        self.assertIn(diagnostic, errors[1])
            registry.assert_called_with(root, workspace.skill_config,
                                        marker_prefix=workspace.config.views.marker_prefix)
            with patch.object(dev_views, "views_for",
                              return_value=((builtin, builtin, unowned), preflight)):
                retained, errors = register_dev_views(workspace)
                self.assertEqual(retained, (unowned,))
                self.assertEqual(errors[:1], preflight)
                self.assertEqual(len(errors), 2)
                self.assertIn(builtin.name, errors[1])
                self.assertIn("duplicate Dev", errors[1])


class DeclaredInputCoverageTests(unittest.TestCase):
    # Reuse the real Git PR fixture setup, without inheriting its test cases.
    setUp = ShadowReceiptTests.setUp
    git = ShadowReceiptTests.git
    write = ShadowReceiptTests.write
    case = ShadowReceiptTests.case
    commit = ShadowReceiptTests.commit
    pair = ScratchParityTests.pair

    def live_snapshot(self):
        root = Path(__file__).resolve().parents[1]
        return Snapshot.read(root, selection._git(root, "rev-parse", "HEAD"))

    def test_all_declared_input_patterns_match_tracked_content(self):
        snapshot = self.live_snapshot()
        groups, controls, shared = selection.impact._policy(
            snapshot.blob(selection.DECLARATION, ""))
        patterns = set(controls)
        for group in groups.values():
            patterns.update(group["inputs"])
        for inputs in shared.values():
            patterns.update(inputs)
        # Match the committed tree and Otto's own root-anchored matcher,
        # not filesystem existence (which could include untracked files).
        missing = [pattern for pattern in sorted(patterns)
                   if not any(selection.impact._matches(path, (pattern,))
                              for path in snapshot.entries)]
        self.assertEqual(missing, [], f"unverified dependency patterns: {missing}")

    def test_every_tracked_unittest_module_is_registered(self):
        # The workspace-validation pre-flight refuses an unregistered module
        # while the shards run. Guard the same inventory here.
        root = Path(__file__).resolve().parents[1]
        revision = selection._git(root, "rev-parse", "HEAD")
        modules = selection.require_complete_inventory(root, revision)
        self.assertTrue(modules)
        self.assertEqual(selection.unmapped_modules(modules), [])

    def test_unmapped_modules_reports_empty_group_membership(self):
        self.assertEqual(selection.unmapped_modules({
            "scripts/test_a.py": ["views"],
            "scripts/test_b.py": [],
            "scripts/test_c.py": ["views", "consumer"],
        }), ["scripts/test_b.py"])

    def test_baseline_diff_change_retains_sweep_runtime_selection(self):
        snapshot = self.live_snapshot()
        declaration = json.loads(snapshot.blob(selection.DECLARATION, ""))
        group = declaration["groups"]["sweep-runtime"]
        helper = "env/baseline-diff.py"
        module = "scripts/test_baseline_diff.py"
        self.assertIn(helper, snapshot.entries)
        self.assertIn(module, snapshot.entries)
        # Full fallback alone would conceal a missing dependency. First
        # require actual group mapping for both the changed source and test.
        self.assertTrue(selection.impact._mapped(helper, group["inputs"]))
        self.assertIn(module, group["inputs"])

        # Transplant the actual group and a committed input for each of its
        # patterns into the isolated, real Git merge fixture. In particular,
        # use the actual helper and test bytes, not invented group rules.
        paths = {helper, module}
        for pattern in group["inputs"]:
            if not any(selection.impact._matches(path, (pattern,)) for path in paths):
                match = next((path for path in sorted(snapshot.entries)
                              if selection.impact._matches(path, (pattern,))), None)
                self.assertIsNotNone(match, pattern)
                paths.add(match)
        for path in sorted(paths):
            self.write(path, snapshot.blob(path, "").decode("utf-8"))
        self.policy["groups"]["sweep-runtime"] = group
        self.write(selection.DECLARATION, json.dumps(self.policy))
        self.base = self.commit()

        source = snapshot.blob(helper, "").decode("utf-8")
        candidate, event = self.pair("baseline-diff", {helper: source + "\n# CI-5 fixture change\n"})
        receipt = selection.report(self.root, candidate=candidate, event=event)
        raw = receipt["otto"]
        self.assertEqual(raw["candidate"], candidate)
        self.assertEqual(raw["base"], self.base)
        self.assertEqual(raw["changes"], [{"path": helper, "status": "modified"}])
        # Python changes are deliberately full controls in pinned Otto.
        # Do not weaken that boundary to manufacture an affected result.
        self.assertEqual(raw["mode"], "full")
        self.assertEqual(receipt["mode"], "full")
        self.assertIn("implementation, configuration, pin or workflow control changed",
                      raw["fallback_reasons"])
        self.assertIn("sweep-runtime", {row["id"] for row in raw["groups"]})
        self.assertIn("sweep-runtime", receipt["module_group_family_union"][module])
        self.assertIn(module, receipt["selected_modules"])
        self.assertFalse(receipt["authoritative"])
        self.assertTrue(receipt["full_check_required"])
        self.assertEqual(receipt["required_jobs_skipped"], [])
        self.assertEqual(receipt["proof"], "not-run")


class LiveViewSourceImpactTests(unittest.TestCase):
    def test_strict_registry_view_sources_are_safe_patterns(self):
        from otto import views as otto_views
        from otto.config import load_workspace

        root = Path(__file__).resolve().parents[1]
        workspace = load_workspace(root, validate_registrations=False)
        registered, errors = otto_views.load_views(workspace)
        self.assertEqual(errors, [])
        self.assertTrue(registered)
        for view in registered:
            self.assertTrue(view.sources, view.name)
            for pattern in view.sources:
                with self.subTest(view=view.name, pattern=pattern):
                    self.assertEqual(selection.impact._path(pattern, pattern=True), pattern)

    def scratch_receipt(self, source, mutate):
        """Real committed Dev tree/policy/registry; isolated exporter comparison.

        No live App checkout or parser execution is claimed by this test.
        A private local clone avoids changing the source checkout or its refs.
        """
        import os

        root = Path(__file__).resolve().parents[1]
        base = selection._git(root, "rev-parse", "HEAD")
        env = dict(os.environ, ASTRID_DEV_REPOSITORY="banodoco/astrid-dev")
        with tempfile.TemporaryDirectory(prefix="ci5-view-source-") as directory:
            scratch = Path(directory).resolve()
            checkout = scratch / "repo"
            subprocess.run(["git", "clone", "--shared", "--no-checkout", "--quiet",
                            str(root), str(checkout)], check=True, capture_output=True)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-C", str(checkout), *args],
                    stderr=subprocess.PIPE, text=True).strip()

            def python(*args):
                result = subprocess.run([sys.executable, "-B", *args], cwd=checkout,
                                        env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result.stdout

            git("config", "user.name", "CI-5 fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "core.hooksPath", os.devnull)
            git("config", "commit.gpgsign", "false")
            git("checkout", "--detach", base)
            base_feed = scratch / "base.json"
            python("scripts/export_public_vision.py", "--revision", base,
                   "--output", str(base_feed))
            self.assertEqual(git("status", "--porcelain=v1", "--untracked-files=all", "--ignored"), "")

            path = checkout / source
            existing = path.is_file()
            before = path.read_text(encoding="utf-8") if existing else ""
            after = mutate(before)
            self.assertNotEqual(before, after)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(after, encoding="utf-8")
            git("add", "--", source)
            git("commit", "-qm", "CI-5 isolated source probe")
            head = git("rev-parse", "HEAD")
            git("checkout", "--detach", base)
            git("merge", "--no-ff", "--no-edit", head)
            candidate = git("rev-parse", "HEAD")
            tree = git("rev-parse", "HEAD^{tree}")
            event = scratch / "event.json"
            event.write_text(json.dumps({"pull_request": {"base": {"sha": base},
                                                          "head": {"sha": head}}}))

            # Run fresh imports from the isolated exact merge checkout. Only
            # replace live App/pin/Node input verification with an explicitly
            # non-authoritative comparison of the two actual Dev exports.
            output = python("-c", """
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, "scripts")
import ci_selection as selection

root = Path.cwd()
base_sha, candidate, event, base_feed, candidate_feed = sys.argv[1:]

def compare(root, base, head, app_root, consumer_feed):
    if base.commit != base_sha or head.commit != candidate:
        raise ValueError("fixture export identity mismatch")
    left = selection._json(Path(base_feed).read_bytes())
    right = selection._export(root, head, Path(candidate_feed))
    result = selection.compare_payloads(left, right, base, head, "banodoco/astrid-dev")
    return dict(result, proof="not-run", venue="fixture-dev-exports-only")

with patch.object(selection, "_consumer", side_effect=compare):
    receipt = selection.report(root, candidate=candidate, event=event)
print(json.dumps(receipt, sort_keys=True))
""", base, candidate, str(event), str(base_feed), str(scratch / "candidate.json"))
            receipt = json.loads(output)
            raw = receipt["otto"]
            self.assertEqual(raw["base"], base)
            self.assertEqual(raw["candidate"], candidate)
            self.assertEqual(raw["candidate_tree"], tree)
            self.assertEqual(raw["changes"],
                             [{"path": source, "status": "modified" if existing else "added"}])
            self.assertEqual(raw["mode"], "affected", receipt["fallback_reasons"])
            self.assertTrue(raw["inventory_complete"])
            self.assertEqual(raw["fallback_reasons"], [])
            self.assertEqual(receipt["required_jobs"], [
                "workspace-validation", "documentation-tests", "vision-consumer-contract"])
            self.assertEqual(receipt["required_jobs_skipped"], [])
            self.assertTrue(receipt["full_check_required"])
            self.assertTrue(receipt["consumer_proof_required"])
            self.assertFalse(receipt["authoritative"])
            self.assertEqual(receipt["proof"], "not-run")
            self.assertEqual(receipt["consumer"]["proof"], "not-run")
            self.assertEqual(receipt["consumer"].get("venue"),
                             "fixture-dev-exports-only", receipt["consumer"])
            self.assertEqual(git("status", "--porcelain=v1", "--untracked-files=all", "--ignored"), "")
            print("CI5 VIEW SOURCE PROBE " + json.dumps({
                "source": source, "base": base, "candidate": candidate, "tree": tree,
                "otto_mode": raw["mode"], "mode": receipt["mode"],
                "inventory_complete": raw["inventory_complete"], "views": raw["views"],
                "groups": raw["groups"], "consumer": receipt["consumer"],
                "required_jobs": receipt["required_jobs"],
                "required_jobs_skipped": receipt["required_jobs_skipped"],
                "full_check_required": receipt["full_check_required"],
                "authoritative": receipt["authoritative"], "proof": receipt["proof"],
                "fallback_reasons": receipt["fallback_reasons"]}, sort_keys=True))
            return receipt

    def test_recursive_vision_source_marks_both_views_and_selects_consumers(self):
        source = "vision/pillars/artistic-ambition.md"

        def change(text):
            self.assertIn("## Explanation\n\n", text)
            return text.replace("## Explanation\n\n",
                                "## Explanation\n\nCI-5 vision source probe. ", 1)

        receipt = self.scratch_receipt(source, change)
        raw = receipt["otto"]
        views = {row["id"]: row["reasons"] for row in raw["views"]}
        for name in ("public-vision", "root-vision-summary"):
            # Both generated views must be considered stale/affected from
            # the recursive source; their rendered bytes need not both differ.
            self.assertIn(f"source or target {source}", views[name])
        groups = {row["id"]: row["reasons"] for row in raw["groups"]}
        for name in ("consumer", "views"):
            self.assertIn(f"changed or affected input {source}", groups[name])
        for module, group in (("scripts/test_export_public_vision.py", "consumer"),
                              ("scripts/test_views.py", "views")):
            family = receipt["module_group_family_union"][module]
            self.assertIn(group, family)
            self.assertTrue(set(family).intersection(groups))
            self.assertIn(module, receipt["selected_modules"])
        # The semantic export change must not be certified equivalent.
        self.assertEqual(receipt["consumer"]["status"], "different")
        self.assertEqual(receipt["mode"], "full")

    def test_mapped_docs_only_pr_is_affected_without_skipping_required_jobs(self):
        receipt = self.scratch_receipt(
            "docs/ci5-scratch-affected.md",
            lambda text: text + "\n# CI-5 isolated mapped-docs probe\n")
        self.assertEqual(receipt["consumer"]["status"], "equivalent",
                         receipt["fallback_reasons"])
        self.assertEqual(receipt["mode"], "affected", receipt["fallback_reasons"])
        self.assertEqual(receipt["fallback_reasons"], [])
        self.assertEqual(receipt["applicable_otto"], receipt["otto"])
        self.assertTrue(receipt["selected_modules"])
