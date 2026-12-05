"""Focused WF-3 transition tests; authored records in a disposable tree."""
from pathlib import Path
import re
import shutil
import tempfile
from types import SimpleNamespace
import unittest
import sys

# The card invokes unittest by file path from repository root.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from otto.transitions import run_transition
from otto_dev import register_dev_transitions
from workspace import get_workspace


ROOT = Path(__file__).resolve().parents[1]
TASKS = """# Tasks — Demo
**Test inventory:** scripts/test_demo.py

| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |
| --- | --- | --- | --- | --- | --- |
| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |
| R Review rounds (at most 1 round) | S | all other tasks | read-only | Inspect candidate and focused proof | rounds used: 0 of 1 |
"""
INPUTS = """# Inputs — Demo

[Plan](plan.md) · [Tasks](tasks.md)

## Planning evidence

**Scope decision:** Accepted — Owner approved the demo in https://github.com/example/demo/issues/1
**Prior art:** Existing example implementation at https://github.com/example/demo/blob/main/demo.py
**Approach:** Reuse the implementation rather than create a separate framework.
**Challenge:** Not needed — A small bounded change.
**Proof and limits:** The demo renders on the supplied scratch fixture; other machines are not proved.
**Review rounds:** R at most 1 round, agreed by the owner; total 1.
**Accountable:** manager-demo

## Owner decisions

None.

## Source identities

The pinned source and destination are recorded.

## References

[Tasks](tasks.md)
"""


# Each expected source is a real rule section, not just a documentation homepage.
RULE_URL = ("https://github.com/banodoco/astrid-dev/blob/"
            "04016c34f7433c825e9065dd571d73e182cc4f4e/")


def assert_rule_links(test, receipt, expected, diagnostic=None):
    rendered = receipt.render()
    test.assertTrue(receipt.missing, rendered)
    matching = [line for line in receipt.missing
                if diagnostic is None or diagnostic in line.split(" — governing rule: ")[0]]
    test.assertTrue(matching, rendered)
    for rule in expected:
        test.assertTrue(any(RULE_URL + rule in line for line in matching), rendered)
    for missing in receipt.missing:
        test.assertIn(" — governing rule: ", missing)
        links = missing.split(" — governing rule: ")[-1].split("; ")
        for link in links:
            test.assertTrue(link.startswith(RULE_URL), missing)
            path, anchor = link[len(RULE_URL):].split("#", 1)
            headings = re.findall(r"(?m)^#{1,6} (.+)$", (ROOT / path).read_text(encoding="utf-8"))
            anchors = {re.sub(r"[^a-z0-9 _-]", "", title.lower()).replace(" ", "-")
                       for title in headings}
            test.assertIn(anchor, anchors, link)


class DevPlanningTransitionsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        settings = get_workspace()
        self.projects = self.root / settings.relative_path("projects")
        self.templates = self.root / settings.relative_path("templates")
        self.projects.mkdir(parents=True)
        self.templates.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(settings.paths["templates"], self.templates)
        (self.projects / "index.md").write_text(
            "# Plans\n\n<!-- plan-catalog:start -->\n<!-- plan-catalog:end -->\n",
            encoding="utf-8")
        (self.projects / "priority.md").write_text("# Priority\n\n## Order\n\n",
                                                   encoding="utf-8")
        self.workspace = SimpleNamespace(
            root=self.root, paths={"projects": self.projects, "templates": self.templates})
        self.transitions = {t.name: t for t in register_dev_transitions(self.workspace)}

    def invoke(self, name, dry_run=False, **args):
        return run_transition(self.workspace, self.transitions[name],
                              SimpleNamespace(**args), dry_run=dry_run)

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def create(self):
        receipt = self.invoke("plan-new", slug="demo")
        self.assertTrue(receipt.ok, receipt.render())
        return self.projects / "01-demo"

    def define(self):
        folder = self.create()
        plan = folder / "plan.md"
        text = plan.read_text(encoding="utf-8")
        text = text.replace("Pending — define the creator outcome", "Show the demo.")
        text = text.replace("Pending — agree scope and readiness", "—")
        text = text.replace("**Vision gaps:** Pending — select the actual gap or record an enabler reason",
                            "**Vision role:** Foundational enabler — supplies a shared demo fixture.")
        text = text.replace(
            "What independently useful change should creators experience? State the included work, "
            "the boundaries and what is deferred.",
            "Creators can render the demo using the supplied scratch fixture; real media and "
            "other machines are outside this plan.", 1)
        text = text.replace(
            "What observable result, evidence and negative case would show the chosen outcome works? "
            "State the limits of that proof and the relevant integration/release boundary without "
            "presuming authority.",
            "On the supplied scratch fixture, python3 -m unittest test_demo must pass and the "
            "demo must render. A missing fixture must refuse rather than report success. "
            "Other machines and production release are not proved.", 1)
        plan.write_text(text, encoding="utf-8")
        (folder / "inputs.md").write_text(INPUTS, encoding="utf-8")
        (folder / "tasks.md").write_text(TASKS, encoding="utf-8")
        return folder

    def test_scaffold_dry_run_and_repeat(self):
        before = self.snapshot()
        dry = self.invoke("plan-new", slug="demo", dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(len(dry.planned_changes), 4)
        self.assertEqual(self.snapshot(), before)
        folder = self.create()
        self.assertEqual({p.name for p in folder.iterdir()}, {"plan.md", "inputs.md", "tasks.md"})
        self.assertIn("**Status:** queued", (folder / "plan.md").read_text(encoding="utf-8"))
        self.assertIn("[Plan 01](01-demo/plan.md)",
                      (self.projects / "index.md").read_text(encoding="utf-8"))
        before = self.snapshot()
        repeat = self.invoke("plan-new", slug="demo")
        self.assertEqual(repeat.status, "no-op", repeat.render())
        self.assertEqual(self.snapshot(), before)

    def test_slug_collision_does_not_replace_an_edited_plan(self):
        folder = self.create()
        with (folder / "inputs.md").open("a", encoding="utf-8") as handle:
            handle.write("\nA real decision.\n")
        before = self.snapshot()
        receipt = self.invoke("plan-new", slug="demo")
        self.assertIn("slug already in use", receipt.render())
        assert_rule_links(self, receipt, ("agent/shared/workstreams/plan.md#steps",))
        self.assertFalse(receipt.ok)
        self.assertEqual(self.snapshot(), before)

    def test_invalid_slug_refusal_links_the_scaffold_rule(self):
        before = self.snapshot()
        for dry_run in (True, False):
            receipt = self.invoke("plan-new", slug="Invalid Slug", dry_run=dry_run)
            self.assertFalse(receipt.ok, receipt.render())
            self.assertIn("slug must be lowercase words joined by hyphens", receipt.render())
            assert_rule_links(self, receipt, ("agent/shared/workstreams/plan.md#steps",
                                             "docs/workflow-transitions.md#commands"))
            self.assertEqual(receipt.changed, ())
            self.assertEqual(receipt.posted, ())
            self.assertEqual(self.snapshot(), before)

    def test_ready_records_checklist_and_date_without_status_change(self):
        folder = self.define()
        before = self.snapshot()
        dry = self.invoke("plan-ready", plan="01", dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(len(dry.planned_changes), 1)
        self.assertEqual(self.snapshot(), before)
        receipt = self.invoke("plan-ready", plan="01")
        self.assertTrue(receipt.ok, receipt.render())
        self.assertEqual(len(receipt.changed), 1)
        text = (folder / "inputs.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^\*\*Readiness:\*\* \d{4}-\d\d-\d\d — \[x\] ")
        self.assertIn("agreed review budget", text)
        self.assertIn("task inventory and focused proofs", text)
        self.assertIn("Run start or Accountable", text)
        self.assertIn("**Status:** queued", (folder / "plan.md").read_text(encoding="utf-8"))
        after = self.snapshot()
        self.assertEqual({key for key in after if after[key] != before[key]},
                         {str(folder.relative_to(self.root) / "inputs.md")})
        repeated = self.invoke("plan-ready", plan="01-demo")
        self.assertEqual(repeated.status, "no-op", repeated.render())
        self.assertEqual(self.snapshot(), after)

    def test_readiness_refuses_each_missing_item_before_any_effect(self):
        folder = self.define()
        cases = (
            ("inputs.md", INPUTS.replace("Existing example implementation", "Pending — investigate"),
             "Pending"),
            ("inputs.md", INPUTS.replace("https://github.com/example/demo/blob/main/demo.py", ""),
             "Prior art"),
            ("inputs.md", INPUTS.replace("Accepted — Owner approved", "Pending — owner considering"),
             "Scope decision"),
            ("inputs.md", INPUTS.replace("Not needed — A small bounded change.", "Unknown"),
             "Challenge"),
            ("inputs.md", INPUTS.replace("R at most 1 round, agreed by the owner; total 1.",
                                         "Pending — Next: owner confirms."),
             "Review rounds"),
            ("tasks.md", TASKS.replace("rounds used: 0 of 1", "rounds used: 2 of 1"),
             "rounds used: 0 of 1"),
            ("tasks.md", TASKS.replace("**Test inventory:** scripts/test_demo.py", ""),
             "Test inventory"),
            ("tasks.md", TASKS.replace("python3 -m unittest test_demo", "—"),
             "focused proof"),
            ("inputs.md", INPUTS.replace("**Accountable:** manager-demo", ""),
             "Run start or Accountable"),
        )
        for filename, text, diagnostic in cases:
            path = folder / filename
            original = path.read_text(encoding="utf-8")
            try:
                path.write_text(text, encoding="utf-8")
                before = self.snapshot()
                for dry_run in (True, False):
                    with self.subTest(diagnostic=diagnostic, dry_run=dry_run):
                        result = self.invoke("plan-ready", plan="01", dry_run=dry_run)
                        self.assertFalse(result.ok, result.render())
                        self.assertIn(diagnostic, result.render())
                        self.assertEqual(result.changed, ())
                        self.assertEqual(result.posted, ())
                        self.assertEqual(self.snapshot(), before)
            finally:
                path.write_text(original, encoding="utf-8")


    def test_readiness_refuses_pending_dependencies_and_markers(self):
        folder = self.define()
        plan = (folder / "plan.md").read_text(encoding="utf-8")
        cases = (
            ("tasks.md", TASKS.replace("| N | — |", "| N | Pending — choose predecessor |", 1),
             "D-1: Depends on: resolve the Pending marker"),
            ("tasks.md", TASKS.replace("| N | — |", "| N | **Pending** — choose predecessor |", 1),
             "D-1: Depends on: resolve the Pending marker"),
            ("plan.md", plan + "\n    Pending — choose boundary\n",
             "plan.md: resolve every Pending marker"),
            ("inputs.md", INPUTS + "\n## Pending — resolve prior art\n",
             "inputs.md: resolve every Pending marker"),
            ("tasks.md", TASKS + "\n  - **Pending** — choose proof\n",
             "tasks.md: resolve every Pending marker"),
            ("plan.md", plan + "\n  ### **Pending** — resolve scope\n",
             "plan.md: resolve every Pending marker"),
        )
        for filename, text, diagnostic in cases:
            path = folder / filename
            original = path.read_text(encoding="utf-8")
            self.assertNotEqual(text, original)
            try:
                path.write_text(text, encoding="utf-8")
                before = self.snapshot()
                for dry_run in (True, False):
                    with self.subTest(filename=filename, text=text, dry_run=dry_run):
                        result = self.invoke("plan-ready", plan="01", dry_run=dry_run)
                        self.assertFalse(result.ok, result.render())
                        self.assertIn(diagnostic, result.render())
                        self.assertEqual(result.changed, ())
                        self.assertEqual(result.posted, ())
                        self.assertEqual(self.snapshot(), before)
            finally:
                path.write_text(original, encoding="utf-8")

    def test_readiness_refuses_missing_completion_content(self):
        folder = self.define()
        path = folder / "plan.md"
        original = path.read_text(encoding="utf-8")
        prefix, heading, content = original.partition("\n## Completion\n")
        self.assertTrue(heading)
        self.assertTrue(content.strip())
        template = (self.templates / "plan.md").read_text(encoding="utf-8")
        _, template_heading, prompt = template.partition("\n## Completion\n")
        self.assertTrue(template_heading)
        self.assertTrue(prompt.strip())
        self.assertNotEqual(content.strip(), prompt.strip())
        cases = (
            ("absent", prefix + "\n", "Completion: missing"),
            ("empty", prefix + heading + "\n  \n", "Completion: record observable"),
            ("empty before next heading", prefix + heading + "\n## Other notes\n\nA real note.\n",
             "Completion: record observable"),
            ("comment only", prefix + heading + "\n<!-- fill this later -->\n",
             "Completion: record observable"),
            ("template", prefix + heading + prompt, "Completion: replace the untouched template"),
        )
        for label, text, diagnostic in cases:
            self.assertNotEqual(text, original)
            try:
                path.write_text(text, encoding="utf-8")
                before = self.snapshot()
                for dry_run in (True, False):
                    with self.subTest(case=label, dry_run=dry_run):
                        result = self.invoke("plan-ready", plan="01", dry_run=dry_run)
                        self.assertFalse(result.ok, result.render())
                        self.assertIn(diagnostic, result.render())
                        self.assertEqual(result.changed, ())
                        self.assertEqual(result.posted, ())
                        self.assertEqual(self.snapshot(), before)
            finally:
                path.write_text(original, encoding="utf-8")


# WF-3 execution evidence uses the actual Otto runner, the real Dev checks,
# a disposable Git DAG, and a REST-only gh executable. The fake is solely the
# transport for GitHub evidence; no predicate, parser or record effect is mocked.
_FAKE_GH = r'''#!/usr/bin/env python3
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, parse_qs

args = sys.argv[1:]
if len(args) not in (6, 8) or args[:4] != ["api", "--hostname", "github.com", "--method"]:
    raise SystemExit("REST-only fake: unexpected gh command")
method, endpoint = args[4:6]
if method not in ("GET", "POST", "PATCH"):
    raise SystemExit("unexpected REST method")
if method == "GET":
    if len(args) != 6:
        raise SystemExit("GET must not have a payload")
    payload = None
else:
    if args[6:] != ["--input", "-"]:
        raise SystemExit("mutations must have JSON on stdin")
    payload = json.load(sys.stdin)
target = urlsplit(endpoint)
# R1.16 permits only explicitly supplied read-only Otto source evidence.
if (not target.netloc and target.path.startswith("/repos/banodoco/otto/")
        and method == "GET"):
    source = json.loads(Path(os.environ["WF3_FAKE_GH_STATE"]).read_text()).get("otto_source", {})
    path = target.path.removeprefix("/repos/banodoco/otto")
    if path not in source:
        raise SystemExit("Otto source evidence unavailable")
    print(json.dumps(source[path]))
    raise SystemExit(0)
if target.netloc or not target.path.startswith("/repos/banodoco/astrid-dev/"):
    raise SystemExit("fake refuses every other repository or host")
path = target.path.removeprefix("/repos/banodoco/astrid-dev")
file = Path(os.environ["WF3_FAKE_GH_STATE"])
state = json.loads(file.read_text())
query = parse_qs(target.query)
page = int(query.get("page", ["1"])[0])
size = int(query.get("per_page", ["100"])[0])
if path == "/issues" and method == "GET":
    unlisted = {int(number) for number in state.get("unlisted", [])}
    visible = [issue for issue in state["issues"] if issue["number"] not in unlisted]
    result = visible[(page-1)*size:page*size]
elif path == "/issues" and method == "POST":
    number = state["next_issue"]
    state["next_issue"] += 1
    result = dict(payload, number=number, state="open",
                  html_url=f"https://github.com/banodoco/astrid-dev/issues/{number}")
    state["issues"].append(result)
    state["comments"][str(number)] = []
elif (match := re.fullmatch(r"/issues/(\d+)/comments", path)):
    number = int(match[1])
    comments = state["comments"][str(number)]
    if method == "GET":
        result = comments[(page-1)*size:page*size]
    elif method == "POST":
        identity = state["next_comment"]
        state["next_comment"] += 1
        result = dict(payload, id=identity,
                      html_url=f"https://github.com/banodoco/astrid-dev/issues/{number}#issuecomment-{identity}")
        comments.append(result)
    else:
        raise SystemExit("unexpected comment method")
elif (match := re.fullmatch(r"/issues/(\d+)", path)):
    result = next(issue for issue in state["issues"] if issue["number"] == int(match[1]))
    if method == "PATCH":
        if payload != {"state": "closed", "state_reason": "completed"}:
            raise SystemExit("unexpected issue mutation")
        result.update(payload)
    elif method != "GET":
        raise SystemExit("unexpected issue method")
elif path.startswith("/git/ref/heads/") and method == "GET":
    import subprocess
    from urllib.parse import unquote

    branch = unquote(path.removeprefix("/git/ref/heads/"))
    tip = subprocess.check_output(
        ["git", "rev-parse", "--verify", f"refs/remotes/origin/{branch}^{{commit}}"],
        cwd=file.parent / "repo", text=True).strip()
    result = {"ref": f"refs/heads/{branch}", "object": {"type": "commit", "sha": tip}}
elif (match := re.fullmatch(r"/commits/([0-9a-f]{7,40})", path)) and method == "GET":
    import subprocess

    resolved = subprocess.run(["git", "rev-parse", "--verify", "--quiet", match[1] + "^{commit}"],
                              cwd=file.parent / "repo", text=True, capture_output=True)
    if resolved.returncode:
        raise SystemExit("commit unavailable")
    result = {"sha": resolved.stdout.strip()}
elif (match := re.fullmatch(r"/actions/runs/(\d+)", path)) and method == "GET":
    result = state["runs"][match[1]]
elif (match := re.fullmatch(r"/actions/runs/(\d+)/jobs", path)) and method == "GET":
    jobs = state["jobs"][match[1]]
    result = {"total_count": len(jobs), "jobs": jobs[(page-1)*size:page*size]}
elif (match := re.fullmatch(r"/actions/jobs/(\d+)/logs", path)) and method == "GET":
    sys.stdout.write(state["job_logs"][match[1]])
    raise SystemExit(0)
elif (match := re.fullmatch(r"/pulls/(\d+)", path)) and method == "GET":
    result = state["pulls"][match[1]]
elif (match := re.fullmatch(r"/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})", path)) and method == "GET":
    import subprocess

    base, head = match.groups()
    # Model GitHub's immutable compare endpoint from the actual scratch DAG.
    comparison = subprocess.run(["git", "merge-base", base, head],
                                cwd=file.parent / "repo", text=True, capture_output=True)
    if comparison.returncode:
        raise SystemExit("comparison commits unavailable")
    common = comparison.stdout.strip()
    status = ("identical" if base == head else "ahead" if common == base
              else "behind" if common == head else "diverged")
    result = {"status": status, "base_commit": {"sha": base},
              "merge_base_commit": {"sha": common}}
else:
    raise SystemExit(f"unexpected REST endpoint {method} {endpoint}")
if method != "GET":
    file.write_text(json.dumps(state, sort_keys=True))
print(json.dumps(result))
'''


class DevFormatSourceTests(unittest.TestCase):
    def test_declared_format_fields_still_appear_in_their_rule_homes(self):
        from otto_dev import _DEV_FORMATS

        sources = {
            "board": "agent/roles/orchestrator/codex-cloud-sessions.md",
            "ready-proof": "agent/shared/workstreams/close-task.md",
            "verdict": "agent/roles/manager/review.md",
        }
        self.assertEqual(set(_DEV_FORMATS), set(sources))
        for name, relative in sources.items():
            text = (ROOT / relative).read_text(encoding="utf-8").casefold()
            for field in _DEV_FORMATS[name]:
                with self.subTest(format=name, field=field):
                    needle = field.casefold()
                    if name == "board":
                        self.assertRegex(text, rf"(?m)^{re.escape(needle)}:")
                    else:
                        self.assertIn(needle, text)


    def test_submit_template_fields_have_current_rule_sources(self):
        import json
        from otto_dev import _DEV_SUBMIT_TEMPLATE

        template = json.loads((ROOT / _DEV_SUBMIT_TEMPLATE).read_text(encoding="utf-8"))
        self.assertEqual(set(template["fields"]),
                         {field for form in template["formats"].values() for field in form["fields"]})
        for label, field in template["fields"].items():
            with self.subTest(field=label):
                relative, _, anchor = field["source"].partition("#")
                self.assertTrue(anchor, field["source"])
                text = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn(field["source_text"], text)
                self.assertTrue(field["example"].startswith(label + ": "))
                if "pattern" in field:
                    self.assertRegex(field["example"].split(": ", 1)[1],
                                     r"\A(?:" + field["pattern"] + r")\Z")


class DevWorkflowTransitionsTests(unittest.TestCase):
    REPOSITORY = "banodoco/astrid-dev"
    LEAD = "lead-wf3-test"
    MANAGER = "manager-wf3-test"
    WORKER = "worker-wf3-test"
    REVIEWER = "reviewer-wf3-test"

    def setUp(self):
        import json
        import os
        import sys
        from unittest.mock import patch
        import golden
        from otto.config import load_workspace

        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        # Otto resolves the workspace root. On macOS, /var and /private/var
        # name the same tree but are different lexical Path prefixes.
        home = Path(temporary.name).resolve()
        self.root = home / "repo"
        golden._copy_tree(self.root)
        self.state_file = home / "github.json"
        self.state_file.write_text(json.dumps({
            "issues": [], "comments": {}, "runs": {}, "pulls": {},
            "next_issue": 1, "next_comment": 1000,
        }, sort_keys=True), encoding="utf-8")
        executable = home / "gh"
        executable.write_text(_FAKE_GH, encoding="utf-8")
        executable.chmod(0o755)
        env = patch.dict(os.environ, {
            "PATH": str(home) + os.pathsep + os.environ.get("PATH", ""),
            "WF3_FAKE_GH_STATE": str(self.state_file),
            # The fake gh answers plain reads; keep reads off the ETag cache.
            "ASTRID_GH_CACHE": "0",
            "ASTRID_DEV_REPOSITORY": self.REPOSITORY,
            "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
        })
        env.start()
        self.addCleanup(env.stop)
        bytecode = patch.object(sys, "dont_write_bytecode", True)
        bytecode.start()
        self.addCleanup(bytecode.stop)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "WF3 Test")
        self.git("config", "user.email", "wf3@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", "/dev/null")
        self.git("remote", "add", "origin", f"https://github.com/{self.REPOSITORY}.git")
        self.git("add", "-A")
        self.git("commit", "-qm", "scratch source baseline")
        self.base = self.git("rev-parse", "HEAD")
        self.workspace = load_workspace(self.root, validate_registrations=False)
        self.projects = self.workspace.paths["projects"]
        self.releases = self.workspace.paths["releases"]
        self.document = home / "message.txt"

    def git(self, *args):
        import subprocess

        result = subprocess.run(["git", *args], cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.strip()

    def state(self):
        import json

        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def set_state(self, value):
        import json

        self.state_file.write_text(json.dumps(value, sort_keys=True), encoding="utf-8")

    def snapshot(self):
        import hashlib

        # Inspect the entire authored source tree as well as the fake board.
        # Git objects and Python caches are not authored transition effects.
        result = {}
        for path in self.root.rglob("*"):
            relative = path.relative_to(self.root)
            if (".git" in relative.parts or "__pycache__" in relative.parts
                    or path.is_symlink() or not path.is_file()):
                continue
            result[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        return result, self.state_file.read_bytes()

    def invoke(self, name, *argv, dry_run=False):
        from otto.transitions import invoke

        return invoke(self.workspace, name, tuple(map(str, argv)), dry_run=dry_run)

    def accepted(self, name, *argv):
        before = self.snapshot()
        dry = self.invoke(name, *argv, dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(dry.changed, ())
        self.assertEqual(dry.posted, ())
        self.assertEqual(self.snapshot(), before)
        result = self.invoke(name, *argv)
        self.assertTrue(result.ok, result.render())
        self.assertTrue(result.checked, result.render())
        after = self.snapshot()
        repeat = self.invoke(name, *argv)
        self.assertTrue(repeat.ok, repeat.render())
        self.assertEqual(repeat.status, "no-op", repeat.render())
        self.assertEqual(self.snapshot(), after)
        return result

    def refused(self, diagnostic, name, *argv):
        before = self.snapshot()
        for dry_run in (True, False):
            with self.subTest(transition=name, dry_run=dry_run, expected=diagnostic):
                result = self.invoke(name, *argv, dry_run=dry_run)
                self.assertFalse(result.ok, result.render())
                self.assertIn(diagnostic, result.render())
                # Every non-readiness refusal keeps its original diagnostic
                # and the actual source anchor in both execution modes.
                expected = {
                    "plan-claim": ("agent/shared/workstreams/start-session.md#procedure"
                                   if diagnostic != "review-limits" else
                                   "agent/shared/run-contract.md#review-and-promotion-boundaries"),
                    "task-claim": "agent/shared/workstreams/start-session.md#procedure",
                    "task-close": "agent/shared/workstreams/close-task.md#steps",
                    "review-start": ("agent/roles/manager/review.md#who"
                                     if "wrote covered code" in diagnostic else
                                     "agent/roles/manager/review.md#steps"),
                    "review-verdict": "agent/roles/manager/review.md#the-reviewer-brief",
                    "submit": "agent/roles/orchestrator/codex-cloud-sessions.md#establish-the-mailbox",
                    "plan-complete": "agent/shared/workstreams/land.md#record-plan-completion",
                    "plan-move": "agent/shared/workstreams/move-to-release.md#steps",
                }
                assert_rule_links(self, result, (expected[name],), diagnostic)
                self.assertEqual(result.changed, ())
                self.assertEqual(result.posted, ())
                self.assertEqual(self.snapshot(), before)

    def check(self):
        import subprocess
        import sys

        result = subprocess.run([sys.executable, "scripts/astrid_dev.py", "check"],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def define(self, *, two_tasks=False):
        release_before = {path.name: path.read_bytes()
                          for path in self.releases.glob("*.md")}
        result = self.accepted("plan-new", "wf3-scratch-demo")
        self.assertEqual(len(result.changed), 4, result.render())
        # New drafts are not release allocations; that is the owner's decision.
        self.assertEqual({path.name: path.read_bytes()
                          for path in self.releases.glob("*.md")}, release_before)
        self.folder, = self.projects.glob("*-wf3-scratch-demo")
        self.plan = self.folder.name.split("-", 1)[0]
        self.plan_branch = f"project/{self.folder.name}"
        plan = self.folder / "plan.md"
        text = plan.read_text(encoding="utf-8")
        text = text.replace("Pending — define the creator outcome", "Show the demo.")
        text = text.replace("Pending — agree scope and readiness", "—")
        text = text.replace("**Vision gaps:** Pending — select the actual gap or record an enabler reason",
                            "**Vision role:** Foundational enabler — supplies a shared demo fixture.")
        text = text.replace(
            "What independently useful change should creators experience? State the included work, "
            "the boundaries and what is deferred.",
            "Creators can render the demo using the supplied scratch fixture; real media and "
            "other machines are outside this plan.", 1)
        text = text.replace(
            "What observable result, evidence and negative case would show the chosen outcome works? "
            "State the limits of that proof and the relevant integration/release boundary without "
            "presuming authority.",
            "On the supplied scratch fixture, python3 -m unittest test_demo must pass and the "
            "demo must render. A missing fixture must refuse rather than report success. "
            "Other machines and production release are not proved.", 1)
        plan.write_text(text, encoding="utf-8")
        run_start = (
            "**Run start:** Owner-authorized scratch run.\n\n"
            "- **Go:** Owner approved the demo on 1 Dec 2026 "
            "https://github.com/example/demo/issues/1\n"
            "- **Covers:** D-1, D-2 and R\n"
            f"- **Plan SHA:** {self.base}\n"
            f"- **Accountable:** {self.MANAGER} (Codex normal, read-write for this scratch run)\n"
            "- **Workers:** Codex; account check passed on the scratch fixture\n"
            f"- **Release and landing:** {self.REPOSITORY}: {self.plan_branch} into main\n"
            "- **May do alone:** implement and prove the named scratch tasks\n"
            "- **Needs the owner:** scope and publication\n"
            "- **Advisor:** none\n"
            "- **Check-ins:** Hourly until this scratch plan completes\n"
        )
        self.inputs = self.folder / "inputs.md"
        self.inputs.write_text(INPUTS.replace("**Accountable:** manager-demo\n", run_start),
                               encoding="utf-8")
        self.tasks = self.folder / "tasks.md"
        tasks = TASKS
        if two_tasks:
            tasks = tasks.replace("| R Review rounds",
                "| D-2 Finish demo | N | D-1 | demo.py | python3 -m unittest test_demo | [ ] |\n"
                "| R Review rounds")
        self.tasks.write_text(tasks, encoding="utf-8")
        release = self.releases / "17.md"
        body = release.read_text(encoding="utf-8")
        body = re.sub(r"(?m)^\*\*Release lead:\*\*.*$",
                      f"**Release lead:** Scratch Lead, signing {chr(96)}{self.LEAD}{chr(96)}", body)
        relative = self.folder.relative_to(self.root).as_posix()
        body = body.replace("## Included plans\n", "## Included plans\n\n"
                            f"- [Plan {self.plan}](../{relative}/plan.md) — Scratch demo.\n", 1)
        # The fixture supplies the owner's release placement, including the
        # provisional allocation required by records.release_branch_errors.
        # It does not claim the placeholder release branch was cut.
        release_row = re.search(
            r"(?m)^\| astrid-dev \| \x60release/17/main\x60 \| release \| [^|\n]+ \| open \|$",
            body)
        self.assertIsNotNone(release_row, "scratch source has no astrid-dev release row")
        plan_row = (f"| astrid-dev | {chr(96)}release/17/plan-{self.plan}{chr(96)} "
                    f"| plan {self.plan} | not yet cut | open |")
        body = body[:release_row.end()] + "\n" + plan_row + body[release_row.end():]
        release.write_text(body, encoding="utf-8")
        self.accepted("plan-ready", self.plan)
        self.check()

    def claim(self):
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace("rounds used: 0 of 1", "rounds used: 2 of 1"),
                              encoding="utf-8")
        try:
            self.refused("review-limits", "plan-claim", self.plan,
                         "--session", self.LEAD, "--manager", self.MANAGER)
        finally:
            self.tasks.write_text(original, encoding="utf-8")
        self.refused("not recorded", "plan-claim", self.plan,
                     "--session", self.WORKER, "--manager", self.MANAGER)
        result = self.accepted("plan-claim", self.plan,
                               "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertEqual(len(result.posted), 1)
        issue, = self.state()["issues"]
        self.board = issue["number"]
        self.assertEqual(issue["title"], f"board: release 17 plan {self.plan}")
        self.assertIn(f"https://github.com/{self.REPOSITORY}/issues/{self.board}",
                      self.inputs.read_text(encoding="utf-8"))
        self.assertIn("**Status:** active", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.assertIn("**Owner:** " + self.MANAGER,
                      (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def test_plan_claim_records_unlisted_board_and_retry_is_noop(self):
        self.define()
        state = self.state()
        state["unlisted"] = [1]
        self.set_state(state)
        before_comments = sum(len(items) for items in self.state()["comments"].values())
        result = self.invoke("plan-claim", self.plan,
                             "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(result.ok, result.render())
        self.assertEqual(len(result.posted), 1)
        self.assertEqual(len(self.state()["issues"]), 1)
        self.assertIn(f"https://github.com/{self.REPOSITORY}/issues/1",
                      self.inputs.read_text(encoding="utf-8"))
        after_comments = sum(len(items) for items in self.state()["comments"].values())
        self.assertEqual(after_comments, before_comments)
        after = self.snapshot()
        retry = self.invoke("plan-claim", self.plan,
                            "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(retry.ok, retry.render())
        self.assertEqual(retry.status, "no-op", retry.render())
        self.assertEqual(len(self.state()["issues"]), 1)
        self.assertEqual(sum(len(items) for items in self.state()["comments"].values()),
                         after_comments)
        self.assertEqual(self.snapshot(), after)

    def test_plan_claim_interrupted_record_refuses_retry_with_board_to_inspect(self):
        from unittest.mock import patch
        import otto.effects

        self.define()
        state = self.state()
        state["unlisted"] = [1]
        self.set_state(state)
        original = otto.effects.record_from_template

        def fail_board_record(root, target, body, previous=None):
            effect = original(root, target, body, previous=previous)
            if (Path(target).name == "inputs.md" and "issues/1" in body
                    and "board-pending" in (previous or "")):
                return SimpleNamespace(name=effect.name, needed=effect.needed,
                                       apply=lambda: (_ for _ in ()).throw(OSError("simulated interruption")))
            return effect

        with patch("otto.effects.record_from_template", side_effect=fail_board_record):
            failed = self.invoke("plan-claim", self.plan,
                                 "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertFalse(failed.ok, failed.render())
        self.assertEqual(len(self.state()["issues"]), 1)
        self.assertIn("board-pending", self.inputs.read_text(encoding="utf-8"))
        retry = self.invoke("plan-claim", self.plan,
                            "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertFalse(retry.ok, retry.render())
        self.assertIn("inspect", retry.render())
        self.assertIn("board: release 17 plan", retry.render())
        self.assertEqual(len(self.state()["issues"]), 1)
        self.assertEqual(sum(len(items) for items in self.state()["comments"].values()), 0)
        # The person records the board the refusal named; the retry then resolves it
        # directly, still unlisted, and clears the pending line without a second post.
        text = self.inputs.read_text(encoding="utf-8")
        link = f"- **Board:** https://github.com/{self.REPOSITORY}/issues/1\n\n"
        self.inputs.write_text(text.replace("## Owner decisions", link + "## Owner decisions", 1),
                               encoding="utf-8")
        resumed = self.invoke("plan-claim", self.plan,
                              "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(resumed.ok, resumed.render())
        self.assertEqual(len(self.state()["issues"]), 1)
        self.assertNotIn("board-pending", self.inputs.read_text(encoding="utf-8"))

    def test_recorded_board_without_marker_still_resolves(self):
        # Boards opened by hand before plan-claim existed carry no marker; the
        # recorded link (number plus title) must still resolve them, unlisted or not.
        self.define()
        claimed = self.invoke("plan-claim", self.plan,
                              "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(claimed.ok, claimed.render())
        state = self.state()
        board, = state["issues"]
        board["body"] = "\n".join(line for line in board["body"].splitlines()
                                  if "otto:plan:" not in line)
        state["unlisted"] = [board["number"]]
        self.set_state(state)
        retry = self.invoke("plan-claim", self.plan,
                            "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(retry.ok, retry.render())
        self.assertEqual(retry.status, "no-op", retry.render())
        self.assertEqual(len(self.state()["issues"]), 1)

    def test_plan_claim_dry_run_with_unlisted_board_posts_nothing(self):
        self.define()
        before = self.snapshot()
        result = self.invoke("plan-claim", self.plan,
                             "--session", self.LEAD, "--manager", self.MANAGER,
                             dry_run=True)
        self.assertTrue(result.ok, result.render())
        self.assertEqual(result.posted, ())
        self.assertEqual(self.state()["issues"], [])
        self.assertEqual(self.snapshot(), before)

    def message(self, kind, actor, role, body, identity):
        from otto.boards import BoardMessage, format_message, parse_message

        board = next(issue for issue in self.state()["issues"] if issue["number"] == self.board)
        run = parse_message(board["body"],
                            extra_types=self.workspace.config.board_type_extensions).run
        text = format_message(BoardMessage(
            run=run, message_id=identity, from_role=role, to_role="manager",
            message_type=kind, reply_to=None, body=body,
            from_session=actor, to_session=self.MANAGER),
            extra_types=self.workspace.config.board_type_extensions)
        self.document.write_text(text, encoding="utf-8")
        return text

    def append_receipt(self, body):
        # The receipt is external evidence, not a mock of any Dev guard.
        state = self.state()
        identity = state["next_comment"]
        state["next_comment"] += 1
        link = f"https://github.com/{self.REPOSITORY}/issues/{self.board}#issuecomment-{identity}"
        state["comments"][str(self.board)].append({"id": identity, "body": body, "html_url": link})
        self.set_state(state)
        return link

    def reserve(self, card, holder):
        return self.accepted("task-claim", self.plan, card, "--session", self.MANAGER,
                             "--holder", holder)

    def candidate(self, parent, author, trailer):
        # A real changed tree with a session trailer, followed by a genuine
        # two-parent merge object. No GitHub network or fake ancestry.
        file = self.root / "wf3-demo.py"
        file.write_text(f"# {author}\n", encoding="utf-8")
        self.git("add", "wf3-demo.py")
        tree = self.git("write-tree")
        self.git("reset", "-q", "HEAD", "--", "wf3-demo.py")
        head = self.git("commit-tree", tree, "-p", parent, "-m", "worker change",
                        "-m", f"Claude-Session: {trailer}")
        merge = self.git("commit-tree", tree, "-p", parent, "-p", head, "-m", "manager join")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", merge)
        return head, merge

    def ready_proof(self, card, holder, head):
        self.message("READY-PROOF", holder, "worker",
            f"READY-PROOF {self.REPOSITORY} task/{self.plan}/{card} {head} "
            "python3 -m unittest test_demo: 1 passed; run 9 claims left: none",
            f"ready-{card}")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", card, "--as", "worker", "--session", holder)
        return self.state()["comments"][str(self.board)][-1]["html_url"]

    def close_args(self, card, ready, merge, proof):
        return (self.plan, card, "--session", self.MANAGER,
                "--ready-proof", ready, "--merge", merge, "--run", proof,
                "--review", "not needed: route N", "--branch-deleted", "--worktree-removed")

    def review_args(self, reviewer, head):
        return (self.plan, "R", "--session", self.MANAGER, "--reviewer", reviewer,
                "--base", self.base, "--head", head)

    def actions_job(self, state, run_id, merge, *, command="python3 -m unittest test_demo",
                    job_conclusion="success", step_conclusion="success", extra_script=(),
                    result=("Ran 1 test in 0.001s", "", "OK"), checkout=None, job_attempt=1,
                    run_attempt=1):
        """Native run/jobs JSON and timestamped raw job log, not a guard stub."""
        run_id = str(run_id)
        state["runs"][run_id] = {"id": int(run_id), "status": "completed",
                                 "conclusion": "success", "head_sha": merge, "run_attempt": run_attempt}
        jobs = state.setdefault("jobs", {}).setdefault(run_id, [])
        job_id = int(run_id) * 100 + len(jobs) + 1
        job = {"id": job_id, "run_id": int(run_id), "run_attempt": job_attempt,
               "head_sha": merge, "name": "focused tests", "status": "completed",
               "conclusion": job_conclusion, "steps": [
                   {"number": 1, "name": "Run actions/checkout@v4", "status": "completed",
                    "conclusion": "success", "started_at": "2026-12-01T10:00:00Z",
                    "completed_at": "2026-12-01T10:00:02Z"},
                   {"number": 2, "name": "Focused proof", "status": "completed",
                    "conclusion": step_conclusion, "started_at": "2026-12-01T10:00:03Z",
                    "completed_at": "2026-12-01T10:00:05Z"},
                   {"number": 3, "name": "After proof", "status": "completed",
                    "conclusion": "success", "started_at": "2026-12-01T10:00:05Z",
                    "completed_at": "2026-12-01T10:00:06Z"}]}
        if job_conclusion == "skipped":
            job["steps"] = []
        jobs.append(job)
        # The following step starts in the same API second as the focused
        # step completes, as real Actions logs frequently do.
        log = [(0, "##[group]Run actions/checkout@v4"), (0, "##[endgroup]"),
               (2, "[command]/usr/bin/git log -1 --format=%H"), (2, checkout or merge),
               (3, "##[group]Run " + command), (3, "\x1b[36;1m" + command + "\x1b[0m")]
        log.extend((3, "\x1b[36;1m" + line + "\x1b[0m") for line in extra_script)
        log.extend([(3, "shell: /usr/bin/bash -e {0}"), (3, "##[endgroup]")])
        log.extend((4, line) for line in result)
        log.extend([(5, "##[group]Run echo 'done'"), (5, "echo 'done'"),
                    (5, "shell: /usr/bin/bash -e {0}"), (5, "##[endgroup]"), (6, "done")])
        state.setdefault("job_logs", {})[str(job_id)] = "".join(
            f"2026-12-01T10:00:{second:02d}.0012345Z {line}\n" for second, line in log)

    def test_actions_closure_requires_focused_command_result(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, "focused-proof-author")
        ready = self.ready_proof("D-1", self.WORKER, head)
        state = self.state()
        # All runs report success and the exact merge. Only 90013 actually
        # proves the card's focused selectors in a successful native step.
        self.actions_job(state, "90002", merge, command="python3 -m unittest other_demo")
        self.actions_job(state, "90003", merge, command="python3 -m unittest other_demo")
        self.actions_job(state, "90003", merge, job_conclusion="skipped")
        self.actions_job(state, "90004", merge, command="python3 -m unittest test_demo || true",
                         result=("Ran 1 test in 0.001s", "FAILED (failures=1)"))
        self.actions_job(state, "90005", merge, step_conclusion="skipped")
        self.actions_job(state, "90006", merge, result=("Ran 0 tests in 0.001s", "", "OK"))
        self.actions_job(state, "90007", merge, checkout=head)
        self.actions_job(state, "90008", merge, job_attempt=1, run_attempt=2)
        self.actions_job(state, "90009", merge,
                         result=("Ran 1 test in 0.001s", "FAILED (failures=1)",
                                 "##[error]Process completed with exit code 1."))
        self.actions_job(state, "90010", merge, command="python3 -m unittest test_demo_extra")
        self.actions_job(state, "90011", merge, result=("Ran 1 test in 0.001s", "", "OK (skipped=1)"))
        self.actions_job(state, "90012", merge, command="set +e",
                         extra_script=("python3 -m unittest test_demo", "exit 0"),
                         result=("Ran 1 test in 0.001s", "FAILED (failures=1)"))
        self.actions_job(state, "90013", merge)
        self.set_state(state)
        for run_id in range(90002, 90013):
            with self.subTest(run=run_id):
                self.refused("focused Actions run needs a completed successful job and step", "task-close",
                             *self.close_args("D-1", ready, merge, run_id))
        proof = f"https://github.com/{self.REPOSITORY}/actions/runs/90013"
        before = len(self.state()["comments"][str(self.board)])
        result = self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertEqual(len(result.posted), 1)
        self.assertEqual(len(self.state()["comments"][str(self.board)]), before + 1)
        self.assertIn(f"[x] merged {merge}", self.tasks.read_text(encoding="utf-8"))
        self.assertIn(proof, self.tasks.read_text(encoding="utf-8"))

    def test_actions_evidence_for_direct_selector_formats(self):
        from otto_dev import _dev_run_evidence

        merge = self.base
        state = self.state()
        self.actions_job(state, "90014", merge, command="pytest -q tests/test_demo.py::test_demo",
                         result=("1 passed in 0.02s",))
        self.actions_job(state, "90015", merge, command="npx vitest run src/demo.test.ts",
                         result=("Test Files  1 passed (1)", "Tests  3 passed (3)"))
        self.actions_job(state, "90016", merge, command="pytest -q tests/test_demo.py::test_demo",
                         result=("1 passed, 1 skipped in 0.02s",))
        self.actions_job(state, "90017", merge,
                         command="pytest -q tests/test_demo.py::test_demo -k other",
                         result=("1 passed in 0.02s",))
        self.actions_job(state, "90018", merge, result=())
        job_id = str(state["jobs"]["90018"][0]["id"])
        state["job_logs"][job_id] = state["job_logs"][job_id].replace(
            "10:00:06.0012345Z done", "10:00:06.0012345Z Ran 1 test in 0.001s\n"
            "2026-12-01T10:00:06.0012345Z OK")
        self.set_state(state)
        before = self.snapshot()
        for run_id, proof, valid in (
            ("90014", "tests/test_demo.py::test_demo", True),
            ("90015", "src/demo.test.ts", True),
            ("90016", "tests/test_demo.py::test_demo", False),
            ("90017", "tests/test_demo.py::test_demo", False),
            ("90018", "python3 -m unittest test_demo", False),
        ):
            with self.subTest(run=run_id):
                row = SimpleNamespace(task_id="D-1", proof=proof)
                link = f"https://github.com/{self.REPOSITORY}/actions/runs/{run_id}"
                if valid:
                    self.assertEqual(_dev_run_evidence(None, None, row, self.REPOSITORY, merge, link), link)
                else:
                    with self.assertRaisesRegex(ValueError, "focused Actions run needs"):
                        _dev_run_evidence(None, None, row, self.REPOSITORY, merge, link)
                self.assertEqual(self.snapshot(), before)

    def test_receipt_quoting_a_proof_cell_that_names_failure(self):
        from otto_dev import _dev_passing_receipt

        sha = "4e9e7eec64f61a5a8fb8a1aeb2346316817079eb"
        proof = ("Every open release:17 item has a cause note; each implicated "
                 "supported-path failure linked to Plan 124")
        passing = f"Proof at {sha}: {proof} ; check exit 0; 3 passed."
        self.assertTrue(_dev_passing_receipt(passing, sha, proof))
        for failing in (f"Proof at {sha}: {proof} ; 1 failed, 2 passed.",
                        f"Proof at {sha}: {proof} ; FAILURE in check; 2 passed.",
                        f"Proof at {sha}: {proof} ; Result: failure; 2 passed."):
            with self.subTest(receipt=failing):
                self.assertFalse(_dev_passing_receipt(failing, sha, proof))

    def test_receipt_accepts_zero_failed_and_inherited_failures_compared_by_id(self):
        from otto_dev import _dev_passing_receipt

        sha = "4e9e7eec64f61a5a8fb8a1aeb2346316817079eb"
        proof = "\x60python3 -m pytest tests/test_demo.py\x60"
        cmd = "python3 -m pytest tests/test_demo.py"
        for passing in (f"PROOF {sha}: {cmd}: 45 passed, 0 failed, exit 0 (run 1)",
                        f"PROOF {sha}: {cmd}: 164 passed, 1 failed, exit 1; the 1 failure is inherited "
                        "(fails on base run 2); 0 new failures by id",
                        f"PROOF {sha}: {cmd}: 12 passed; FAILED tests/test_demo.py::test_old also fails "
                        "on base; no new failing ids"):
            with self.subTest(receipt=passing):
                self.assertTrue(_dev_passing_receipt(passing, sha, proof))
        for failing in (f"PROOF {sha}: {cmd}: 44 passed, 1 failed, exit 1",
                        f"PROOF {sha}: {cmd}: 44 passed; 1 new failure",
                        f"PROOF {sha}: {cmd}: not run; 0 new failures"):
            with self.subTest(receipt=failing):
                self.assertFalse(_dev_passing_receipt(failing, sha, proof))

    def test_receipt_parses_prose_proof_with_apostrophe(self):
        from otto_dev import _dev_passing_receipt, _dev_proof_tokens

        sha = "4e9e7eec64f61a5a8fb8a1aeb2346316817079eb"
        proof = "the pack-neutral guard passes and RS1's 12 selectors pass on the merged tree"
        tokens = _dev_proof_tokens(proof)
        self.assertIn("RS1's", tokens)
        self.assertTrue(_dev_passing_receipt(
            f"Proof at {sha}: {proof}; Focused proof succeeded: 210 passed.", sha, proof))
        self.assertFalse(_dev_passing_receipt(
            f"Proof at {sha}: focused proof succeeded: 210 passed.", sha, proof))

    def test_receipt_token_may_end_a_sentence(self):
        from otto_dev import _dev_passing_receipt, _dev_proof_tokens

        sha = "4e9e7eec64f61a5a8fb8a1aeb2346316817079eb"
        proof = "python3 -m pytest -k US-P"
        tokens = _dev_proof_tokens(proof)
        self.assertTrue(tokens)
        ending = f"Proof at {sha}: 12 passed, exit 0 for " + " ".join(tokens) + "."
        self.assertTrue(_dev_passing_receipt(ending, sha, proof))
        # A token that continues into a longer name is not the token.
        for longer in (" ".join(token + ".py" for token in tokens),
                       " ".join(token + "x" for token in tokens)):
            with self.subTest(receipt=longer):
                self.assertFalse(_dev_passing_receipt(
                    f"Proof at {sha}: 12 passed, exit 0 for {longer}", sha, proof))

    def test_receipt_needs_the_proof_cells_selectors_not_its_wrapper(self):
        from otto_dev import _dev_passing_receipt, _dev_proof_selectors

        sha = "4e9e7eec64f61a5a8fb8a1aeb2346316817079eb"
        # Plan 94's cells wrap their files in the `T` test runner.
        files = "tests/core/generation/test_engine_cli.py tests/core/generation/test_engine_recipe.py"
        proof = f"\x60T {files}\x60"
        self.assertEqual(_dev_proof_selectors(proof), files.split())
        self.assertTrue(_dev_passing_receipt(f"PROOF {sha}: {files}: 92 passed, 0 failed, exit 0", sha, proof))
        self.assertTrue(_dev_passing_receipt(f"PROOF {sha}: T {files}: 92 passed, exit 0", sha, proof))
        for failing in (f"PROOF {sha}: tests/core/generation/test_engine_cli.py: 50 passed, exit 0",
                        f"PROOF {sha[:12]}: {files}: 92 passed, exit 0",
                        f"PROOF {sha}: {files}: 91 passed, 1 failed, exit 1"):
            with self.subTest(receipt=failing):
                self.assertFalse(_dev_passing_receipt(failing, sha, proof))
        # A wrapper script and its flags need not appear; a bare test filename may
        # be the end of the printed path, but not a node inside it or a longer name.
        proof = "\x60bash scripts/worker-env/agent-pytest.sh -q test_spec.py test_time.py::test_seed -k US_P\x60"
        self.assertEqual(_dev_proof_selectors(proof), ["test_spec.py", "test_time.py::test_seed", "US_P"])
        named = "tests/packs/h3_av/test_spec.py tests/packs/h3_av/test_time.py::test_seed[a] -k US_P"
        self.assertTrue(_dev_passing_receipt(f"PROOF {sha}: {named}: 145 passing, 0 failed IDs", sha, proof))
        for missing in (named.replace("-k US_P", ""),
                        named.replace("test_spec.py", "test_spec.py::test_one"),
                        named.replace("test_spec.py", "old_test_spec.py")):
            with self.subTest(receipt=missing):
                self.assertFalse(_dev_passing_receipt(f"PROOF {sha}: {missing}: 12 passed", sha, proof))
        # A command with no selector, and a prose cell, still need every word.
        self.assertEqual(_dev_proof_selectors("\x60bash scripts/check.sh\x60"), ["bash", "scripts/check.sh"])
        self.assertFalse(_dev_passing_receipt(f"PROOF {sha}: scripts/check.sh: exit 0", sha,
                                              "\x60bash scripts/check.sh\x60"))

    def test_ready_proof_fields_read_hand_posted_layouts(self):
        from otto_dev import _DEV_READY_PROOF, _dev_ready_fields

        sha = "4e9e7eec64f61a5a8fb8a1aeb2346316817079eb"
        canonical = f"READY-PROOF banodoco/astrid-agent task/94/94-D {sha} run 9: 3 passed claims left: none"
        match = _DEV_READY_PROOF.search(canonical)
        self.assertEqual(_dev_ready_fields(canonical), (*match.group(0, 1, 2, 3, 4, 5), None))
        # The task ID before the repository; tests and claims on later lines (#2694/7446772492).
        later = (f"READY-PROOF 94-C banodoco/astrid-agent task/94/94-C {sha}\n\nReview correction.\n\n"
                 "Proof: tests/test_offer.py\nFocused run 47576979182: 114 passed.\n"
                 "Claims left: Windows 11 desktop qualification remains.\n\nSigned: author")
        fields = _dev_ready_fields(later)
        self.assertEqual(fields[1:4], ("banodoco/astrid-agent", "task/94/94-C", sha))
        self.assertEqual(fields[5:], ("Windows 11 desktop qualification remains.", "94-C"))
        self.assertIn("Focused run 47576979182: 114 passed", fields[4])
        # A dash before the tests, then a list of ids before the claims (#2821/7445616351).
        dash = (f"READY-PROOF banodoco/astrid-agent task/66/CC-2.2 {sha} — CC-2.2. run 4: 12 passed:\n"
                "- tests/test_spec.py::test_a — 1/1.\n\nAdjacent edits: none.\nclaims left: none")
        self.assertEqual(_dev_ready_fields(dash)[2:6], (
            "task/66/CC-2.2", sha,
            "CC-2.2. run 4: 12 passed: - tests/test_spec.py::test_a — 1/1. Adjacent edits: none", "none"))
        for incomplete in (f"READY-PROOF banodoco/astrid-agent task/94/94-C {sha} 3 passed",
                           f"READY-PROOF banodoco/astrid-agent task/94/94-C {sha}\nclaims left: none",
                           f"READY-PROOF banodoco/astrid-agent task/94/94-C {sha} 3 passed claims left: ",
                           f"READY-PROOF banodoco/astrid-agent task/94/94-C {sha[:12]} 3 passed claims left: none",
                           f"READY-PROOF task/94/94-C {sha} 3 passed claims left: none"):
            with self.subTest(body=incomplete):
                self.assertIsNone(_dev_ready_fields(incomplete))

    def test_evidence_header_ignores_extra_fields_and_takes_the_board_run(self):
        from otto.boards import parse_message
        from otto_dev import _dev_evidence_text

        posted = ("from: author\nfrom_session: author\nto: manager\ntype: READY-PROOF\n"
                  "task: CC-8.1\nreply_to: 7444756959\n\nREADY-PROOF body\n\nSigned: author")
        message = parse_message(_dev_evidence_text(posted, "release-17-plan-68"),
                                extra_types=self.workspace.config.board_type_extensions)
        self.assertEqual((message.run, message.from_session, message.to_session, message.reply_to),
                         ("release-17-plan-68", "author", "manager", "7444756959"))
        self.assertEqual(message.body, "READY-PROOF body\n\nSigned: author")
        # A stated run is kept, so another run's post is still another run's.
        other = "run: release-16\nmessage_id: m\n" + posted
        self.assertEqual(parse_message(_dev_evidence_text(other, "release-17-plan-68"),
                         extra_types=self.workspace.config.board_type_extensions).run, "release-16")
        # Not a header: unchanged, so the strict parser still reports it.
        for text in ("READY-PROOF a/b c d\n\nclaims left: none", "from: a\nREADY-PROOF x\n\nbody"):
            with self.subTest(text=text):
                self.assertEqual(_dev_evidence_text(text, "run"), text)

    def test_close_reads_a_hand_posted_ready_proof(self):
        # A ChatGPT worker posts READY-PROOF by hand "with the task ID"
        # (worker/chatgpt-task.md step 3). A header line the canonical format
        # lacks and a READY-PROOF whose tests and claims follow on later lines
        # close the card, and the dependent card reads the same evidence.
        self.define(two_tasks=True)
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)

        def posted(*, run="", task="D-1", claims="Claims left: none"):
            return self.append_receipt(
                f"{run}from: worker\nfrom_session: {self.WORKER}\nto: {self.MANAGER}\n"
                f"type: READY-PROOF\ntask: {task}\nreply_to: 1\n\n"
                f"READY-PROOF {task} {self.REPOSITORY} task/{self.plan}/D-1 {head}\n\n"
                f"Proof: python3 -m unittest test_demo, run 9: 1 passed.\n{claims}\n\nSigned: worker")

        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        for diagnostic, ready in (
                ("READY-PROOF belongs to a different run", posted(run="run: another\nmessage_id: m\n")),
                ("READY-PROOF names a different task", posted(task="D-2")),
                ("READY-PROOF needs repository", posted(claims="Signed off"))):
            self.refused(diagnostic, "task-close", *self.close_args("D-1", ready, merge, proof))
        ready = posted()
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertIn(f"[x] merged {merge}; READY-PROOF {ready}; proof {proof}; claims left: none |",
                      self.tasks.read_text(encoding="utf-8"))
        self.accepted("task-claim", self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")

    def distinct_merge_candidate(self):
        # The worker commit is genuinely contained in a merge whose tree has
        # additional manager changes; the merge is itself on the plan branch.
        head, _ = self.candidate(self.base, self.WORKER, self.WORKER)
        file = self.root / "wf3-demo.py"
        file.write_text(file.read_text(encoding="utf-8") + "# merge resolution\n",
                        encoding="utf-8")
        self.git("add", "wf3-demo.py")
        tree = self.git("write-tree")
        self.git("reset", "-q", "HEAD", "--", "wf3-demo.py")
        merge = self.git("commit-tree", tree, "-p", self.base, "-p", head,
                         "-m", "manager join with additional changes")
        tip = self.git("commit-tree", tree, "-p", merge, "-m", "later plan commit")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", tip)
        self.assertNotEqual(self.git("rev-parse", f"{head}^{{tree}}"),
                            self.git("rev-parse", f"{merge}^{{tree}}"))
        self.assertEqual(self.git("rev-parse", f"{merge}^2"), head)
        self.assertEqual(self.git("rev-parse", f"{tip}^"), merge)
        self.git("merge-base", "--is-ancestor", head, merge)
        self.git("merge-base", "--is-ancestor", merge, tip)
        return head, merge

    def closure_review_receipt(self, head, identity):
        document = self.message("ACCEPT", self.REVIEWER, "reviewer",
                                f"ACCEPT — exact reviewed head {head}.", identity)
        return self.append_receipt(document)

    def test_close_keeps_a_retained_task_branch(self):
        # No session deletes branches, so a task branch may be kept at close.
        self.define(two_tasks=True)
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        args = list(self.close_args("D-1", ready, merge, proof))
        retained_args = ["--branch-retained" if a == "--branch-deleted" else a for a in args]
        task_ref = f"refs/remotes/origin/task/{self.plan}/D-1"
        self.refused("confirm --branch-deleted or --branch-retained", "task-close",
                     *(args + ["--branch-retained"]))
        self.refused("retained task branch is not in fetched refs", "task-close", *retained_args)
        unmerged = self.git("commit-tree", self.git("rev-parse", f"{head}^{{tree}}"), "-p", head,
                            "-m", "work the merge lacks")
        self.git("update-ref", task_ref, unmerged)
        self.refused("retained task branch has commits the merge lacks", "task-close", *retained_args)
        self.git("update-ref", task_ref, head)
        self.accepted("task-close", *retained_args)
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"branch retained at {head}, worktree removed", closed)
        self.assertIn(f"[x] merged {merge}", self.tasks.read_text(encoding="utf-8"))
        # The retained closure satisfies a dependent card's claim.
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                             "--holder", "worker-2", dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())

    def set_progress(self, card_cell, progress):
        text = self.tasks.read_text(encoding="utf-8")
        old = "| python3 -m unittest test_demo | [ ] |"
        self.assertIn(old, text)
        self.tasks.write_text(text.replace(old, f"| python3 -m unittest test_demo | {progress} |", 1),
                              encoding="utf-8")

    def test_claim_accepts_an_open_card_with_a_note(self):
        self.define(two_tasks=True)
        self.claim()
        note = "[ ] unblocked by #2941; validate original publication evidence"
        self.set_progress("D-1", note)
        self.reserve("D-1", self.WORKER)
        self.assertIn(f"{note}; holder: {self.WORKER}", self.tasks.read_text(encoding="utf-8"))

    def test_claim_still_refuses_an_open_cell_that_records_a_merge(self):
        self.define(two_tasks=True)
        self.claim()
        self.set_progress("D-1", "[ ] merged " + "a" * 40 + " by hand")
        self.refused("not an unclaimed cell", "task-claim", self.plan, "D-1",
                     "--session", self.MANAGER, "--holder", self.WORKER)

    def test_close_accepts_a_merged_card_that_was_never_claimed(self):
        self.define(two_tasks=True)
        self.claim()
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertIn(f"[x] merged {merge}; READY-PROOF {ready}",
                      self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"READY-PROOF {ready}", closed)

    def test_close_accepts_the_author_branch_the_card_names(self):
        # A card told to continue an existing author branch closes on that branch.
        self.define()
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace(
            "| D-1 Build demo | N | — | demo.py |",
            f"| D-1 Build demo | N | — | demo.py; continue the `task/{self.plan}/demo-author` branch |"),
            encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)

        def ready_on(branch, key):
            self.message("READY-PROOF", self.WORKER, "worker",
                f"READY-PROOF {self.REPOSITORY} {branch} {head} "
                "python3 -m unittest test_demo: 1 passed; run 9 claims left: none", key)
            return self.document

        self.refused("names a different card", "submit", "ready-proof",
                     ready_on(f"task/{self.plan}/unnamed", "ready-unnamed"), "--plan", self.plan,
                     "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        self.accepted("submit", "ready-proof",
                      ready_on(f"task/{self.plan}/demo-author", "ready-named"), "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        ready = self.state()["comments"][str(self.board)][-1]["html_url"]
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertIn(f"[x] merged {merge}", self.tasks.read_text(encoding="utf-8"))

    def test_task_ready_lists_ready_held_and_waiting_cards(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        before = self.snapshot()
        args = SimpleNamespace(plan=self.plan)
        self.assertEqual(_dev_task_ready_lines(self.workspace, args),
                         ["READY D-1", "WAITING D-2 on D-1", "1 ready, 0 held, 1 waiting, 0 to check"])
        self.reserve("D-1", self.WORKER)
        before = self.snapshot()
        self.assertEqual(_dev_task_ready_lines(self.workspace, args),
                         [f"HELD D-1 by {self.WORKER}", "WAITING D-2 on D-1",
                          "0 ready, 1 held, 1 waiting, 0 to check"])
        self.assertEqual(self.snapshot(), before)

    def test_task_ready_reads_card_ids_out_of_prose_depends_cells(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        args = SimpleNamespace(plan=self.plan)
        original = self.tasks.read_text(encoding="utf-8")

        def depends(d1, d2="D-1"):
            text = original.replace("| D-1 Build demo | N | — |", f"| D-1 Build demo | N | {d1} |")
            self.tasks.write_text(text.replace("| D-2 Finish demo | N | D-1 |",
                                               f"| D-2 Finish demo | N | {d2} |"), encoding="utf-8")
            return _dev_task_ready_lines(self.workspace, args)

        # Prose alone: READY with a note to check by hand, and claimable.
        lines = depends("the owner's go")
        self.assertEqual(lines[0], "READY D-1 (check by hand: the owner's go)")
        claim = (self.plan, "D-1", "--session", self.MANAGER, "--holder", "worker-1")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("expected exactly one card", result.render())
        self.assertNotIn("unmerged dependencies", result.render())
        # A real card id inside prose (possessive, joined by "/") still blocks.
        lines = depends("None", "D-1's multi-step check, the owner's go")
        self.assertEqual(lines[:2], ["READY D-1", "WAITING D-2 on D-1"])
        self.assertEqual(depends("None", "D-1/D-9 joined; consume it")[1], "WAITING D-2 on D-1")
        # "None; ..." is no dependency at all, with no note.
        self.assertEqual(depends("None; independent follow-up, not a prerequisite")[0], "READY D-1")
        self.assertEqual(depends("none.")[0], "READY D-1")
        self.assertEqual(depends("None")[0], "READY D-1")
        self.tasks.write_text(original, encoding="utf-8")

    def test_task_ready_shows_unclosed_cross_plan_card_as_waiting(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        other = self.projects / "99-other"
        other.mkdir()
        (other / "plan.md").write_text("# Plan 99\n", encoding="utf-8")
        other_tasks = other / "tasks.md"
        other_tasks.write_text(TASKS.replace("| D-1 Build demo | N | — |", "| CC-5 Build demo | N | — |"),
                               encoding="utf-8")
        original = self.tasks.read_text(encoding="utf-8")
        args = SimpleNamespace(plan=self.plan)
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | Plan 99 CC-5 |"), encoding="utf-8")
        self.assertEqual(_dev_task_ready_lines(self.workspace, args)[1], "WAITING D-2 on Plan 99 CC-5")
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | Plan 99 CC-6 |"), encoding="utf-8")
        self.assertTrue(_dev_task_ready_lines(self.workspace, args)[1].startswith("CHECK D-2:"))
        self.tasks.write_text(original, encoding="utf-8")

    def test_candidate_review_requires_matching_merged_tree(self):
        self.define(two_tasks=True)
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.distinct_merge_candidate()
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        candidate_review = self.closure_review_receipt(head, "candidate-review-different-tree")
        args = list(self.close_args("D-1", ready, merge, proof))
        args[args.index("--review") + 1] = candidate_review
        self.refused("reviewed tree differs from merged tree", "task-close", *args)
        # Exact review evidence cannot be a substring of a different SHA.
        embedded = self.closure_review_receipt("a" + merge, "not-exact-reviewed-head")
        args[args.index("--review") + 1] = embedded
        self.refused("review evidence must be ACCEPT", "task-close", *args)
        # Review of the actual merged tree is sufficient, but it does not
        # substitute for the separately required focused merged-head proof.
        merged_review = self.closure_review_receipt(merge, "actual-merge-review")
        args[args.index("--review") + 1] = merged_review
        wrong_proof = self.append_receipt(
            f"PROOF {head}: python3 -m unittest test_demo: 1 passed, exit 0")
        args[args.index("--run") + 1] = wrong_proof
        self.refused("exact merged SHA", "task-close", *args)
        args[args.index("--run") + 1] = proof
        result = self.accepted("task-close", *args)
        self.assertEqual(len(result.posted), 1)
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"review {merged_review}, tree matches,", closed)
        self.assertIn(f"closed: proof {proof}", closed)
        self.assertIn(f"[x] merged {merge}", self.tasks.read_text(encoding="utf-8"))

        # A reviewed candidate with a different commit identity but an
        # identical tree remains a valid review of the merge.
        self.reserve("D-2", "worker-2")
        second_head, second_merge = self.candidate(merge, "worker-2", "worker-2")
        self.assertNotEqual(second_head, second_merge)
        self.assertEqual(self.git("rev-parse", f"{second_head}^{{tree}}"),
                         self.git("rev-parse", f"{second_merge}^{{tree}}"))
        second_ready = self.ready_proof("D-2", "worker-2", second_head)
        second_proof = self.append_receipt(
            f"PROOF {second_merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        second_review = self.closure_review_receipt(second_head, "candidate-review-equal-tree")
        args = list(self.close_args("D-2", second_ready, second_merge, second_proof))
        args[args.index("--review") + 1] = second_review
        result = self.accepted("task-close", *args)
        self.assertEqual(len(result.posted), 1)
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"review {second_review}, tree matches,", closed)
        self.assertIn(f"closed: proof {second_proof}", closed)
        self.assertIn(f"[x] merged {second_merge}", self.tasks.read_text(encoding="utf-8"))

    def test_review_not_needed_preserves_exact_merged_proof(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.distinct_merge_candidate()
        ready = self.ready_proof("D-1", self.WORKER, head)
        wrong_proof = self.append_receipt(
            f"PROOF {head}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.refused("exact merged SHA", "task-close",
                     *self.close_args("D-1", ready, merge, wrong_proof))
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        result = self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertEqual(len(result.posted), 1)
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn("review not needed: route N, tree matches,", closed)
        self.assertIn(f"closed: proof {proof}", closed)
        self.assertIn(f"[x] merged {merge}", self.tasks.read_text(encoding="utf-8"))
    def test_carried_row_keeps_its_move_marker_through_claim_and_close(self):
        self.define(two_tasks=True)
        self.claim()
        marker = "Release 17 (owner, 2 Dec 2026; continue fresh)"
        original = self.tasks.read_text(encoding="utf-8")
        carried = original.replace("test_demo | [ ] |", f"test_demo | {marker} — [ ] not started |", 1)
        self.assertNotEqual(carried, original)
        self.tasks.write_text(carried, encoding="utf-8")
        # Other recorded state is still refused.
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | {marker} — [ ] not started; [x] other |", 1), encoding="utf-8")
        self.refused("not an unclaimed cell", "task-claim", self.plan, "D-1",
                     "--session", self.MANAGER, "--holder", self.WORKER)
        self.tasks.write_text(carried, encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        self.assertIn(f"| {marker} — [ ] not started; holder: {self.WORKER} |",
                      self.tasks.read_text(encoding="utf-8"))
        head, merge = self.distinct_merge_candidate()
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertIn(f"| [x] {marker} — merged {merge}; READY-PROOF {ready}; proof {proof}; claims left: none |",
                      self.tasks.read_text(encoding="utf-8"))
        # The closed carried row satisfies a dependency through the full merge check.
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                             "--holder", "worker-2", dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())

    def test_carried_row_with_a_partial_work_note_can_be_claimed(self):
        self.define(two_tasks=True)
        self.claim()
        marker = "Release 17 (owner, 2 Dec 2026; continue fresh)"
        note = f"{marker} — partial trace; [run #1](https://example.invalid/1): 5 pass/2 inherited"
        original = self.tasks.read_text(encoding="utf-8")
        claim = (self.plan, "D-1", "--session", self.MANAGER, "--holder", self.WORKER)
        # A note that records a tick or a holder is still not an unclaimed cell.
        for bad in (f"{note}; [x] done", f"{note}; holder: someone"):
            self.tasks.write_text(original.replace("test_demo | [ ] |", f"test_demo | {bad} |", 1), encoding="utf-8")
            self.refused("not an unclaimed cell" if "[x]" in bad else "already held", "task-claim", *claim)
        self.tasks.write_text(original.replace("test_demo | [ ] |", f"test_demo | {note} |", 1), encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        self.assertIn(f"| {note}; holder: {self.WORKER} |", self.tasks.read_text(encoding="utf-8"))

    def test_plan_prefix_carries_over_a_listed_card(self):
        self.define(two_tasks=True)
        plan_text = (self.folder / "plan.md").read_text(encoding="utf-8")
        (self.folder / "plan.md").write_text(plan_text.replace("**Status:** queued", "**Status:** active"),
                                               encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        other = self.projects / "99-other"
        other.mkdir()
        (other / "plan.md").write_text("# Plan 99\n", encoding="utf-8")
        other_tasks = other / "tasks.md"
        both = TASKS.replace("| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |",
                             "| CC-5 Build demo | N | — | demo.py | python3 -m unittest test_demo | [x] |\n"
                             "| CC-6 More demo | N | — | demo.py | python3 -m unittest test_demo | [x] |")
        other_tasks.write_text(both, encoding="utf-8")
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | Plan 99 CC-5, CC-6 |"), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("expected exactly one card", result.render())
        self.assertNotIn("Plan 99", result.render())
        # The carried card must be closed in that plan.
        other_tasks.write_text(both.replace("| CC-6 More demo | N | — | demo.py | python3 -m unittest test_demo | [x] |",
                                            "| CC-6 More demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |"),
                               encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertIn("Plan 99 CC-6", result.render())
        # After the ; the prefix no longer applies: D-1 is this plan's open card.
        other_tasks.write_text(both, encoding="utf-8")
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | Plan 99 CC-5; D-1 |"), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertIn("D-1", result.render())
        self.tasks.write_text(original, encoding="utf-8")

    def test_open_note_and_card_of_one_other_plan(self):
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        other = self.projects / "995-other"
        other.mkdir()
        (other / "plan.md").write_text("# Plan 995\n", encoding="utf-8")
        closed = TASKS.replace("| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |",
                               "| ZQ-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [x] |")
        (other / "tasks.md").write_text(closed, encoding="utf-8")
        original = self.tasks.read_text(encoding="utf-8")
        # A bare ID only Plan 995 has resolves there, and must be closed there.
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | ZQ-1 |"), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("ZQ-1", result.render())
        (other / "tasks.md").write_text(closed.replace("test_demo | [x] |", "test_demo | [ ] |", 1),
                                        encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertIn("Plan 995 ZQ-1", result.render())
        # A second plan with the same ID makes it ambiguous again.
        (other / "tasks.md").write_text(closed, encoding="utf-8")
        twin = self.projects / "994-twin"
        twin.mkdir()
        (twin / "plan.md").write_text("# Plan 994\n", encoding="utf-8")
        (twin / "tasks.md").write_text(closed, encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertIn("expected exactly one card 'ZQ-1'", result.render())
        # An open row with a note on earlier partial work is claimable and keeps the note.
        note = "[ ] — repair closed: [Agent 6a4ff66c](https://example.com); full card open"
        self.tasks.write_text(original.replace("test_demo | [ ] |", f"test_demo | {note} |", 1),
                              encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        self.assertIn(f"| {note}; holder: {self.WORKER} |", self.tasks.read_text(encoding="utf-8"))

    def test_legacy_over_limit_review_and_blocking_finding(self):
        import otto_dev
        # A review budget may be stated in Scope rather than the task cell.
        row = SimpleNamespace(task_id="RS1", outcome="RS1 Review stop",
                              scope="Read-only. At most 1 round.")
        self.assertEqual(otto_dev._dev_maximum(row), 1)
        self.define(two_tasks=True)
        self.claim()
        original = self.tasks.read_text(encoding="utf-8")
        legacy = ("| R Review rounds | S | all other tasks | Read-only. At most 1 round. | "
                  "Inspect candidate and focused proof | [x] rounds used: 3 of 1, over limit, closed "
                  "before the 1 Dec 2026 rule; closed on rows R.1–R.2 (merged elsewhere); "
                  "verdict: HOLD https://example.com |\n"
                  "| R.3 Fix after review | S | R | demo.py | python3 -m unittest test_demo | [ ] blocking |\n")
        findings = ("\n## R findings\n\n"
                    "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
                    "| --- | --- | --- | --- | --- | --- |\n"
                    "| R.1 First finding | S | R | demo.py | python3 -m unittest test_demo | [x] abc1234 |\n"
                    "| R.2 Second finding | S | R | demo.py | python3 -m unittest test_demo | {} |\n")
        text = re.sub(r"(?m)^\| R Review rounds .*\n", lambda _: legacy, original)
        self.assertNotEqual(text, original)
        claim = (self.plan, "R.3", "--session", self.MANAGER, "--holder", self.WORKER)
        # Its finding rows, in their own table, must all be closed.
        self.tasks.write_text(text + findings.format("[ ] blocking"), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertIn("closed on open rows R.2", result.render())
        self.tasks.write_text(text + findings.format("[x] def5678"), encoding="utf-8")
        self.reserve("R.3", self.WORKER)
        self.assertIn(f"| [ ] blocking; holder: {self.WORKER} |", self.tasks.read_text(encoding="utf-8"))

    def test_whole_plan_dependencies_and_bracketed_notes(self):
        self.define(two_tasks=True)
        plan_text = (self.folder / "plan.md").read_text(encoding="utf-8")
        (self.folder / "plan.md").write_text(plan_text.replace("**Status:** queued", "**Status:** active"),
                                               encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        for number, status in (("997", "done"), ("998", "done"), ("996", "active")):
            folder = self.projects / f"{number}-other"
            folder.mkdir()
            (folder / "plan.md").write_text(f"# Plan {number}\n\n**Status:** {status}\n", encoding="utf-8")
            (folder / "tasks.md").write_text(TASKS, encoding="utf-8")
        original = self.tasks.read_text(encoding="utf-8")
        for depends in ("Plans 997, 998", "Plans 997 and 998"):
            self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                                   f"| D-2 Finish demo | N | {depends} |"), encoding="utf-8")
            result = self.invoke("task-claim", *claim, dry_run=True)
            self.assertNotIn("expected exactly one card", result.render(), depends)
            self.assertNotIn("plan dependency", result.render(), depends)
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | Plans 997, 996 |"), encoding="utf-8")
        self.refused("plan dependency Plan 996 is not done", "task-claim", *claim)
        # A bracketed note is not a card; the card before it is still checked.
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | D-1 (same unit) |"), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("'(same'", result.render())
        self.assertIn("D-1", result.render())
        self.tasks.write_text(original, encoding="utf-8")

    def test_prose_prerequisites_are_not_read_as_cards(self):
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        original = self.tasks.read_text(encoding="utf-8")
        prose = original.replace("| D-2 Finish demo | N | D-1 |",
                                 "| D-2 Finish demo | N | owner's go; a machine with `npm install` |")
        self.assertNotEqual(prose, original)
        self.tasks.write_text(prose, encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("expected exactly one card", result.render())
        self.assertNotIn("unmerged dependencies", result.render())
        # A real card beside prose is still checked, and a lone unknown ID is refused.
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | owner's go; D-1 |"), encoding="utf-8")
        self.assertIn("D-1", self.invoke("task-claim", *claim, dry_run=True).render())
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | D-9 |"), encoding="utf-8")
        self.refused("expected exactly one card 'D-9'", "task-claim", *claim)
        self.tasks.write_text(original, encoding="utf-8")

    def test_dependencies_require_recorded_closure_on_plan_branch(self):
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        original = self.tasks.read_text(encoding="utf-8")
        bare = original.replace("test_demo | [ ] |", "test_demo | [x] |", 1)
        self.assertNotEqual(bare, original)
        self.tasks.write_text(bare, encoding="utf-8")
        self.refused("record the exact merge", "task-claim", *claim)
        self.tasks.write_text(original, encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        original = self.tasks.read_text(encoding="utf-8")
        purported = original.replace(
            f"[ ] holder: {self.WORKER}",
            f"[x] merged {merge}; READY-PROOF {ready}; proof {proof}; claims left: none", 1)
        self.assertNotEqual(purported, original)
        self.tasks.write_text(purported, encoding="utf-8")
        self.refused("missing or ambiguous MERGED closure", "task-claim", *claim)
        self.tasks.write_text(original, encoding="utf-8")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        original = self.tasks.read_text(encoding="utf-8")
        # A valid closure record cannot authorize a merge on another branch.
        unrelated = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                             "-p", self.base, "-m", "unrelated plan branch commit")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", unrelated)
        self.refused("dependency merge is not on the recorded plan branch", "task-claim", *claim)
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", merge)
        self.tasks.write_text(original.replace(f"proof {proof}", f"proof {ready}", 1),
                              encoding="utf-8")
        self.refused("MERGED closed line does not match", "task-claim", *claim)
        self.tasks.write_text(original, encoding="utf-8")
        result = self.accepted("task-claim", *claim)
        self.assertEqual(len(result.posted), 1)
        self.assertIn("[ ] holder: worker-2", self.tasks.read_text(encoding="utf-8"))

    def test_active_plan_claim_accepts_owner_named_in_prose(self):
        self.define()
        plan = self.folder / "plan.md"
        text = plan.read_text(encoding="utf-8").replace("**Status:** queued", "**Status:** active")
        text = re.sub(r"(?m)^\*\*Owner:\*\*.*$", "**Owner:** the lane manager, session "
                      f"[`{self.MANAGER}`](https://example.com/session)", text)
        plan.write_text(text, encoding="utf-8")
        claim = (self.plan, "--session", self.LEAD, "--manager", self.MANAGER)
        result = self.invoke("plan-claim", *claim, dry_run=True)
        self.assertNotIn("different recorded accountable session", result.render())
        for other in (f"{self.MANAGER}-2", f"x-{self.MANAGER}", "someone-else"):
            plan.write_text(text.replace(f"`{self.MANAGER}`", f"`{other}`"), encoding="utf-8")
            self.refused("different recorded accountable session", "plan-claim", *claim)
        plan.write_text(text, encoding="utf-8")
        result = self.accepted("plan-claim", *claim)
        self.assertIn("**Owner:** " + self.MANAGER + "\n", plan.read_text(encoding="utf-8"))

    def test_legacy_closed_dependency_must_be_on_the_plan_branch(self):
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        original = self.tasks.read_text(encoding="utf-8")
        # A commit on the recorded plan branch: the legacy row counts as merged.
        _, on_branch = self.candidate(self.base, self.WORKER, self.WORKER)
        legacy = original.replace("test_demo | [ ] |", f"test_demo | [x] {on_branch[:8]} |", 1)
        self.assertNotEqual(legacy, original)
        self.tasks.write_text(legacy, encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())
        # A commit that is not on the plan branch, or no commit at all, is refused.
        stray = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                         "-p", self.base, "-m", "not on the plan branch")
        self.tasks.write_text(original.replace("test_demo | [ ] |", f"test_demo | [x] {stray[:8]} |", 1),
                              encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        self.tasks.write_text(original.replace("test_demo | [ ] |", "test_demo | [x] 0badc0de |", 1),
                              encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        # A repository label narrows the lookup: Dev is this workspace, Agent is not recorded here.
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] Dev {on_branch[:8]}; merged-tree proof |", 1), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] Agent {on_branch[:8]} |", 1), encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        # Older wordings: the commit may follow prose, a backtick or a run number.
        for progress in (f"[x] astrid-dev plan-31 {on_branch[:8]}: 20 focused tests passed",
                         f"[x] run 47409139509; Dev merge `{on_branch[:10]}`"):
            self.tasks.write_text(original.replace("test_demo | [ ] |", f"test_demo | {progress} |", 1),
                                  encoding="utf-8")
            result = self.invoke("task-claim", *claim, dry_run=True)
            self.assertNotIn("unmerged dependencies", result.render(), progress)
        # A board-authorized legacy close in the bare "[x] merged <sha>" form counts
        # when that commit is on the plan branch, and is refused when it is not.
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] merged {on_branch} |", 1), encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] merged {stray} |", 1), encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        # A row carried from an earlier release counts when its commit is on this
        # plan's branch in that release, but not on another plan's.
        other_plan = f"release/16/plan-{int(self.plan) + 1}"
        self.git("update-ref", f"refs/remotes/origin/{other_plan}", stray)
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] #700 `{stray[:9]}` (plan-93 only) |", 1), encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        self.git("update-ref", f"refs/remotes/origin/release/16/plan-{int(self.plan)}", stray)
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())
        self.git("update-ref", "-d", f"refs/remotes/origin/release/16/plan-{int(self.plan)}")
        self.git("update-ref", "-d", f"refs/remotes/origin/{other_plan}")
        # An earlier release's main counts, up to three releases back; no further.
        # A comment id or digits inside a URL are never read as a commit.
        url = "([board proof](https://github.com/banodoco/astrid-dev/issues/2086#issuecomment-7247124701))"
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] 28 Nov: #699 landed at `{stray[:9]}` {url} |", 1),
            encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        self.git("update-ref", "refs/remotes/origin/release/13/main", stray)
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        self.git("update-ref", "-d", "refs/remotes/origin/release/13/main")
        self.git("update-ref", "refs/remotes/origin/release/16/main", stray)
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())
        self.git("update-ref", "-d", "refs/remotes/origin/release/16/main")
        from otto_dev import _dev_legacy_candidates
        self.assertEqual(_dev_legacy_candidates(f"landed at `{stray[:9]}` {url}; comment 7247124701")
                         , [("", stray[:9])])
        # A commit on the repository's own main counts as merged (astrid-dev plan work
        # merges straight into main); one that is on no branch stays refused.
        self.tasks.write_text(original.replace(
            "test_demo | [ ] |", f"test_demo | [x] {stray[:8]} |", 1), encoding="utf-8")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        self.git("update-ref", "refs/remotes/origin/main", stray)
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertNotIn("unmerged dependencies", result.render())
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        # A tick naming no commit still needs the recorded merge.
        self.tasks.write_text(original.replace("test_demo | [ ] |", "test_demo | [x] done |", 1), encoding="utf-8")
        self.refused("record the exact merge", "task-claim", *claim)
        self.tasks.write_text(original, encoding="utf-8")

    def test_cross_plan_dependencies_require_closed_card_without_local_board_proof(self):
        self.define(two_tasks=True)
        plan_text = (self.folder / "plan.md").read_text(encoding="utf-8")
        (self.folder / "plan.md").write_text(plan_text.replace("**Status:** queued", "**Status:** active"),
                                               encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        other = self.projects / "99-other"
        other.mkdir()
        (other / "plan.md").write_text("# Plan 99\n", encoding="utf-8")
        other_tasks = other / "tasks.md"
        other_tasks.write_text(TASKS.replace("| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |",
                                            "| CC-5 Build demo | N | — | demo.py | python3 -m unittest test_demo | [x] |"),
                              encoding="utf-8")
        original = self.tasks.read_text(encoding="utf-8")
        cross = original.replace("| D-2 Finish demo | N | D-1 |", "| D-2 Finish demo | N | Plan 99 CC-5 |")
        self.tasks.write_text(cross, encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertFalse(result.ok, result.render())
        self.assertNotIn("Plan 99 CC-5", result.render())
        # The closed cross-plan card passes; the claim stops later, on the fixture board.
        self.assertNotIn("expected exactly one card", result.render())
        self.assertNotIn("unmerged dependencies", result.render())

        other_tasks.write_text(other_tasks.read_text(encoding="utf-8").replace("| [x] |", "| [ ] |", 1),
                               encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertFalse(result.ok, result.render())
        self.assertIn("Plan 99 CC-5", result.render())
        other_tasks.write_text(TASKS.replace("| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |",
                                             "| CC-6 Build demo | N | — | demo.py | python3 -m unittest test_demo | [x] |"),
                               encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertFalse(result.ok, result.render())
        self.assertIn("Plan 99 CC-5", result.render())

        # Same-plan dependencies still require the existing recorded merge proof.
        self.tasks.write_text(original, encoding="utf-8")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertFalse(result.ok, result.render())
        self.assertIn("D-1", result.render())

    def test_external_otto_release_dependency_uses_recorded_source(self):
        self.define(two_tasks=True)
        self.claim()
        original = self.tasks.read_text(encoding="utf-8")
        original = original.replace("D-1", "WF-1").replace("D-2", "WF-2")
        clause = "WF-1, WF-2, an Otto release"
        original = original.replace("| R Review rounds",
            f"| WF-4 Pin Otto | N | {clause} | demo.py | python3 -m unittest test_demo | [ ] |\n"
            "| R Review rounds")
        self.tasks.write_text(original, encoding="utf-8")
        claim = (self.plan, "WF-4", "--session", self.MANAGER, "--holder", "worker-4")

        # Close actual local cards with the normal closure path, not ticks or
        # synthesized external cards. The external clause still has to pass.
        parent = self.base
        for card, worker in (("WF-1", self.WORKER), ("WF-2", "worker-2")):
            self.reserve(card, worker)
            head, merge = self.candidate(parent, worker, worker)
            ready = self.ready_proof(card, worker, head)
            proof = self.append_receipt(
                f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
            self.accepted("task-close", *self.close_args(card, ready, merge, proof))
            parent = merge
        closed = self.tasks.read_text(encoding="utf-8")
        before_inputs = self.inputs.read_text(encoding="utf-8")

        self.refused("external dependency 'an Otto release': expected one recorded Otto release",
                     "task-claim", *claim)
        # Match the existing Plan 117 Owner decisions record: a released tag
        # and a recorded abbreviated source revision, separate from the Dev pin.
        decision = "- Otto \x60v0.3.0\x60 (\x602c444949\x60) carries WF-1, WF-2 and RS1."
        recorded = before_inputs.replace("## Owner decisions\n\nNone.",
                                         "## Owner decisions\n\n" + decision)
        self.assertNotEqual(recorded, before_inputs)
        self.inputs.write_text(recorded, encoding="utf-8")
        revision = "2c444949cf8a691431345c2199ca7df08ca8b65c"
        wrong = "1" * 40
        commit_path = "/commits/2c444949"
        tag_path = "/git/ref/tags/v0.3.0"
        state = self.state()
        source = state["otto_source"] = {commit_path: {"sha": revision}}

        # A recorded release name alone is not proof of a real release.
        self.set_state(state)
        self.refused("external dependency 'an Otto release'", "task-claim", *claim)
        source[tag_path] = {"ref": "refs/tags/v0.3.0",
                            "object": {"type": "commit", "sha": wrong}}
        self.set_state(state)
        self.refused("does not identify recorded source revision", "task-claim", *claim)
        source[tag_path]["object"]["sha"] = revision
        del source[commit_path]
        self.set_state(state)
        self.refused("external dependency 'an Otto release'", "task-claim", *claim)
        source[commit_path] = {"sha": wrong}
        self.set_state(state)
        self.refused("cannot resolve recorded Otto source revision", "task-claim", *claim)
        source[commit_path] = {"sha": revision}
        self.set_state(state)

        # A correct release cannot mask an unknown local ID.
        self.tasks.write_text(closed.replace(clause, "WF-1, WF-99, an Otto release"),
                              encoding="utf-8")
        self.refused("expected exactly one card 'WF-99'", "task-claim", *claim)
        self.tasks.write_text(closed, encoding="utf-8")
        # A lightweight release tag resolves correctly in dry-run.
        before = self.snapshot()
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertTrue(result.ok, result.render())
        self.assertEqual(result.changed, ())
        self.assertEqual(result.posted, ())
        self.assertEqual(self.snapshot(), before)

        # The real claim also supports an annotated tag pointing at the same
        # immutable revision; accepted() proves dry-run and idempotent retry.
        annotation = "a" * 40
        source[tag_path]["object"] = {"type": "tag", "sha": annotation}
        source[f"/git/tags/{annotation}"] = {
            "sha": annotation, "tag": "v0.3.0",
            "object": {"type": "commit", "sha": revision}}
        self.set_state(state)
        result = self.accepted("task-claim", *claim)
        self.assertEqual(len(result.posted), 1)
        self.assertEqual(self.tasks.read_text(encoding="utf-8"),
                         closed.replace("test_demo | [ ] |", "test_demo | [ ] holder: worker-4 |", 1))

    def test_review_and_declined_dependency_dispositions(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        verdict = (
            f"HOLD — exact reviewed head {merge}.\n\n"
            "### Finding 1. Fix the edge\n"
            "Outcome: Fix the edge\nRoute: N\nScope: demo.py\nDepends on: D-1\n"
            "Focused proof: python3 -m unittest test_demo\nBlocking: yes\n\n"
            "### Finding 2. Optional improvement\n"
            "Outcome: Optional improvement\nRoute: N\nScope: demo.py\nDepends on: D-1\n"
            "Focused proof: python3 -m unittest test_demo\nBlocking: no"
        )
        hold = self.message("HOLD", self.REVIEWER, "reviewer", verdict, "dependency-hold")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        with self.tasks.open("a", encoding="utf-8") as handle:
            handle.write("| D-2 After review | N | R | demo.py | python3 -m unittest test_demo | [ ] |\n"
                         "| D-3 After disposition | N | R1.2 | demo.py | python3 -m unittest test_demo | [ ] |\n")
        review_claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        decline_claim = (self.plan, "D-3", "--session", self.MANAGER, "--holder", "worker-3")
        self.refused("unmerged dependencies R", "task-claim", *review_claim)
        self.refused("unmerged dependencies R1.2", "task-claim", *decline_claim)
        original = self.tasks.read_text(encoding="utf-8")
        empty_decline = re.sub(r"(?m)^(\| R1\.2 .+ \| )\[ \]( \|)$", r"\1declined:\2", original)
        self.assertNotEqual(empty_decline, original)
        self.tasks.write_text(empty_decline, encoding="utf-8")
        self.refused("unmerged dependencies R1.2", "task-claim", *decline_claim)
        decline = empty_decline.replace("declined: |", "declined: outside agreed scope |", 1)
        self.assertNotEqual(decline, empty_decline)
        self.tasks.write_text(decline, encoding="utf-8")
        self.accepted("task-claim", *decline_claim)
        self.reserve("R1.1", "fix-worker")
        fixed, fixed_merge = self.candidate(merge, "fix-worker", "fix-worker")
        fix_ready = self.ready_proof("R1.1", "fix-worker", fixed)
        fix_proof = self.append_receipt(f"PROOF {fixed_merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("R1.1", fix_ready, fixed_merge, fix_proof))
        self.document.write_text(hold, encoding="utf-8")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.MANAGER, "--as", "manager")
        self.accepted("task-claim", *review_claim)

    def test_accept_review_dependency_uses_verdict_not_merge(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        self.message("ACCEPT", self.REVIEWER, "reviewer",
                     f"ACCEPT — exact reviewed head {merge}.", "dependency-accept")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        with self.tasks.open("a", encoding="utf-8") as handle:
            handle.write("| D-2 After review | N | R | demo.py | python3 -m unittest test_demo | [ ] |\n")
        self.reserve("D-2", "worker-2")

    def test_review_start_requires_fresh_sessions_across_rows_and_rounds(self):
        from unittest.mock import patch

        # Give the scratch plan a real review stop and a final review with
        # enough rounds to exercise both immediate and historical reuse.
        tasks = TASKS.replace("at most 1 round", "at most 3 rounds").replace(
            "rounds used: 0 of 1", "rounds used: 0 of 3").replace(
            "| R Review rounds",
            "| RS1 Review stop (at most 1 round) | S | D-1 | read-only | "
            "Inspect candidate and focused proof | rounds used: 0 of 1 |\n"
            "| R Review rounds")
        inputs = INPUTS.replace(
            "R at most 1 round, agreed by the owner; total 1.",
            "RS1 at most 1 round; R at most 3 rounds, agreed by the owner; total 4.")
        with patch.dict(globals(), {"TASKS": tasks, "INPUTS": inputs}):
            self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))

        reviewer_a = self.REVIEWER
        reviewer_b = "fresh-reviewer-b"
        reviewer_c = "fresh-reviewer-c"
        reviewer_d = "fresh-reviewer-d"
        stop_args = list(self.review_args(reviewer_a, merge))
        stop_args[1] = "RS1"
        self.accepted("review-start", *stop_args)
        self.message("ACCEPT", reviewer_a, "reviewer",
                     f"ACCEPT — exact reviewed head {merge}.", "fresh-stop-accept")
        self.accepted("review-verdict", self.plan, "RS1", self.document,
                      "--session", reviewer_a, "--as", "reviewer")
        self.assertIn("[x] rounds used: 1 of 1;", self.tasks.read_text(encoding="utf-8"))
        self.refused("already reviewed a round of RS1", "review-start",
                     *self.review_args(reviewer_a, merge))
        # accepted() also checks the same open round's exact no-op retry.
        self.accepted("review-start", *self.review_args(reviewer_b, merge))
        self.refused("already started", "review-start", *self.review_args(reviewer_c, merge))

        # File two actual HOLD verdicts and merge their fixes. Round three
        # must reject not only its immediately prior reviewer but also the
        # earlier reviewer recovered from the canonical verdict comment.
        for round_number, reviewer, next_reviewer in (
                (1, reviewer_b, reviewer_c), (2, reviewer_c, reviewer_d)):
            self.message("HOLD", reviewer, "reviewer",
                         f"HOLD — exact reviewed head {merge}.\n\n"
                         f"### Finding 1. Fix edge {round_number}\n"
                         f"Outcome: Fix edge {round_number}\nRoute: N\nScope: demo.py\n"
                         "Depends on: D-1\nFocused proof: python3 -m unittest test_demo\n"
                         "Blocking: yes", f"fresh-hold-{round_number}")
            self.accepted("review-verdict", self.plan, "R", self.document,
                          "--session", reviewer, "--as", "reviewer")
            card = f"R{round_number}.1"
            worker = f"fresh-fix-worker-{round_number}"
            self.reserve(card, worker)
            fixed, merge = self.candidate(merge, worker, worker)
            ready = self.ready_proof(card, worker, fixed)
            proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
            self.accepted("task-close", *self.close_args(card, ready, merge, proof))
            self.refused("each review round needs a fresh reviewer session", "review-start",
                         *self.review_args(reviewer, merge))
            if round_number == 2:
                self.refused("already reviewed a round of this row", "review-start",
                             *self.review_args(reviewer_b, merge))
            self.refused("already reviewed a round of RS1", "review-start",
                         *self.review_args(reviewer_a, merge))
            self.accepted("review-start", *self.review_args(next_reviewer, merge))
        self.assertIn(f"rounds used: 3 of 3; reviewer: {reviewer_d};",
                      self.tasks.read_text(encoding="utf-8"))
        self.check()

    def test_submit_declared_body_fields_and_retries(self):
        self.define()
        self.claim()
        counts = "flags: raised 0 (0 up a level, 0 to the owner), answered 0, sent back 0, doc gaps fixed 0"
        hourly = ("acted on: none", "cursor: none read in this stand-in", counts)
        flag = ("decision needed: choose proof venue", "options: Mac or Linux",
                "recommendation: Mac", "why: exact pinned venv is available",
                "default: leave the action blocked", "deadline: next check-in",
                "blocked: merged-head proof", "continuing: inspect the diff")
        closing = ("outcome: scratch plan claimed",
                   f"proof: scratch source {self.base}; plan claim and check passed",
                   "failures: none", "decisions needed: none", "check-ins: cancelled; none remain")
        examples = (
            ("status", "STATUS", ("progress: no change",) + hourly),
            ("blocked", "BLOCKED", flag),
            ("request", "REQUEST", flag),
            ("closing-report", "STATUS", closing + hourly),
            ("closing-report", "DONE", closing),
        )
        for index, (form, kind, lines) in enumerate(examples):
            args = (form, self.document, "--plan", self.plan, "--as", "manager",
                    "--session", self.MANAGER)
            identity = f"required-fields-{index}"
            for field_index, line in enumerate(lines):
                label = line.split(":", 1)[0]
                with self.subTest(form=form, kind=kind, missing=label):
                    bad = lines[:field_index] + lines[field_index + 1:]
                    self.message(kind, self.MANAGER, "manager", "\n".join(bad), identity)
                    self.refused(label, "submit", *args)
            # The same field-line parser applies to each label. Representative
            # blank and duplicate cases also ensure it never borrows another line.
            label = lines[0].split(":", 1)[0]
            for bad in ((label + ": ",) + lines[1:], lines + (lines[0],)):
                self.message(kind, self.MANAGER, "manager", "\n".join(bad), identity)
                self.refused(label, "submit", *args)
            # Counts and cleanup are structured fields, not free-text mentions.
            if form == "status":
                for piece in ("raised 0 ", "0 up a level, ", ", 0 to the owner",
                              "answered 0, ", "sent back 0, ", "doc gaps fixed 0"):
                    bad_counts = counts.replace(piece, "", 1)
                    self.message(kind, self.MANAGER, "manager",
                                 "\n".join(bad_counts if x == counts else x for x in lines), identity)
                    self.refused("flags", "submit", *args)
            if form == "closing-report" and kind == "DONE":
                for value in ("cancelled", "none remain", "still scheduled"):
                    self.message(kind, self.MANAGER, "manager",
                                 "\n".join("check-ins: " + value if x.startswith("check-ins:")
                                           else x for x in lines), identity)
                    self.refused("check-ins", "submit", *args)
            self.message(kind, self.MANAGER, "manager", "\n".join(lines), identity)
            before = len(self.state()["comments"][str(self.board)])
            result = self.accepted("submit", *args)
            self.assertEqual(len(result.posted), 1)
            self.assertEqual(len(self.state()["comments"][str(self.board)]), before + 1)

        # Worker milestones do not inherit an hourly scheduler's fields.
        self.reserve("D-1", self.WORKER)
        args = ("status", self.document, "--plan", self.plan, "--as", "worker",
                "--session", self.WORKER, "--card", "D-1")
        self.message("STATUS", self.WORKER, "worker", "waiting", "worker-status")
        self.refused("progress", "submit", *args)
        self.message("STATUS", self.WORKER, "worker", "progress: D-1 started", "worker-status")
        self.assertEqual(len(self.accepted("submit", *args).posted), 1)

    def test_submit_new_declared_format_uses_same_path(self):
        import json
        from otto_dev import _DEV_SUBMIT_TEMPLATE

        self.define()
        self.claim()
        template = self.root / _DEV_SUBMIT_TEMPLATE
        data = json.loads(template.read_text(encoding="utf-8"))
        args = ("decision-receipt", self.document, "--plan", self.plan, "--as", "manager",
                "--session", self.MANAGER)
        self.message("DECISION", self.MANAGER, "manager", "decision needed: select venue",
                     "new-format")
        self.refused("unknown submit format", "submit", *args)
        # Add just template data to the disposable workspace, including a
        # new field label, using an already-supported board message type.
        data["fields"]["ruling"] = {
            "source": "agent/shared/run-contract.md#coordination-boards-and-check-ins",
            "source_text": "Ruling format", "example": "ruling: use Mac"}
        data["formats"]["decision-receipt"] = {"types": ["DECISION"], "fields": ["ruling"]}
        template.write_text(json.dumps(data), encoding="utf-8")
        self.message("DECISION", self.MANAGER, "manager", "waiting", "new-format")
        self.refused("ruling", "submit", *args)
        self.message("STATUS", self.MANAGER, "manager", "ruling: use Mac", "new-format")
        self.refused("document type differs", "submit", *args)
        self.message("DECISION", self.MANAGER, "manager", "ruling: use Mac", "new-format")
        self.assertEqual(len(self.accepted("submit", *args).posted), 1)

    def test_submit_ready_proof_and_envelope_require_existing_fields(self):
        from otto_dev import _DEV_BOARD_FIELDS

        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, _ = self.candidate(self.base, self.WORKER, self.WORKER)
        fields = (self.REPOSITORY, f"task/{self.plan}/D-1", head,
                  "python3 -m unittest test_demo: 1 passed; run 9", "claims left: none")
        args = ("ready-proof", self.document, "--plan", self.plan, "--as", "worker",
                "--session", self.WORKER, "--card", "D-1")
        for index, label in enumerate(("repository", "branch", "SHA", "tests run", "claims left:")):
            self.message("READY-PROOF", self.WORKER, "worker",
                         "READY-PROOF " + " ".join(fields[:index] + fields[index + 1:]), "ready-fields")
            self.refused(label, "submit", *args)
        complete = self.message("READY-PROOF", self.WORKER, "worker",
                                "READY-PROOF " + " ".join(fields), "ready-fields")
        header, body = complete.split("\n\n", 1)
        for field in _DEV_BOARD_FIELDS:
            with self.subTest(header=field):
                self.document.write_text("\n".join(line for line in header.splitlines()
                                                    if not line.startswith(field + ":"))
                                         + "\n\n" + body, encoding="utf-8")
                self.refused(field, "submit", *args)
        self.document.write_text(complete, encoding="utf-8")
        self.assertEqual(len(self.accepted("submit", *args).posted), 1)

    def test_round_trip_and_required_refusals(self):
        self.define(two_tasks=True)
        self.claim()
        self.refused("unmerged dependencies D-1", "task-claim", self.plan, "D-2",
                     "--session", self.MANAGER, "--holder", "worker-2")
        self.reserve("D-1", self.WORKER)
        self.refused("already held", "task-claim", self.plan, "D-1",
                     "--session", self.MANAGER, "--holder", "other-worker")
        cursor = self.state()["comments"][str(self.board)][-1]["id"]
        self.message("STATUS", self.MANAGER, "manager",
                     "progress: Scratch D-1 is reserved.\nacted on: D-1 reservation\n"
                     f"cursor: {cursor}\n"
                     "flags: raised 0 (0 up a level, 0 to the owner), answered 0, "
                     "sent back 0, doc gaps fixed 0", "status-1")
        self.accepted("submit", "status", self.document, "--plan", self.plan,
                      "--as", "manager", "--session", self.MANAGER)
        head, merge = self.candidate(self.base, self.WORKER, "covered-trailer-author")
        ready = self.ready_proof("D-1", self.WORKER, head)
        wrong = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                         "-p", self.base, "-m", "unmerged other commit")
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.refused("merge is not on the recorded plan branch", "task-close",
                     *self.close_args("D-1", ready, wrong, proof))
        wrong_proof = self.append_receipt(
            f"PROOF {head}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.refused("exact merged SHA", "task-close",
                     *self.close_args("D-1", ready, merge, wrong_proof))
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.reserve("D-2", "worker-2")
        second_head, second_merge = self.candidate(merge, "worker-2", "second-trailer-author")
        second_ready = self.ready_proof("D-2", "worker-2", second_head)
        state = self.state()
        state["runs"]["90001"] = {"conclusion": "success", "head_sha": second_head}
        self.set_state(state)
        self.refused("exact merged SHA", "task-close",
                     *self.close_args("D-2", second_ready, second_merge, "90001"))
        self.actions_job(state, "90001", second_merge)
        self.set_state(state)
        self.accepted("task-close", *self.close_args("D-2", second_ready, second_merge, "90001"))
        self.refused("wrote covered code", "review-start",
                     *self.review_args(self.WORKER, second_merge))
        self.refused("wrote covered code", "review-start",
                     *self.review_args("covered-trailer-author", second_merge))
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace("READY-PROOF " + ready, "missing proof link"),
                              encoding="utf-8")
        try:
            self.refused("D-1: covered card has no linked READY-PROOF", "review-start",
                         *self.review_args(self.REVIEWER, second_merge))
        finally:
            self.tasks.write_text(original, encoding="utf-8")
        self.accepted("review-start", *self.review_args(self.REVIEWER, second_merge))
        self.message("ACCEPT", self.REVIEWER, "reviewer",
                     f"ACCEPT — exact reviewed head {second_merge}.", "review-verdict-1")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        self.refused("maximum", "review-start", *self.review_args("new-reviewer", second_merge))
        self.assertIn("[x] rounds used: 1 of 1;", self.tasks.read_text(encoding="utf-8"))
        self.check()

        state = self.state()
        state["pulls"]["17"] = {
            "merged": True, "merge_commit_sha": second_merge,
            "head": {"ref": self.plan_branch, "sha": second_merge,
                     "repo": {"full_name": self.REPOSITORY}},
            "base": {"ref": "not-main", "repo": {"full_name": self.REPOSITORY}},
        }
        self.set_state(state)
        args = (self.plan, "--session", self.MANAGER,
                "--pr", f"https://github.com/{self.REPOSITORY}/pull/17")
        self.refused("not merged from", "plan-complete", *args)
        state["pulls"]["17"]["base"]["ref"] = "main"
        self.set_state(state)
        self.accepted("plan-complete", *args)
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        self.assertIn("**Status:** done", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def test_hold_creates_cards_and_closes_only_after_blocking_fix(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        verdict = (
            f"HOLD — exact reviewed head {merge}.\n\n"
            "### Finding 1. Fix the edge\n"
            "Outcome: Fix the edge\n"
            "Route: N\n"
            "Scope: demo.py\n"
            "Depends on: D-1\n"
            "Focused proof: python3 -m unittest test_demo\n"
            "Blocking: yes"
        )
        self.message("HOLD", self.REVIEWER, "reviewer", verdict.replace("Blocking: yes", ""),
                     "review-incomplete")
        self.refused("missing or duplicate blocking", "review-verdict", self.plan, "R",
                     self.document, "--session", self.REVIEWER, "--as", "reviewer")
        for label in ("Outcome", "Route", "Scope", "Depends on", "Focused proof", "Blocking"):
            incomplete = "\n".join(line for line in verdict.splitlines()
                                   if not line.startswith(label + ":"))
            self.message("HOLD", self.REVIEWER, "reviewer", incomplete, "review-field-omission")
            self.refused(label.lower(), "submit", "verdict", self.document, "--plan", self.plan,
                         "--row", "R", "--session", self.REVIEWER, "--as", "reviewer")
        hold = self.message("HOLD", self.REVIEWER, "reviewer", verdict, "review-hold")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        self.accepted("submit", "verdict", self.document, "--plan", self.plan,
                      "--row", "R", "--session", self.REVIEWER, "--as", "reviewer")
        self.assertIn("| R1.1 Fix the edge (blocking) |", self.tasks.read_text(encoding="utf-8"))
        self.assertNotIn("[x] rounds used: 1 of 1;", self.tasks.read_text(encoding="utf-8"))
        self.reserve("R1.1", "fix-worker")
        fixed, fixed_merge = self.candidate(merge, "fix-worker", "fix-worker")
        fix_ready = self.ready_proof("R1.1", "fix-worker", fixed)
        fix_proof = self.append_receipt(f"PROOF {fixed_merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("R1.1", fix_ready, fixed_merge, fix_proof))
        self.document.write_text(hold, encoding="utf-8")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.MANAGER, "--as", "manager")
        self.assertIn("[x] rounds used: 1 of 1;", self.tasks.read_text(encoding="utf-8"))
        self.assertEqual(self.tasks.read_text(encoding="utf-8").count("| R1.1 "), 1)
        self.check()

    def test_verdict_refuses_finding_cycles_before_any_effect(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))

        def write_verdict(dependencies):
            findings = [
                f"### Finding {n}. Fix edge {n}\n"
                f"Outcome: Fix edge {n}\nRoute: N\nScope: demo.py\nDepends on: {depends}\n"
                "Focused proof: python3 -m unittest test_demo\nBlocking: yes"
                for n, depends in enumerate(dependencies, 1)
            ]
            self.message("HOLD", self.REVIEWER, "reviewer",
                         f"HOLD — exact reviewed head {merge}.\n\n" + "\n\n".join(findings),
                         "review-finding-dependencies")

        args = (self.plan, "R", self.document, "--session", self.REVIEWER, "--as", "reviewer")
        submit = ("verdict", self.document, "--plan", self.plan, "--row", "R",
                  "--session", self.REVIEWER, "--as", "reviewer")
        for dependencies in (
                ("R1.2", "R1.1"),
                ("D-1", "R1.3, D-1", "R1.4", "R1.2"),
                ("R1.1",),
                ("R",),
                ("unknown-card",)):
            with self.subTest(dependencies=dependencies):
                write_verdict(dependencies)
                diagnostic = ("unknown or circular review dependency" if len(dependencies) == 1
                              else "circular review dependency")
                self.refused(diagnostic, "review-verdict", *args)
                self.refused(diagnostic, "submit", *submit)

        # A forward-reference diamond is not a cycle. Keep the existing
        # closed-task dependency, no-dependency sentinel and backward reference.
        write_verdict(("R1.2, R1.3", "R1.4", "R1.4, D-1", "none", "R1.1"))
        result = self.accepted("review-verdict", *args)
        self.assertEqual(len(result.posted), 1)
        self.accepted("submit", *submit)
        recorded = self.tasks.read_text(encoding="utf-8")
        for n, depends in enumerate(("R1.2, R1.3", "R1.4", "R1.4, D-1", "none", "R1.1"), 1):
            self.assertEqual(recorded.count(f"| R1.{n} Fix edge {n} (blocking) |"), 1)
            self.assertIn(f"| R1.{n} Fix edge {n} (blocking) | N | {depends} |", recorded)
        self.assertIn("; findings: R1.1,R1.2,R1.3,R1.4,R1.5", recorded)
        self.check()

    def completion_pr(self, number, source, landed):
        state = self.state()
        state["pulls"][str(number)] = {
            "merged": True, "merge_commit_sha": landed,
            "head": {"ref": self.plan_branch, "sha": source,
                     "repo": {"full_name": self.REPOSITORY}},
            "base": {"ref": "main", "repo": {"full_name": self.REPOSITORY}},
        }
        self.set_state(state)
        return (self.plan, "--session", self.MANAGER,
                "--pr", f"https://github.com/{self.REPOSITORY}/pull/{number}")

    def test_completion_requires_later_task_merge_and_exact_reviewed_source(self):
        self.define(two_tasks=True)
        self.claim()
        self.reserve("D-1", self.WORKER)
        first_head, first_merge = self.candidate(self.base, self.WORKER, self.WORKER)
        first_ready = self.ready_proof("D-1", self.WORKER, first_head)
        first_proof = self.append_receipt(
            f"PROOF {first_merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", first_ready, first_merge, first_proof))

        # An earlier PR really landed before the second task was merged.
        earlier_landed = self.git("commit-tree", self.git("rev-parse", f"{first_merge}^{{tree}}"),
                                  "-p", self.base, "-m", "earlier squash landing")
        self.git("update-ref", "refs/remotes/origin/main", earlier_landed)
        earlier_pr = self.completion_pr(21, first_merge, earlier_landed)

        self.reserve("D-2", "worker-2")
        second_head, second_merge = self.candidate(first_merge, "worker-2", "worker-2")
        second_ready = self.ready_proof("D-2", "worker-2", second_head)
        second_proof = self.append_receipt(
            f"PROOF {second_merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-2", second_ready, second_merge, second_proof))
        tasks_landed = self.git("commit-tree", self.git("rev-parse", f"{second_merge}^{{tree}}"),
                                "-p", earlier_landed, "-m", "tasks-only squash landing")
        self.git("update-ref", "refs/remotes/origin/main", tasks_landed)
        tasks_only_pr = self.completion_pr(22, second_merge, tasks_landed)

        # The reviewed head includes a later integration change; possession
        # of every task merge alone is not proof of this reviewed result.
        _, reviewed = self.candidate(second_merge, "integrator", "integration-author")
        self.accepted("review-start", *self.review_args(self.REVIEWER, reviewed))
        self.message("ACCEPT", self.REVIEWER, "reviewer",
                     f"ACCEPT — exact reviewed head {reviewed}.", "completion-accept")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        self.refused("D-2: closed task merge", "plan-complete", *earlier_pr)
        self.refused("R: reviewed head", "plan-complete", *tasks_only_pr)

        # The successful squash/rebase-style landing deliberately has no
        # source ancestry. The merged PR's source SHA is the correct identity.
        landed = self.git("commit-tree", self.git("rev-parse", f"{reviewed}^{{tree}}"),
                          "-p", tasks_landed, "-m", "reviewed squash landing")
        self.assertEqual(self.git("merge-base", reviewed, landed), self.base)
        self.git("update-ref", "refs/remotes/origin/main", landed)
        complete = self.completion_pr(23, reviewed, landed)
        state = self.state()
        state["pulls"]["23"]["head"].pop("sha")
        self.set_state(state)
        self.refused("exact source head.sha", "plan-complete", *complete)
        state["pulls"]["23"]["head"]["sha"] = reviewed
        state["pulls"]["23"]["head"]["repo"]["full_name"] = "elsewhere/astrid-dev"
        self.set_state(state)
        self.refused("not merged from", "plan-complete", *complete)
        state["pulls"]["23"]["head"]["repo"]["full_name"] = self.REPOSITORY
        self.set_state(state)

        self.accepted("plan-complete", *complete)
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        self.assertIn("**Status:** done", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def test_completion_requires_closed_finding_merge_after_hold(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        hold = self.message("HOLD", self.REVIEWER, "reviewer",
            f"HOLD — exact reviewed head {merge}.\n\n"
            "### Finding 1. Fix the edge\n"
            "Outcome: Fix the edge\n"
            "Route: N\n"
            "Scope: demo.py\n"
            "Depends on: D-1\n"
            "Focused proof: python3 -m unittest test_demo\n"
            "Blocking: yes", "completion-hold")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        earlier_landed = self.git("commit-tree", self.git("rev-parse", f"{merge}^{{tree}}"),
                                  "-p", self.base, "-p", merge, "-m", "pre-fix landing")
        self.git("update-ref", "refs/remotes/origin/main", earlier_landed)
        pre_fix = self.completion_pr(24, merge, earlier_landed)

        self.reserve("R1.1", "fix-worker")
        fixed, fixed_merge = self.candidate(merge, "fix-worker", "fix-worker")
        fixed_ready = self.ready_proof("R1.1", "fix-worker", fixed)
        fixed_proof = self.append_receipt(
            f"PROOF {fixed_merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("R1.1", fixed_ready, fixed_merge, fixed_proof))
        self.document.write_text(hold, encoding="utf-8")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.MANAGER, "--as", "manager")
        self.refused("R1.1: closed task merge", "plan-complete", *pre_fix)
        landed = self.git("commit-tree", self.git("rev-parse", f"{fixed_merge}^{{tree}}"),
                          "-p", earlier_landed, "-p", fixed_merge, "-m", "fixed merge landing")
        self.assertEqual(self.git("merge-base", fixed_merge, landed), fixed_merge)
        self.git("update-ref", "refs/remotes/origin/main", landed)
        self.accepted("plan-complete", *self.completion_pr(25, fixed_merge, landed))
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        self.assertIn("**Status:** done", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def test_completion_reconciles_started_accept_round(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        self.message("ACCEPT", self.REVIEWER, "reviewer",
                     f"ACCEPT — exact reviewed head {merge}.", "completion-verified-accept")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        complete = self.completion_pr(26, merge, merge)
        original = self.tasks.read_text(encoding="utf-8")
        declaration = (f"reviewer: {self.REVIEWER}; repository: {self.REPOSITORY}; "
                       f"reviewed: {self.base}...{merge}; ")
        # Every mutated record is still ticked and the PR source is valid.
        # The old guard accepted the first, third and fourth cases.
        for old, new, diagnostic in (
                ("rounds used: 1 of 1", "rounds used: 0 of 1", "no started round"),
                (declaration, declaration.split("; ", 1)[1], "review start must record"),
                (f"reviewer: {self.REVIEWER};", "reviewer: wrong-reviewer;",
                 "recorded review round or reviewer"),
                (f"reviewed: {self.base}...{merge}", f"reviewed: {self.base}...{self.base}",
                 "every exact reviewed head")):
            with self.subTest(diagnostic=diagnostic):
                altered = original.replace(old, new, 1)
                self.assertNotEqual(altered, original)
                self.tasks.write_text(altered, encoding="utf-8")
                self.refused(diagnostic, "plan-complete", *complete)
        self.tasks.write_text(original, encoding="utf-8")

        # A genuine same-run ACCEPT for another review row or round is not
        # evidence of this recorded round, even with the same reviewer/head.
        marker = f"<!-- otto:plan:{int(self.plan)}:review:R:round:1:verdict -->"
        state = self.state()
        verdict, = [item for item in state["comments"][str(self.board)]
                    if marker in item["body"].splitlines()]
        for other in (marker.replace(":review:R:", ":review:RS1:"),
                      marker.replace(":round:1:", ":round:2:")):
            with self.subTest(marker=other):
                link = self.append_receipt(verdict["body"].replace(marker, other))
                altered = original.replace(verdict["html_url"], link, 1)
                self.assertNotEqual(altered, original)
                self.tasks.write_text(altered, encoding="utf-8")
                self.refused("recorded review round or reviewer", "plan-complete", *complete)
        self.tasks.write_text(original, encoding="utf-8")
        self.accepted("plan-complete", *complete)
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        self.assertIn("**Status:** done", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def test_completion_reconciles_all_linked_hold_findings(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        hold = self.message("HOLD", self.REVIEWER, "reviewer",
            f"HOLD — exact reviewed head {merge}.\n\n"
            "### Finding 1. Fix the edge\n"
            "Outcome: Fix the edge\nRoute: N\nScope: demo.py\nDepends on: D-1\n"
            "Focused proof: python3 -m unittest test_demo\nBlocking: yes\n\n"
            "### Finding 2. Optional improvement\n"
            "Outcome: Optional improvement\nRoute: N\nScope: demo.py\nDepends on: D-1\n"
            "Focused proof: python3 -m unittest test_demo\nBlocking: no",
            "completion-verified-hold")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        self.reserve("R1.1", "fix-worker")
        fixed, fixed_merge = self.candidate(merge, "fix-worker", "fix-worker")
        fixed_ready = self.ready_proof("R1.1", "fix-worker", fixed)
        fixed_proof = self.append_receipt(
            f"PROOF {fixed_merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("R1.1", fixed_ready, fixed_merge, fixed_proof))
        original = self.tasks.read_text(encoding="utf-8")
        declined = re.sub(r"(?m)^(\| R1\.2 .+ \| )\[ \]( \|)$",
                          r"\1declined: outside agreed scope\2", original)
        self.assertNotEqual(declined, original)
        self.tasks.write_text(declined, encoding="utf-8")
        self.document.write_text(hold, encoding="utf-8")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.MANAGER, "--as", "manager")
        complete = self.completion_pr(27, fixed_merge, fixed_merge)
        original = self.tasks.read_text(encoding="utf-8")
        self.assertIn("[x] rounds used: 1 of 1;", original)
        self.assertIn("; findings: R1.1,R1.2", original)
        without_blocker = re.sub(r"(?m)^\| R1\.1 .+\n", "", original)
        without_optional = re.sub(r"(?m)^\| R1\.2 .+\n", "", original)
        # With the missing rows the old global open-row check was vacuous.
        for altered, diagnostic in (
                (without_blocker, "expected exactly one card 'R1.1'"),
                (without_optional, "expected exactly one card 'R1.2'"),
                (without_blocker.replace("findings: R1.1,R1.2", "findings: R1.2"),
                 "finding IDs differ"),
                (original.replace("findings: R1.1,R1.2", "findings: R1.2,R1.1"),
                 "finding IDs differ"),
                (original.replace("Fix the edge (blocking)", "Fix the edge (nonblocking)"),
                 "finding card fields differ"),
                (original.replace("declined: outside agreed scope", "declined: "),
                 "unclosed rows")):
            with self.subTest(diagnostic=diagnostic):
                self.assertNotEqual(altered, original)
                self.tasks.write_text(altered, encoding="utf-8")
                self.refused(diagnostic, "plan-complete", *complete)
        self.tasks.write_text(original, encoding="utf-8")
        self.accepted("plan-complete", *complete)
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        self.assertIn("**Status:** done", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def test_move_projects_release_carry_before_posting(self):
        from otto.boards import BoardMessage, format_message

        self.define()
        source = self.releases / "17.md"
        target = self.releases / "18.md"
        ruling = f"owner, 1 Dec 2026: Plan {self.plan} moves to Release 18."
        text = source.read_text(encoding="utf-8").replace("## Rulings\n",
            f"## Rulings\n\n- {ruling}\n", 1)
        source.write_text(text, encoding="utf-8")
        state = self.state()
        for release in (17, 18):
            number = state["next_issue"]
            state["next_issue"] += 1
            header = format_message(BoardMessage(
                run=f"release-{release}", message_id=f"board-{release}",
                from_role="lead", to_role="all", message_type="STATUS",
                reply_to=None, body="Scratch release board.",
                from_session=self.LEAD, to_session="all"),
                extra_types=self.workspace.config.board_type_extensions)
            state["issues"].append({"number": number, "state": "open",
                                    "title": f"board: release {release} lead", "body": header})
            state["comments"][str(number)] = []
        self.set_state(state)
        args = (self.plan, "--session", self.LEAD, "--to", "18", "--date", "1 Dec 2026",
                "--continue", "fresh")
        self.refused("owner's dated ruling", "plan-move", *args, "--ruling", "not recorded")
        from records import release_branch_errors
        from release_carry import plan_lines
        from otto_dev import _dev_section

        source_original = source.read_text(encoding="utf-8")
        source_row = (f"| astrid-dev | {chr(96)}release/17/plan-{self.plan}{chr(96)} "
                      f"| plan {self.plan} | not yet cut | open |")
        target_row = source_row.replace("release/17/", "release/18/")
        source_before = _dev_section(source_original, "Branches")
        target_before = _dev_section(target.read_text(encoding="utf-8"), "Branches")
        self.assertIn(source_row, source_before)
        # A missing source allocation is not authority to guess repositories.
        source.write_text(source_original.replace(source_row + "\n", "", 1), encoding="utf-8")
        try:
            self.refused("has no", "plan-move", *args, "--ruling", ruling)
        finally:
            source.write_text(source_original, encoding="utf-8")
        self.accepted("plan-move", *args, "--ruling", ruling)
        source_after = source.read_text(encoding="utf-8")
        target_after = target.read_text(encoding="utf-8")
        self.assertEqual(_dev_section(source_after, "Branches"),
                         source_before.replace(source_row + "\n", "", 1).rstrip())
        self.assertEqual(_dev_section(target_after, "Branches"),
                         target_before + "\n" + target_row)
        for release, text in ((17, source_after), (18, target_after)):
            self.assertEqual(release_branch_errors(
                text, str(release), [number for number, _, _ in plan_lines(text)]), [])
        self.assertIn(f"[Plan {self.plan}]", target.read_text(encoding="utf-8"))
        self.assertIn("(from Release 17, owner, 1 Dec 2026; continue fresh)",
                      target.read_text(encoding="utf-8"))
        self.assertEqual(sum(len(items) for items in self.state()["comments"].values()), 2)
        self.check()


if __name__ == "__main__":
    unittest.main()
