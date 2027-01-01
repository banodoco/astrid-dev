"""Focused WF-3 transition tests; authored records in a disposable tree."""
import contextlib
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

# Plan 136 finding cards exactly as the reviewer filed them: RS1 Finding 1 (#4450 7669255025)
# and R Finding 3 (#4450 7676398618). A Lead ruling later changed both rows.
RS1_FINDING_1 = """## Finding 1. The App session and undo the mapping calls mounted have no production caller; freeze the real gesture chain before SWN-4
Outcome: SWN-4 binds the cut on the path that production actually runs. That path must end in one guarded `doc.patch` and a reachable undo. The mapping is corrected so it no longer calls `commitSession.ts` mounted.
Evidence:
- `git grep` at ddea1744 finds no non-test caller of `createTimelineCommandSession` (`commands/commitSession.ts:177`). It finds no non-test import of `commitSession` at all. So §1's row "Occurrence ports that are mounted" (`:646-679`, `:1148-1184`, `:1335-1349`) is false, and §3's App undo (`:332-378`, `:1403-1407`) is unmounted.
- `DataProvider.undoTimeline` (`integrations/runtime/dataProvider.ts:800-829`) also has no UI caller.
- The mounted save chain is: `hooks/useTimelineSave.ts:491` → `createTimelineLocalSaveHandoff` (`hooks/timelineLocalSaveHandoff.ts:388`) → `commands/localSaveSession.ts` (`appendDocument` `:506-514`, request `:330-356`) → `documentPatchIntent` → `commitOutbox`. The shot popup chain is `shotTimelineDataProvider.ts:1348,1565` (`bindTimelinePersistenceHandoff`).
- Today no occurrence-edge gesture can start. Group members hide their clip handles (`ClipAction.tsx:43`, `TimelineEditorCore.tsx:813`), and the overlay edge handles were removed (`ShotGroupOverlay.tsx:358-365`). A trim that does reach the handoff on a projected child clip is refused `gesture-clip-ambiguous` or `child-ownership-unavailable` (`timelineLocalSaveHandoff.ts:702-710`) before any request.
- Binding SWN-4 in `commitSession.ts` as its row says would give a representable but unreachable request.
Freeze for SWN-4:
- Selection: the projected clip's `app.canonical.occurrenceId` (`data/shotCompositionProjection.ts:461-472`), resolved to the authored row `parent_revision.payload.occurrences[occurrence_id]`. Never by ordinal or clip id alone.
- UI: the outer end edge of the occurrence. A handle in `ClipAction.tsx` or `ShotGroupOverlay.tsx` → `TimelineEditorCore.tsx:374,431,975` `onClipEdgeResizeEnd` → `hooks/useClipResize.ts` `applyEdit` with a new `TimelineGestureReadBasis` kind (for example `occurrence-window`, with `occurrenceId` and integer `durationMs`).
- Session: `timelineLocalSaveHandoff.ts` `capture`, with a branch beside `:698` that expects exactly one changed leaf `duration_ms` on that row. Then `documentPatchIntent` → `localSaveSession.append` → POST `/commit`.
- Undo: mount `DataProvider.undoTimeline`, or state that the Completion undo is the Agent's. The ordinary parent trim branch (`:698-715`) and `clipTrimPort` stay unchanged.
Route: X
Scope: `plans/136-shot-windows-and-sound/evidence/mapping.md` §1 and §3. SWN-4 row in `tasks.md`: replace `commitSession.ts` with `hooks/timelineLocalSaveHandoff.ts`, `hooks/useClipResize.ts`, `components/TimelineEditor/ClipAction.tsx` or `ShotGroupOverlay.tsx`, and `TimelineEditorCore.tsx`. Add the undo mount (`integrations/runtime/dataProvider.ts` caller) or name the Agent as the undo client.
Depends on: none
Focused proof: `git grep -n -e createTimelineCommandSession -e 'undoTimeline(' ddea1744 -- src` shows only definitions and tests. SWN-4 tests in `hooks/timelineLocalSaveHandoff.test.ts` must show: one `set` with present `before` for B; cancel sends nothing; a stale basis is refused; ordinary parent trim is unchanged.
Blocking: yes
"""
R_FINDING_3 = """## Finding 3. The revised mapping is accurate at its pins but stale on the heads and keeps one self-contradiction
Outcome: readers of mapping.md (Plans 130 and 102) do not take pre-plan behaviour for the shipped state.
Evidence:
- mapping.md §5 "Source offset on audio: Not applied" and §7 "agree ... on ignoring the audio source offset" are false on the heads after the V5 ruling; §4 "The authored duration_ms is not an input" is false after SWN-6a; §5 "merged under its raw track id, once" is false after SWN-5 and SWN-6. The file names its pins, so this is a missing "state at the plan tip" note, not a wrong citation.
- §8.6 still opens "No registry verb writes an existing occurrence's duration_ms" and then names `timeline.restructure` (SWN-2b RULING note 1, not applied); dataProvider.ts paths are relative to src/ (note 3).
Route: N
Scope: Dev plans/136-shot-windows-and-sound/evidence/mapping.md only, a short section on the state at the plan heads and the §8.6 sentence.
Depends on: none
Focused proof: `python3 scripts/astrid_dev.py check`.
Blocking: no
"""
# What Plan 136's R1.3 row says instead (#4341 7740565483: a bounded-fix check before acceptance).
R1_3_OUTCOME = ("readers of mapping.md (Plans 130 and 102) do not take pre-plan behaviour for the "
                "shipped state. (originally nonblocking, proof hold before acceptance)")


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
# What the session's token may do in a repository; state["no_push"] lists those it can't push to.
no_push = json.loads(Path(os.environ["WF3_FAKE_GH_STATE"]).read_text()).get("no_push", [])
if not target.netloc and method == "GET" and re.fullmatch(
        r"/repos/banodoco/(?:astrid-(?:dev|agent|app)|steerable-motion|poms_packs)", target.path, re.I):
    name = target.path.removeprefix("/repos/")
    print(json.dumps({"full_name": name, "permissions": {"push": name not in no_push}}))
    raise SystemExit(0)
if (not target.netloc and method == "PATCH" and "/git/refs/heads/" in target.path
        and any(target.path.startswith(f"/repos/{name}/") for name in no_push)):
    raise SystemExit("gh: Resource not accessible by integration (HTTP 403)")
# A shared proof may cover different commits on the same task branch in two repositories.
ref_repository = target.path.split("/git/ref/heads/")[0].removeprefix("/repos/")
# The repository the caller asked about, before the alias below rewrites it.
requested = re.match(r"/repos/([^/]+/[^/]+)/", target.path)
requested_repository = requested[1] if requested else ""
# A multi-repository plan: secondary refs, runs and comparisons come from the same scratch DAG.
if not target.netloc and re.match(r"/repos/banodoco/(?:astrid-(?:agent|app)|steerable-motion|poms_packs)/"
                                  r"(git/refs?/heads/|actions/runs/|compare/|commits/)", target.path, re.I):
    target = target._replace(path=re.sub(r"/repos/banodoco/(?:astrid-(?:agent|app)|steerable-motion|poms_packs)/",
                                        "/repos/banodoco/astrid-dev/", target.path, count=1, flags=re.I))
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
elif (match := re.fullmatch(r"/issues/comments/(\d+)", path)):
    found = [(number, item) for number, items in state["comments"].items()
             for item in items if item["id"] == int(match[1])]
    if not found:
        raise SystemExit("comment unavailable")
    number, result = found[0]
    if method == "PATCH":
        if set(payload) != {"body"}:
            raise SystemExit("unexpected comment mutation")
        result.update(payload)
    elif method != "GET":
        raise SystemExit("unexpected comment method")
    result = dict(result, issue_url=f"https://api.github.com/repos/banodoco/astrid-dev/issues/{number}")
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
    local_ref = state.get("task_refs", {}).get(f"{ref_repository}:{branch}", branch)
    resolved = subprocess.run(
        ["git", "rev-parse", "--verify", f"refs/remotes/origin/{local_ref}^{{commit}}"],
        cwd=file.parent / "repo", text=True, capture_output=True)
    if resolved.returncode:
        # GitHub answers a ref the repository does not hold with 404, not a transport crash.
        raise SystemExit("404")
    tip = resolved.stdout.strip()
    result = {"ref": f"refs/heads/{branch}", "object": {"type": "commit", "sha": tip}}
elif (match := re.fullmatch(r"/commits/([0-9a-f]{40})/pulls", path)) and method == "GET":
    result = [dict(pull, number=int(number),
                   html_url=f"https://github.com/banodoco/astrid-dev/pull/{number}")
              for number, pull in state["pulls"].items()
              if pull.get("merge_commit_sha") == match[1]]
elif (match := re.fullmatch(r"/commits/([0-9a-f]{7,40})", path)) and method == "GET":
    import subprocess

    # A commit SHA exists in one repository on GitHub, not in every aliased one.
    owners = state.get("commit_repositories", {}).get(match[1])
    if owners and requested_repository.casefold() not in {owner.casefold() for owner in owners}:
        raise SystemExit("commit unavailable")
    resolved = subprocess.run(["git", "rev-list", "--parents", "-n", "1", match[1] + "^{commit}", "--"],
                              cwd=file.parent / "repo", text=True, capture_output=True)
    if resolved.returncode:
        raise SystemExit("commit unavailable")
    sha, *parents = resolved.stdout.split()
    tree = subprocess.run(["git", "rev-parse", sha + "^{tree}"],
                          cwd=file.parent / "repo", text=True, capture_output=True).stdout.strip()
    result = {"sha": sha, "parents": [{"sha": parent} for parent in parents],
              "commit": {"tree": {"sha": tree}}}
elif (match := re.fullmatch(r"/commits/([0-9a-f]{40})/check-runs", path)) and method == "GET":
    runs = state.get("check_runs", {}).get(match[1], [])
    if query.get("filter") != ["all"]:
        # GitHub's default `filter=latest`: only the newest run of each name and app.
        newest = {}
        for run in runs:
            key = (run["name"], run["app"]["id"])
            if key not in newest or run["id"] > newest[key]["id"]:
                newest[key] = run
        runs = [run for run in runs if newest[(run["name"], run["app"]["id"])] is run]
    result = {"check_runs": runs[(page-1)*size:page*size]}
elif path == "/commits" and method == "GET":
    import subprocess

    # The commits on main touching one path, newest first, committed no later than `until`.
    command = ["git", "log", f"-n{size}", "--format=%H", f"refs/remotes/origin/{query['sha'][0]}"]
    if "until" in query:
        command.insert(3, f"--until={query['until'][0]}")
    listed = subprocess.run(command + ["--", *query.get("path", [])],
                            cwd=file.parent / "repo", text=True, capture_output=True)
    result = [{"sha": sha} for sha in listed.stdout.split()]
elif path.startswith("/contents/") and method == "GET":
    import base64
    import subprocess

    name = path.removeprefix("/contents/")
    shown = subprocess.run(["git", "show", f"{query['ref'][0]}:{name}"],
                           cwd=file.parent / "repo", capture_output=True)
    if shown.returncode:
        raise SystemExit("404")
    result = {"path": name, "type": "file", "encoding": "base64",
              "content": base64.b64encode(shown.stdout).decode()}
elif (match := re.fullmatch(r"/branches/(task/.+)", path)) and method == "GET":
    if match[1] not in state.get("branches", {}):
        raise SystemExit("404")
    result = {"commit": {"commit": {"committer": {"date": state["branches"][match[1]]}}}}
elif (match := re.fullmatch(r"/git/refs/heads/(.+)", path)) and method == "PATCH":
    import subprocess
    from urllib.parse import unquote

    branch = unquote(match[1])
    ref = f"refs/remotes/origin/{branch}"
    current = subprocess.check_output(["git", "rev-parse", "--verify", ref + "^{commit}"],
                                      cwd=file.parent / "repo", text=True).strip()
    if payload.get("force") is not False or subprocess.run(
            ["git", "merge-base", "--is-ancestor", current, payload["sha"]],
            cwd=file.parent / "repo").returncode:
        raise SystemExit("Update is not a fast forward")
    subprocess.check_call(["git", "update-ref", ref, payload["sha"]], cwd=file.parent / "repo")
    result = {"ref": f"refs/heads/{branch}", "object": {"type": "commit", "sha": payload["sha"]}}
elif (match := re.fullmatch(r"/actions/runs/(\d+)", path)) and method == "GET":
    result = state["runs"][match[1]]
elif (match := re.fullmatch(r"/actions/runs/(\d+)/jobs", path)) and method == "GET":
    result = {"jobs": state.get("jobs", {}).get(match[1], [])[(page-1)*size:page*size]}
elif (match := re.fullmatch(r"/actions/jobs/(\d+)/logs", path)) and method == "GET":
    # A job log is plain text, not JSON.
    sys.stdout.write(state["logs"][match[1]])
    raise SystemExit(0)
elif (match := re.fullmatch(r"/pulls/(\d+)/files", path)) and method == "GET":
    result = state.get("pull_files", {}).get(match[1], [])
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
    count = subprocess.run(["git", "rev-list", "--count", f"{base}..{head}"],
                           cwd=file.parent / "repo", text=True, capture_output=True).stdout.strip()
    changed = subprocess.run(["git", "diff", "--name-only", base, head],
                             cwd=file.parent / "repo", text=True, capture_output=True).stdout.split()
    result = {"status": status, "base_commit": {"sha": base},
              "merge_base_commit": {"sha": common}, "ahead_by": int(count or 0),
              "files": [{"filename": name} for name in changed]}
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


class DevClosedPlanBoardTests(unittest.TestCase):
    """A closed plan board still yields its posts: a board is closed at plan completion, but a
    card landed there remains the evidence a dependency check needs, so it must not read as
    unclosed once its own plan's board closes (Plan 17's board closing left `47/IP4` blocked).
    A board that genuinely cannot be read still yields none."""

    def test_closed_plan_board_still_yields_its_posts(self):
        import otto_dev
        from unittest import mock

        board = {"number": 4090, "state": "closed"}
        comments = [{"id": 1, "created_at": "2026-12-24T12:00:00Z",
                     "body": "run: r\nmessage_id: m1\nfrom: manager\nfrom_session: orch\nto: manager\n"
                             "to_session: orch\ntype: MERGED\nreply_to: none\n\nMERGED IP4 " + "a" * 40}]

        def board_read(context, *, allow_closed=False, **kwargs):
            if board["state"] != "open" and not allow_closed:
                raise ValueError("board is not open")
            return board

        with mock.patch.object(otto_dev, "_dev_board", side_effect=board_read), \
                mock.patch.object(otto_dev, "_dev_comments", return_value=comments):
            posts = otto_dev._dev_plan_posts(SimpleNamespace())
        self.assertEqual([post["kind"] for post in posts], ["MERGED"])

    def test_unreadable_plan_board_still_yields_none(self):
        import otto_dev
        from unittest import mock

        with mock.patch.object(otto_dev, "_dev_board", side_effect=ValueError("no board")):
            self.assertEqual(otto_dev._dev_plan_posts(SimpleNamespace()), [])


class DevCutContainsTests(unittest.TestCase):
    """A plan PR merged into main before release/<N>/main was cut has landed."""

    MERGE = "b" * 40
    CUT = "c" * 40

    def contains(self, cut, status="identical", merge=MERGE, repository="banodoco/vibecomfy"):
        import otto_dev
        from unittest import mock
        import release_carry
        from unittest import mock

        page = ("# Release 17\n\n## Branches\n\n"
                "| Repository | Branch | Role | Cut at | State |\n| --- | --- | --- | --- | --- |\n"
                f"| VibeComfy | \x60release/17/main\x60 | release | {cut} | open |\n"
                "| VibeComfy | \x60release/17/plan-68\x60 | plan 68 | not yet cut | open |\n")
        calls = []

        def api(method, path):
            calls.append(path)
            return {"status": status}

        ctx = SimpleNamespace(release=17, repository="banodoco/astrid-dev")
        with mock.patch.object(release_carry, "open_pages", return_value={17: page}), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            found = otto_dev._dev_cut_contains(SimpleNamespace(root=Path(".")), ctx, repository, merge)
        return found, calls

    def test_recorded_cut_containing_the_merge_counts(self):
        for status in ("identical", "ahead"):
            found, calls = self.contains(self.CUT, status)
            self.assertTrue(found)
            self.assertEqual(calls, [f"/repos/banodoco/vibecomfy/compare/{self.MERGE}...{self.CUT}?per_page=1"])

    def test_uncut_other_repository_or_unrelated_merge_does_not_count(self):
        self.assertEqual(self.contains("not yet cut"), (False, []))
        self.assertEqual(self.contains(self.CUT, repository="banodoco/astrid-agent"), (False, []))
        self.assertEqual(self.contains(self.CUT, merge=None), (False, []))
        for status in ("behind", "diverged"):
            self.assertFalse(self.contains(self.CUT, status)[0])


class DevLegacyWorkspaceMainTests(unittest.TestCase):
    """Records-only cards on workspace main count done when the brief lists only product branches."""

    RECORDS = "3" * 40
    ELSEWHERE = "4" * 40
    MAIN_TIP = "9" * 40

    def run_legacy(self, progress):
        import otto_dev
        from unittest import mock

        ctx = SimpleNamespace(
            release=18,
            number=135,
            repository="banodoco/astrid-dev",
            branch_record="astrid-agent: `release/18/plan-135`; astrid-runtime: `release/18/plan-135`",
        )
        row = SimpleNamespace(progress=progress)

        def api(method, path):
            if path == f"/repos/banodoco/astrid-dev/commits/{self.RECORDS}":
                return {"sha": self.RECORDS}
            if path == f"/repos/banodoco/astrid-dev/commits/{self.ELSEWHERE}":
                return {"sha": self.ELSEWHERE}
            if path == "/repos/banodoco/astrid-dev/git/ref/heads/main":
                return {"object": {"sha": self.MAIN_TIP}}
            if path == f"/repos/banodoco/astrid-dev/compare/{self.RECORDS}...{self.MAIN_TIP}?per_page=1":
                return {
                    "status": "ahead",
                    "base_commit": {"sha": self.RECORDS},
                    "merge_base_commit": {"sha": self.RECORDS},
                }
            if path == f"/repos/banodoco/astrid-dev/compare/{self.ELSEWHERE}...{self.MAIN_TIP}?per_page=1":
                return {
                    "status": "diverged",
                    "base_commit": {"sha": self.ELSEWHERE},
                    "merge_base_commit": {"sha": "1" * 40},
                }
            raise ValueError(f"unexpected api call: {path}")

        with mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            return otto_dev._dev_legacy_merge(ctx, row)

    def test_records_commit_on_workspace_main_counts_without_dev_plan_branch(self):
        progress = f"[x] done 13 Dec 2026 (checks recorded per row; Dev PR #4553 merged to main as {self.RECORDS})"
        self.assertEqual(self.run_legacy(progress), self.RECORDS)

    def test_records_commit_not_on_workspace_main_still_refuses(self):
        progress = f"[x] done 13 Dec 2026 (Dev PR #4553 merged to main as {self.ELSEWHERE})"
        with self.assertRaisesRegex(ValueError, "not on a recorded plan branch"):
            self.run_legacy(progress)

    def test_product_repo_label_does_not_match_workspace_main(self):
        progress = f"[x] Agent {self.RECORDS}"
        with self.assertRaisesRegex(ValueError, "not on a recorded plan branch"):
            self.run_legacy(progress)


class DevPackPrDirectLandingTests(unittest.TestCase):
    """task close --pr accepts a pack repository the plan explicitly routes `by pack PR`, on passing CI only."""

    PACK_REPO = "banodoco/Steerable-Motion"
    MERGE = "2e30449add5c05fff467f02e6a4930f8d42a320a"

    def context(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        (Path(directory.name) / "ci").mkdir()
        (Path(directory.name) / "ci" / "required-checks.json").write_text(
            '{"version": 2, "landing": {}, "repositories": {"banodoco/astrid-agent": {}}}', encoding="utf-8")
        return SimpleNamespace(
            repository="banodoco/astrid-dev",
            release=18,
            number=141,
            workspace=SimpleNamespace(root=Path(directory.name)),
            branch_record=("`banodoco/astrid-agent: release/18/plan-141`; "
                           "`banodoco/astrid-dev: release/18/plan-141`, "
                           "Steerable-Motion and poms_packs by pack PR"),
        )

    def row(self):
        return SimpleNamespace(task_id="EX-12", outcome="EX-12 Simplify stock H3",
                               scope="Steerable-Motion h3/")

    def pull(self, repo=PACK_REPO):
        return {
            "number": 102, "merged": True, "merged_at": "2026-12-20T10:42:45Z", "state": "closed",
            "merge_commit_sha": self.MERGE,
            "head": {"sha": self.MERGE, "ref": "task/141/EX-12", "repo": {"full_name": repo}},
            "base": {"ref": "release/18/main", "repo": {"full_name": repo}},
        }

    def test_direct_main_landing_accepts_recorded_pack_pr_repo_on_a_green_run_only(self):
        import otto_dev as dev
        from unittest import mock

        ctx, row, pull_obj = self.context(), self.row(), self.pull()
        self.assertEqual(dev._dev_pack_pr_repositories(ctx),
                         {"banodoco/steerable-motion", "banodoco/poms_packs"})
        runs = {"501": ("completed", "success", self.MERGE), "502": ("completed", "failure", self.MERGE),
                "503": ("in_progress", None, self.MERGE), "504": ("completed", "success", "f" * 40),
                "505": ("completed", "success", "a" * 40)}

        def fake_api(method, path):
            if path == "/repos/banodoco/steerable-motion/pulls/102":
                return pull_obj
            if path == f"/repos/banodoco/steerable-motion/commits/{self.MERGE}":
                return {"sha": self.MERGE}
            found = re.fullmatch(r"/repos/banodoco/steerable-motion/actions/runs/(\d+)", path)
            if found and found[1] in runs:
                status, conclusion, head = runs[found[1]]
                return {"status": status, "conclusion": conclusion, "head_sha": head}
            raise AssertionError(f"unexpected {method} {path}")

        def run_url(run_id):
            return f"https://github.com/{self.PACK_REPO}/actions/runs/{run_id}"

        with mock.patch.object(dev, "_dev_api", side_effect=fake_api), \
                mock.patch.object(dev, "_dev_remote_tip", return_value=self.MERGE), \
                mock.patch.object(dev, "_dev_dependency_ancestor", return_value=True):
            repo, pull, link = dev._dev_direct_main_landing(
                ctx, row, self.MERGE, f"https://github.com/{self.PACK_REPO}/pull/102")
            self.assertEqual((repo, link),
                             ("banodoco/steerable-motion", "https://github.com/banodoco/steerable-motion/pull/102"))
            self.assertEqual(dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, run_url(501)),
                             "https://github.com/banodoco/steerable-motion/actions/runs/501")
            # An unrecorded pack repository is still refused.
            with self.assertRaisesRegex(ValueError, "not one of the workspace's code repositories"):
                dev._dev_direct_main_landing(ctx, row, self.MERGE,
                                             "https://github.com/banodoco/unknown-pack/pull/102")
            # A failed or unfinished run, a run of another commit, and a comment or PR URL that merely
            # names the merge are no proof: close refuses, it does not warn.
            with self.assertRaisesRegex(ValueError, "not a completed successful run"):
                dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, run_url(502))
            with self.assertRaisesRegex(ValueError, "not a completed successful run"):
                dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, run_url(503))
            with self.assertRaisesRegex(ValueError, "neither the PR head"):
                dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, run_url(504))
            # With a squash-style landing the PR head H and the landing commit M differ: a green run on either
            # is proof, a descendant of either is not.
            pull["head"]["sha"] = "a" * 40
            for run in (501, 505):
                self.assertEqual(dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, run_url(run)),
                                 f"https://github.com/banodoco/steerable-motion/actions/runs/{run}")
            with self.assertRaisesRegex(ValueError, "neither the PR head"):
                dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, run_url(504))
            pull["head"]["sha"] = self.MERGE
            for reference in ("https://github.com/banodoco/astrid-dev/issues/4870#issuecomment-7885211968",
                              "7885211968", f"https://github.com/{self.PACK_REPO}/pull/102"):
                with self.assertRaisesRegex(ValueError, "a comment that names the merge is not proof"):
                    dev._dev_direct_main_proof(ctx, repo, pull, self.MERGE, reference)


class DevHandRecordedLandedUpgradeTests(unittest.TestCase):
    """`task close --as orchestrator` upgrades a verified hand-recorded landed cell in place
    (Chairman Option (b), 26 Dec 2026, #5476/8083780614; fault RM#1/8077414632)."""

    DEV = "banodoco/astrid-dev"
    SHA = "bc8b451b1a7795ce8d33a457843f0c99f360eba0"

    def close(self, progress, *, landed_sha=None, as_role="orchestrator"):
        import otto_dev as dev
        from unittest import mock

        ctx = SimpleNamespace(repository=self.DEV, release=18, number=142, branch_record="")
        row = SimpleNamespace(task_id="PK-4b", outcome="Solve", scope="astrid-dev `tasks.md`",
                              progress=progress)
        args = SimpleNamespace(landed=f"{self.DEV}@{landed_sha or self.SHA}",
                               receipt="https://github.com/banodoco/astrid-dev/pull/5871",
                               run=None, ready_proof=None, claims_left="none", review=None,
                               session="steerable-motion-orchestrator", as_role=as_role)
        with mock.patch.object(dev, "_dev_carried_marker", return_value=None), \
                mock.patch.object(dev, "_dev_carried_card_releases", return_value={"18"}), \
                mock.patch.object(dev, "_dev_card_repositories", return_value={"astrid-agent"}), \
                mock.patch.object(dev, "_dev_prior_landing",
                                  side_effect=lambda c, r, repo, sha: (repo, sha, "release/18/main")), \
                mock.patch.object(dev, "_dev_landing_receipt",
                                  side_effect=lambda c, r, receipt, sha: receipt), \
                mock.patch.object(dev, "_dev_close_session", return_value="steerable-motion-orchestrator"), \
                mock.patch.object(dev, "_dev_board", return_value={"number": 4869, "state": "open"}):
            return dev._dev_close_landed(SimpleNamespace(root=Path(".")), ctx, row, args, [])

    def test_upgrades_a_hand_recorded_cell_in_place(self):
        progress = (f"[x] landed {self.DEV}@{self.SHA} on main (PR #5871, head 8496d77c); "
                    "hand-recorded")
        _, _, _, upgraded, _ = self.close(progress)
        self.assertEqual(
            upgraded,
            f"[x] landed {self.DEV}@{self.SHA} on release/18/main; accepted receipt "
            "https://github.com/banodoco/astrid-dev/pull/5871; READY-PROOF none; claims left: none")

    def test_upgrades_a_short_recorded_sha_that_prefixes_the_full_sha(self):
        progress = f"[x] landed {self.DEV}@bc8b451b1a77 on main; hand-recorded"
        _, _, _, upgraded, _ = self.close(progress)
        self.assertIn(f"landed {self.DEV}@{self.SHA} on release/18/main", upgraded)

    def test_a_manager_close_still_refuses_an_already_closed_hand_recorded_cell(self):
        progress = (f"[x] landed {self.DEV}@{self.SHA} on main (PR #5871, head 8496d77c); "
                    "hand-recorded")
        with self.assertRaisesRegex(ValueError, "already closed"):
            self.close(progress, as_role=None)

    def test_an_orchestrator_upgrade_refuses_a_sha_the_cell_does_not_name(self):
        progress = f"[x] landed {self.DEV}@{'0' * 40} on main; hand-recorded"
        with self.assertRaisesRegex(ValueError, "already closed"):
            self.close(progress)

    def test_a_canonical_cell_is_still_verified_not_upgraded(self):
        progress = (f"[x] landed {self.DEV}@{self.SHA} on release/18/main; accepted receipt "
                    "https://github.com/banodoco/astrid-dev/pull/5871; READY-PROOF none; "
                    "claims left: none")
        # A canonical landing cell is accepted as-is (no upgrade needed); a wrong SHA is refused.
        _, _, _, kept, _ = self.close(progress, as_role=None)
        self.assertEqual(kept, progress)
        with self.assertRaisesRegex(ValueError, "already closed"):
            self.close(progress, landed_sha="0" * 40, as_role=None)


class DevPackVenuePairsTests(unittest.TestCase):
    """`_dev_pack_venue_pairs` gives each pack proof venue its own integration branch.

    A pack with a release main (`Steerable-Motion`) lands on `release/<N>/main`; a pack without one
    (`poms_packs`) lands on `main` and pins its approved PR commits
    (releases/18/briefs/steerable-motion.md, "Pack-PR proof venue"). Before this both mapped to
    `release/<N>/main`, so `task close` refused a `banodoco/poms_packs` card with "cannot resolve
    the recorded plan branch banodoco/poms_packs:release/18/main" (#7914340948).
    """

    MERGE = "6acd920966d6b3f93bbbd61ae50f705ad867885d"

    def context(self):
        return SimpleNamespace(
            repository="banodoco/astrid-dev", release=18, number=143,
            branch_record=("`banodoco/astrid-agent: release/18/plan-143`; "
                           "`banodoco/astrid-dev: release/18/plan-143`, "
                           "Steerable-Motion and poms_packs by pack PR"))

    def row(self, scope):
        return SimpleNamespace(task_id="RT-1", outcome="RT-1 Retake workflow", scope=scope)

    def test_poms_packs_maps_to_main_and_steerable_motion_to_the_release_main(self):
        import otto_dev as dev

        ctx = self.context()
        self.assertEqual(dev._dev_pack_venue_pairs(ctx, self.row("pack in poms_packs 81dcf0b4")),
                         {"banodoco/poms_packs": "main"})
        self.assertEqual(dev._dev_pack_venue_pairs(ctx, self.row("Steerable-Motion h3/ recipe")),
                         {"banodoco/steerable-motion": "release/18/main"})
        self.assertEqual(dev._dev_pack_venue_pairs(
            ctx, self.row("Steerable-Motion and poms_packs by pack PR")),
            {"banodoco/steerable-motion": "release/18/main", "banodoco/poms_packs": "main"})
        self.assertEqual(dev._dev_pack_venue_pairs(ctx, self.row("banodoco/astrid-agent only")), {})

    def test_merge_repository_resolves_a_poms_packs_merge_on_main(self):
        import otto_dev as dev
        from unittest import mock

        ctx, row = self.context(), self.row("poms_packs 81dcf0b4 Retake")

        def fake_api(method, path):
            # The merge exists only in the pack repository, as it does on GitHub.
            if path == f"/repos/banodoco/poms_packs/commits/{self.MERGE}":
                return {"sha": self.MERGE}
            raise ValueError(f"gh api GET {path} failed without credentials http=404")

        with mock.patch.object(dev, "_dev_api", side_effect=fake_api):
            repository, branch = dev._dev_merge_repository(ctx, self.MERGE, None, row)
        self.assertEqual((repository, branch), ("banodoco/poms_packs", "main"))

    def test_branch_pairs_recognizes_pack_short_names(self):
        import otto_dev as dev

        ctx = SimpleNamespace(
            repository="banodoco/astrid-dev", release=19, number=157,
            branch_record=("Steerable-Motion: `release/19/plan-157` "
                           "(cut from `release/19/main@29cd2d7b89`, pack PR); "
                           "astrid-dev: `release/19/plan-157` (not yet cut)"))
        self.assertEqual(dev._dev_branch_pairs(ctx), {
            "banodoco/steerable-motion": "release/19/plan-157",
            "banodoco/astrid-dev": "release/19/plan-157",
        })
        poms_ctx = SimpleNamespace(
            repository="banodoco/astrid-dev", release=19, number=157,
            branch_record="poms_packs: `release/19/plan-157`; astrid-dev: `release/19/plan-157`")
        self.assertEqual(dev._dev_branch_pairs(poms_ctx), {
            "banodoco/poms_packs": "release/19/plan-157",
            "banodoco/astrid-dev": "release/19/plan-157",
        })

    def test_finding_rows_accepts_per_repo_split_cards_when_bare_row_absent(self):
        import otto_dev as dev

        r1_rt = SimpleNamespace(task_id="R1.1-runtime")
        r1_ag = SimpleNamespace(task_id="R1.1-agent")
        r1_6 = SimpleNamespace(task_id="R1.6")
        ctx = SimpleNamespace(rows=[r1_rt, r1_ag, r1_6])
        self.assertEqual(dev._dev_finding_rows(ctx, "R1.1"), [r1_rt, r1_ag])
        self.assertEqual(dev._dev_finding_rows(ctx, "R1.6"), [r1_6])
        with self.assertRaisesRegex(ValueError, "expected exactly one card 'R1.2'"):
            dev._dev_finding_rows(ctx, "R1.2")
        dup_ctx = SimpleNamespace(rows=[r1_rt, SimpleNamespace(task_id="R1.1-runtime")])
        with self.assertRaisesRegex(ValueError, "duplicate split finding cards for 'R1.1'"):
            dev._dev_finding_rows(dup_ctx, "R1.1")

    def test_verified_review_record_reconciles_per_repo_split_findings(self):
        import otto_dev as dev
        from unittest import mock

        head = "a" * 40
        base = "b" * 40
        link = "https://github.com/banodoco/astrid-dev/issues/6316#issuecomment-1"
        ruling = "https://github.com/banodoco/astrid-dev/issues/4080#issuecomment-2"
        finding = {"outcome": "Fix boundary", "route": "X", "depends on": "EA-2g",
                   "scope": "Runtime + Agent", "focused proof": "pytest", "blocking": "yes"}
        marker = "<!-- otto:plan:125:review:R:round:1:verdict -->"
        review = SimpleNamespace(
            task_id="R", outcome="R Final review",
            progress=(f"[x] rounds used: 1 of 1; reviewer: rev-1; "
                      f"repository: banodoco/astrid-runtime; reviewed: {base}...{head}; "
                      f"verdict: HOLD {link}; findings: R1.1"))
        r1_rt = SimpleNamespace(
            task_id="R1.1-runtime", route="X", depends_on="EA-2g", scope="Runtime",
            proof="pytest rt", progress="[x] merged " + "c" * 40,
            outcome=f"Fix boundary (Runtime half) rescoped by {ruling}")
        r1_ag = SimpleNamespace(
            task_id="R1.1-agent", route="X", depends_on="EA-2g", scope="Agent",
            proof="pytest ag", progress="[x] merged " + "d" * 40,
            outcome=f"Fix boundary (Agent half) rescoped by {ruling}")
        ctx = SimpleNamespace(number=125, rows=[review, r1_rt, r1_ag])
        board = SimpleNamespace(number=6316)
        msg = SimpleNamespace(run="r19", from_session="rev-1", from_role="reviewer",
                              body=f"HOLD {head}\n\n{marker}")

        with (mock.patch.object(dev, "_dev_review_row", return_value=(review, 1, 1)),
              mock.patch.object(dev, "_dev_verdict_post", return_value=({"body": msg.body}, board)),
              mock.patch.object(dev, "_dev_verdict_document", return_value=(msg, "HOLD", [finding])),
              mock.patch.object(dev, "_dev_board_run", return_value="r19"),
              mock.patch.object(dev, "_dev_marked_link", return_value=link),
              mock.patch.object(dev, "_dev_message_link", return_value=link),
              mock.patch.object(dev, "_dev_finding_rescoped",
                                side_effect=lambda _c, r: "rescoped by" in r.outcome),
              mock.patch.object(dev, "_dev_closed",
                                side_effect=lambda r, _c: r.progress.startswith("[x]"))):
            self.assertEqual(
                dev._dev_verified_review_record(SimpleNamespace(), ctx, board, review),
                [("banodoco/astrid-runtime", head)])
            # Missing rescoped-by on one split part refuses.
            r1_ag.outcome = "Fix boundary (Agent half)"
            with self.assertRaisesRegex(ValueError, "R1.1-agent: finding card fields differ"):
                dev._dev_verified_review_record(SimpleNamespace(), ctx, board, review)
            # Open split part refuses even when rescoped.
            r1_ag.outcome = f"Fix boundary (Agent half) rescoped by {ruling}"
            r1_ag.progress = "[ ] waiting"
            with self.assertRaisesRegex(ValueError, "R1.1-agent: finding needs a merged or declined"):
                dev._dev_verified_review_record(SimpleNamespace(), ctx, board, review)


class DevMergeRepositoryTransientErrorTests(unittest.TestCase):
    """A transient Dev API failure is never reported as a missing commit (#5476, RM#22/8137747536).

    `_dev_merge_repository` searched the plan's recorded repositories and swallowed every
    `ValueError`, so one broker blip refused all seven Plan 142 `R1.x` cards with
    `CHECK [142] R1.x: unmerged dependencies … merge <sha> is not a commit in the plan's
    recorded repositories`, nearly writing that verdict into `tasks.md` (`#4869/8137630724`).
    """

    MERGE = "a" * 40

    def _ctx(self):
        return SimpleNamespace(repository="banodoco/astrid-agent", number=142)

    def test_a_genuine_404_still_continues_to_the_next_recorded_repository(self):
        import otto_dev
        from unittest import mock

        pairs = {"banodoco/astrid-agent": "release/19/plan-142",
                 "banodoco/astrid-app": "release/19/plan-142"}

        def api(method, path):
            if path == f"/repos/banodoco/astrid-app/commits/{self.MERGE}":
                return {"sha": self.MERGE}
            raise ValueError(f"gh api GET {path} failed without credentials http=404")

        with mock.patch.object(otto_dev, "_dev_branch_pairs", return_value=pairs), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            self.assertEqual(otto_dev._dev_merge_repository(self._ctx(), self.MERGE),
                             ("banodoco/astrid-app", "release/19/plan-142"))

    def test_a_transport_failure_propagates_instead_of_reading_as_a_missing_commit(self):
        import otto_dev
        from unittest import mock

        pairs = {"banodoco/astrid-agent": "release/19/plan-142"}

        def api(method, path):
            raise ValueError(f"gh api GET {path} failed http=503 attempt=2 elapsed=1.00s")

        with mock.patch.object(otto_dev, "_dev_branch_pairs", return_value=pairs), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            with self.assertRaises(ValueError) as caught:
                otto_dev._dev_merge_repository(self._ctx(), self.MERGE)
        self.assertIn("http=503", str(caught.exception))
        self.assertNotIn("is not a commit", str(caught.exception))

    def test_a_404_when_no_recorded_repository_holds_the_merge_is_still_refused(self):
        import otto_dev
        from unittest import mock

        pairs = {"banodoco/astrid-agent": "release/19/plan-142"}

        def api(method, path):
            raise ValueError(f"gh api GET {path} failed without credentials http=404")

        with mock.patch.object(otto_dev, "_dev_branch_pairs", return_value=pairs), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            with self.assertRaisesRegex(ValueError, "is not a commit in the plan's recorded"):
                otto_dev._dev_merge_repository(self._ctx(), self.MERGE)


class DevPackVenueReviewRangesTests(unittest.TestCase):
    """`_dev_review_ranges` honors `_DEV_PACK_VENUES` for recorded pack-PR venues (#7924606772)."""

    def _init_repo(self, path, origin_url):
        import subprocess

        path.mkdir(parents=True, exist_ok=True)

        def run(*args):
            result = subprocess.run(["git", *args], cwd=path, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result.stdout.strip()

        run("init", "-q", "-b", "main")
        run("config", "user.name", "Test")
        run("config", "user.email", "test@example.com")
        run("remote", "add", "origin", origin_url)
        return run

    def _commit(self, run, filename, content, message, *, parent=None, orphan=False):
        if orphan:
            run("checkout", "--orphan", "tmp-orphan")
            run("rm", "-rf", "--ignore-unmatch", ".")
        elif parent is not None:
            run("checkout", "-q", "--detach", parent)
        tree_file = Path(run("rev-parse", "--show-toplevel")) / filename
        tree_file.write_text(content, encoding="utf-8")
        run("add", filename)
        run("commit", "-q", "-m", message)
        return run("rev-parse", "HEAD")

    def test_review_ranges_accepts_steerable_motion_and_poms_packs_pack_pr_venues(self):
        import otto_dev as dev

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agent = root / "astrid-agent"
            sm = root / "Steerable-Motion"
            poms = root / "poms_packs"

            agent_git = self._init_repo(agent, "https://github.com/banodoco/astrid-agent.git")
            agent_base = self._commit(agent_git, "a.txt", "1\n", "agent base")
            agent_head = self._commit(agent_git, "a.txt", "2\n", "agent work", parent=agent_base)
            agent_git("update-ref", "refs/remotes/origin/release/18/plan-140", agent_head)

            # Steerable-Motion has an unrelated legacy origin/main AND a clean-start origin/release/18/main.
            sm_git = self._init_repo(sm, "https://github.com/banodoco/Steerable-Motion.git")
            legacy_main = self._commit(sm_git, "legacy.txt", "old\n", "legacy main")
            sm_git("update-ref", "refs/remotes/origin/main", legacy_main)
            sm_base = self._commit(sm_git, "pack.txt", "base\n", "r18 base", orphan=True)
            sm_head = self._commit(sm_git, "pack.txt", "sm2\n", "sm2 merge", parent=sm_base)
            sm_later = self._commit(sm_git, "pack.txt", "ex8\n", "other plan pack PR", parent=sm_head)
            sm_git("update-ref", "refs/remotes/origin/release/18/main", sm_later)

            # poms_packs lands directly on origin/main.
            poms_git = self._init_repo(poms, "https://github.com/banodoco/poms_packs.git")
            poms_base = self._commit(poms_git, "p.txt", "1\n", "poms base")
            poms_head = self._commit(poms_git, "p.txt", "2\n", "poms work", parent=poms_base)
            poms_later = self._commit(poms_git, "p.txt", "3\n", "poms later", parent=poms_head)
            poms_git("update-ref", "refs/remotes/origin/main", poms_later)

            ctx = SimpleNamespace(
                repository="banodoco/astrid-dev",
                release=18,
                number=140,
                branch_record=("`banodoco/astrid-agent: release/18/plan-140`; "
                               "`banodoco/astrid-app: release/18/plan-140`; "
                               "`banodoco/astrid-dev: release/18/plan-140`, "
                               "Steerable-Motion and poms_packs by pack PR"),
            )
            ws = SimpleNamespace(root=root)
            args = SimpleNamespace(
                repository="banodoco/astrid-agent",
                base=agent_base,
                head=agent_head,
                checkout=str(agent),
                range=[
                    f"banodoco/Steerable-Motion={sm_base}...{sm_head}={sm}",
                    f"banodoco/poms_packs={poms_base}...{poms_head}={poms}",
                ],
            )
            ranges = dev._dev_review_ranges(ws, ctx, args)
            self.assertEqual(
                {repo: (base, head) for repo, (base, head, _) in ranges.items()},
                {
                    "banodoco/astrid-agent": (agent_base, agent_head),
                    "banodoco/steerable-motion": (sm_base, sm_head),
                    "banodoco/poms_packs": (poms_base, poms_head),
                },
            )

            # Legacy origin/main head is NOT an ancestor of origin/release/18/main and must be refused.
            bad_legacy = SimpleNamespace(
                repository="banodoco/astrid-agent",
                base=agent_base,
                head=agent_head,
                checkout=str(agent),
                range=[f"banodoco/Steerable-Motion={legacy_main}...{legacy_main}={sm}"],
            )
            with self.assertRaisesRegex(ValueError, "origin/release/18/main"):
                dev._dev_review_ranges(ws, ctx, bad_legacy)

            # A plan that does NOT declare Steerable-Motion by pack PR still refuses it.
            no_pack_ctx = SimpleNamespace(
                repository="banodoco/astrid-dev",
                release=18,
                number=140,
                branch_record="`banodoco/astrid-agent: release/18/plan-140`",
            )
            with self.assertRaisesRegex(ValueError, "no recorded plan branch for banodoco/steerable-motion"):
                dev._dev_review_ranges(ws, no_pack_ctx, SimpleNamespace(
                    repository="banodoco/astrid-agent",
                    base=agent_base,
                    head=agent_head,
                    checkout=str(agent),
                    range=[f"banodoco/Steerable-Motion={sm_base}...{sm_head}={sm}"],
                ))

            # Canonical direct release-main landing (`task close --pr`) is accepted by author evidence.
            sm_row = SimpleNamespace(
                task_id="SM-2",
                depends_on="none",
                progress=(f"[x] landed banodoco/steerable-motion@{sm_head} on release/18/main; "
                          "accepted receipt https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-1; "
                          "READY-PROOF https://github.com/banodoco/astrid-dev/issues/4873#issuecomment-2; "
                          "claims left: none"),
            )
            rs1_row = SimpleNamespace(task_id="RS1", depends_on="SM-2", progress="[ ] (rounds used: 0 of 1)")
            ctx.rows = [sm_row, rs1_row]
            authors = dev._dev_review_author_evidence(ws, ctx, rs1_row, ranges, {"number": 4873})
            self.assertEqual(authors, set())


class DevReviewRangeProbeTests(unittest.TestCase):
    """`_dev_review_ranges_holding` answers range membership from local history, never a fetching
    ancestry probe.

    On the R19 review host (Git 2.43) each `git merge-base --is-ancestor` in a partial clone lazily
    fetches a foreign checkout's missing object (~2 s), so probing every supplied checkout for every
    covered merge exceeded the tool timeout and read the covered merge as "not in the reviewed
    range" (`review start 128 R`, #5476/8096557477, #5476/8097785175).
    """

    def _init_repo(self, path, origin_url):
        import subprocess

        path.mkdir(parents=True, exist_ok=True)

        def run(*args):
            result = subprocess.run(["git", *args], cwd=path, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result.stdout.strip()

        run("init", "-q", "-b", "main")
        run("config", "user.name", "Test")
        run("config", "user.email", "test@example.com")
        run("remote", "add", "origin", origin_url)
        return run

    def _commit(self, run, filename, content, message, *, parent=None):
        if parent is not None:
            run("checkout", "-q", "--detach", parent)
        tree_file = Path(run("rev-parse", "--show-toplevel")) / filename
        tree_file.write_text(content, encoding="utf-8")
        run("add", filename)
        run("commit", "-q", "-m", message)
        return run("rev-parse", "HEAD")

    def test_membership_is_read_from_the_owning_range_without_a_fetching_ancestry_probe(self):
        import subprocess
        from unittest import mock

        import otto_dev as dev

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            agent = root / "astrid-agent"
            runtime = root / "astrid-runtime"
            agent_git = self._init_repo(agent, "https://github.com/banodoco/astrid-agent.git")
            agent_base = self._commit(agent_git, "a.txt", "1\n", "agent base")
            covered = self._commit(agent_git, "a.txt", "2\n", "covered merge", parent=agent_base)
            agent_head = self._commit(agent_git, "a.txt", "3\n", "agent head", parent=covered)
            runtime_git = self._init_repo(runtime, "https://github.com/banodoco/astrid-runtime.git")
            runtime_base = self._commit(runtime_git, "r.txt", "1\n", "runtime base")
            runtime_head = self._commit(runtime_git, "r.txt", "2\n", "runtime head",
                                        parent=runtime_base)
            ranges = {
                "banodoco/astrid-agent": (agent_base, agent_head, agent),
                "banodoco/astrid-runtime": (runtime_base, runtime_head, runtime),
            }
            real = dev._dev_git

            def git(root_, *command):
                # The R19 host: a fetching ancestry probe in a partial clone exceeds the tool
                # timeout; a local commit walk is answered from history the checkout already has.
                if command[:2] == ("merge-base", "--is-ancestor"):
                    return subprocess.CompletedProcess(command, 124, "",
                                                       "timed out after 30 seconds")
                return real(root_, *command)

            with mock.patch.object(dev, "_dev_git", side_effect=git):
                found = dev._dev_review_ranges_holding(ranges, covered)
                self.assertEqual([repo for repo, _ in found], ["banodoco/astrid-agent"])
                # A named repository is probed alone: a foreign checkout is never walked.
                self.assertEqual(
                    [repo for repo, _ in dev._dev_review_ranges_holding(
                        ranges, runtime_head, "banodoco/astrid-runtime")],
                    ["banodoco/astrid-runtime"])


class DevPlanMergedIntoReleaseTests(unittest.TestCase):
    """task close accepts the plan branch merged into release/<N>/main, and nothing else ahead of it."""

    REPOSITORY = "banodoco/astrid-agent"
    TIP = "d" * 40
    MERGE = "e" * 40
    OTHER = "f" * 40
    RELEASE_TIP = "a" * 40

    def merged(self, parents, ancestor_status="ahead", release_tip=RELEASE_TIP):
        import otto_dev
        from unittest import mock
        from unittest import mock

        def api(method, path):
            if "/compare/" in path:
                return {"status": ancestor_status, "base_commit": {"sha": self.MERGE},
                        "merge_base_commit": {"sha": self.MERGE}}
            return {"sha": self.MERGE, "parents": [{"sha": sha} for sha in parents]}

        ctx = SimpleNamespace(release=17)
        with mock.patch.object(otto_dev, "_dev_api", side_effect=api), \
                mock.patch.object(otto_dev, "_dev_remote_tip", return_value=release_tip) as tip:
            found = otto_dev._dev_plan_merged_into_release(ctx, self.REPOSITORY, self.MERGE, self.TIP)
        tip.assert_called_once_with(self.REPOSITORY, "release/17/main")
        return found

    def test_the_plan_tip_merged_into_the_release_branch_counts(self):
        self.assertTrue(self.merged(["5" * 40, self.TIP]))

    def test_a_commit_without_the_plan_tip_as_a_parent_does_not_count(self):
        self.assertFalse(self.merged(["5" * 40, self.OTHER]))

    def test_a_commit_off_the_release_branch_or_with_no_release_branch_does_not_count(self):
        self.assertFalse(self.merged(["5" * 40, self.TIP], ancestor_status="diverged"))
        self.assertFalse(self.merged(["5" * 40, self.TIP], release_tip=None))

    def test_the_cut_lookup_is_shared_with_the_cut_check(self):
        import otto_dev
        from unittest import mock
        import release_carry
        from unittest import mock

        page = ("# Release 17\n\n## Branches\n\n"
                "| Repository | Branch | Role | Cut at | State |\n| --- | --- | --- | --- | --- |\n"
                f"| astrid-agent | \x60release/17/main\x60 | release | {'c' * 40} | open |\n")
        ctx = SimpleNamespace(release=17, repository="banodoco/astrid-dev")
        with mock.patch.object(release_carry, "open_pages", return_value={17: page}):
            workspace = SimpleNamespace(root=Path("."))
            self.assertEqual(otto_dev._dev_release_cut(workspace, ctx, self.REPOSITORY), "c" * 40)
            self.assertIsNone(otto_dev._dev_release_cut(workspace, ctx, "banodoco/astrid-runtime"))


class DevPlanCompleteLandingTests(unittest.TestCase):
    """Plan complete reads astrid-dev records on main and a product plan tip already on the release branch."""

    DEV = "banodoco/astrid-dev"
    AGENT = "banodoco/astrid-agent"
    DEV_TIP = "1" * 40
    AGENT_TIP = "2" * 40
    RELEASE_TIP = "3" * 40
    DEV_MERGE = "4" * 40
    AGENT_MERGE = "5" * 40
    DEV_MAIN_TIP = "6" * 40
    PLAN = "# Demo\n\n**Status:** active\n\n## Completion\n\nProof.\n"

    def complete(self, prs, *, dev_base="main", product_base="main", release_tip=RELEASE_TIP,
                 contained=True, cut_contains=False, dev_main_tip=DEV_MAIN_TIP,
                 rows=None, reviewed=None):
        """Run the plan-complete guard against a two-repository plan record.

        The review row records both repositories; only astrid-dev holds closed
        task merges, so the product repository's plan tip comes from the review
        record alone.
        """
        import otto_dev
        from unittest import mock

        calls = []

        def api(method, path):
            calls.append(path)
            pull = re.fullmatch(r"/repos/([^/]+/[^/]+)/pulls/(\d+)", path)
            if pull:
                repository = pull[1]
                product = repository == self.AGENT
                return {
                    "merged": True,
                    "merge_commit_sha": self.AGENT_MERGE if product else self.DEV_MERGE,
                    "head": {"ref": "release/18/plan-137",
                             "sha": self.AGENT_TIP if product else self.DEV_TIP,
                             "repo": {"full_name": repository}},
                    "base": {"ref": product_base if product else dev_base,
                             "repo": {"full_name": repository}}}
            if path.endswith("/git/ref/heads/release/18/main"):
                if release_tip is None:
                    raise ValueError("404 branch is gone")
                return {"ref": "refs/heads/release/18/main",
                        "object": {"type": "commit", "sha": release_tip}}
            if path == f"/repos/{self.DEV}/git/ref/heads/main":
                if dev_main_tip is None:
                    raise ValueError("404 branch is gone")
                return {"ref": "refs/heads/main",
                        "object": {"type": "commit", "sha": dev_main_tip}}
            comparison = re.fullmatch(
                r"/repos/[^/]+/[^/]+/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})\?per_page=1", path)
            if comparison:
                base = comparison[1] if contained else "9" * 40
                return {"status": "ahead" if contained else "diverged",
                        "base_commit": {"sha": base}, "merge_base_commit": {"sha": base}}
            comments = re.fullmatch(r"/repos/[^/]+/[^/]+/issues/\d+/comments\?per_page=100&page=1", path)
            if comments:
                # The plan's own board is readable and carries no MERGED post, so it closes
                # nothing: `plan complete` reads it for a close whose tick is not on main yet.
                return []
            raise AssertionError(f"unexpected API read {method} {path}")

        ctx = SimpleNamespace(
            workspace=SimpleNamespace(root=Path(".")), path=Path("plans/137-demo"),
            number=137, release=18, repository=self.DEV,
            branch_record=("banodoco/astrid-dev: release/18/plan-137 into main; "
                           "banodoco/astrid-agent: release/18/plan-137 into release/18/main"),
            plan=self.PLAN, inputs="", tasks="", fields={"Status": "active"},
            rows=rows if rows is not None
            else [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome="")])
        reviewed = reviewed if reviewed is not None else [(self.DEV, self.DEV_TIP), (self.AGENT, self.AGENT_TIP)]
        outcome = SimpleNamespace(error=None, calls=calls)
        with mock.patch.object(otto_dev, "_dev_context", return_value=ctx), \
                mock.patch.object(otto_dev, "_dev_board",
                                  return_value={"number": 1, "state": "open"}), \
                mock.patch.object(otto_dev, "_dev_verified_review_record",
                                  return_value=reviewed), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api), \
                mock.patch.object(otto_dev, "_dev_cut_contains",
                                  side_effect=lambda *_: cut_contains) as cut:
            try:
                _, _, plan, evidence = otto_dev._dev_complete_state(
                    SimpleNamespace(root=Path(".")), SimpleNamespace(pr=list(prs)))
            except ValueError as exc:
                outcome.error = str(exc)
            else:
                outcome.plan, outcome.evidence = plan, evidence
            outcome.cuts = cut.call_count
        return outcome

    def test_a_product_plan_still_needs_at_least_one_plan_pr(self):
        outcome = self.complete([])
        self.assertIn("omit --pr only for a Dev-only release plan", outcome.error)

    def test_astrid_dev_records_land_on_main_whatever_the_recorded_cut(self):
        # The recorded astrid-dev Cut at does not contain the merge, and the
        # records repository never lands a plan PR on release/<N>/main.
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"])
        self.assertIsNone(outcome.error)
        self.assertEqual(outcome.cuts, 0)
        self.assertIn(f"https://github.com/{self.DEV}/pull/4651", outcome.evidence)
        self.assertIn("**Status:** done", outcome.plan)
        self.assertIn(f"**Completion evidence:** {outcome.evidence}", outcome.plan)

    def test_a_row_carried_to_a_later_release_needs_no_close_of_its_own(self):
        """Plan 86's `TF-0` was carried to Release 20 by the owner (`R19-TI-86-TF0-TO-R20`), so the
        plan completes for Release 19 with only that row unclosed on its own; the landing loop
        refused it at the `close-task step 4` check (#5476/8281489728)."""
        rows = [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
                SimpleNamespace(task_id="TF-0", outcome="", progress=(
                    "Release 20 (owner, 29 Dec 2026; continue fresh) — [ ] waiting on Release 20: "
                    "carried (R19-TI-86-TF0-TO-R20, #4076/8201573456); needs Plan 85 MS-2, "
                    "Plan 77 SL-7"))]
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], rows=rows)
        self.assertIsNone(outcome.error)

    def test_a_product_repository_without_a_plan_pr_needs_its_recorded_tip_on_the_release_branch(self):
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"])
        self.assertIsNone(outcome.error)
        self.assertIn(f"https://github.com/{self.AGENT}/compare/{self.AGENT_TIP}...{self.RELEASE_TIP}",
                      outcome.evidence)
        self.assertIn(f"/repos/{self.AGENT}/git/ref/heads/release/18/main", outcome.calls)

    def test_a_product_tip_off_the_release_branch_or_a_missing_release_branch_is_refused(self):
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], contained=False)
        self.assertEqual(outcome.error,
                         f"{self.AGENT}: R: reviewed head {self.AGENT_TIP} is not on release/18/main")
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], release_tip=None)
        self.assertEqual(outcome.error,
                         f"{self.AGENT}: no release/18/main holds the plan's work")

    def test_the_records_repository_sources_are_verified_on_main_without_a_plan_pr(self):
        # The records repository (astrid-dev) lands its plan records on `main`, so it records no
        # plan PR even in a two-repository plan: its recorded sources must already be on `main`.
        outcome = self.complete([f"https://github.com/{self.AGENT}/pull/1042"],
                                product_base="release/18/main")
        self.assertIsNone(outcome.error)
        self.assertIn(f"/repos/{self.DEV}/git/ref/heads/main", outcome.calls)
        self.assertIn(f"https://github.com/{self.DEV}/compare/{self.DEV_TIP}...{self.DEV_MAIN_TIP}",
                      outcome.evidence)

    def test_a_records_repository_source_off_main_is_refused(self):
        outcome = self.complete([f"https://github.com/{self.AGENT}/pull/1042"],
                                product_base="release/18/main", contained=False)
        self.assertEqual(
            outcome.error,
            f"{self.DEV}: R: reviewed head {self.DEV_TIP} is not on main")

    def test_a_product_plan_pr_still_lands_on_the_release_branch(self):
        prs = [f"https://github.com/{self.DEV}/pull/4651",
               f"https://github.com/{self.AGENT}/pull/1042"]
        self.assertIsNone(self.complete(prs, product_base="release/18/main").error)
        outcome = self.complete(prs)
        self.assertEqual(
            outcome.error,
            f"{self.AGENT}: plan PR is not merged from release/18/plan-137 into release/18/main")

    def test_a_landed_row_on_main_verifies_its_source_without_a_merged_marker(self):
        # A records-only row lands on `main` and names it (`plans/32-generation-placement-targets`
        # R18-0): it is closed, but it carries no `merged <40-hex>`.
        sha = "a" * 40
        rows = [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
                SimpleNamespace(task_id="B1",
                                progress=(f"[x] landed {self.DEV}@{sha} on main; "
                                          f"proof https://github.com/{self.DEV}/actions/runs/1; "
                                          "accepted receipt https://github.com/x/1; "
                                          "READY-PROOF https://github.com/x/2"), outcome="")]
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], rows=rows)
        self.assertIsNone(outcome.error)
        # The landed source is verified: astrid-dev names it, and its plan PR source head is DEV_TIP.
        self.assertIn(f"/repos/{self.DEV}/compare/{sha}...{self.DEV_TIP}?per_page=1", outcome.calls)

    def test_a_proof_only_row_with_its_receipts_needs_no_product_merge(self):
        # Plan 129 OCD-12: proof-only work pushes nothing, so it records no source. Both the
        # board's `accepted receipt` and its `READY-PROOF` are named.
        rows = [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
                SimpleNamespace(task_id="P1",
                                progress=("[x] proof-only, nothing pushed; "
                                          "accepted receipt https://github.com/x/1; "
                                          "READY-PROOF https://github.com/x/2"), outcome="")]
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], rows=rows)
        self.assertIsNone(outcome.error)

    def test_a_proof_only_row_with_no_ready_proof_link_closes_on_its_accepted_receipt(self):
        """Plan 86's `TF-4.6` (#4076/8284524176): `task close 86 TF-4.6 --receipt <url>
        --claims-left …` with no `--ready-proof` writes the documented `(READY-PROOF none)` line,
        which `plan complete` then refused as a bare claim — the row the sanctioned close had just
        written. Seven live proof-only rows across plans 31, 63, 87, 91 and 141 carry the same
        spelling, so each would refuse its plan's completion the same way."""
        rows = [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
                SimpleNamespace(task_id="P1",
                                progress=("[x] proof-only, nothing pushed; "
                                          "accepted receipt https://github.com/x/1; "
                                          "READY-PROOF none; claims left: none stated"),
                                outcome="")]
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], rows=rows)
        self.assertIsNone(outcome.error)

    def test_a_proof_only_row_with_no_ready_proof_field_still_needs_a_closed_task_merge(self):
        # `none` is a value of the `READY-PROOF` field, not a licence to omit it: a proof-only row
        # that names its accepted receipt but no `READY-PROOF` field at all is still a bare claim.
        rows = [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
                SimpleNamespace(task_id="P1",
                                progress=("[x] proof-only, nothing pushed; "
                                          "accepted receipt https://github.com/x/1"),
                                outcome="")]
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], rows=rows)
        self.assertEqual(outcome.error,
                         "P1: plan completion needs an exact closed task merge (close-task step 4)")

    def test_a_bare_proof_only_claim_still_needs_a_closed_task_merge(self):
        rows = [SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
                SimpleNamespace(task_id="P1",
                                progress="[x] proof-only, nothing pushed; READY-PROOF https://github.com/x/2",
                                outcome="")]
        outcome = self.complete([f"https://github.com/{self.DEV}/pull/4651"], rows=rows)
        self.assertEqual(outcome.error,
                         "P1: plan completion needs an exact closed task merge (close-task step 4)")

    def test_a_records_release_name_with_no_cut_needs_no_missing_source(self):
        # Fault #7978248866: Plan 12 keeps `astrid-dev: release/18/plan-12`, a name the release
        # record never cuts, while every task row merged in the product repository. The records
        # repository records no source there and needs none.
        reviewed = [(self.AGENT, self.AGENT_TIP)]
        outcome = self.complete([f"https://github.com/{self.AGENT}/pull/1042"],
                                product_base="release/18/main", reviewed=reviewed)
        self.assertIsNone(outcome.error)

    def test_plan_landing_names_main_for_records_and_standalone_plans(self):
        import otto_dev

        ctx = SimpleNamespace(release=18, repository=self.DEV)
        self.assertEqual(otto_dev._dev_plan_landing(ctx, self.DEV, "release/18/plan-137"), "main")
        self.assertEqual(otto_dev._dev_plan_landing(ctx, self.AGENT, "release/18/plan-137"),
                         "release/18/main")
        self.assertEqual(otto_dev._dev_plan_landing(ctx, self.AGENT, "project/137-demo"), "main")


class DevPlanCompleteDevOnlyTests(unittest.TestCase):
    """Plan 106: a Dev-only plan whose only recorded repository is the records repository.

    The release record reserves its astrid-dev `release/<N>/plan-<P>` name for records only
    ("Planning PRs target main"), so such a plan lands its evidence straight on `main` and
    records no plan PR. Its recorded sources must then already be on `main`. Nothing here
    relaxes a plan that names any product repository.
    """

    DEV = "banodoco/astrid-dev"
    AGENT = "banodoco/astrid-agent"
    DEV_TIP = "1" * 40
    AGENT_TIP = "2" * 40
    MAIN_TIP = "3" * 40
    FI_MERGE = "4" * 40
    PLAN = "# Demo\n\n**Status:** active\n\n## Completion\n\nProof.\n"

    def complete(self, *, branch_record=None, reviewed=None, main_tip=MAIN_TIP, contained=True,
                 prs=(), rows=None):
        import otto_dev
        from unittest import mock

        calls = []

        def api(method, path):
            calls.append(path)
            if path == f"/repos/{self.DEV}/git/ref/heads/main":
                if main_tip is None:
                    raise ValueError("404 branch is gone")
                return {"ref": "refs/heads/main", "object": {"type": "commit", "sha": main_tip}}
            pull = re.fullmatch(r"/repos/([^/]+/[^/]+)/pulls/(\d+)", path)
            if pull:
                return {"merged": True, "merge_commit_sha": self.FI_MERGE,
                        "head": {"ref": "release/19/plan-106", "sha": self.DEV_TIP,
                                 "repo": {"full_name": pull[1]}},
                        "base": {"ref": "main", "repo": {"full_name": pull[1]}}}
            if re.fullmatch(r"/repos/[^/]+/[^/]+/pulls/\d+/files\?per_page=100", path):
                return [{"filename": "plans/106-demo/plan.md"},
                        {"filename": "plans/106-demo/tasks.md"}]
            comparison = re.fullmatch(
                r"/repos/[^/]+/[^/]+/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})\?per_page=1", path)
            if comparison:
                base = comparison[1] if contained else "9" * 40
                return {"status": "ahead" if contained else "diverged",
                        "base_commit": {"sha": base}, "merge_base_commit": {"sha": base}}
            comments = re.fullmatch(r"/repos/[^/]+/[^/]+/issues/\d+/comments\?per_page=100&page=1", path)
            if comments:
                # The plan's own board is readable and carries no MERGED post, so it closes
                # nothing: `plan complete` reads it for a close whose tick is not on main yet.
                return []
            raise AssertionError(f"unexpected API read {method} {path}")

        ctx = SimpleNamespace(
            workspace=SimpleNamespace(root=Path(".")), path=Path("plans/106-demo"),
            number=106, release=19, repository=self.DEV,
            branch_record=branch_record
            or f"banodoco/astrid-dev: release/19/plan-106 into main",
            plan=self.PLAN, inputs="", tasks="", fields={"Status": "active"},
            rows=rows if rows is not None else [
                SimpleNamespace(task_id="FI-1", progress=f"[x] merged {self.FI_MERGE}", outcome=""),
                SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome="")])
        outcome = SimpleNamespace(error=None, calls=calls)
        with mock.patch.object(otto_dev, "_dev_context", return_value=ctx), \
                mock.patch.object(otto_dev, "_dev_board",
                                  return_value={"number": 1, "state": "open"}), \
                mock.patch.object(otto_dev, "_dev_verified_review_record",
                                  return_value=reviewed or [(self.DEV, self.DEV_TIP)]), \
                mock.patch.object(otto_dev, "_dev_merge_repository",
                                  return_value=(self.DEV, "release/19/plan-106")), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            try:
                _, _, plan, evidence = otto_dev._dev_complete_state(
                    SimpleNamespace(root=Path(".")), SimpleNamespace(pr=list(prs)))
            except ValueError as exc:
                outcome.error = str(exc)
            else:
                outcome.plan, outcome.evidence = plan, evidence
        return outcome

    def test_complete_parser_allows_verified_dev_only_evidence_without_a_plan_pr(self):
        import argparse
        import otto_dev

        parser = argparse.ArgumentParser()
        otto_dev._dev_complete_args(parser)
        flags = ["106", "--session", "demo", "--as", "orchestrator"]
        args = parser.parse_args(flags)
        self.assertEqual(args.pr, [])
        self.assertIsNone(self.complete(prs=args.pr).error)
        url = f"https://github.com/{self.DEV}/pull/5401"
        self.assertEqual(parser.parse_args(flags + ["--pr", url]).pr, [url])

    def test_no_pr_and_no_recorded_source_cannot_complete(self):
        rows = [SimpleNamespace(task_id="R1.1", progress="declined: withdrawn", outcome="")]
        outcome = self.complete(rows=rows)
        self.assertIn("omit --pr only for a Dev-only release plan", outcome.error)

    def test_a_dev_only_plan_completes_without_a_plan_pr_on_main(self):
        outcome = self.complete()
        self.assertIsNone(outcome.error)
        self.assertIn(f"/repos/{self.DEV}/git/ref/heads/main", outcome.calls)
        self.assertIn(f"https://github.com/{self.DEV}/compare/{self.DEV_TIP}...{self.MAIN_TIP}",
                      outcome.evidence)
        self.assertIn("**Status:** done", outcome.plan)

    def test_a_dev_only_plan_still_accepts_its_recorded_plan_pr(self):
        outcome = self.complete(prs=[f"https://github.com/{self.DEV}/pull/5401"])
        self.assertIsNone(outcome.error)
        self.assertIn(f"https://github.com/{self.DEV}/pull/5401", outcome.evidence)

    def test_a_dev_only_source_off_main_or_a_missing_main_is_refused(self):
        outcome = self.complete(contained=False)
        self.assertEqual(
            outcome.error,
            f"{self.DEV}: FI-1: closed task merge {self.FI_MERGE} is not on main")
        outcome = self.complete(main_tip=None)
        self.assertEqual(outcome.error, f"{self.DEV}: no main holds the plan's work")

    def test_a_dev_only_standalone_plan_still_needs_its_plan_pr(self):
        outcome = self.complete(branch_record="banodoco/astrid-dev: project/106-demo into main")
        self.assertEqual(outcome.error, f"missing merged plan PR for {self.DEV}")

    def test_a_product_repository_is_never_relaxed_by_the_records_rule(self):
        # The records repository lands on `main` and needs no plan PR, but a product repository
        # still needs its own merged plan PR or its recorded tip on release/19/main.
        records = ("banodoco/astrid-dev: release/19/plan-106 into main; "
                   "banodoco/astrid-agent: release/19/plan-106 into release/19/main")
        outcome = self.complete(branch_record=records, reviewed=[(self.DEV, self.DEV_TIP)])
        self.assertEqual(
            outcome.error,
            f"{self.AGENT}: no recorded task merge or reviewed head for plan completion")

    def test_a_dev_only_record_correction_finding_row_completes(self):
        # Fault #7907953943 (1): a Dev-only review-finding row closed by a record-only PR has no
        # product merge; plan completion must accept it, at the `_dev_dependency_record_correction` gate.
        rows = [
            SimpleNamespace(task_id="FI-1", progress=f"[x] merged {self.FI_MERGE}", outcome=""),
            SimpleNamespace(task_id="R1.1",
                            progress="[x] record correction landed in astrid-dev#5401: record fixed",
                            outcome="", scope="plans/106-demo/plan.md"),
            SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome=""),
        ]
        outcome = self.complete(rows=rows)
        self.assertIsNone(outcome.error)
        self.assertIn(f"/repos/{self.DEV}/pulls/5401/files?per_page=100", outcome.calls)

    def test_a_dev_only_combined_record_correction_completes_without_a_plan_pr(self):
        # Fault #8102680466: Plan 106's fourteen findings were fixed in ONE combined record-only
        # PR (#5401: `evidence/fi-*.md` + `tasks.md`). A finding row's Scope names only its own
        # files, so no row bounds the PR, and a Dev-only records plan records no plan PR, so
        # `plan complete` must accept it with no `--pr` at all.
        rows = [
            SimpleNamespace(task_id="R1.1",
                            progress="[x] record correction landed in astrid-dev#5401: resolved",
                            outcome="", scope="plans/106-demo/evidence/fi-2.md"),
            SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome="", scope=""),
        ]
        outcome = self.complete(rows=rows)
        self.assertIsNone(outcome.error)
        self.assertIn(f"/repos/{self.DEV}/pulls/5401/files?per_page=100", outcome.calls)

    def test_plan_complete_does_not_require_a_plan_pr_argument(self):
        # Fault #8102680466 (2): `_dev_complete_state` accepts an empty plan-PR list, but the CLI
        # made `--pr` required, so the Dev-only zero-PR path was unreachable from the command line.
        import argparse
        import otto_dev
        parser = argparse.ArgumentParser()
        otto_dev._dev_complete_args(parser)
        args = parser.parse_args(["106", "--session", "timeline-integration-orchestrator"])
        self.assertEqual(list(args.pr or []), [])

    def test_each_closed_row_keeps_its_own_landing_repository(self):
        # `plan complete` is a transition, so its per-row landing lookups are not the read-only
        # fast path; it now starts them together inside `_dev_reads_once` and reads each result
        # in order (#RM#1/8127446920). A mis-zip would record one row's repository for another:
        # two closed rows on two repositories must each keep its own source.
        import otto_dev
        from unittest import mock

        sha_dev, sha_agent = "a" * 40, "b" * 40
        repositories = {sha_dev: self.DEV, sha_agent: self.AGENT}
        agent_pr = "f" * 40
        tip, bogus = "e" * 40, "0" * 40

        def api(method, path):
            if path == f"/repos/{self.AGENT}/pulls/901":
                return {"merged": True, "merge_commit_sha": agent_pr,
                        "head": {"ref": "release/19/plan-106", "sha": agent_pr,
                                 "repo": {"full_name": self.AGENT}},
                        "base": {"ref": "release/19/main", "repo": {"full_name": self.AGENT}}}
            comparison = re.fullmatch(
                r"/repos/[^/]+/[^/]+/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})\?per_page=1", path)
            if comparison:
                return {"status": "ahead", "base_commit": {"sha": comparison[1]},
                        "merge_base_commit": {"sha": comparison[1]}}
            comments = re.fullmatch(r"/repos/[^/]+/[^/]+/issues/\d+/comments\?per_page=100&page=1", path)
            if comments:
                # The plan's own board is readable and carries no MERGED post, so it closes
                # nothing: `plan complete` reads it for a close whose tick is not on main yet.
                return []
            raise AssertionError(f"unexpected API read {method} {path}")

        ctx = SimpleNamespace(
            workspace=SimpleNamespace(root=Path(".")), path=Path("plans/106-demo"),
            number=106, release=19, repository=self.DEV,
            branch_record=("banodoco/astrid-dev: release/19/plan-106 into main; "
                           "banodoco/astrid-agent: release/19/plan-106 into release/19/main"),
            plan=self.PLAN, inputs="", tasks="", fields={"Status": "active"},
            rows=[SimpleNamespace(task_id="FI-1", progress=f"[x] merged {sha_dev}", outcome=""),
              SimpleNamespace(task_id="FI-2", progress=f"[x] merged {sha_agent}", outcome=""),
              # A finding row the loop closes at the record-correction guard, before its
              # `merged <sha>` token is read; its landing lookup must never fail the run.
              SimpleNamespace(task_id="R1.1",
                              progress=f"[x] record correction landed in astrid-dev#5401: "
                                       f"replaced the build merged {bogus}",
                              outcome="", scope="plans/106-demo/plan.md"),
              SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome="")])
        seen = {}

        def landing(context, merge, run=None, row=None):
            seen[row.task_id] = merge
            return repositories[merge], "release/19/plan-106"

        with mock.patch.object(otto_dev, "_dev_context", return_value=ctx), \
                mock.patch.object(otto_dev, "_dev_board",
                                  return_value={"number": 1, "state": "open"}), \
                mock.patch.object(otto_dev, "_dev_verified_review_record", return_value=[]), \
                mock.patch.object(otto_dev, "_dev_merge_repository", side_effect=landing), \
                mock.patch.object(otto_dev, "_dev_dependency_record_correction",
                                  side_effect=lambda _ctx, row: row.task_id == "R1.1"), \
                mock.patch.object(otto_dev, "_dev_record_correction_merge", return_value=sha_dev), \
                mock.patch.object(otto_dev, "_dev_plan_contained_in", return_value=tip), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            _, _, plan, evidence = otto_dev._dev_complete_state(
                SimpleNamespace(root=Path(".")),
                SimpleNamespace(pr=[f"https://github.com/{self.AGENT}/pull/901"]))
        self.assertEqual(seen, {"FI-1": sha_dev, "FI-2": sha_agent, "R1.1": bogus})
        self.assertIn(f"https://github.com/{self.DEV}/compare/{sha_dev}...{tip}", evidence)
        self.assertIn(f"https://github.com/{self.AGENT}/pull/901", evidence)
        self.assertIn("**Status:** done", plan)


class DevPlanCompleteMultiRepoRecordCorrectionTests(unittest.TestCase):
    """Plan 12: a multi-repository plan whose records repository records a `release/<N>/plan-<P>`
    branch the release record never cuts.

    `releases/18.md` states "astrid-dev records land on `main`; the astrid-dev `release/18/main`
    entries reserve names only". The brief still records `astrid-dev: release/18/plan-12`, so the
    plan is not Dev-only, and its records repository lands its records on `main` — never on a
    synthetic `release/18/plan-12`. Its last closed row is a review finding repaired only by a
    record-only PR (`astrid-dev#4117`) that touched `inputs.md` alone, ticking `tasks.md` in a
    separate progress PR. Fault #7978248866.
    """

    DEV = "banodoco/astrid-dev"
    AGENT = "banodoco/astrid-agent"
    DEV_TIP = "1" * 40          # R18-0's reviewed head on the records repository
    AGENT_TIP = "2" * 40        # the product repository's reviewed head
    DEV_MERGE = "4" * 40        # the record correction's merged commit on astrid-dev main
    AGENT_MERGE = "5" * 40      # the product plan PR's merge commit
    MAIN_TIP = "6" * 40         # astrid-dev main after the record correction landed
    RELEASE_TIP = "7" * 40      # astrid-agent release/18/main after the plan PR
    PLAN = "# Demo\n\n**Status:** active\n\n## Completion\n\nProof.\n"

    def complete(self, *, prs, record_correction_files):
        """Run the plan-complete guard against Plan 12's recorded two-repository shape."""
        import otto_dev
        from unittest import mock

        calls = []

        def api(method, path):
            calls.append(path)
            pull = re.fullmatch(r"/repos/([^/]+/[^/]+)/pulls/(\d+)", path)
            if pull:
                repository = pull[1]
                product = repository == self.AGENT
                if not product and pull[2] == "4117":
                    # The record-only PR: merged into astrid-dev main, head a records branch.
                    return {"merged": True, "merge_commit_sha": self.DEV_MERGE,
                            "head": {"ref": "record/12/r18-0", "sha": self.DEV_TIP,
                                     "repo": {"full_name": repository}},
                            "base": {"ref": "main", "repo": {"full_name": repository}}}
                return {"merged": True,
                        "merge_commit_sha": self.AGENT_MERGE if product else self.DEV_MERGE,
                        "head": {"ref": "release/18/plan-12",
                                 "sha": self.AGENT_TIP if product else self.DEV_TIP,
                                 "repo": {"full_name": repository}},
                        "base": {"ref": "release/18/main" if product else "main",
                                 "repo": {"full_name": repository}}}
            if re.fullmatch(r"/repos/[^/]+/[^/]+/pulls/\d+/files\?per_page=100", path):
                return [{"filename": name} for name in record_correction_files]
            if path == f"/repos/{self.DEV}/git/ref/heads/main":
                return {"ref": "refs/heads/main", "object": {"type": "commit", "sha": self.MAIN_TIP}}
            if path == f"/repos/{self.AGENT}/git/ref/heads/release/18/main":
                return {"ref": "refs/heads/release/18/main",
                        "object": {"type": "commit", "sha": self.RELEASE_TIP}}
            comparison = re.fullmatch(
                r"/repos/[^/]+/[^/]+/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})\?per_page=1", path)
            if comparison:
                return {"status": "ahead", "base_commit": {"sha": comparison[1]},
                        "merge_base_commit": {"sha": comparison[1]}}
            comments = re.fullmatch(r"/repos/[^/]+/[^/]+/issues/\d+/comments\?per_page=100&page=1", path)
            if comments:
                # The plan's own board is readable and carries no MERGED post, so it closes
                # nothing: `plan complete` reads it for a close whose tick is not on main yet.
                return []
            raise AssertionError(f"unexpected API read {method} {path}")

        ctx = SimpleNamespace(
            workspace=SimpleNamespace(root=Path(".")), path=Path("plans/12-multiple-inference-routes"),
            number=12, release=18, repository=self.DEV,
            branch_record=("banodoco/astrid-dev: release/18/plan-12 into main; "
                           "banodoco/astrid-agent: release/18/plan-12 into release/18/main"),
            plan=self.PLAN, inputs="", tasks="", fields={"Status": "active"},
            rows=[
                SimpleNamespace(task_id="R18-0",
                                progress="[x] record correction landed in astrid-dev#4117: "
                                         "inputs corrected; tasks ticked in a progress PR",
                                outcome="", scope="plans/12-multiple-inference-routes/inputs.md"),
                SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome="",
                                scope=""),
            ])
        outcome = SimpleNamespace(error=None, calls=calls)
        with mock.patch.object(otto_dev, "_dev_context", return_value=ctx), \
                mock.patch.object(otto_dev, "_dev_board",
                                  return_value={"number": 4088, "state": "open"}), \
                mock.patch.object(otto_dev, "_dev_verified_review_record",
                                  return_value=[(self.AGENT, self.AGENT_TIP)]), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            try:
                _, _, plan, evidence = otto_dev._dev_complete_state(
                    SimpleNamespace(root=Path(".")), SimpleNamespace(pr=list(prs)))
            except ValueError as exc:
                outcome.error = str(exc)
            else:
                outcome.plan, outcome.evidence = plan, evidence
        return outcome

    def test_a_multi_repo_plan_whose_records_repo_lands_on_main_completes(self):
        # The recorded astrid-dev plan branch is a release name the release record reserves for
        # records only, so the records repository lands on main; its closed record-correction row
        # must be proven as an astrid-dev merge, not left unrecorded.
        outcome = self.complete(
            prs=[f"https://github.com/{self.AGENT}/pull/901"],
            record_correction_files=["plans/12-multiple-inference-routes/inputs.md"])
        self.assertIsNone(outcome.error)
        self.assertIn(f"/repos/{self.DEV}/pulls/4117/files?per_page=100", outcome.calls)
        self.assertIn(f"/repos/{self.DEV}/git/ref/heads/main", outcome.calls)
        # The records repository lands on main without a plan PR: its evidence is the
        # record-correction merge on main, and the product PR is named directly.
        self.assertIn(f"https://github.com/{self.DEV}/compare/{self.DEV_MERGE}...{self.MAIN_TIP}",
                      outcome.evidence)
        self.assertIn(f"https://github.com/{self.AGENT}/pull/901", outcome.evidence)
        self.assertIn("**Status:** done", outcome.plan)

    def test_a_record_correction_touching_only_inputs_is_accepted(self):
        # Fault #7978248866 (3): astrid-dev#4117 changed only inputs.md, ticking tasks.md in a
        # separate progress PR; `changed` is a subset of the finding's scoped records, not equal.
        outcome = self.complete(
            prs=[f"https://github.com/{self.AGENT}/pull/901"],
            record_correction_files=["plans/12-multiple-inference-routes/inputs.md"])
        self.assertIsNone(outcome.error)

    def test_a_record_correction_touching_a_foreign_file_is_still_refused(self):
        # The upper bound is the finding's own scoped plan records; anything else is never accepted.
        outcome = self.complete(
            prs=[f"https://github.com/{self.AGENT}/pull/901"],
            record_correction_files=["plans/12-multiple-inference-routes/inputs.md",
                                     "scripts/otto_dev.py"])
        self.assertIn("files do not exactly match", outcome.error)

    def test_a_record_correction_touching_nested_evidence_md_is_accepted(self):
        # Fault #8023620119 (otto-dev-rglob): nested plan evidence files (`evidence/<subdir>/*.md`)
        # sit inside the plan directory and must be accepted when named in the finding's Scope.
        import otto_dev, tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / "plans/54-warm-latency/evidence/2026-12-23-phase1-design/README.md"
            nested.parent.mkdir(parents=True)
            nested.write_text("# Design\n", encoding="utf-8")
            ctx = SimpleNamespace(
                workspace=SimpleNamespace(root=root), path=Path("plans/54-warm-latency"),
                number=54, release=19, repository=self.DEV)
            row = SimpleNamespace(
                task_id="RS1.6",
                progress="[x] record correction landed in astrid-dev#5850: design note updated",
                scope="plans/54-warm-latency/evidence/2026-12-23-phase1-design/README.md; plans/54-warm-latency/tasks.md")

            def api(method, path):
                if path == f"/repos/{self.DEV}/pulls/5850":
                    return {"merged": True, "merge_commit_sha": self.DEV_MERGE,
                            "base": {"ref": "main", "repo": {"full_name": self.DEV}}}
                if path == f"/repos/{self.DEV}/git/ref/heads/main":
                    return {"object": {"sha": self.MAIN_TIP}}
                if path == f"/repos/{self.DEV}/pulls/5850/files?per_page=100":
                    return [{"filename": "plans/54-warm-latency/evidence/2026-12-23-phase1-design/README.md"},
                            {"filename": "plans/54-warm-latency/tasks.md"}]
                if path == f"/repos/{self.DEV}/compare/{self.DEV_MERGE}...{self.MAIN_TIP}?per_page=1":
                    return {"status": "ahead", "base_commit": {"sha": self.DEV_MERGE},
                            "merge_base_commit": {"sha": self.DEV_MERGE}}
                raise AssertionError(f"unexpected API read {method} {path}")

            with mock.patch.object(otto_dev, "_dev_api", side_effect=api):
                self.assertTrue(otto_dev._dev_dependency_record_correction(ctx, row))
                # A combined record-only PR resolves several findings at once (#5401 fixed
                # fourteen across `evidence/fi-*.md` and `tasks.md`), so a row whose Scope names
                # only one file still accepts any subset of the plan's records directory.
                combined_row = SimpleNamespace(
                    task_id="RS1.6",
                    progress="[x] record correction landed in astrid-dev#5850: design note updated",
                    scope="plans/54-warm-latency/plan.md")
                self.assertTrue(otto_dev._dev_dependency_record_correction(ctx, combined_row))
                foreign_row = SimpleNamespace(
                    task_id="RS1.6",
                    progress="[x] record correction landed in astrid-dev#5850: design note updated",
                    scope="scripts/otto_dev.py")
                with mock.patch.object(
                        otto_dev, "_dev_api",
                        side_effect=lambda method, path: (
                            [{"filename": "plans/54-warm-latency/plan.md"},
                             {"filename": "scripts/otto_dev.py"}]
                            if path.endswith("/files?per_page=100") else api(method, path))):
                    with self.assertRaisesRegex(ValueError, "files do not exactly match"):
                        otto_dev._dev_dependency_record_correction(ctx, foreign_row)


class DevPlanCompleteRecordsRepoSourcesTests(unittest.TestCase):
    """Plan 125: a multi-repository plan whose records repository lands a row on `main` directly.

    `plan complete` collected a source only for the repositories `_dev_branch_pairs` lists — the
    plan's product repositories — so a closed row spelling its records landing
    `landed banodoco/astrid-dev@<40-hex> on main` (RS1.15) was refused with "no recorded plan
    branch for banodoco/astrid-dev" before its SHA was ever read. The records repository lands on
    `main` and records no plan branch in `Plans and order`, so its collected sources must be
    verified on `main` there instead (#4080/8234658689, item 2).
    """

    DEV = "banodoco/astrid-dev"
    AGENT = "banodoco/astrid-agent"
    RECORDS_SHA = "6bb40979ae781f17aeb5a6ee89c36cbd0e912bfc"  # RS1.15's landed row
    AGENT_TIP = "2" * 40      # the product repository's reviewed head
    AGENT_MERGE = "5" * 40    # the product plan PR's merge commit
    MAIN_TIP = "6" * 40       # astrid-dev main after the records landing
    PLAN = "# Demo\n\n**Status:** active\n\n## Completion\n\nProof.\n"

    def complete(self, *, records_on_main):
        """Run the plan-complete guard against Plan 125's recorded multi-repository shape."""
        import otto_dev
        from unittest import mock

        calls = []

        def api(method, path):
            calls.append(path)
            pull = re.fullmatch(r"/repos/([^/]+/[^/]+)/pulls/(\d+)", path)
            if pull:
                repository = pull[1]
                return {"merged": True, "merge_commit_sha": self.AGENT_MERGE,
                        "head": {"ref": "release/18/plan-125", "sha": self.AGENT_TIP,
                                 "repo": {"full_name": repository}},
                        "base": {"ref": "release/18/main", "repo": {"full_name": repository}}}
            if path == f"/repos/{self.DEV}/git/ref/heads/main":
                return {"ref": "refs/heads/main", "object": {"type": "commit", "sha": self.MAIN_TIP}}
            comparison = re.fullmatch(
                r"/repos/[^/]+/[^/]+/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})\?per_page=1", path)
            if comparison:
                # The records repository's landed SHA is on main only in the first case.
                base = comparison[1] if records_on_main else comparison[2]
                return {"status": "ahead" if records_on_main else "diverged",
                        "base_commit": {"sha": base}, "merge_base_commit": {"sha": base}}
            comments = re.fullmatch(r"/repos/[^/]+/[^/]+/issues/\d+/comments\?per_page=100&page=1", path)
            if comments:
                # The plan's own board is readable and carries no MERGED post, so it closes
                # nothing: `plan complete` only reads it for a close whose tick is not on main yet.
                return []
            raise AssertionError(f"unexpected API read {method} {path}")

        ctx = SimpleNamespace(
            workspace=SimpleNamespace(root=Path(".")), path=Path("plans/125-element-runtime-adapters"),
            number=125, release=18, repository=self.DEV,
            branch_record="banodoco/astrid-agent: release/18/plan-125 into release/18/main",
            plan=self.PLAN, inputs="", tasks="", fields={"Status": "active"},
            rows=[
                SimpleNamespace(task_id="RS1.15",
                                progress=f"[x] landed {self.DEV}@{self.RECORDS_SHA} on main; "
                                         "proof https://github.com/banodoco/astrid-dev/actions/runs/1; "
                                         "accepted receipt "
                                         "https://github.com/banodoco/astrid-dev/issues/2795#issuecomment-1; "
                                         "READY-PROOF none; claims left: record correction only; no code",
                                outcome="", scope="plans/125-element-runtime-adapters/inputs.md"),
                SimpleNamespace(task_id="R", progress="[x] rounds used: 1 of 1", outcome="", scope=""),
            ])
        outcome = SimpleNamespace(error=None, calls=calls)
        with mock.patch.object(otto_dev, "_dev_context", return_value=ctx), \
                mock.patch.object(otto_dev, "_dev_board",
                                  return_value={"number": 4088, "state": "open"}), \
                mock.patch.object(otto_dev, "_dev_verified_review_record",
                                  return_value=[(self.AGENT, self.AGENT_TIP)]), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            try:
                _, _, plan, evidence = otto_dev._dev_complete_state(
                    SimpleNamespace(root=Path(".")),
                    SimpleNamespace(pr=[f"https://github.com/{self.AGENT}/pull/901"]))
            except ValueError as exc:
                outcome.error = str(exc)
            else:
                outcome.plan, outcome.evidence = plan, evidence
        return outcome

    def test_a_records_repo_landed_row_on_main_completes(self):
        # The row names the records repository, which is not in `Plans and order`; its landed SHA
        # is verified on astrid-dev main and recorded as the same compare link.
        outcome = self.complete(records_on_main=True)
        self.assertIsNone(outcome.error)
        self.assertIn(f"/repos/{self.DEV}/git/ref/heads/main", outcome.calls)
        self.assertIn(f"https://github.com/{self.DEV}/compare/{self.RECORDS_SHA}...{self.MAIN_TIP}",
                      outcome.evidence)
        self.assertIn(f"https://github.com/{self.AGENT}/pull/901", outcome.evidence)
        self.assertIn("**Status:** done", outcome.plan)

    def test_a_records_repo_landed_sha_not_on_main_is_refused(self):
        # A records SHA main does not hold still has to fail, not be waved through by the
        # acceptance above.
        outcome = self.complete(records_on_main=False)
        self.assertIn("is not on main", outcome.error or "")


class DevRetainedScratchTests(unittest.TestCase):
    def setUp(self):
        import otto_dev as dev
        from unittest.mock import patch

        self.dev = dev
        self.repo, self.branch, self.sha = "banodoco/astrid-agent", "proof/116/combined", "a" * 40
        self.ctx = SimpleNamespace(number=116, release=17, workspace=None, repository="banodoco/astrid-dev",
                                   branch_record=f"{self.repo}: release/17/plan-116")
        self.row = SimpleNamespace(task_id="D-1", progress="[ ] holder: worker-1")
        self.message = SimpleNamespace(from_role="worker", from_session="worker-1", run="plan-run", message_type="READY-PROOF")
        self.board = {"number": 123}
        self.run = dict(head_branch=self.branch, head_sha=self.sha, head_repository={"full_name": self.repo},
                        status="completed", conclusion="success", path=".github/workflows/focused-proof.yml")
        self.url = f"https://github.com/{self.repo}/actions/runs/123"
        self.ready = f"READY-PROOF D-1 {self.repo} {self.branch} {self.sha} tests passed {self.url} claims left: CI"
        self.args = SimpleNamespace(ready_proof="https://github.com/banodoco/astrid-dev/issues/123#issuecomment-6",
                                    run=self.url, branch_retained=True)
        self.comments = [{"id": 5, "body": "type: STATUS\n\n<!-- otto:plan:116:task:D-1:holder:worker-1 -->"},
                         {"id": 6, "body": self.ready}]
        for name, value in (("_dev_comments", self.comments), ("_dev_board_run", "plan-run"),
                            ("_dev_parse_message", self.message), ("_dev_remote_tip", self.sha),
                            ("_dev_api", self.run)):
            self.enterContext(patch.object(dev, name, return_value=value))

    def close(self):
        self.message.body = self.comments[1]["body"]
        return self.dev._dev_close_scratch(self.ctx, self.board, self.row, self.repo, self.sha, self.args)

    def test_requires_card_plan_holder_and_live_reservation(self):
        self.assertEqual(self.close(), self.url)
        for old, new in (("D-1 ", ""), ("D-1", "D-2"), ("proof/116/", "proof/115/"),
                         ("proof/116/", "task/116/"), (self.repo, "banodoco/astrid-app"),
                         (self.sha, "b" * 40), ("runs/123", "runs/456")):
            with self.subTest(change=new), self.assertRaises(ValueError):
                self.comments[1]["body"] = self.ready.replace(old, new)
                self.close()
        self.comments[1]["body"] = self.ready
        self.message.from_session = "different-holder"
        with self.assertRaisesRegex(ValueError, "recorded holder"):
            self.close()
        self.message.from_session = "worker-1"
        self.comments.append({"id": 7, "body": "type: RELEASE\n\nRELEASE D-1 holder: worker-1"})
        with self.assertRaisesRegex(ValueError, "recorded holder"):
            self.close()

    def test_refuses_missing_or_moved_branch_and_mismatched_run(self):
        for tip in (None, "b" * 40):
            self.dev._dev_remote_tip.return_value = tip
            with self.subTest(tip=tip), self.assertRaisesRegex(ValueError, "live tip"):
                self.close()
        self.dev._dev_remote_tip.return_value = self.sha
        for changes in (dict(head_branch="other"), dict(head_sha="b" * 40), dict(status="in_progress"),
                        dict(conclusion="failure"), dict(path="other.yml"), dict(head_repository=None)):
            self.dev._dev_api.return_value = {**self.run, **changes}
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, "green focused proof"):
                self.close()

    def test_rejects_other_board_or_task_sha_and_keeps_task_accept_strict(self):
        self.args.task_sha = "b" * 40
        with self.assertRaisesRegex(ValueError, "exact merged commit"):
            self.close()
        self.args.task_sha = self.sha
        self.args.ready_proof = self.args.ready_proof.replace("issues/123", "issues/124")
        with self.assertRaisesRegex(ValueError, "recorded plan board"):
            self.close()
        self.assertFalse(self.dev._dev_names_task_branch(self.ctx, self.row, self.branch))


class DevDependsRangeTests(unittest.TestCase):
    # Plan 38's landing card depends on "38-01 to 38-09": "to" was read as prose, so the card
    # stayed READY "(check by hand: to)" and the cards between the ends were never checked.
    def dependencies(self, depends, ids):
        from otto_dev import _dev_dependencies

        rows = [SimpleNamespace(task_id=card, depends_on="—") for card in ids]
        row = SimpleNamespace(task_id="X-L", depends_on=depends)
        ctx = SimpleNamespace(rows=rows + [row])
        prose = []
        cards = [dep.task_id for dep in _dev_dependencies(ctx, row, prose)]
        return cards, prose

    def test_a_range_names_every_card_between_its_ends(self):
        ids = ["38-00", "38-01", "38-02", "38-03", "38-05", "38-09", "38-10", "38-RS", "38-L1"]
        self.assertEqual(self.dependencies("38-01 to 38-09", ids),
                         (["38-01", "38-02", "38-03", "38-05", "38-09"], []))
        self.assertEqual(self.dependencies("38-01 to 38-09, 38-RS, 38-L1", ids),
                         (["38-01", "38-02", "38-03", "38-05", "38-09", "38-RS", "38-L1"], []))
        self.assertEqual(self.dependencies("SR-1 through SR-3", ["SR-1", "SR-2", "SR-3", "SR-4"]),
                         (["SR-1", "SR-2", "SR-3"], []))
        self.assertEqual(self.dependencies("R1.2\u2013R1.4", ["R1.1", "R1.2", "R1.3", "R1.4"]),
                         (["R1.2", "R1.3", "R1.4"], []))
        self.assertEqual(self.dependencies("SP-9 to SP-11", ["SP-9", "SP-10", "SP-11", "SP-12"]),
                         (["SP-9", "SP-10", "SP-11"], []))
        self.assertEqual(self.dependencies("R1.1 to R1.2 where they receive an item", ["R1.1", "R1.2"]),
                         (["R1.1", "R1.2"], ["where they receive an item"]))

    def test_a_range_whose_ends_are_not_cards_stays_prose(self):
        self.assertEqual(self.dependencies("RN-1 to RN-3", ["RN-1", "RN-2"]),
                         (["RN-1"], ["to RN-3"]))
        self.assertEqual(self.dependencies("lines 1 to 9", ["RN-1"]), ([], ["lines 1 to 9"]))


class DevLaneBoardTitleTests(unittest.TestCase):
    """A plan that joined a lane keeps the release board it started on, through its recorded link."""

    def board(self, title, lane=True, recorded=3162):
        import otto_dev
        from unittest import mock
        from unittest import mock

        ctx = SimpleNamespace(repository="banodoco/astrid-dev", release=17, number=126,
                              path=Path("plans/126-timeline-statuses"),
                              lane={"lane": "h3"} if lane else None)
        issue = {"number": 3162, "title": title, "state": "open"}
        with mock.patch.object(otto_dev, "_dev_board_reference", return_value=recorded), \
                mock.patch.object(otto_dev, "_dev_api", return_value=issue):
            return otto_dev._dev_board(ctx)["number"]

    def test_a_lane_plan_reads_its_lane_or_its_own_release_board(self):
        self.assertEqual(self.board("board: lane h3 plan 126"), 3162)
        self.assertEqual(self.board("board: release 17 plan 126"), 3162)

    def test_another_plans_or_releases_board_is_still_refused(self):
        for title in ("board: release 17 plan 125", "board: release 16 plan 126", "board: lane core plan 126"):
            with self.assertRaisesRegex(ValueError, "does not resolve to the canonical board"):
                self.board(title)

    def test_a_plan_outside_a_lane_reads_only_its_release_board(self):
        self.assertEqual(self.board("board: release 17 plan 126", lane=False), 3162)
        with self.assertRaisesRegex(ValueError, "does not resolve to the canonical board"):
            self.board("board: lane h3 plan 126", lane=False)


class DevBoardReferenceTests(unittest.TestCase):
    """Outside a lane, a plan's board link comes from inputs.md: the `Board:` field, else the
    link Run start labels as the board, else Run start's bare links (Plan 124, 13 Dec 2026)."""

    ISSUES = "https://github.com/banodoco/astrid-dev/issues/"

    def reference(self, run_start, board=None):
        import otto_dev

        inputs = f"**Run start:** {run_start}\n" + (f"- **Board:** {board}\n" if board else "")
        ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=124, lane=None,
                              inputs=inputs, run_start=run_start)
        return otto_dev._dev_board_reference(ctx)

    def test_run_start_link_labelled_as_the_board_wins_over_where_the_plan_reports(self):
        run_start = (f"**Go:** Owner. [Lead GO]({self.ISSUES}2686#issuecomment-7383909372). "
                     f"The replacement uses #2757's HANDOVER. Board [#2757]({self.ISSUES}2757); "
                     f"reports to [#2696]({self.ISSUES}2696). **Workers:** none.")
        self.assertEqual(self.reference(run_start), 2757)
        self.assertEqual(self.reference(f"Plan 79's board is [#3240]({self.ISSUES}3240); "
                                        f"lane STATUS stays on [#2795]({self.ISSUES}2795)."), 3240)

    def test_the_board_field_wins_over_run_start_links(self):
        run_start = f"Board [#2757]({self.ISSUES}2757); reports to [#2696]({self.ISSUES}2696)."
        self.assertEqual(self.reference(run_start, board=f"{self.ISSUES}3300"), 3300)

    def test_one_bare_link_still_names_the_board_and_two_unlabelled_links_stay_ambiguous(self):
        import otto_dev

        self.assertEqual(self.reference(f"Lead go on [#2696]({self.ISSUES}2696)."), 2696)
        self.assertIsNone(self.reference(f"Ruling [here]({self.ISSUES}2696#issuecomment-1)."))
        for run_start in (f"[#2757]({self.ISSUES}2757) and [#2696]({self.ISSUES}2696)",
                          f"Board [#2757]({self.ISSUES}2757); board [#2696]({self.ISSUES}2696)"):
            with self.assertRaisesRegex(otto_dev._DevBoardError, "ambiguous recorded manager board link"):
                self.reference(run_start)
            # Still a ValueError, so every write command refuses it as before.
            with self.assertRaises(ValueError):
                self.reference(run_start)


class DevManagedBoardWriterTests(unittest.TestCase):
    """An enrolled managed board takes Otto's logical writer for a new post
    (#5476/8029661266); every other board keeps the native writer."""

    DOCUMENT = ("run: plan-run\n"
                "message_id: msg-1\n"
                "from: orchestrator\n"
                "from_session: o-1\n"
                "to: lead\n"
                "to_session: lead-1\n"
                "type: STATUS\n\n"
                "STATUS: the tick\n\n"
                "<!-- otto:message:msg-1 -->")

    def setUp(self):
        import otto_dev

        self.dev = otto_dev
        self.ctx = SimpleNamespace(repository="banodoco/astrid-dev")
        self.board = {"number": 4092}
        self.marker = "<!-- otto:message:msg-1 -->"

    def test_document_run_is_read_from_the_message_header(self):
        self.assertEqual(self.dev._dev_document_run(self.DOCUMENT), "plan-run")
        self.assertIsNone(self.dev._dev_document_run("no header here"))

    def test_managed_board_routes_a_new_post_through_the_logical_writer(self):
        from unittest import mock

        effect = SimpleNamespace(name="post", needed=lambda: False, apply=lambda: None)
        with mock.patch.object(self.dev, "_dev_comments", return_value=[]), \
             mock.patch.object(self.dev, "_dev_managed_board", return_value=True), \
             mock.patch("otto.effects.logical_board_comment", return_value=effect) as logical, \
             mock.patch("otto.effects.comment_issue", return_value=effect) as native:
            self.dev._dev_comment(self.ctx, self.board, self.DOCUMENT, self.marker)
        logical.assert_called_once_with("banodoco/astrid-dev", 4092, self.DOCUMENT,
                                        self.marker, run="plan-run")
        native.assert_not_called()

    def test_plain_board_still_takes_the_native_writer(self):
        from unittest import mock

        effect = SimpleNamespace(name="post", needed=lambda: False, apply=lambda: None)
        with mock.patch.object(self.dev, "_dev_comments", return_value=[]), \
             mock.patch.object(self.dev, "_dev_managed_board", return_value=False), \
             mock.patch("otto.effects.logical_board_comment", return_value=effect) as logical, \
             mock.patch("otto.effects.comment_issue", return_value=effect) as native:
            self.dev._dev_comment(self.ctx, self.board, self.DOCUMENT, self.marker)
        native.assert_called_once_with("banodoco/astrid-dev", 4092, self.DOCUMENT, self.marker)
        logical.assert_not_called()

    def test_enrollment_is_read_from_the_shared_routing_store(self):
        import os
        import sqlite3
        from unittest import mock

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "send.db"
            with sqlite3.connect(path) as db:
                db.execute("CREATE TABLE board_routing (kind TEXT NOT NULL, key TEXT NOT NULL, "
                           "value TEXT NOT NULL, PRIMARY KEY(kind,key))")
                db.execute("INSERT INTO board_routing VALUES (?,?,?)",
                           ("segment", "banodoco/astrid-dev#4092", '{"floor": 65}'))
            with mock.patch.dict(os.environ, {"OTTO_BOARD_SEND_STORE": str(path),
                                              "OTTO_BOARD_POSTER": "otto-dev"}):
                self.assertTrue(self.dev._dev_managed_board(self.ctx, self.board))
                self.assertFalse(self.dev._dev_managed_board(self.ctx, {"number": 5476}))
            # No store configured: never a managed board, so never a routing fault.
            with mock.patch.dict(os.environ, {"OTTO_BOARD_SEND_STORE": "",
                                              "OTTO_BOARD_POSTER": "otto-dev"}):
                self.assertFalse(self.dev._dev_managed_board(self.ctx, self.board))


class DevStaleSendRecoveryTests(unittest.TestCase):
    """`_dev_comment` recovers a stale, unconfirmed board send (#6515) but never
    a confirmed store row or a live differing marker."""

    DOCUMENT = ("run: plan-run\n"
                "message_id: msg-1\n"
                "from: orchestrator\n"
                "from_session: o-1\n"
                "to: lead\n"
                "to_session: lead-1\n"
                "type: STATUS\n\n"
                "STATUS: the tick\n\n"
                "<!-- otto:message:msg-1 -->")

    def setUp(self):
        import otto_dev

        self.dev = otto_dev
        self.ctx = SimpleNamespace(repository="banodoco/astrid-dev")
        self.board = {"number": 4092}
        self.marker = "<!-- otto:message:msg-1 -->"
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.store = Path(self.folder.name) / "send.db"

    def store_row(self, state, confirmation):
        import sqlite3

        with sqlite3.connect(self.store) as db:
            db.execute("CREATE TABLE IF NOT EXISTS sends (operation_id TEXT PRIMARY KEY, "
                       "binding TEXT NOT NULL, state TEXT NOT NULL, attempt_id TEXT, "
                       "confirmation TEXT, evidence TEXT)")
            db.execute("DELETE FROM sends WHERE operation_id=?", (self.marker,))
            db.execute("INSERT INTO sends VALUES (?,?,?,?,?,NULL)",
                       (self.marker, "{}", state, "attempt-1", confirmation))

    def inner(self, *, needed_error=None, apply_error=None):
        from otto.send import SendError

        def needed():
            if needed_error is not None:
                raise SendError(needed_error)
            return True

        def apply():
            if apply_error is not None:
                raise SendError(apply_error)
            return None

        return SimpleNamespace(name="post", needed=needed, apply=apply)

    @contextlib.contextmanager
    def comment_for(self, inner, comments=(), *, store_state=("attempted", None)):
        """`_dev_comment`'s effect, over a real temp store and a fixed board scan.

        The environment, the board scan and `_dev_api` stay mocked for the whole
        `with` body, so `needed()`/`apply()` read the same store the test seeded.
        """
        import os
        from unittest import mock

        if store_state is not None:
            self.store_row(*store_state)
        posted = []

        def api(method, endpoint, payload=None):
            posted.append((method, endpoint, payload))
            return dict(payload, id=77, html_url="https://github.com/banodoco/astrid-dev"
                                                 "/issues/4092#issuecomment-77")

        with mock.patch.dict(os.environ, {"OTTO_BOARD_SEND_STORE": str(self.store),
                                          "OTTO_BOARD_POSTER": "otto-dev"}), \
             mock.patch.object(self.dev, "_dev_comments", return_value=list(comments)), \
             mock.patch.object(self.dev, "_dev_managed_board", return_value=False), \
             mock.patch("otto.effects.comment_issue", return_value=inner), \
             mock.patch.object(self.dev, "_dev_api", api):
            yield self.dev._dev_comment(self.ctx, self.board, self.DOCUMENT, self.marker), posted

    def test_a_stale_unconfirmed_row_recovers_from_an_operation_collision(self):
        collision = self.inner(needed_error="operation-collision",
                               apply_error="operation-collision")
        with self.comment_for(collision) as (effect, posted):
            self.assertTrue(effect.needed())
            self.assertEqual(effect.apply(), "https://github.com/banodoco/astrid-dev"
                                             "/issues/4092#issuecomment-77")
            self.assertEqual([method for method, _, _ in posted], ["POST"])

    def test_a_stale_unconfirmed_row_recovers_from_a_missing_confirmation(self):
        with self.comment_for(self.inner(apply_error="confirmation")) as (effect, posted):
            self.assertTrue(effect.needed())
            self.assertEqual(effect.apply(), "https://github.com/banodoco/astrid-dev"
                                             "/issues/4092#issuecomment-77")
            self.assertEqual([method for method, _, _ in posted], ["POST"])

    def test_a_confirmed_store_row_still_refuses(self):
        from otto.send import SendError

        with self.comment_for(self.inner(needed_error="operation-collision"),
                              store_state=("confirmed", '{"provider_id": "1"}')) as (effect, posted):
            with self.assertRaises(SendError):
                effect.needed()
            self.assertEqual(posted, [])

    def test_a_live_marker_with_different_content_still_refuses(self):
        other = dict(id=55, html_url="https://github.com/banodoco/astrid-dev"
                                     "/issues/4092#issuecomment-55",
                     body=f"RELEASE D-1 holder: x\nreason: y\n\n{self.marker}")
        with self.assertRaisesRegex(ValueError, "marker already exists with different content"):
            with self.comment_for(self.inner(needed_error="operation-collision"),
                                  comments=[other]) as (effect, posted):
                effect.needed()

    def test_an_unconfigured_store_leaves_recovery_available(self):
        import os
        from unittest import mock

        with self.comment_for(self.inner(needed_error="operation-collision"),
                              store_state=None) as (effect, posted):
            with mock.patch.dict(os.environ, {"OTTO_BOARD_SEND_STORE": "",
                                              "OTTO_BOARD_POSTER": "otto-dev"}):
                self.assertTrue(effect.needed())
            self.assertEqual(posted, [])


class DevLabelledBoardTests(unittest.TestCase):
    """A plan outside a lane whose inputs.md labels its board link may use another board of its
    release (Plan 124 on #2757 `board: release 17 qualifier`, Lead, 13 Dec 2026)."""

    ISSUES = "https://github.com/banodoco/astrid-dev/issues/"

    def board(self, title, run_start=None, board=None):
        import otto_dev
        from unittest import mock

        if run_start is None:
            run_start = f"Board [#2757]({self.ISSUES}2757); reports to [#2696]({self.ISSUES}2696)."
        inputs = f"**Run start:** {run_start}\n" + (f"- **Board:** {board}\n" if board else "")
        ctx = SimpleNamespace(repository="banodoco/astrid-dev", release=17, number=124, lane=None,
                              path=Path("plans/124-release-17-qualification"),
                              inputs=inputs, run_start=run_start)
        issue = {"number": 2757, "title": title, "state": "open"}
        with mock.patch.object(otto_dev, "_dev_api", return_value=issue):
            return otto_dev._dev_board(ctx)["number"]

    def test_a_labelled_board_of_the_same_release_is_accepted(self):
        self.assertEqual(self.board("board: release 17 qualifier"), 2757)
        self.assertEqual(self.board("board: release 17 qualifier", run_start="Go: owner.",
                                    board=f"{self.ISSUES}2757"), 2757)
        self.assertEqual(self.board("board: release 17 plan 124"), 2757)

    def test_a_labelled_board_of_another_release_is_refused(self):
        import otto_dev

        for title in ("board: release 16 qualifier", "board: release 170 qualifier", "board: lane h3 plan 124",
                      "Release 17 qualification notes"):
            with self.assertRaisesRegex(otto_dev._DevBoardError,
                                        "does not resolve to the canonical board"):
                self.board(title)

    def test_an_unlabelled_link_still_needs_the_canonical_title(self):
        import otto_dev

        run_start = f"Lead go on [#2757]({self.ISSUES}2757)."
        self.assertEqual(self.board("board: release 17 plan 124", run_start=run_start), 2757)
        with self.assertRaisesRegex(otto_dev._DevBoardError, "does not resolve to the canonical board"):
            self.board("board: release 17 qualifier", run_start=run_start)


class DevOutsideLaneDispatcherTests(unittest.TestCase):
    """A plan with no lane of its own also takes the dispatcher named on a lane brief's Dispatcher
    line that lists its number (Plan 124 QJ-1 on the dependable line, Lead, 13 Dec 2026). Only the
    dispatcher role: the plan's manager keeps its rights and manager-only actions stay refused."""

    def setUp(self):
        from tempfile import TemporaryDirectory

        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "releases").mkdir()
        (self.root / "releases" / "17.md").write_text("# Release 17\n\n**Release lead:** `release-17-lead`\n",
                                                     encoding="utf-8")
        run_start = "**Go:** owner. **Accountable:** `r17-qualifier`. **Workers:** none."
        self.ctx = SimpleNamespace(workspace=SimpleNamespace(root=self.root), lane=None, number=124,
                                   release=17, inputs=f"**Run start:** {run_start}\n", plan="",
                                   run_start=run_start)

    def brief(self, lane, session, plans, release=16):
        path = self.root / "releases" / str(release) / "briefs" / f"{lane}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# Lane {lane}\n\n**Lane:** {lane}\n**Releases:** {release}, continuing in 17\n\n"
                        f"## Roles\n\n- **Orchestrator:** `{lane}-orchestrator`.\n"
                        f"- **Dispatcher:** `{session}` (on Cloud). Plans: {plans} (QJ-1 only). "
                        "At most 6 open writers and 4 new starts per tick.\n\n## Standing rulings\n",
                        encoding="utf-8")

    def role(self, session):
        import otto_dev

        return otto_dev._dev_task_claim_role(self.ctx, SimpleNamespace(session=session, holder="w-1"))

    def require(self, role, session):
        import otto_dev

        return otto_dev._dev_require_role(self.ctx.workspace, self.ctx, role, session)

    def test_a_listed_lane_dispatcher_claims_and_the_manager_still_does(self):
        self.brief("dependable", "dependable-orchestrator", "31, 35, and 124")
        self.brief("h3", "h3-orchestrator", "66, 67")
        self.assertEqual(self.role("dependable-orchestrator"), "dispatcher")
        self.assertEqual(self.require("dispatcher", "dependable-orchestrator"), "dependable-orchestrator")
        self.assertEqual(self.role("r17-qualifier"), "manager")
        self.assertEqual(self.require("manager", "r17-qualifier"), "r17-qualifier")
        # Only the dispatcher role: no manager, orchestrator or lead right comes with it.
        for role in ("manager", "orchestrator", "lead"):
            with self.assertRaisesRegex(ValueError, f"is not recorded for role {role}"):
                self.require(role, "dependable-orchestrator")

    def test_an_unlisted_session_is_refused(self):
        self.brief("dependable", "dependable-orchestrator", "31, 124")
        self.brief("h3", "h3-orchestrator", "66, 67")
        self.assertEqual(self.role("h3-orchestrator"), "manager")
        with self.assertRaisesRegex(ValueError, "'h3-orchestrator' is not recorded for role manager"):
            self.require(self.role("h3-orchestrator"), "h3-orchestrator")
        with self.assertRaisesRegex(ValueError, "is not recorded for role dispatcher"):
            self.require("dispatcher", "h3-orchestrator")

    def test_a_near_number_does_not_list_the_plan(self):
        import otto_dev

        self.brief("dependable", "dependable-orchestrator", "31, 1240")
        self.brief("h3", "h3-orchestrator", "12, 24 and 1124")
        self.assertEqual(otto_dev._dev_role_ids(self.ctx.workspace, self.ctx, "dispatcher"), set())
        self.assertEqual(self.role("dependable-orchestrator"), "manager")
        with self.assertRaisesRegex(ValueError, "is not recorded for role manager"):
            self.require("manager", "dependable-orchestrator")

    def test_two_lanes_listing_the_plan_refuse_as_ambiguous(self):
        import otto_dev

        self.brief("dependable", "dependable-orchestrator", "31, 124")
        self.brief("core", "core-orchestrator", "9, 124", release=17)
        for call in (lambda: otto_dev._dev_role_ids(self.ctx.workspace, self.ctx, "dispatcher"),
                     lambda: self.role("dependable-orchestrator"),
                     lambda: self.role("r17-qualifier")):
            with self.assertRaisesRegex(ValueError, "ambiguous dispatcher for plan 124"):
                call()

    def test_old_deployer_spellings_still_resolve(self):
        # A brief written before the rename keeps the Deployer label, and callers may
        # still pass the old role spelling; both resolve to the dispatcher.
        import otto_dev

        self.brief("dependable", "dependable-orchestrator", "31, 124")
        path = self.root / "releases" / "16" / "briefs" / "dependable.md"
        path.write_text(path.read_text(encoding="utf-8").replace(
            "- **Dispatcher:**", "- **Deployer:**", 1), encoding="utf-8")
        self.assertEqual(self.role("dependable-orchestrator"), "dispatcher")
        self.assertEqual(self.require("dispatcher", "dependable-orchestrator"), "dependable-orchestrator")
        self.assertEqual(self.require("deployer", "dependable-orchestrator"), "dependable-orchestrator")
        self.assertEqual(otto_dev._dev_role_ids(self.ctx.workspace, self.ctx, "deployer"),
                         otto_dev._dev_role_ids(self.ctx.workspace, self.ctx, "dispatcher"))


class DevDirectModeClaimTests(unittest.TestCase):
    """**Execution mode:** direct in a lane brief's Roles lets that brief's recorded
    orchestrator satisfy the manager guard for task claim on its own lane's plans —
    and nothing wider: another lane's orchestrator, a non-direct lane, and a brief
    recording both direct mode and a Dispatcher line all stay refused."""

    def ctx(self, orchestrator, number=135, *, direct=True, dispatcher=False,
            manager=False, extra_roles=""):
        roles = f"- **Orchestrator:** `{orchestrator}`.\n"
        if direct:
            roles += "- **Execution mode:** direct — the orchestrator holds the manager duties.\n"
        if manager:
            roles += f"- **Manager:** Plan {number} `manager-{number}`.\n"
        if dispatcher:
            roles += f"- **Dispatcher:** `lane-dispatcher`. Plans: {number}.\n"
        roles += extra_roles
        text = (f"# Lane brief — fixture\n\n**Lane:** fixture\n"
                f"**Orchestrator:** mailbox `{orchestrator}`\n\n## Roles\n\n{roles}\n"
                "## Standing rulings\n")
        return SimpleNamespace(
            workspace=SimpleNamespace(root=Path(".")),
            lane={"lane": "fixture", "plans": [{"label": "Plan", "path": "p", "release": 18}]},
            lane_text=text, number=number, release=18,
            path=Path(f"plans/{number}-fixture"), repository="banodoco/astrid-dev")

    def guard(self, ctx, session):
        import otto_dev
        from unittest import mock

        args = SimpleNamespace(plan=str(ctx.number), session=session, holder="worker-1",
                               card="D-1")
        with mock.patch.object(otto_dev, "_dev_context", return_value=ctx):
            return otto_dev._dev_task_claim_role_guard(ctx.workspace, args)

    def test_own_lane_orchestrator_satisfies_the_manager_claim_guard(self):
        import otto_dev

        ctx = self.ctx("fixes-orchestrator")
        self.assertTrue(otto_dev._dev_direct_mode(ctx))
        self.assertEqual(otto_dev._dev_task_claim_role(
            ctx, SimpleNamespace(session="fixes-orchestrator", holder="worker-1")), "manager")
        self.assertEqual(self.guard(ctx, "fixes-orchestrator"), [])
        # The release guard reads the same recorded orchestrator.
        self.assertEqual(otto_dev._dev_release_role(ctx.workspace, ctx, "fixes-orchestrator"),
                         "orchestrator")

    def test_another_lanes_orchestrator_is_refused_on_this_lanes_plan(self):
        import otto_dev

        ctx = self.ctx("agent-green-orchestrator", number=91)
        with self.assertRaisesRegex(ValueError, "'fixes-orchestrator' is not recorded for role manager"):
            self.guard(ctx, "fixes-orchestrator")
        self.assertEqual(self.guard(ctx, "agent-green-orchestrator"), [])

    def test_a_non_direct_lane_is_unchanged(self):
        import otto_dev

        ctx = self.ctx("fixes-orchestrator", direct=False)
        self.assertFalse(otto_dev._dev_direct_mode(ctx))
        with self.assertRaisesRegex(ValueError, "'fixes-orchestrator' is not recorded for role manager"):
            self.guard(ctx, "fixes-orchestrator")

    def test_direct_mode_with_a_dispatcher_line_is_not_direct(self):
        import otto_dev

        ctx = self.ctx("fixes-orchestrator", dispatcher=True)
        self.assertFalse(otto_dev._dev_direct_mode(ctx))
        with self.assertRaisesRegex(ValueError, "is not recorded for role dispatcher"):
            self.guard(ctx, "fixes-orchestrator")
        # The recorded dispatcher still passes its own guard.
        self.assertEqual(self.guard(ctx, "lane-dispatcher"), [])

    def test_only_one_direct_line_in_roles_records_direct_mode(self):
        from records import lane_direct_mode

        one = "## Roles\n\n- **Execution mode:** direct — itself.\n\n## Standing rulings\n"
        self.assertTrue(lane_direct_mode(one))
        self.assertFalse(lane_direct_mode(one.replace("direct", "dispatcher")))
        # A second line outside Roles is prose, not a second recording.
        self.assertTrue(lane_direct_mode(
            one + "\n## Context\n\n- **Execution mode:** direct.\n"))
        self.assertFalse(lane_direct_mode(one.replace(
            "- **Execution mode:** direct — itself.\n",
            "- **Execution mode:** direct — itself.\n- **Execution mode:** direct — itself.\n")))

    def test_direct_mode_with_a_recorded_manager_keeps_the_manager_guard(self):
        import otto_dev

        ctx = self.ctx("fixes-orchestrator", manager=True)
        self.assertTrue(otto_dev._dev_direct_mode(ctx))
        self.assertFalse(otto_dev._dev_direct_orchestrator(
            ctx.workspace, ctx, "fixes-orchestrator"))
        with self.assertRaisesRegex(ValueError, "'fixes-orchestrator' is not recorded for role manager"):
            self.guard(ctx, "fixes-orchestrator")
        # The recorded manager still passes the normal guard.
        self.assertEqual(self.guard(ctx, "manager-135"), [])

    def test_a_dispatcher_line_lane_dispatcher_returns_none_is_not_direct(self):
        import otto_dev

        variants = {
            "duplicate": ("- **Dispatcher:** `lane-dispatcher`. Plans: 135.\n"
                          "- **Dispatcher:** `second-dispatcher`. Plans: 135.\n"),
            "malformed": "- **Dispatcher:** lane-dispatcher, plans to be named.\n",
            "duplicate_deployer": ("- **Deployer:** `lane-dispatcher`. Plans: 135.\n"
                                   "- **Deployer:** `second-dispatcher`. Plans: 135.\n"),
        }
        for shape, lines in variants.items():
            with self.subTest(shape=shape):
                ctx = self.ctx("fixes-orchestrator", extra_roles=lines)
                self.assertIsNone(otto_dev._dev_dispatcher(ctx))
                self.assertFalse(otto_dev._dev_direct_mode(ctx))
                with self.assertRaisesRegex(ValueError, "is not recorded for role manager"):
                    self.guard(ctx, "fixes-orchestrator")


class DevReleaseBranchHeadTests(unittest.TestCase):
    """A RELEASE names the task branch head in the plan's code repository, not only in astrid-dev."""

    def head(self, tips_by_repository, pairs=("banodoco/astrid-agent", "banodoco/vibecomfy"),
             unreadable=("banodoco/vibecomfy",)):
        import otto_dev
        from unittest import mock
        from unittest import mock

        ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=67)
        row = SimpleNamespace(task_id="CS-3")

        def tips(ctx, row, repository):
            if repository in unreadable:
                raise RuntimeError("403")
            found = tips_by_repository.get(repository)
            return ["task/67/CS-3"], ([("task/67/CS-3", found)] if found else [])

        with mock.patch.object(otto_dev, "_dev_branch_pairs", return_value={p: "x" for p in pairs}), \
                mock.patch.object(otto_dev, "_dev_task_branch_tips", side_effect=tips):
            return otto_dev._dev_release_branch_head(ctx, row)

    def test_the_code_repository_branch_is_named_with_its_repository(self):
        self.assertEqual(self.head({"banodoco/astrid-agent": "1" * 40}, unreadable=()),
                         [("banodoco/astrid-agent:task/67/CS-3", "1" * 40)])

    def test_the_plan_repository_branch_keeps_its_bare_name(self):
        self.assertEqual(self.head({"banodoco/astrid-dev": "2" * 40}, pairs=("banodoco/astrid-dev",)),
                         [("task/67/CS-3", "2" * 40)])

    def test_no_branch_in_any_readable_repository_reads_none(self):
        self.assertEqual(self.head({}, unreadable=()), [("task/67/CS-3", "none")])

    def test_an_unreadable_repository_reads_unreadable_never_none(self):
        # Receipt 7469310332: a session that cannot read astrid-agent printed `none` for CS-3.
        self.assertEqual(self.head({}), [("banodoco/vibecomfy:task/67/CS-3", "unreadable")])
        self.assertEqual(self.head({}, unreadable=("banodoco/astrid-agent",), pairs=("banodoco/astrid-agent",)),
                         [("banodoco/astrid-agent:task/67/CS-3", "unreadable")])
        self.assertNotIn("none", [head for _, head in self.head({}, unreadable=("banodoco/astrid-dev",))])

    def test_a_card_in_two_repositories_names_each_head_on_its_own_pair(self):
        self.assertEqual(self.head({"banodoco/astrid-agent": "1" * 40, "banodoco/vibecomfy": "3" * 40},
                                   unreadable=()),
                         [("banodoco/astrid-agent:task/67/CS-3", "1" * 40),
                          ("banodoco/vibecomfy:task/67/CS-3", "3" * 40)])
        # One readable head and one unreadable repository: both are on the RELEASE.
        self.assertEqual(self.head({"banodoco/astrid-agent": "1" * 40}),
                         [("banodoco/astrid-agent:task/67/CS-3", "1" * 40),
                          ("banodoco/vibecomfy:task/67/CS-3", "unreadable")])


class DevLegacyReservationReleaseTests(unittest.TestCase):
    """`task release` replies to a legacy RESERVATION's GitHub comment id when `message_id` is absent."""

    LEGACY = (
        "run: r18-steerable-motion\n"
        "from: steerable-motion-orchestrator\n"
        "from_session: steerable-motion-deployer\n"
        "to: all\n"
        "type: STATUS\n\n"
        "RESERVATION SM-3 holder: steerable-motion-140-SM-3-cpu-1\n"
        "<!-- otto:plan:140:task:SM-3:holder:steerable-motion-140-SM-3-cpu-1 -->"
    )
    CANONICAL = (
        "run: r18-steerable-motion\n"
        "message_id: msg-sm3-canonical\n"
        "from: orchestrator\n"
        "from_session: steerable-motion-orchestrator\n"
        "to: all\n"
        "to_session: all\n"
        "type: STATUS\n"
        "reply_to: none\n\n"
        "RESERVATION SM-3 holder: steerable-motion-140-SM-3-cpu-2\n"
        "<!-- otto:plan:140:task:SM-3:holder:steerable-motion-140-SM-3-cpu-2 -->"
    )

    def test_canonical_reservation_keeps_its_message_id(self):
        import otto_dev
        from unittest import mock

        ws = SimpleNamespace(config=SimpleNamespace(board_type_extensions={}))
        ctx = SimpleNamespace(number=140)
        comments = [{"id": 7809826999, "body": self.CANONICAL}]
        with mock.patch.object(otto_dev, "_dev_comments", return_value=comments):
            self.assertEqual(
                otto_dev._dev_reservation_message_id(ws, ctx, {"number": 4873}, "SM-3",
                                                     "steerable-motion-140-SM-3-cpu-2"),
                "msg-sm3-canonical",
            )

    def test_legacy_reservation_without_message_id_falls_back_to_comment_id_and_answers_release(self):
        import otto_dev
        from unittest import mock

        ws = SimpleNamespace(config=SimpleNamespace(board_type_extensions={}))
        ctx = SimpleNamespace(number=140)
        holder = "steerable-motion-140-SM-3-cpu-1"
        reservation = {"id": 7809826938, "body": self.LEGACY}
        with mock.patch.object(otto_dev, "_dev_comments", return_value=[reservation]):
            self.assertEqual(
                otto_dev._dev_reservation_message_id(ws, ctx, {"number": 4873}, "SM-3", holder),
                "7809826938",
            )
            self.assertEqual(otto_dev._dev_open_reservation(ctx, {"number": 4873}, "SM-3"), holder)
        release = {
            "id": 7888999999,
            "body": (
                "run: r18-steerable-motion\n"
                "message_id: rel-sm3-1\n"
                "from: orchestrator\n"
                "from_session: steerable-motion-orchestrator\n"
                "to: all\n"
                "to_session: all\n"
                "type: RELEASE\n"
                "reply_to: 7809826938\n\n"
                f"RELEASE SM-3 holder: {holder}\n"
                "reason: superseded legacy reservation\n"
            ),
        }
        with mock.patch.object(otto_dev, "_dev_comments", return_value=[reservation, release]):
            self.assertIsNone(otto_dev._dev_open_reservation(ctx, {"number": 4873}, "SM-3"))
            self.assertEqual(
                otto_dev._dev_holder_reservations(ctx, {"number": 4873}, "SM-3", holder)[0][1],
                "7888999999",
            )

    def test_legacy_reservation_without_comment_id_still_raises(self):
        import otto_dev
        from unittest import mock

        ws = SimpleNamespace(config=SimpleNamespace(board_type_extensions={}))
        ctx = SimpleNamespace(number=140)
        holder = "steerable-motion-140-SM-3-cpu-1"
        with mock.patch.object(otto_dev, "_dev_comments", return_value=[{"body": self.LEGACY}]):
            with self.assertRaisesRegex(ValueError, "missing board header field 'message_id'"):
                otto_dev._dev_reservation_message_id(ws, ctx, {"number": 4873}, "SM-3", holder)


class DevCarriedPlanBranchTests(unittest.TestCase):
    """A plan carried into a release may name its plan branch of an earlier release, and nothing else."""

    def pairs(self, branch, *, carried_from=(16,), release=18, number=79, plan="79-local-media-any-size"):
        import otto_dev
        from unittest import mock
        import release_carry
        from unittest import mock

        entries = [{"plan": plan, "rows": None, "to": release, "from": list(carried_from)}] if carried_from else []
        ctx = SimpleNamespace(branch_record=f"astrid-agent: `{branch}`", release=release, number=number,
                              path=Path("/repo/plans") / plan, repository="banodoco/astrid-dev")
        with mock.patch.object(release_carry, "moves", return_value=(entries, [])):
            return otto_dev._dev_branch_pairs(ctx)

    def test_a_rows_from_record_marks_only_its_named_cards_as_carried(self):
        import otto_dev
        import release_carry
        from unittest import mock

        folder = "93-comfyui-desktop-and-existing-environments"
        page = ("# Release 17\n\n## Included plans\n\n"
                f"- [Plan 93](../plans/{folder}/plan.md) — (rows from Release 16: CD-3, CD-4) carry\n")
        ctx = SimpleNamespace(workspace=SimpleNamespace(root=Path("/repo")),
                              path=Path("plans") / folder, release=17)
        with mock.patch.object(release_carry, "moves", return_value=([], [])), \
                mock.patch.object(release_carry, "open_pages", return_value={17: page}):
            self.assertEqual(otto_dev._dev_carried_card_releases(ctx, SimpleNamespace(task_id="CD-3")), {16})
            self.assertEqual(otto_dev._dev_carried_card_releases(ctx, SimpleNamespace(task_id="CD-5")), set())

    def test_a_carried_plan_names_the_plan_branch_of_the_release_it_came_from(self):
        self.assertEqual(self.pairs("release/16/plan-79"), {"banodoco/astrid-agent": "release/16/plan-79"})

    def test_the_current_release_still_works_without_a_carry_record(self):
        self.assertEqual(self.pairs("release/18/plan-79", carried_from=()), {"banodoco/astrid-agent": "release/18/plan-79"})

    def test_a_later_release_than_the_context_is_refused(self):
        with self.assertRaisesRegex(ValueError, "different release or plan"):
            self.pairs("release/19/plan-79", carried_from=(16, 19))

    def test_another_plans_number_is_refused_even_when_carried(self):
        with self.assertRaisesRegex(ValueError, "different release or plan"):
            self.pairs("release/16/plan-80")

    def test_an_uncarried_plan_naming_an_earlier_release_is_refused(self):
        with self.assertRaisesRegex(ValueError, "different release or plan"):
            self.pairs("release/16/plan-79", carried_from=())

    def test_a_carry_from_another_release_does_not_admit_this_one(self):
        with self.assertRaisesRegex(ValueError, "different release or plan"):
            self.pairs("release/15/plan-79", carried_from=(16,))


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
        # The scratch tree is an in-flight Release 17 that still accepts this
        # run's plan. Once the committed page is published (`Released`),
        # release_carry treats it as closed and the synthetic plan resolves no
        # release placement, so the fixture restores the open Draft page its
        # plan is allocated into and refreshes the Moved-in-and-out views.
        self._open_scratch_release()
        self.state_file = home / "github.json"
        self.state_file.write_text(json.dumps({
            "issues": [], "comments": {}, "runs": {}, "pulls": {},
            "next_issue": 1, "next_comment": 1000,
        }, sort_keys=True), encoding="utf-8")
        executable = home / "gh"
        executable.write_text(_FAKE_GH, encoding="utf-8")
        executable.chmod(0o755)
        # The current Otto board interface is explicit: a configured shared
        # send store, a permitted poster login, and destination credentials
        # verified through `github_api`. The fixture supplies all three locally:
        # a throwaway SQLite store in the temp home, a fictional poster, and
        # a fake token that the fake transport below verifies. No real
        # credential or network authority is involved.
        self.BOARD_POSTER = "wf3-board-poster"
        env = patch.dict(os.environ, {
            "PATH": str(home) + os.pathsep + os.environ.get("PATH", ""),
            "WF3_FAKE_GH_STATE": str(self.state_file),
            # The fake gh answers plain reads; keep reads off the ETag cache.
            "ASTRID_GH_CACHE": "0",
            "ASTRID_DEV_REPOSITORY": self.REPOSITORY,
            "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
            "OTTO_BOARD_SEND_STORE": str(home / "board-send.sqlite3"),
            "OTTO_BOARD_POSTER": self.BOARD_POSTER,
            "GH_TOKEN": "wf3-fake-token",
        })
        env.start()
        self.addCleanup(env.stop)
        # Replace Otto's `github_api` transport with the same fake REST state the
        # fake `gh` executable serves, in the current credentials form. The
        # executable remains the state engine; this shim only adds the
        # `/user` identity answer and the provider identity fields (poster,
        # repository URL, label objects, comment issue URL) that Otto's
        # board transport verifies on readback.
        import subprocess as _subprocess

        poster = self.BOARD_POSTER
        repository = self.REPOSITORY

        def fake_api(method, endpoint, payload=None, *, credentials=None):
            if method == "GET" and endpoint == "/user":
                return {"login": poster}
            command = [str(executable), "api", "--hostname", "github.com",
                       "--method", method, endpoint]
            data = None
            if method != "GET":
                command += ["--input", "-"]
                # Otto's board transport sends the safe-send JSON bytes; Dev
                # reads send a payload mapping. Both are the same JSON body.
                data = (payload.decode("utf-8") if isinstance(payload, bytes)
                        else json.dumps(payload))
            run = _subprocess.run(command, input=data, text=True,
                                  capture_output=True)
            if run.returncode:
                raise ValueError((run.stderr or run.stdout).strip()
                                 or "fake GitHub transport failed")
            result = json.loads(run.stdout) if run.stdout.strip() else None
            found = re.match(r"/repos/([^/]+/[^/]+)/", endpoint)
            repo = found.group(1).lower() if found else repository
            issue = re.search(r"/issues/(\d+)(?:/comments)?(?:\?|$)", endpoint)

            def enrich(value):
                if isinstance(value, list):
                    return [enrich(item) for item in value]
                if not isinstance(value, dict):
                    return value
                value = dict(value)
                if "number" in value and "title" in value:
                    value.setdefault(
                        "repository_url",
                        f"https://api.github.com/repos/{repo}")
                    value.setdefault("user", {"login": poster})
                    if isinstance(value.get("labels"), list):
                        value["labels"] = [
                            {"name": label} if isinstance(label, str) else label
                            for label in value["labels"]]
                if ("id" in value and "body" in value
                        and "#issuecomment-" in str(value.get("html_url", ""))):
                    value.setdefault("user", {"login": poster})
                    if "issue_url" not in value and issue:
                        value["issue_url"] = (
                            f"https://api.github.com/repos/{repo}"
                            f"/issues/{issue.group(1)}")
                return value

            return enrich(result)

        import otto.effects
        import otto_dev

        otto_dev._DEV_API_CREDENTIALS = None
        transport = patch.object(otto.effects, "github_api", fake_api)
        transport.start()
        self.addCleanup(transport.stop)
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

    def _open_scratch_release(self):
        """Make the scratch tree's Release 17 (and any finalized later release) an open Draft.

        The committed page for Release 17 (or a later release such as 18) may already be published
        (`Released`/`Final`), which release_carry treats as closed and which causes a finalized
        release-number gap when Release 17 is reopened to Draft. Restore Draft state (including the
        unpinned publication) on Release 17 and every finalized later release, isolate those pages
        from newer open releases, and refresh the derived Moved-in-and-out views, exactly as
        `astrid_dev.py sync` would."""
        from otto import views as otto_views
        import views

        reopened = []
        for path in sorted((self.root / "releases").glob("[0-9]*.md"),
                           key=lambda p: int(p.stem)):
            number = int(path.stem)
            if number < 17:
                continue
            body = path.read_text(encoding="utf-8")
            state_match = re.search(r"(?m)^\*\*State:\*\*\s*(.+?)\s*$", body)
            if number > 17 and (not state_match or state_match.group(1) == "Draft"):
                continue
            body = re.sub(r"(?m)^\*\*State:\*\*.*$", "**State:** Draft", body, count=1)
            heading = re.search(r"(?m)^## Publication\s*$", body)
            self.assertIsNotNone(heading, f"scratch release {number} page has no Publication section")
            path.write_text(
                body[:heading.start()] + "## Publication\n\nNot pinned. A Draft is a strategy "
                "document, never an instruction to publish.\n", encoding="utf-8")
            reopened.append(number)
        for number in reopened:
            self._drop_taken_plans(number)
        otto_views.sync(self.root, views.release_carry_views(self.root))

    def _drop_taken_plans(self, number):
        """Drop from the opened scratch release the plans a live later release has taken over.

        The live later releases stay open beside this one and keep the carry record for every plan
        they have taken, so a plan both pages claim would have two open homes and release-carry
        refuses it. A later page that picks the plan up as `(rows from Release <this page>: ...)`
        still names this page as the home, so those lines keep the plan here; every other claim
        removes it from this page (with its Branches rows, which must name an Included plan)."""
        import release_carry
        from otto.markdown import split_table_row

        pages = release_carry.open_pages(self.root)
        mine = set(release_carry.plan_folders(pages[number]))
        taken = set()
        for other, text in pages.items():
            if other <= number:
                continue
            for _plan, folder, summary in release_carry.plan_lines(text):
                picked_up = release_carry.ROWS_LINE.match(summary)
                if folder in mine and not (picked_up and int(picked_up.group(1)) == number):
                    taken.add(folder)
        page = self.root / "releases" / f"{number}.md"
        kept, section, dropped = [], None, set()
        for line in page.read_text(encoding="utf-8").splitlines(keepends=True):
            heading = re.match(r"## (.*?)\s*$", line)
            if heading:
                section = heading.group(1)
            plan_line = release_carry.PLAN_LINE.match(line.rstrip("\r\n"))
            if section == "Included plans" and plan_line and plan_line.group(2) in taken:
                dropped.add(plan_line.group(1))
                continue
            if section == "Branches" and line.startswith("|"):
                cells = split_table_row(line.rstrip("\r\n"))
                if (len(cells) == 5 and cells[2].startswith("plan ")
                        and cells[2].split()[1] in dropped):
                    continue
            kept.append(line)
        page.write_text("".join(kept), encoding="utf-8")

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
        # Git objects, Otto's local control state (`.otto/`, which the
        # repository keeps out of git) and Python caches are not authored
        # transition effects.
        result = {}
        for path in self.root.rglob("*"):
            relative = path.relative_to(self.root)
            if (".git" in relative.parts or ".otto" in relative.parts
                    or "__pycache__" in relative.parts
                    or path.is_symlink() or not path.is_file()):
                continue
            result[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        return result, self.state_file.read_bytes()

    def invoke(self, name, *argv, dry_run=False):
        from otto.transitions import invoke

        return invoke(self.workspace, name, tuple(map(str, argv)), dry_run=dry_run)

    def github_git(self, refuse=None):
        """Fake git's fetch and push to github.com: a push moves the fake remote's branch."""
        import contextlib
        import subprocess
        from unittest import mock

        real = subprocess.run
        pushed = []

        def run(command, *args, **kwargs):
            urls = [part for part in command if str(part).startswith("https://github.com/")]
            if command[:1] != ["git"] or not urls:
                return real(command, *args, **kwargs)
            if "push" in command:
                if refuse:
                    return subprocess.CompletedProcess(command, 1, "", refuse)
                refspec = command[-1]
                pushed.append((urls[0], refspec))
                sha, ref = refspec.split(":", 1)
                self.git("update-ref", "refs/remotes/origin/" + ref.removeprefix("refs/heads/"), sha)
            return subprocess.CompletedProcess(command, 0, "", "")

        @contextlib.contextmanager
        def patched():
            with mock.patch.object(subprocess, "run", side_effect=run):
                yield pushed

        return patched()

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
                    "task-accept": "agent/shared/workstreams/close-task.md#steps",
                    "review-start": ("agent/roles/manager/review.md#who"
                                     if "wrote covered code" in diagnostic else
                                     "agent/roles/manager/review.md#steps"),
                    "review-verdict": "agent/roles/manager/review.md#the-reviewer-brief",
                    "submit": "agent/roles/orchestrator/codex-cloud-sessions.md#establish-the-mailbox",
                    "task-release": "agent/roles/dispatcher.md#responsibilities",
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
        # The scratch release has no account cap unless a test adds one (`account_lanes`).
        body = re.sub(r"(?m)^- \*\*ChatGPT account:\*\*.*\n\n", "", body)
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

    def test_plan_claim_ignores_a_historical_board_with_the_same_plan_number(self):
        # Plan numbers repeat across releases: an earlier release opened a board
        # for this number in another lane. Its historical board marker must not
        # block the new claim, which the fail-closed marker scan would otherwise
        # read as an unowned duplicate.
        self.define()
        state = self.state()
        historical = {
            "number": state["next_issue"], "state": "open",
            "title": f"board: lane h3 plan {self.plan}",
            "body": f"historical board for this number\n\n<!-- otto:plan:{self.plan}:board -->",
        }
        state["issues"].append(historical)
        state["next_issue"] += 1
        state["comments"][str(historical["number"])] = []
        self.set_state(state)
        result = self.invoke("plan-claim", self.plan,
                             "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(result.ok, result.render())
        self.assertEqual(len(result.posted), 1)
        created = [issue for issue in self.state()["issues"]
                   if issue["title"] == f"board: release 17 plan {self.plan}"]
        self.assertEqual(len(created), 1, self.state()["issues"])
        self.assertIn(f"<!-- otto:plan:{self.plan}:board:release-17 -->", created[0]["body"])

    def test_plan_claim_ignores_a_ruling_comment_link_in_run_start(self):
        self.define()
        text = self.inputs.read_text(encoding="utf-8")
        ruling = (f" [Lead ruling](https://github.com/{self.REPOSITORY}/issues/5"
                  "#issuecomment-7459686697).")
        line = next(item for item in text.splitlines() if item.startswith("**Run start:**"))
        self.inputs.write_text(text.replace(line, line + ruling), encoding="utf-8")
        self.accepted("plan-ready", self.plan)
        result = self.invoke("plan-claim", self.plan,
                             "--session", self.LEAD, "--manager", self.MANAGER)
        self.assertTrue(result.ok, result.render())
        issue, = self.state()["issues"]
        self.assertEqual(issue["title"], f"board: release 17 plan {self.plan}")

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
        return (self.plan, card, "--merge", merge, "--run", proof,
                "--ready-proof", ready, "--claims-left", "none")

    def review_args(self, reviewer, head):
        return (self.plan, "R", "--session", self.MANAGER, "--reviewer", reviewer,
                "--base", self.base, "--head", head)

    def actions_job(self, state, run_id, merge, *, status="completed", conclusion="success"):
        """The Actions run record task close reads: its head_sha and outcome."""
        state["runs"][str(run_id)] = {"id": int(run_id), "status": status,
                                      "conclusion": conclusion, "head_sha": merge, "run_attempt": 1}

    def close_output(self, *argv, dry_run=False):
        import contextlib
        import io

        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            result = self.invoke("task-close", *argv, dry_run=dry_run)
        return result, printed.getvalue()

    def closable(self, two_tasks=False):
        self.define(two_tasks=two_tasks)
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        return head, merge, ready

    def change_lane(self, run=None):
        """The plan changes lanes: the board it was recorded on keeps its posts and a new board is
        recorded, as Plan 35 went from `board: lane dependable plan 35` #2847 to `board: lane fixes
        plan 35` #4942. `run` is the new board's run, when the old board's is not kept. Returns
        (old board number, new board number)."""
        state = self.state()
        old, = [issue for issue in state["issues"]
                if issue["title"] == f"board: release 17 plan {self.plan}"]
        old["title"] = f"board: lane dependable plan {self.plan}"
        new = dict(old, number=state["next_issue"], title=f"board: release 17 plan {self.plan}")
        if run:
            new["body"] = re.sub(r"(?m)^run: \S+$", f"run: {run}", new["body"])
        state["next_issue"] += 1
        state["issues"].append(new)
        state["comments"][str(new["number"])] = []
        self.set_state(state)
        self.inputs.write_text(self.inputs.read_text(encoding="utf-8").replace(
            f"/issues/{old['number']}", f"/issues/{new['number']}"), encoding="utf-8")
        return old["number"], new["number"]

    def test_close_short_form_with_an_actions_run_on_the_merge(self):
        # The contract: --merge and --run, nothing else. The task branch is
        # gone, so the task commit comes from the READY-PROOF's first full SHA.
        head, merge, ready = self.closable()
        state = self.state()
        self.actions_job(state, "90013", merge)
        self.set_state(state)
        proof = f"https://github.com/{self.REPOSITORY}/actions/runs/90013"
        result = self.accepted("task-close", self.plan, "D-1", "--merge", merge, "--run", proof,
                               "--ready-proof", ready)
        self.assertEqual(len(result.posted), 1)
        self.assertIn(f"[x] merged {merge}; READY-PROOF {ready}; proof {proof}; claims left: none stated",
                      self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"closed: proof {proof} (READY-PROOF {ready}), review not recorded, "
                      "claims left: none stated, branch deleted", closed)
        self.assertIn(f"from_session: {self.MANAGER}", closed)

    def test_close_accepts_a_pack_venue_landing_proved_by_a_receipt(self):
        """A Release 18 pack card has no Astrid plan branch: it lands by a PR into the pack
        repository's release main and proves on a receipt comment naming the merge, not an Actions
        run (releases/18/briefs/steerable-motion.md, "Pack-PR proof venue")."""
        head, merge, ready = self.closable()
        # The card writes in the pack venue, not in the plan's Astrid repositories.
        self.tasks.write_text(self.tasks.read_text(encoding="utf-8").replace(
            "| D-1 Build demo | N | — | demo.py |",
            "| D-1 Clean the recipe | N | — | Steerable-Motion h3/ recipe |"), encoding="utf-8")
        pack = "banodoco/Steerable-Motion"
        self.git("update-ref", "refs/remotes/origin/release/17/main", merge)
        state = self.state()
        # The merge exists only in the pack venue, as it does on GitHub.
        state.setdefault("commit_repositories", {})[merge] = [pack]
        self.set_state(state)
        receipt = self.append_receipt(f"PROOF {merge}: 37 passed (pack PR checks; no Actions workflow)")
        result = self.accepted("task-close", self.plan, "D-1", "--merge", merge, "--run", receipt,
                               "--ready-proof", ready, "--claims-left", "none")
        self.assertEqual(len(result.posted), 1)
        self.assertIn(f"[x] merged {merge}; READY-PROOF {ready}; proof {receipt}; claims left: none",
                      self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"closed: proof {receipt} (READY-PROOF {ready}), review not recorded, "
                      "claims left: none, branch deleted", closed)
        self.assertIn(f"from_session: {self.MANAGER}", closed)

    def test_submit_and_close_retained_scratch_proof(self):
        self.define(two_tasks=True)
        self.claim()
        self.reserve("D-1", self.WORKER)
        _, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        branch = f"proof/{int(self.plan)}/combined-123"
        self.git("update-ref", f"refs/remotes/origin/{branch}", merge)
        state = self.state()
        self.actions_job(state, "90013", merge)
        state["runs"]["90013"].update(head_branch=branch, path=".github/workflows/focused-proof.yml",
                                      head_repository={"full_name": self.REPOSITORY})
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/90013"
        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF D-1 {self.REPOSITORY} {branch} {merge}\n"
                     f"1 passed {run}\nclaims left: full CI", "combined-proof")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        ready = self.state()["comments"][str(self.board)][-1]["html_url"]
        args = (self.plan, "D-1", "--merge", merge, "--run", run, "--ready-proof", ready,
                "--branch-retained", "--claims-left", "full CI")
        self.refused("requires --branch-retained", "task-close",
                     *(arg for arg in args if arg != "--branch-retained"), "--task-sha", merge)
        self.accepted("task-close", *args)
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"claims left: full CI, branch retained at {merge}", closed)
        self.assertNotIn("branch deleted", closed)
        self.assertIn(f"[x] merged {merge}; READY-PROOF {ready}; proof {run}; claims left: full CI",
                      self.tasks.read_text(encoding="utf-8"))
        dry = self.invoke("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                          "--holder", "worker-2", dry_run=True)
        self.assertTrue(dry.ok, dry.render())

    def test_close_refuses_a_run_that_did_not_run_on_the_merge(self):
        head, merge, ready = self.closable()
        state = self.state()
        self.actions_job(state, "90002", head)
        self.set_state(state)
        args = (self.plan, "D-1", "--merge", merge, "--ready-proof", ready, "--run")
        self.refused("does not contain the exact merged SHA", "task-close",
                     *args, f"https://github.com/{self.REPOSITORY}/actions/runs/90002")
        self.refused("Actions run belongs to banodoco/astrid-agent", "task-close",
                     *args, "https://github.com/banodoco/astrid-agent/actions/runs/90002")
        receipt = self.append_receipt(f"PROOF {head}: python3 -m unittest test_demo: 1 passed")
        self.refused("does not contain the exact merged SHA", "task-close", *args, receipt)
        # A receipt containing a longer hex string is not the merge.
        embedded = self.append_receipt(f"PROOF a{merge}: 1 passed")
        self.refused("does not contain the exact merged SHA", "task-close", *args, embedded)
        self.refused("is not a comment URL on banodoco/astrid-dev", "task-close", *args,
                     "https://github.com/banodoco/astrid-agent/issues/1#issuecomment-5")
        self.refused("--run must be", "task-close", *args, "passed locally")

    def test_close_warns_on_a_failing_or_unfinished_run_and_an_unrecorded_session(self):
        head, merge, ready = self.closable()
        state = self.state()
        self.actions_job(state, "90003", merge, conclusion="failure")
        self.actions_job(state, "90004", merge, status="in_progress", conclusion=None)
        self.set_state(state)
        args = (self.plan, "D-1", "--merge", merge, "--ready-proof", ready, "--run")
        result, printed = self.close_output(
            *args, f"https://github.com/{self.REPOSITORY}/actions/runs/90003",
            "--session", self.WORKER, dry_run=True)
        self.assertTrue(result.ok, result.render())
        self.assertIn("warning: Actions run 90003 concluded failure; compare its failures with the base "
                      "by test id and confirm `0 new failures` in --claims-left", printed)
        self.assertIn(f"warning: --session {self.WORKER} is not a recorded manager for Plan {int(self.plan)} "
                      f"(recorded: {self.MANAGER}); rerun with --session {self.MANAGER}", printed)
        # A run on a child of the merge (one that adds only the workflow) is
        # accepted with a warning naming the child.
        child = self.git("commit-tree", self.git("rev-parse", f"{merge}^{{tree}}"), "-p", merge,
                         "-m", "add the dispatch workflow")
        state = self.state()
        self.actions_job(state, "90005", child)
        self.set_state(state)
        result, printed = self.close_output(
            *args, f"https://github.com/{self.REPOSITORY}/actions/runs/90005", dry_run=True)
        self.assertTrue(result.ok, result.render())
        self.assertIn(f"warning: Actions run 90005 ran on {child}, a descendant of the merge {merge}",
                      printed)
        result, printed = self.close_output(
            *args, f"https://github.com/{self.REPOSITORY}/actions/runs/90004", dry_run=True)
        self.assertTrue(result.ok, result.render())
        self.assertIn("warning: Actions run 90004 has not completed (status in_progress)", printed)
        self.assertNotIn("--session", printed)
        result, printed = self.close_output(
            *args, f"https://github.com/{self.REPOSITORY}/actions/runs/90003",
            "--claims-left", "0 new failures by test id against base run 90001")
        self.assertTrue(result.ok, result.render())
        self.assertIn("warning: Actions run 90003 concluded failure", printed)
        self.assertIn("claims left: 0 new failures by test id against base run 90001",
                      self.tasks.read_text(encoding="utf-8"))

    def test_close_refuses_a_merge_off_the_plan_branch_or_outside_the_repository(self):
        head, merge, ready = self.closable()
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        args = ("--ready-proof", ready, "--run", receipt)
        self.refused("is not a commit in the plan's recorded repositories", "task-close",
                     self.plan, "D-1", "--merge", "e" * 40, *args)
        self.refused("--merge must name a full 40-character commit SHA", "task-close",
                     self.plan, "D-1", "--merge", merge[:12], *args)
        unrelated = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                             "-p", self.base, "-m", "not on the plan branch")
        other = self.append_receipt(f"PROOF {unrelated}: 1 passed")
        self.refused("merge is not on the recorded plan branch", "task-close",
                     self.plan, "D-1", "--merge", unrelated, "--ready-proof", ready, "--run", other)

    def direct_landing(self, *, plan_branch=True, two_tasks=False):
        """D-1 landed by its own PR straight onto release/17/main: a squash of the PR head, with
        the PR's CI run on that head. With plan_branch=False the plan records no plan branch at
        all (Plan 124's shape) and the closing orchestrator is the one of the lane brief whose
        Dispatcher line lists the plan. With two_tasks, D-2 depends on D-1."""
        self.define(two_tasks=two_tasks)
        self.claim()
        self.reserve("D-1", self.WORKER)
        file = self.root / "wf3-direct.py"
        file.write_text("# landed by its own PR\n", encoding="utf-8")
        self.git("add", "wf3-direct.py")
        tree = self.git("write-tree")
        self.git("reset", "-q", "HEAD", "--", "wf3-direct.py")
        head = self.git("commit-tree", tree, "-p", self.base, "-m", "direct PR head")
        landed = self.git("commit-tree", tree, "-p", self.base, "-m", "direct PR squash landing")
        self.git("update-ref", "refs/remotes/origin/release/17/main", landed)
        # The plan branch has moved on by itself; the landing never touched it.
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", self.git(
            "commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"), "-p", self.base,
            "-m", "plan branch work"))
        ready = self.ready_proof("D-1", self.WORKER, head)
        state = self.state()
        state["pulls"]["21"] = {
            "number": 21, "merged": True, "merged_at": "2026-12-13T21:13:12Z", "state": "closed",
            "merge_commit_sha": landed, "title": "D-1 direct landing", "body": "",
            "head": {"ref": "release/17/d-1", "sha": head, "repo": {"full_name": self.REPOSITORY}},
            "base": {"ref": "release/17/main", "repo": {"full_name": self.REPOSITORY}},
        }
        self.actions_job(state, "90021", head)
        self.set_state(state)
        if not plan_branch:
            inputs = self.inputs.read_text(encoding="utf-8")
            recorded = f"- **Release and landing:** {self.REPOSITORY}: {self.plan_branch} into main\n"
            self.assertIn(recorded, inputs)
            self.inputs.write_text(inputs.replace(recorded, (
                f"- **Release and landing:** records by {self.REPOSITORY} PR to main; product "
                "release branches release/17/main, Lead controls landing\n")), encoding="utf-8")
            self.invoke("plan-ready", self.plan)
            briefs = self.releases / "16" / "briefs"
            briefs.mkdir(parents=True, exist_ok=True)
            (briefs / "dp.md").write_text(
                "# Lane dp\n\n**Lane:** dp\n**Releases:** 16, continuing in 17\n"
                "**Orchestrator:** mailbox `dp-orchestrator`\n\n"
                "## Roles\n\n- **Orchestrator:** `dp-orchestrator`. It may cut plan branches and "
                "merge a task into its plan branch.\n"
                f"- **Deployer:** `dp-orchestrator` (on Cloud). Plans: 31, and {int(self.plan)} "
                "(D-1 only). At most 6 open writers and 4 new starts per tick.\n\n"
                "## Standing rulings\n", encoding="utf-8")
        return head, landed, ready

    def direct_args(self, landed, ready, *, pull="21", run="90021", actor=("--as", "lead")):
        session = self.LEAD if actor[-1] == "lead" else "dp-orchestrator"
        return (self.plan, "D-1", "--merge", landed,
                "--pr", f"https://github.com/{self.REPOSITORY}/pull/{pull}",
                "--run", f"https://github.com/{self.REPOSITORY}/actions/runs/{run}",
                "--ready-proof", ready, "--claims-left", "none", *actor, "--session", session)

    def test_close_accepts_a_direct_release_main_landing(self):
        head, landed, ready = self.direct_landing()
        args = self.direct_args(landed, ready)
        # Without --pr the same merge is still held to the plan branch.
        without = tuple(part for part in args[:-4] if not part.endswith("/pull/21") and part != "--pr")
        self.refused("merge is not on the recorded plan branch", "task-close", *without)
        result = self.accepted("task-close", *args)
        self.assertEqual(len(result.posted), 1)
        proof = f"https://github.com/{self.REPOSITORY}/actions/runs/90021"
        self.assertIn(f"[x] merged {landed}; READY-PROOF {ready}; proof {proof}; claims left: none",
                      self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"closed: proof {proof} (READY-PROOF {ready}), review not recorded, claims left: "
                      f"none, landed by PR https://github.com/{self.REPOSITORY}/pull/21 into "
                      "release/17/main, branch deleted", closed)
        self.assertIn(f"from_session: {self.LEAD}", closed)

    def test_close_direct_landing_refuses_a_merge_on_another_branch(self):
        head, landed, ready = self.direct_landing()
        args = self.direct_args(landed, ready)
        # The PR names the merge, but release/17/main does not hold it.
        elsewhere = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                             "-p", self.base, "-m", "release main moved elsewhere")
        self.git("update-ref", "refs/remotes/origin/release/17/main", elsewhere)
        self.refused(f"merge is not on {self.REPOSITORY}:release/17/main", "task-close", *args)
        self.git("update-ref", "refs/remotes/origin/release/17/main", landed)
        # A merge the PR did not make is refused even when it is on the branch.
        state = self.state()
        state["pulls"]["21"]["merge_commit_sha"] = elsewhere
        self.set_state(state)
        self.refused("is not the merge commit of", "task-close", *args)

    def test_close_direct_landing_refuses_a_pr_not_based_on_release_main(self):
        head, landed, ready = self.direct_landing()
        args = self.direct_args(landed, ready)
        for base in ("main", "release/16/main", f"release/17/plan-{self.plan}"):
            state = self.state()
            state["pulls"]["21"]["base"]["ref"] = base
            self.set_state(state)
            self.refused(f"targeted {base}, not {self.REPOSITORY}:release/17/main", "task-close", *args)

    def test_close_direct_landing_refuses_an_unmerged_pr(self):
        head, landed, ready = self.direct_landing()
        args = self.direct_args(landed, ready)
        state = self.state()
        state["pulls"]["21"].update(merged=False, merged_at=None, state="open")
        self.set_state(state)
        self.refused("pull/21 is not merged", "task-close", *args)
        state["pulls"]["21"].update(state="closed")
        self.set_state(state)
        self.refused("pull/21 is not merged", "task-close", *args)

    def test_close_direct_landing_keeps_the_run_actor_and_proof_checks(self):
        head, landed, ready = self.direct_landing()
        state = self.state()
        self.actions_job(state, "90022", self.base)
        self.set_state(state)
        self.refused("neither the PR head", "task-close", *self.direct_args(landed, ready, run="90022"))
        receipt = self.append_receipt(f"PROOF {landed}: 1 passed")
        args = list(self.direct_args(landed, ready))
        args[args.index("--run") + 1] = receipt
        self.refused("--run for a direct release-main landing must be", "task-close", *args)
        self.refused("closed only by the lane brief's orchestrator", "task-close",
                     *self.direct_args(landed, ready, actor=("--as", "manager")))
        args = list(self.direct_args(landed, ready))
        args[-1] = self.MANAGER
        self.refused(f"closed only by the recorded lead (recorded: {self.LEAD})", "task-close", *args)
        # A plan with its own non-lane record names no orchestrator who may close.
        self.refused("lane brief does not name the orchestrator as a task merge authority", "task-close",
                     *self.direct_args(landed, ready, actor=("--as", "orchestrator")))
        self.refused("--as lead closes only a direct release-main landing", "task-close",
                     self.plan, "D-1", "--merge", landed, "--run",
                     f"https://github.com/{self.REPOSITORY}/actions/runs/90021",
                     "--ready-proof", ready, "--as", "lead", "--session", self.LEAD)
        # The READY-PROOF's commit must still be what the PR merged.
        other = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                         "-p", self.base, "-m", "another head")
        state = self.state()
        state["pulls"]["21"]["head"]["sha"] = other
        self.actions_job(state, "90021", other)
        self.set_state(state)
        self.refused(f"merge {landed} contains none of", "task-close", *self.direct_args(landed, ready))

    def test_close_accepts_a_direct_landing_of_a_plan_with_no_plan_branch(self):
        head, landed, ready = self.direct_landing(plan_branch=False)
        args = self.direct_args(landed, ready, actor=("--as", "orchestrator"))
        self.refused("plan branch is not explicitly recorded", "task-close",
                     *(part for part in args if not part.endswith("/pull/21") and part != "--pr"))
        refused = list(args)
        refused[-1] = "other-orchestrator"
        self.refused("closed only by the recorded orchestrator (recorded: dp-orchestrator)",
                     "task-close", *refused)
        result = self.accepted("task-close", *args)
        self.assertEqual(len(result.posted), 1)
        self.assertIn(f"[x] merged {landed}; READY-PROOF {ready};", self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"landed by PR https://github.com/{self.REPOSITORY}/pull/21 into release/17/main",
                      closed)
        self.assertIn("from: dp-orchestrator\n", closed)

    def test_a_dependency_on_a_direct_release_main_landing_counts(self):
        # Plan 70 LAND-1 closed by `task close --pr` (astrid-agent PR #796 into release/17/main), so
        # its merge is on release/17/main, never on its plan branch, and its proof ran on the PR
        # head. A card depending on it met "dependency merge is not on the recorded plan branch".
        head, landed, ready = self.direct_landing(two_tasks=True)
        self.accepted("task-close", *self.direct_args(landed, ready))
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # check_upstream reads the same verification: the landing it names is the merge on
        # release/17/main, which a downstream base must still contain.
        import otto_dev as dev

        ctx = dev._dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        row = dev._dev_task_row(ctx, "D-1")
        board = dev._dev_board(ctx)
        run = dev._dev_board_run(ctx.workspace, board)
        self.assertEqual(dev._dev_dependency_merge(ctx, row, board, run),
                         ((self.REPOSITORY.casefold(), landed),))

        state = self.state()
        post = next(c for c in state["comments"][str(self.board)]
                    if f"MERGED D-1 {landed}" in c["body"].splitlines())
        written = post["body"]
        self.assertIn("from: lead\n", written)
        # The Lead closes only a direct landing: without that clause its MERGED post is no closure.
        post["body"] = re.sub(r"landed by PR \S+ into release/17/main, ", "", written)
        self.assertNotEqual(post["body"], written)
        self.set_state(state)
        self.refused("MERGED closed line does not match", "task-claim", *claim)
        # Refused: a later release's main can never be this plan's, whatever the PR's own base is.
        post["body"] = written.replace("into release/17/main, ", "into release/18/main, ", 1)
        self.assertNotEqual(post["body"], written)
        self.set_state(state)
        self.refused("landed into release/18/main, not Plan", "task-claim", *claim)
        # Refused: an earlier release's landing this PR did not make (its base is still release/17/main).
        post["body"] = written.replace("into release/17/main, ", "into release/16/main, ", 1)
        self.set_state(state)
        self.refused("recorded direct release-main landing does not verify", "task-claim", *claim)
        post["body"] = written
        self.set_state(state)
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # Refused: the recorded PR did not make this merge.
        other = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                         "-p", self.base, "-m", "another landing")
        state["pulls"]["21"]["merge_commit_sha"] = other
        self.set_state(state)
        self.refused("is not the merge commit of", "task-claim", *claim)
        state["pulls"]["21"]["merge_commit_sha"] = landed
        self.set_state(state)
        # Refused: release/17/main no longer holds the merge.
        self.git("update-ref", "refs/remotes/origin/release/17/main", other)
        self.refused(f"merge is not on {self.REPOSITORY}:release/17/main", "task-claim", *claim)
        self.git("update-ref", "refs/remotes/origin/release/17/main", landed)
        # Refused: a PR not based on release/17/main.
        state["pulls"]["21"]["base"]["ref"] = f"release/17/plan-{self.plan}"
        self.set_state(state)
        self.refused("recorded direct release-main landing does not verify", "task-claim", *claim)
        state["pulls"]["21"]["base"]["ref"] = "release/17/main"
        self.set_state(state)
        result = self.accepted("task-claim", *claim)
        self.assertEqual(len(result.posted), 1)
        self.assertIn("[ ] holder: worker-2", self.tasks.read_text(encoding="utf-8"))

    def test_a_dependency_on_a_direct_landing_of_a_plan_with_no_plan_branch_counts(self):
        head, landed, ready = self.direct_landing(plan_branch=False, two_tasks=True)
        self.accepted("task-close", *self.direct_args(landed, ready, actor=("--as", "orchestrator")))
        import otto_dev as dev

        ctx = dev._dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        board = dev._dev_board(ctx)
        self.assertEqual(
            dev._dev_dependency_merge(ctx, dev._dev_task_row(ctx, "D-1"), board,
                                      dev._dev_board_run(ctx.workspace, board)),
            ((self.REPOSITORY.casefold(), landed),))

    def test_a_dependency_on_an_earlier_release_main_landing_counts_once_forward_merged(self):
        # A card landed by its own PR into release/16/main is recorded by an R17 plan once
        # release/17/main carries that merge (the one-way release/16/main -> release/17/main join):
        # the reader verifies it against release/16/main and requires the R17 containment.
        head, landed, ready = self.direct_landing(two_tasks=True)
        self.accepted("task-close", *self.direct_args(landed, ready))
        state = self.state()
        post = next(c for c in state["comments"][str(self.board)]
                    if f"MERGED D-1 {landed}" in c["body"].splitlines())
        # Re-shape the landing as an earlier-release one: its PR base is release/16/main, which holds
        # the merge, and release/17/main carries it through a forward merge.
        self.git("update-ref", "refs/remotes/origin/release/16/main", landed)
        forward = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                           "-p", landed, "-m", "forward merge of release/16/main")
        self.git("update-ref", "refs/remotes/origin/release/17/main", forward)
        state["pulls"]["21"]["base"]["ref"] = "release/16/main"
        post["body"] = post["body"].replace("into release/17/main, ", "into release/16/main, ", 1)
        self.set_state(state)
        import otto_dev as dev

        ctx = dev._dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        board = dev._dev_board(ctx)
        run = dev._dev_board_run(ctx.workspace, board)
        self.assertEqual(dev._dev_dependency_merge(ctx, dev._dev_task_row(ctx, "D-1"), board, run),
                         ((self.REPOSITORY.casefold(), landed),))
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # Refused while release/17/main does not carry the release/16/main landing.
        self.git("update-ref", "refs/remotes/origin/release/17/main", self.base)
        self.refused("release/17/main does not carry the release/16/main landing", "task-claim", *claim)

    def landing_verdict(self, pr_head, *, run_id=1001, app=6338541, conclusion="success", header="verdict_reason=ok",
                        completed_at="2026-12-13T21:00:00Z", summary=None, **bound):
        """A `landing / no-regressions` check run on the PR head, bound to the PR's exact base, head and tree."""
        fields = {"repo": self.REPOSITORY, "pr": 21, "base_ref": "release/17/main", "base": self.base,
                  "head": pr_head, "tree": self.git("rev-parse", f"{pr_head}^{{tree}}")}
        fields.update(bound)
        return {"id": run_id, "name": "landing / no-regressions", "app": {"id": app},
                "status": "completed", "conclusion": conclusion, "completed_at": completed_at,
                "output": {"summary": summary if summary is not None else
                           f"{header}\nconclusion={conclusion}\npolicy_sha={'a' * 64}\nevidence_sha256=x\n\n- blockers"},
                "external_id": "landing-verdict/v1|" + "|".join(f"{key}={value}" for key, value in fields.items())}

    def publish_verdicts(self, head, *checks):
        state = self.state()
        state.setdefault("check_runs", {})[head] = list(checks)
        self.set_state(state)

    def cover_with_landing_policy(self):
        """The workspace's landing policy covers the repository, as it does astrid-agent, runtime and app."""
        import json

        path = self.root / "ci" / "required-checks.json"
        policy = json.loads(path.read_text(encoding="utf-8"))
        policy["repositories"][self.REPOSITORY] = {"checks": []}
        path.write_text(json.dumps(policy), encoding="utf-8")

    def test_close_direct_landing_refuses_failed_unfinished_or_comment_only_proof(self):
        head, landed, ready = self.direct_landing()
        state = self.state()
        self.actions_job(state, "90023", head, conclusion="failure")
        self.actions_job(state, "90024", head, status="in_progress", conclusion=None)
        self.set_state(state)
        for run in ("90023", "90024"):
            self.refused("is not a completed successful run", "task-close",
                         *self.direct_args(landed, ready, run=run))
        receipt = self.append_receipt(f"PROOF {landed}: 37 passed (checks run elsewhere)")
        args = list(self.direct_args(landed, ready))
        args[args.index("--run") + 1] = receipt
        self.refused("a comment that names the merge is not proof", "task-close", *args)
        # Only the passing run on the exact PR head closes it.
        self.accepted("task-close", *self.direct_args(landed, ready))

    def test_close_direct_landing_requires_the_trusted_landing_verdict_where_one_is_configured(self):
        head, landed, ready = self.direct_landing()
        self.cover_with_landing_policy()
        verdict = f"https://github.com/{self.REPOSITORY}/runs/1001"

        def args(run=verdict):
            found = list(self.direct_args(landed, ready))
            found[found.index("--run") + 1] = run
            return found

        # A green Actions run is not the verdict, and no verdict at all is not a pass.
        self.refused("must be that check run's URL", "task-close", *args(
            f"https://github.com/{self.REPOSITORY}/actions/runs/90021"))
        self.refused("no `landing / no-regressions` check run from the trusted publisher", "task-close", *args())
        self.publish_verdicts(head, self.landing_verdict(head, app=1))
        self.refused("no `landing / no-regressions` check run from the trusted publisher", "task-close", *args())
        # A failed verdict, or one without the machine header, or bound to another base, head or tree, never counts.
        self.publish_verdicts(head, self.landing_verdict(head, conclusion="failure"))
        self.refused("is not a success", "task-close", *args())
        for header in ("", "verdict_reason=stale_base", "verdict_reason=okay", "conclusion=success"):
            self.publish_verdicts(head, self.landing_verdict(head, header=header))
            self.refused("does not begin `verdict_reason=ok`", "task-close", *args())
        other = "e" * 40
        for bound in ({"base": other}, {"head": other}, {"tree": other}, {"base_ref": "release/16/main"}):
            self.publish_verdicts(head, self.landing_verdict(head, **bound))
            self.refused("not this PR's exact base, head and tree", "task-close", *args())
        # Another PR's verdict on the same head is not this PR's, whatever its number or time.
        self.publish_verdicts(head, self.landing_verdict(head, pr=22))
        self.refused("no `landing / no-regressions` check run from the trusted publisher", "task-close", *args())
        # A refusal that superseded the green before the merge withdraws it, even beyond the first page.
        self.publish_verdicts(head, self.landing_verdict(head),
                              self.landing_verdict(head, run_id=1002, conclusion="failure"))
        self.refused("is not the newest trusted", "task-close", *args())
        filler = [self.landing_verdict(head, run_id=2000 + n, app=1) for n in range(99)]
        self.publish_verdicts(head, self.landing_verdict(head), *filler,
                              self.landing_verdict(head, run_id=1002, conclusion="failure"))
        self.refused("is not the newest trusted", "task-close", *args())
        self.publish_verdicts(head, self.landing_verdict(head), *filler)
        self.accepted("task-close", *args())
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"closed: proof {verdict} (READY-PROOF {ready})", closed)

    def covered_close(self, *checks, run_id=1001, history=None):
        """A covered direct landing closed on `checks` (or `history(head)`), its tick never landing; returns
        (PR head, landed, claim)."""
        head, landed, ready = self.direct_landing(two_tasks=True)
        self.cover_with_landing_policy()
        self.publish_verdicts(head, *(history(head) if history else checks or (self.landing_verdict(head),)))
        args = list(self.direct_args(landed, ready))
        args[args.index("--run") + 1] = f"https://github.com/{self.REPOSITORY}/runs/{run_id}"
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-close", *args)
        self.tasks.write_text(before, encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        return head, landed, claim

    def test_close_and_replay_read_every_check_run_ever_posted_not_only_the_latest(self):
        # The default `filter=latest` would show only the newest run per name: the later post-merge refusal and
        # another PR's run hide the success that was operative when the PR merged.
        history = lambda head: (  # noqa: E731
            self.landing_verdict(head),
            self.landing_verdict(head, run_id=1002, conclusion="failure", header="verdict_reason=stale_base",
                                 completed_at="2026-12-13T22:00:00Z"),
            self.landing_verdict(head, run_id=1003, conclusion="failure", pr=22, header="verdict_reason=new_failure"))
        head, landed, claim = self.covered_close(history=history)
        # The same history keeps the board-only dependent startable.
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # A superseding refusal completed before the merge, on a later page, stops close and replay.
        filler = [self.landing_verdict(head, run_id=2000 + n, app=1) for n in range(99)]
        self.publish_verdicts(head, self.landing_verdict(head), *filler,
                              self.landing_verdict(head, run_id=1004, conclusion="failure",
                                                   header="verdict_reason=new_failure"))
        self.refused("is not the newest trusted", "task-claim", *claim)

    def test_close_and_replay_refuse_a_missing_or_malformed_merge_or_completion_instant(self):
        head, landed, claim = self.covered_close()
        for merged_at in (None, "", "yesterday", "2026-12-13T21:13:12"):
            state = self.state()
            state["pulls"]["21"]["merged_at"] = merged_at
            self.set_state(state)
            self.refused("merged_at", "task-claim", *claim)
        state = self.state()
        state["pulls"]["21"]["merged_at"] = "2026-12-13T21:13:12Z"
        self.set_state(state)
        for done in (None, "soon", "2026-12-13T21:00:00"):
            self.publish_verdicts(head, self.landing_verdict(head, completed_at=done))
            self.refused("has no valid completed_at", "task-claim", *claim)
        # The only verdict completing after the merge is not evidence the landing rested on.
        self.publish_verdicts(head, self.landing_verdict(head, completed_at="2026-12-13T22:00:00Z"))
        self.refused("completed by the time it merged", "task-claim", *claim)
        self.publish_verdicts(head, self.landing_verdict(head))
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")

    def test_close_refuses_a_verdict_without_a_valid_completion_instant(self):
        head, landed, ready = self.direct_landing()
        self.cover_with_landing_policy()
        self.publish_verdicts(head, self.landing_verdict(head, completed_at=None))
        close = list(self.direct_args(landed, ready))
        close[close.index("--run") + 1] = f"https://github.com/{self.REPOSITORY}/runs/1001"
        self.refused("has no valid completed_at", "task-close", *close)

    def test_a_refreshed_verdict_is_one_receipt_that_close_and_replay_both_accept(self):
        head, landed, ready = self.direct_landing(two_tasks=True)
        self.cover_with_landing_policy()
        refreshed = (self.landing_verdict(head), self.landing_verdict(head, run_id=1002,
                                                                      completed_at="2026-12-13T21:05:00Z"))
        self.publish_verdicts(head, *refreshed)

        def close(run):
            args = list(self.direct_args(landed, ready))
            args[args.index("--run") + 1] = f"https://github.com/{self.REPOSITORY}/runs/{run}"
            return args
        # Green A then green B: B is operative, so A's receipt is refused and B's is the one that closes.
        self.refused("is not the newest trusted", "task-close", *close(1001))
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-close", *close(1002))
        self.tasks.write_text(before, encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # Green A then red B before the merge: nothing releases the dependent.
        self.publish_verdicts(head, refreshed[0], self.landing_verdict(
            head, run_id=1002, conclusion="failure", header="verdict_reason=new_failure",
            completed_at="2026-12-13T21:05:00Z"))
        self.refused("is not a success", "task-claim", *claim)

    def test_close_and_replay_refuse_a_landing_that_is_not_the_tested_tree_or_a_malformed_policy_header(self):
        head, landed, claim = self.covered_close()
        good = f"verdict_reason=ok\nconclusion=success\npolicy_sha={'b' * 64}\n\n- none"
        for name, summary in {
                "missing": "verdict_reason=ok\nconclusion=success\n\n- none",
                "short": f"verdict_reason=ok\npolicy_sha={'b' * 63}\n\n",
                "uppercase": f"verdict_reason=ok\npolicy_sha={'B' * 64}\n\n",
                "duplicate": f"verdict_reason=ok\npolicy_sha={'b' * 64}\npolicy_sha={'c' * 64}\n\n",
                "after the header": f"verdict_reason=ok\nconclusion=success\n\npolicy_sha={'b' * 64}"}.items():
            with self.subTest(name):
                self.publish_verdicts(head, self.landing_verdict(head, summary=summary))
                self.refused("exactly one well-formed `policy_sha=<64 hex>`", "task-claim", *claim)
        # Historical proof is not compared with today's policy digest: any well-formed one stands.
        self.publish_verdicts(head, self.landing_verdict(head, summary=good))
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")

    def test_close_refuses_a_landed_commit_that_is_not_the_tested_tree_or_shape(self):
        # A landed commit that is not the tested tree, or whose parents are not the base (and head), is refused
        # at close, as the broker's post-merge read-back refuses it.
        head, landed, ready = self.direct_landing()
        self.cover_with_landing_policy()
        self.publish_verdicts(head, self.landing_verdict(head))
        run = f"https://github.com/{self.REPOSITORY}/runs/1001"
        other_tree = self.git("rev-parse", f"{self.base}^{{tree}}")
        stranger = self.git("commit-tree", other_tree, "-p", self.base, "-m", "a different landed tree")
        wrong_parent = self.git("commit-tree", self.git("rev-parse", f"{head}^{{tree}}"), "-p", self.base,
                                "-p", stranger, "-m", "merge of something else")
        for name, merged in {"tree": stranger, "parents": wrong_parent}.items():
            with self.subTest(name):
                state = self.state()
                state["pulls"]["21"]["merge_commit_sha"] = merged
                self.set_state(state)
                self.git("update-ref", "refs/remotes/origin/release/17/main", merged)
                args = list(self.direct_args(merged, ready))
                args[args.index("--run") + 1] = run
                self.refused("is not the tested landing", "task-close", *args)

    def test_close_direct_landing_never_downgrades_a_covered_product_when_the_policy_is_unreadable(self):
        head, landed, ready = self.direct_landing()
        policy = self.root / "ci" / "required-checks.json"
        actions = self.direct_args(landed, ready)  # a green Actions run on the PR head, the ordinary proof
        original = policy.read_text(encoding="utf-8")
        policy.unlink()
        self.refused("cannot read the landing policy", "task-close", *actions)
        for text in ("{not json", "[]", '{"version": 1, "landing": {}, "repositories": {}}',
                     '{"version": 2, "landing": {}, "repositories": []}'):
            policy.write_text(text, encoding="utf-8")
            self.refused("landing policy", "task-close", *actions)
        # Established noncoverage (a readable policy that does not list the repository) still takes the Actions run.
        policy.write_text(original, encoding="utf-8")
        self.accepted("task-close", *actions)

    def test_a_merged_direct_landing_keeps_its_verdict_after_later_refusals_and_other_prs(self):
        head, landed, ready = self.direct_landing(two_tasks=True)
        self.cover_with_landing_policy()
        verdict = f"https://github.com/{self.REPOSITORY}/runs/1001"
        self.publish_verdicts(head, self.landing_verdict(head))
        args = list(self.direct_args(landed, ready))
        args[args.index("--run") + 1] = verdict
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-close", *args)
        self.tasks.write_text(before, encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # After the merge the old publisher's `stale_base` failure on the closed PR, and a second PR sharing the
        # head, change nothing: the board-only dependent still starts.
        self.publish_verdicts(
            head, self.landing_verdict(head),
            self.landing_verdict(head, run_id=1002, conclusion="failure", header="verdict_reason=stale_base",
                                 completed_at="2026-12-13T22:00:00Z"),
            self.landing_verdict(head, run_id=1003, conclusion="failure", pr=22,
                                 header="verdict_reason=new_failure"))
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # A refusal that superseded the green before it merged still stops the dependent.
        self.publish_verdicts(
            head, self.landing_verdict(head),
            self.landing_verdict(head, run_id=1004, conclusion="failure", header="verdict_reason=new_failure"))
        self.refused("is not the newest trusted", "task-claim", *claim)

    def test_a_verified_direct_landing_settles_its_dependent_without_a_tick_pr(self):
        head, landed, ready = self.direct_landing(two_tasks=True)
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-close", *self.direct_args(landed, ready))
        # The records PR that ticks D-1 never lands, and the plan branch has since merged the landing.
        self.tasks.write_text(before, encoding="utf-8")
        plan_ref = f"refs/remotes/origin/{self.plan_branch}"
        tip = self.git("rev-parse", plan_ref)
        self.git("update-ref", plan_ref, self.git("commit-tree", self.git("rev-parse", f"{tip}^{{tree}}"),
                                                   "-p", tip, "-p", landed, "-m", "plan branch holds the landing"))
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        import otto_dev as dev

        ctx = dev._dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        board = dev._dev_board(ctx)
        closure = dev._dev_board_closed_row(ctx, dev._dev_task_row(ctx, "D-1"), dev._dev_plan_closures(ctx))
        self.assertEqual(dev._dev_dependency_merge(ctx, closure, board, dev._dev_board_run(ctx.workspace, board)),
                         ((self.REPOSITORY.casefold(), landed),))
        # A moved PR head, a failed run, a wrong base or a hold on the dependent still refuse.
        state = self.state()
        pull = state["pulls"]["21"]
        moved = self.git("commit-tree", self.git("rev-parse", f"{head}^{{tree}}"), "-p", self.base, "-m", "moved")
        pull["head"]["sha"] = moved
        self.set_state(state)
        self.refused("neither the PR head", "task-claim", *claim)
        pull["head"]["sha"] = head
        state["runs"]["90021"]["conclusion"] = "failure"
        self.set_state(state)
        self.refused("is not a completed successful run", "task-claim", *claim)
        state["runs"]["90021"]["conclusion"] = "success"
        pull["base"]["ref"] = "release/16/main"
        self.set_state(state)
        self.refused("recorded direct release-main landing does not verify", "task-claim", *claim)
        pull["base"]["ref"] = "release/17/main"
        self.set_state(state)
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        text = self.tasks.read_text(encoding="utf-8")
        held = text.replace("python3 -m unittest test_demo | [ ] |\n| R", "python3 -m unittest test_demo | "
                            "[ ] blocked: the owner has not ruled |\n| R", 1)
        self.assertNotEqual(held, text)
        self.tasks.write_text(held, encoding="utf-8")
        self.refused("Progress records a hold", "task-claim", *claim)

    def carried_landing(self, *, two_tasks=False):
        """An open carried row whose claimed commit is only on release/16/main."""
        self.define(two_tasks=two_tasks)
        self.claim()
        note = "[ ] — prior accepted work; record-only close pending"
        original = self.tasks.read_text(encoding="utf-8")
        carried = original.replace("test_demo | [ ] |", f"test_demo | {note} |", 1)
        self.assertNotEqual(carried, original)
        self.tasks.write_text(carried, encoding="utf-8")
        release = self.releases / "17.md"
        body = release.read_text(encoding="utf-8")
        plan_line = f"- [Plan {self.plan}](../plans/{self.folder.name}/plan.md) — Scratch demo."
        moved = (f"- [Plan {self.plan}](../plans/{self.folder.name}/plan.md) — "
                 "(from Release 16, owner, 2 Dec 2026; continue fresh) Scratch demo.")
        self.assertIn(plan_line, body)
        release.write_text(body.replace(plan_line, moved, 1), encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        file = self.root / "wf3-prior.py"
        file.write_text("# landed in the prior release\n", encoding="utf-8")
        self.git("add", "wf3-prior.py")
        tree = self.git("write-tree")
        self.git("reset", "-q", "HEAD", "--", "wf3-prior.py")
        landed = self.git("commit-tree", tree, "-p", self.base, "-m", "prior release work")
        self.git("update-ref", "refs/remotes/origin/release/16/main", landed)
        decision = self.message(
            "DECISION", self.LEAD, "release-17-lead",
            f"D-1: record-only close against its real Release 16 landing {landed[:8]}.",
            "carried-landing-decision")
        receipt = self.append_receipt(decision)
        return note, landed, receipt

    def test_close_closes_a_carried_card_on_its_verified_prior_landing(self):
        _note, landed, receipt = self.carried_landing(two_tasks=True)
        before = self.tasks.read_text(encoding="utf-8")
        args = (self.plan, "D-1", "--landed", f"{self.REPOSITORY}@{landed}",
                "--receipt", receipt, "--claims-left", "record only; landed in Release 16")
        result = self.accepted("task-close", *args)
        self.assertEqual(len(result.posted), 1)
        identity = f"{self.REPOSITORY}@{landed}"
        self.assertIn(
            f"[x] landed {identity} on release/16/main; accepted receipt {receipt}; "
            "READY-PROOF none; claims left: record only; landed in Release 16",
            self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"MERGED D-1 landed {identity}", closed)
        self.assertIn(f"closed: proof {receipt} (READY-PROOF none), review not recorded, "
                      "claims left: record only; landed in Release 16, prior landing release/16/main", closed)
        self.assertIn(f"<!-- otto:plan:{self.plan}:task:D-1:merge:landed:{identity} -->", closed)
        # The board-only close also satisfies a dependent card before its progress PR lands.
        self.tasks.write_text(before, encoding="utf-8")
        dependent = self.invoke("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                                "--holder", "worker-2", dry_run=True)
        self.assertTrue(dependent.ok, dependent.render())
        self.assertNotIn("unmerged dependencies", dependent.render())

    def test_close_landed_refuses_bad_repository_ancestry_and_receipt(self):
        _marker, landed, receipt = self.carried_landing()
        args = (self.plan, "D-1", "--landed", f"{self.REPOSITORY}@{landed}")
        self.refused("--landed requires --receipt", "task-close", *args)
        self.refused("--landed must be <owner/repository>@<full 40-character commit SHA>",
                     "task-close", self.plan, "D-1", "--landed",
                     f"{self.REPOSITORY}@{landed[:12]}", "--receipt", receipt)
        self.refused("prior landing repository banodoco/astrid-agent is not one of the plan's recorded",
                     "task-close", self.plan, "D-1", "--landed",
                     f"banodoco/astrid-agent@{landed}", "--receipt", receipt)
        unrelated = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                             "-p", self.base, "-m", "unrelated release tip")
        self.git("update-ref", "refs/remotes/origin/release/16/main", unrelated)
        self.refused("is not an ancestor of a carried-from release main", "task-close",
                     *args, "--receipt", receipt)
        self.git("update-ref", "refs/remotes/origin/release/16/main", landed)
        empty = self.append_receipt("")
        self.refused("is empty", "task-close", *args, "--receipt", empty)

    def test_close_landed_requires_an_explicit_lead_disposition(self):
        _marker, landed, _receipt = self.carried_landing()
        args = (self.plan, "D-1", "--landed", f"{self.REPOSITORY}@{landed}")
        body = f"D-1: record-only close against its real Release 16 landing {landed[:8]}."
        ordinary = self.append_receipt(body)
        diagnostic = "is not a DECISION from the recorded Release 17 Lead"
        self.refused(diagnostic, "task-close", *args, "--receipt", ordinary)
        non_lead = self.append_receipt(self.message(
            "DECISION", self.MANAGER, "manager", body, "non-lead-landing-decision"))
        self.refused(diagnostic, "task-close", *args, "--receipt", non_lead)
        unrelated = self.append_receipt(self.message(
            "DECISION", self.LEAD, "release-17-lead",
            f"D-2: record-only close against its real Release 16 landing {landed[:8]}.",
            "unrelated-landing-decision"))
        self.refused("does not explicitly authorize D-1 record-only close", "task-close",
                     *args, "--receipt", unrelated)

    def test_close_landed_refuses_an_ordinary_card(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        receipt = self.append_receipt(f"Accepted landing {'a' * 40}.")
        self.refused("--landed is only for a carried card; pass --merge", "task-close",
                     self.plan, "D-1", "--landed", f"{self.REPOSITORY}@{'a' * 40}",
                     "--receipt", receipt)

    def records_landing(self, *, two_tasks=False):
        """An astrid-dev-only card with a merged main records PR and green proof on its PR head."""
        self.define(two_tasks=two_tasks)
        self.lane()
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        original = self.tasks.read_text(encoding="utf-8")
        old = "| D-1 Build demo | N | — | demo.py |"
        new = "| D-1 Correct demo records | N | — | astrid-dev plans/demo.md |"
        self.assertIn(old, original)
        self.tasks.write_text(original.replace(old, new, 1), encoding="utf-8")
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER,
                      "--holder", self.WORKER)
        file = self.root / "wf3-records.md"
        file.write_text("# corrected records\n", encoding="utf-8")
        self.git("add", "wf3-records.md")
        tree = self.git("write-tree")
        self.git("reset", "-q", "HEAD", "--", "wf3-records.md")
        head = self.git("commit-tree", tree, "-p", self.base, "-m", "records PR head")
        landed = self.git("commit-tree", tree, "-p", self.base, "-m", "records PR squash landing")
        self.git("update-ref", "refs/remotes/origin/main", landed)
        state = self.state()
        state["pulls"]["17"] = {
            "merged": True, "merged_at": "2026-12-10T11:31:21Z", "state": "closed",
            "merge_commit_sha": landed, "title": "D-1 correct the demo records",
            "body": "D-1 lands through this records PR.",
            "head": {"ref": f"task/{self.plan}/D-1", "sha": head,
                     "repo": {"full_name": self.REPOSITORY}},
            "base": {"ref": "main", "repo": {"full_name": self.REPOSITORY}},
        }
        run = "48532272576"
        self.actions_job(state, run, head)
        self.set_state(state)
        ruling = self.message(
            "RULING", self.LEAD, "release-17-lead",
            "RULING D-1: this astrid-dev card proves on its records PR through Documentation integrity.",
            "records-landing-ruling")
        receipt = self.append_receipt(ruling)
        return landed, head, receipt, run

    def records_close_args(self, landed, receipt, run, repository=None):
        return (self.plan, "D-1", "--landed", f"{repository or self.REPOSITORY}@{landed}",
                "--receipt", receipt, "--run", run,
                "--claims-left", "record correction only; no code and no film proof",
                "--session", self.DISPATCHER)

    def test_close_closes_an_astrid_dev_card_on_its_records_pr(self):
        # RS1.18 (#3947): the green Documentation integrity run is on the PR head,
        # while --landed names its distinct squash merge on main; the Lead's venue RULING is enough.
        landed, _head, receipt, run = self.records_landing(two_tasks=True)
        before = self.tasks.read_text(encoding="utf-8")
        result = self.accepted("task-close", *self.records_close_args(landed, receipt, run))
        self.assertEqual(len(result.posted), 1)
        identity = f"{self.REPOSITORY}@{landed}"
        proof = f"https://github.com/{self.REPOSITORY}/actions/runs/{run}"
        pull = f"https://github.com/{self.REPOSITORY}/pull/17"
        self.assertIn(
            f"[x] landed {identity} on main; proof {proof}; accepted receipt {receipt}; "
            "READY-PROOF none; claims left: record correction only; no code and no film proof",
            self.tasks.read_text(encoding="utf-8"))
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"MERGED D-1 landed {identity}", closed)
        self.assertIn(f"closed: proof {proof} (READY-PROOF none), review not recorded, "
                      "claims left: record correction only; no code and no film proof, "
                      f"records PR {pull} on main; accepted receipt {receipt}", closed)
        self.assertIn(f"<!-- otto:plan:{self.plan}:task:D-1:merge:landed:{identity} -->", closed)
        self.assertIn(f"from_session: {self.DISPATCHER}", closed)
        # The board-only close also satisfies a dependent card before its progress PR lands.
        self.tasks.write_text(before, encoding="utf-8")
        dependent = self.invoke("task-claim", self.plan, "D-2", "--session", self.DISPATCHER,
                                "--holder", "worker-2", dry_run=True)
        self.assertTrue(dependent.ok, dependent.render())
        self.assertNotIn("unmerged dependencies", dependent.render())

    def test_review_start_checks_a_records_pr_squashed_onto_main(self):
        landed, head, receipt, run = self.records_landing()
        # As in the timeline lanes, the release records a provisional, uncut branch.
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            self.plan_branch, f"release/17/plan-{self.plan}"), encoding="utf-8")
        ready = self.ready_proof("D-1", self.WORKER, head)
        self.accepted("task-close", *self.records_close_args(landed, receipt, run),
                      "--ready-proof", ready)

        def review(reviewer, base):
            return (self.plan, "R", "--session", self.ORCHESTRATOR, "--reviewer", reviewer,
                    "--base", base, "--head", landed)

        self.refused("wrote covered code", "review-start", *review(self.WORKER, self.base))
        self.refused("records landing is not in the reviewed range", "review-start",
                     *review(self.REVIEWER, landed))
        state = self.state()
        post, = [item for item in state["comments"][str(self.board)] if item["html_url"] == ready]
        original = post["body"]
        post["body"] = original.replace(head, landed)
        self.set_state(state)
        self.refused("READY-PROOF must identify the records PR head", "review-start",
                     *review(self.REVIEWER, self.base))
        post["body"] = original.replace(f"from_session: {self.WORKER}", "from_session: other-worker")
        self.set_state(state)
        self.refused("not from a recorded holder", "review-start", *review(self.REVIEWER, self.base))
        post["body"] = original
        state["runs"][run]["conclusion"] = "failure"
        self.set_state(state)
        self.refused("not a green completed run", "review-start", *review(self.REVIEWER, self.base))
        state["runs"][run]["conclusion"] = "success"
        self.set_state(state)
        self.accepted("review-start", *review(self.REVIEWER, self.base))

    def test_review_start_accepts_a_records_card_closed_without_a_ready_proof(self):
        # PK-4b (#4871 8088138780): task close defaults --ready-proof to "none" on an
        # astrid-dev records card, so the review must accept the verified records landing
        # without a READY-PROOF comment naming its head. The dependency check binds the
        # merged records PR, the green run on its PR head and the accepted RULING receipt.
        landed, _head, receipt, run = self.records_landing()
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            self.plan_branch, f"release/17/plan-{self.plan}"), encoding="utf-8")
        self.accepted("task-close", *self.records_close_args(landed, receipt, run))
        self.assertIn("READY-PROOF none", self.tasks.read_text(encoding="utf-8"))
        self.accepted("review-start", self.plan, "R", "--session", self.ORCHESTRATOR,
                      "--reviewer", self.REVIEWER, "--base", self.base, "--head", landed)

    def test_close_records_pr_refuses_wrong_repository_and_evidence(self):
        landed, head, receipt, run = self.records_landing()
        args = self.records_close_args(landed, receipt, run)
        self.refused("records landing repository banodoco/astrid-agent must be banodoco/astrid-dev",
                     "task-close", *self.records_close_args(
                         landed, receipt, run, repository="banodoco/astrid-agent"))
        without_run = tuple(part for part in args if part not in {run, "--run"})
        self.refused("records-PR landing requires --run", "task-close", *without_run)
        state = self.state()
        state["runs"][run]["head_sha"] = landed
        self.set_state(state)
        self.refused("does not contain the exact merged SHA", "task-close", *args)
        state["runs"][run].update(head_sha=head, conclusion="failure")
        self.set_state(state)
        self.refused("not a green completed run", "task-close", *args)
        state["runs"][run]["conclusion"] = "success"
        self.set_state(state)
        ordinary = self.append_receipt("D-1 records PR accepted")
        self.refused("not a RULING from the recorded orchestrator or Release 17 Lead",
                     "task-close", *self.records_close_args(landed, ordinary, run))
        manager = self.append_receipt(self.message(
            "RULING", self.MANAGER, "manager",
            "RULING D-1: prove this card on its records PR.", "manager-records-ruling"))
        self.refused("not a RULING from the recorded orchestrator or Release 17 Lead",
                     "task-close", *self.records_close_args(landed, manager, run))
        unrelated = self.append_receipt(self.message(
            "RULING", self.LEAD, "release-17-lead",
            "RULING D-2: prove this card on its records PR.", "unrelated-records-ruling"))
        self.refused("does not explicitly authorize D-1 records-PR proof",
                     "task-close", *self.records_close_args(landed, unrelated, run))

    def test_close_records_pr_requires_the_matching_main_landing(self):
        landed, _head, receipt, run = self.records_landing()
        args = self.records_close_args(landed, receipt, run)
        state = self.state()
        state["pulls"]["17"]["base"]["ref"] = "release/17/main"
        self.set_state(state)
        self.refused("does not identify one merged records PR on main", "task-close", *args)
        state["pulls"]["17"]["base"]["ref"] = "main"
        state["pulls"]["17"]["title"] = "D-2 correct other records"
        state["pulls"]["17"]["body"] = "D-2 lands here."
        self.set_state(state)
        self.refused("records PR #17 does not name D-1", "task-close", *args)
        state["pulls"]["17"]["title"] = "D-1 correct the demo records"
        state["pulls"]["17"]["body"] = "D-1 lands through this records PR."
        self.set_state(state)
        unrelated = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                             "-p", self.base, "-m", "unrelated main tip")
        self.git("update-ref", "refs/remotes/origin/main", unrelated)
        self.refused("is not an ancestor of main", "task-close", *args)

    def superseded_records_receipt(self, *, records_pr="#17", links_closure=True):
        """D-1 closed on the Lead's first venue RULING; its record then names a later Lead RULING,
        which names `records_pr` and links the MERGED closure unless `links_closure` is false.
        Return (landed, head, first receipt, later receipt, closure link, run)."""
        landed, head, first, run = self.records_landing(two_tasks=True)
        self.accepted("task-close", *self.records_close_args(landed, first, run))
        closure = self.state()["comments"][str(self.board)][-1]["html_url"]
        ruling = self.message(
            "RULING", self.LEAD, "release-17-lead",
            f"RULING D-1: its records PR {records_pr} landed on main. "
            + (f"The MERGED closure {closure} stays canonical. " if links_closure else "")
            + "This RULING is its current accepted receipt and supersedes the earlier one.",
            "superseding-records-ruling")
        later = self.append_receipt(ruling)
        self.tasks.write_text(self.tasks.read_text(encoding="utf-8").replace(first, later, 1),
                              encoding="utf-8")
        return landed, head, first, later, closure, run

    def records_dependent(self, head):
        """D-1 counts done for D-2: the review path's own check returns `head`, and a dependent
        card's claim passes its dependency check."""
        import otto_dev as dev

        ctx = dev._dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        board = dev._dev_board(ctx)
        row = dev._dev_task_row(ctx, "D-1")
        checked = dev._dev_records_landed_dependency(
            ctx, row, board, dev._dev_board_run(ctx.workspace, board),
            *dev._DEV_RECORDS_LANDED_ONLY.fullmatch(row.progress).groups())
        self.assertEqual(checked, head)
        claim = ("task-claim", self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-2")
        dependent = self.invoke(*claim, dry_run=True)
        self.assertTrue(dependent.ok, dependent.render())
        self.assertNotIn("unmerged dependencies", dependent.render())

    def test_a_records_card_counts_done_when_a_live_ruling_supersedes_its_closures_receipt(self):
        """Plan 12 R18-0: task close wrote the MERGED closure on a receipt a later Lead RULING
        (#4088 7761540663) superseded, naming the closure as canonical. The closure keeps its line."""
        landed, head, first, later, closure, _run = self.superseded_records_receipt()
        self.assertNotEqual(first, later)
        closed = next(post["body"] for post in self.state()["comments"][str(self.board)]
                      if f"MERGED D-1 landed {self.REPOSITORY}@{landed}" in post["body"])
        self.assertIn(f"records PR https://github.com/{self.REPOSITORY}/pull/17 on main; "
                      f"accepted receipt {first}", closed)
        self.records_dependent(head)
        # The ruling may name the records PR by its URL instead of `#<number>`.
        by_url = self.append_receipt(self.message(
            "RULING", self.LEAD, "release-17-lead",
            f"RULING D-1: its records PR https://github.com/{self.REPOSITORY}/pull/17 landed on main. "
            f"The MERGED closure {closure} stays canonical.", "superseding-records-ruling-url"))
        self.tasks.write_text(self.tasks.read_text(encoding="utf-8").replace(later, by_url, 1),
                              encoding="utf-8")
        self.records_dependent(head)

    def test_a_ruling_naming_another_records_pr_does_not_supersede_a_closures_receipt(self):
        _landed, _head, _first, later, _closure, _run = self.superseded_records_receipt(records_pr="#18")
        claim = ("task-claim", self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-2")
        self.refused(f"unmerged dependencies D-1: receipt {later} does not supersede the closure's "
                     "receipt", *claim)

    def test_a_ruling_that_does_not_link_the_closure_does_not_supersede_its_receipt(self):
        _landed, _head, _first, later, _closure, _run = self.superseded_records_receipt(links_closure=False)
        claim = ("task-claim", self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-2")
        self.refused(f"unmerged dependencies D-1: receipt {later} does not supersede the closure's "
                     "receipt", *claim)

    def test_a_ruling_does_not_supersede_a_closure_receipt_that_follows_it(self):
        """A closure rewritten after the ruling to name a later comment is not the earlier,
        superseded receipt."""
        _landed, _head, first, later, _closure, _run = self.superseded_records_receipt()
        newer = self.append_receipt("An unrelated comment posted after the ruling.")
        state = self.state()
        post = next(post for post in state["comments"][str(self.board)] if "MERGED D-1 landed" in post["body"])
        post["body"] = post["body"].replace(first, newer)
        self.set_state(state)
        claim = ("task-claim", self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-2")
        self.refused(f"unmerged dependencies D-1: receipt {later} does not supersede the closure's "
                     "receipt", *claim)

    def push_nothing_card(self):
        """D-1 becomes a rehearsal card: its own row says nothing is pushed."""
        self.define()
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("| D-1 Build demo |", "| D-1 Rehearse the demo; nothing is pushed |", 1),
                              encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        return self.append_receipt("Accepted rehearsal receipt: the scratch Final rendered; nothing was pushed.")

    def test_close_closes_a_card_that_pushes_nothing_on_its_accepted_receipt(self):
        receipt = self.push_nothing_card()
        result = self.accepted("task-close", self.plan, "D-1", "--receipt", receipt,
                               "--claims-left", "no merge exists by design")
        self.assertEqual(len(result.posted), 1)
        progress = self.tasks.read_text(encoding="utf-8")
        self.assertIn(f"[x] proof-only, nothing pushed; accepted receipt {receipt}; READY-PROOF none; "
                      "claims left: no merge exists by design", progress)
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn("MERGED D-1 proof-only", closed)
        self.assertIn(f"closed: proof {receipt} (READY-PROOF none), review not recorded, "
                      "claims left: no merge exists by design, no branch (nothing pushed)", closed)
        # A rerun updates the same post and record instead of refusing or adding another.
        again = self.accepted("task-close", self.plan, "D-1", "--receipt", receipt,
                              "--claims-left", "no merge exists by design")
        self.assertTrue(again.ok, again.render())

    def test_close_without_a_merge_refuses_a_card_that_does_not_push_nothing(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        receipt = self.append_receipt("A receipt for a card that does push.")
        self.refused("--merge is required; only a card whose row says it pushes nothing",
                     "task-close", self.plan, "D-1", "--receipt", receipt)
        self.refused("--merge is required; only a card whose row says it pushes nothing",
                     "task-close", self.plan, "D-1")

    def test_close_refuses_a_receipt_with_a_merge_and_a_missing_receipt(self):
        receipt = self.push_nothing_card()
        self.refused("--receipt is only for a card whose row says it pushes nothing; pass --merge",
                     "task-close", self.plan, "D-1", "--merge", "a" * 40, "--run", receipt,
                     "--receipt", receipt)
        self.refused("pass --receipt", "task-close", self.plan, "D-1")
        self.refused("is not a comment URL", "task-close", self.plan, "D-1", "--receipt", "not-a-link")

    def test_a_card_depending_on_a_proof_only_card_counts_it_done(self):
        self.define(two_tasks=True)
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("| D-1 Build demo |", "| D-1 Rehearse the demo; nothing is pushed |", 1),
                              encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        claim = ("task-claim", self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.refused("unmerged dependencies D-1", *claim)
        receipt = self.append_receipt("Accepted rehearsal receipt: nothing was pushed.")
        self.accepted("task-close", self.plan, "D-1", "--receipt", receipt, "--claims-left", "none")
        self.accepted(*claim)

    def test_a_records_card_closed_by_hand_counts_done_when_its_progress_names_its_records_merge(self):
        """Plan 135 SW-0c: a records-only card ticked `[x] done` by hand. No task close form takes
        it (no merge on a plan branch, no receipt, no records-landing row), so the close the tool
        verifies is the merge commit of its records PR on main, named in its Progress cell."""
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        original = self.tasks.read_text(encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        records = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                           "-p", self.base, "-m", "records PR merged to main")
        self.git("update-ref", "refs/remotes/origin/main", records)

        def closed(progress):
            self.tasks.write_text(original.replace(
                "test_demo | [ ] |", f"test_demo | {progress} |", 1), encoding="utf-8")

        closed("[x] done 13 Dec 2026 (checks recorded per row)")
        self.refused("unmerged dependencies D-1: record the exact merge, linked READY-PROOF and "
                     "closure proof", "task-claim", *claim)
        # The commit must be where the cell says: one that is on neither main nor a plan branch refuses.
        elsewhere = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                              "-p", self.base, "-m", "not on main")
        self.assertNotEqual(elsewhere, records)
        closed(f"[x] done 13 Dec 2026 (records PR #4553 merged to main as {elsewhere})")
        self.refused("not on a recorded plan branch", "task-claim", *claim)
        closed(f"[x] done 13 Dec 2026 (checks recorded per row; records PR #4553 merged to main "
                f"as {records})")
        self.assertIn("READY D-2", _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)))
        self.accepted("task-claim", *claim)

    def test_a_dependency_closed_on_a_board_the_plan_left_still_counts_done(self):
        """Plan 35 S35-2dL: its dependency's MERGED post is on `board: lane dependable plan 35`
        #2847, though the plan is now recorded on `board: lane fixes plan 35` #4942. The post is
        found there and read with that board's own run."""
        from otto_dev import _dev_task_ready_lines

        head, merge, ready = self.closable(two_tasks=True)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.change_lane(run=f"release-18-plan-{self.plan}")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
        self.assertIn("READY D-2", lines)
        self.assertTrue(lines[-1].endswith("0 to check"), lines)
        self.accepted("task-claim", *claim)

    def test_a_closure_is_read_once_across_the_boards_of_one_plan_and_with_its_board_run(self):
        head, merge, ready = self.closable(two_tasks=True)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        old, _new = self.change_lane()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        state = self.state()
        posts = state["comments"][str(old)]
        twin = dict(state["issues"][0], number=state["next_issue"])
        state["next_issue"] += 1
        state["issues"].append(twin)
        missing = "missing or ambiguous MERGED closure on the recorded board or an earlier board of this plan"

        # The same MERGED post on a second board of this plan is ambiguous.
        twin["title"] = f"board: lane h3 plan {self.plan}"
        state["comments"][str(twin["number"])] = [dict(posts[-1])]
        self.set_state(state)
        self.refused(missing, "task-claim", *claim)
        # A board of another plan is not this plan's, whatever it carries.
        twin["title"] = f"board: lane dependable plan {int(self.plan) + 1}"
        state["comments"][str(old)] = []
        self.set_state(state)
        self.refused(missing, "task-claim", *claim)
        # On a board of this plan, the post carries the run of the board it is on.
        twin["title"] = f"board: lane h3 plan {self.plan}"
        twin["body"] = re.sub(r"(?m)^run: \S+$", f"run: release-16-plan-{self.plan}", twin["body"])
        self.set_state(state)
        self.refused("MERGED closed line does not match the recorded dependency evidence",
                     "task-claim", *claim)
        state["comments"][str(twin["number"])], state["comments"][str(old)] = [], posts
        self.set_state(state)
        self.accepted("task-claim", *claim)

    def test_a_review_verdict_on_a_board_the_plan_left_still_closes_its_review(self):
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
        self.change_lane(run=f"release-18-plan-{self.plan}")
        with self.tasks.open("a", encoding="utf-8") as handle:
            handle.write("| D-2 After review | N | R | demo.py | python3 -m unittest test_demo | [ ] |\n")
        self.reserve("D-2", "worker-2")

    def test_task_ready_settles_a_closed_card_whose_tick_is_not_on_main(self):
        from otto_dev import _dev_task_ready_lines

        head, merge, ready = self.closable(two_tasks=True)
        main = self.tasks.read_text(encoding="utf-8")
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.tasks.write_text(main, encoding="utf-8")
        # The MERGED post is the close every reader takes, so the unticked row is no card at all:
        # no CHECK, no records PR, and D-1's dependents are free on the board's close alone.
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)),
                         ["READY D-2", "1 ready, 0 held, 0 waiting, 0 to check"])
        self.accepted("task-claim", self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")

    def test_task_ready_settles_a_proof_only_card_closed_on_the_board(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("| D-1 Build demo |", "| D-1 Rehearse the demo; nothing is pushed |", 1),
                              encoding="utf-8")
        main = self.tasks.read_text(encoding="utf-8")
        receipt = self.append_receipt("Accepted rehearsal receipt: nothing was pushed.")
        self.accepted("task-close", self.plan, "D-1", "--receipt", receipt, "--claims-left", "none")
        self.tasks.write_text(main, encoding="utf-8")
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)),
                         ["READY D-2", "1 ready, 0 held, 0 waiting, 0 to check"])

    def test_a_merge_still_needs_a_run(self):
        head, merge, ready = self.closable()
        self.refused("--run is required with --merge", "task-close", self.plan, "D-1", "--merge", merge,
                     "--ready-proof", ready)

    def test_close_requires_the_task_commit_in_the_merge(self):
        head, merge, ready = self.closable(two_tasks=True)
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        task_ref = f"refs/remotes/origin/task/{self.plan}/D-1"
        # A task branch that still exists decides the task commit; work the
        # merge lacks refuses, whatever the READY-PROOF says.
        unmerged = self.git("commit-tree", self.git("rev-parse", f"{head}^{{tree}}"), "-p", head,
                            "-m", "work the merge lacks")
        self.git("update-ref", task_ref, unmerged)
        args = (self.plan, "D-1", "--merge", merge, "--run", receipt, "--ready-proof", ready)
        self.refused(f"contains none of: task/{self.plan}/D-1 at {unmerged}; merge the task's last "
                     "commit, or pass --task-sha", "task-close", *args)
        # --task-sha names the card's commit outright; only its containment is checked.
        dry = self.invoke("task-close", *args, "--task-sha", head, dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        # Any task branch the card has will do, here an author branch its row names.
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace(
            "| D-1 Build demo | N | — | demo.py |",
            f"| D-1 Build demo | N | — | demo.py; continue `task/{self.plan}/demo-author` |"),
            encoding="utf-8")
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/demo-author", head)
        dry = self.invoke("task-close", *args, dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.tasks.write_text(text, encoding="utf-8")
        self.git("update-ref", "-d", f"refs/remotes/origin/task/{self.plan}/demo-author")
        self.git("update-ref", task_ref, head)
        # Old flags are still accepted and ignored; the branch state is the fact.
        self.accepted("task-close", self.plan, "D-1", "--merge", merge, "--run", receipt,
                      "--ready-proof", ready, "--session", self.MANAGER, "--branch-deleted",
                      "--worktree-removed", "--review", "not needed: route N",
                      "--checkout", "/nonexistent", "--claims-left", "none")
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"review not needed: route N, claims left: none, "
                      f"branch retained at {head}", closed)
        self.assertNotIn("worktree removed", closed)
        # The closure satisfies a dependent card's claim.
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                             "--holder", "worker-2", dry_run=True)
        self.assertTrue(result.ok, result.render())

    def test_close_without_a_task_branch_or_ready_proof_needs_task_sha(self):
        head, merge, _ = self.closable()
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        args = (self.plan, "D-1", "--merge", merge, "--run", receipt)
        self.refused("pass --task-sha", "task-close", *args)
        outside = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                           "-p", self.base, "-m", "a different task head")
        self.refused(f"does not contain --task-sha {outside}", "task-close",
                     *args, "--task-sha", outside)
        self.accepted("task-close", *args, "--task-sha", head)
        self.assertIn(f"[x] merged {merge}; READY-PROOF none; proof {receipt}; claims left: none stated",
                      self.tasks.read_text(encoding="utf-8"))

    def test_close_signs_with_the_mailbox_and_reports_a_kept_branch(self):
        head, merge, ready = self.closable(two_tasks=True)
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        # --task-sha names the commit; the task branch still exists, so the
        # record must not say it was deleted.
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", head)
        self.accepted("task-close", self.plan, "D-1", "--merge", merge, "--run", receipt,
                      "--ready-proof", ready, "--task-sha", head, "--session", "p9-demo-manager")
        closed = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn("from: p9-demo-manager\n", closed)
        self.assertIn(f"branch retained at {head}", closed)
        # A closure signed with a mailbox name still satisfies a dependent card.
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                             "--holder", "worker-2", dry_run=True)
        self.assertTrue(result.ok, result.render())

    def test_close_refuses_inactive_plans_review_rows_and_closed_cards(self):
        head, merge, ready = self.closable(two_tasks=True)
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        args = ("--merge", merge, "--run", receipt, "--ready-proof", ready)
        self.refused("review rows close through review verdict", "task-close", self.plan, "R", *args)
        self.refused("expected exactly one card", "task-close", self.plan, "D-9", *args)
        plan = self.folder / "plan.md"
        text = plan.read_text(encoding="utf-8")
        plan.write_text(text.replace("**Status:** active", "**Status:** done"), encoding="utf-8")
        self.refused("task close requires an active plan", "task-close", self.plan, "D-1", *args)
        plan.write_text(text, encoding="utf-8")
        self.accepted("task-close", self.plan, "D-1", *args)
        # A second close of the card for another merge refuses.
        self.reserve("D-2", "worker-2")
        second_head, second_merge = self.candidate(merge, "worker-2", "worker-2")
        other = self.append_receipt(f"PROOF {second_merge}: 1 passed")
        self.refused("D-1: already closed", "task-close", self.plan, "D-1", "--merge", second_merge,
                     "--run", other, "--task-sha", second_head)
        self.tasks.write_text(self.tasks.read_text(encoding="utf-8").replace(
            "[ ] holder: worker-2", "[~] superseded by D-1"), encoding="utf-8")
        self.refused("D-2: already closed", "task-close", self.plan, "D-2", "--merge", second_merge,
                     "--run", other, "--task-sha", second_head)
        # A cell marked [x] by hand, without the closed record, names the fix instead of "already closed".
        self.tasks.write_text(self.tasks.read_text(encoding="utf-8").replace(
            "[~] superseded by D-1", "[x] merged 1234abcd; proof 47678247412"), encoding="utf-8")
        self.refused("D-2: Progress is marked [x] without the closed record", "task-close", self.plan, "D-2",
                     "--merge", second_merge, "--run", other, "--task-sha", second_head)

    def test_close_rerun_for_the_same_merge_updates_its_record_and_post(self):
        head, merge, ready = self.closable()
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        args = (self.plan, "D-1", "--merge", merge, "--run", receipt, "--ready-proof", ready)
        self.accepted("task-close", *args, "--claims-left", "none")
        posts = len(self.state()["comments"][str(self.board)])
        before = self.snapshot()
        dry = self.invoke("task-close", *args, "--claims-left", "Windows not run", dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(self.snapshot(), before)
        result = self.invoke("task-close", *args, "--claims-left", "Windows not run")
        self.assertTrue(result.ok, result.render())
        self.assertEqual(len(result.posted), 1, result.render())
        comments = self.state()["comments"][str(self.board)]
        self.assertEqual(len(comments), posts)
        self.assertIn("claims left: Windows not run, branch deleted", comments[-1]["body"])
        self.assertIn("claims left: Windows not run |", self.tasks.read_text(encoding="utf-8"))
        self.assertNotIn("claims left: none", self.tasks.read_text(encoding="utf-8"))
        repeat = self.invoke("task-close", *args, "--claims-left", "Windows not run")
        self.assertEqual(repeat.status, "no-op", repeat.render())

    def test_close_rerun_is_a_no_op_when_the_client_appended_a_footer_to_its_post(self):
        head, merge, ready = self.closable()
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        args = (self.plan, "D-1", "--merge", merge, "--run", receipt, "--ready-proof", ready,
                "--claims-left", "none")
        self.accepted("task-close", *args)
        state = self.state()
        posted = state["comments"][str(self.board)][-1]
        posted["body"] += "\n\n---\n_Generated by [Claude Code](https://claude.ai/code)_"
        self.set_state(state)
        repeat = self.invoke("task-close", *args)
        self.assertEqual(repeat.status, "no-op", repeat.render())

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

    def test_an_open_note_naming_a_merge_without_the_dash_names_the_dash(self):
        # Plan 128 CR-3b, 8 Dec: "[ ] The route … (CR-3 merged b45d7ce2) …" was CHECK with no
        # reason; the refusal now names the one-character fix.
        self.define(two_tasks=True)
        self.claim()
        self.set_progress("D-1", "[ ] route is on the plan branch (CR-3 merged b45d7ce2)")
        self.refused("written '[ ] — <note>' (with the dash)", "task-claim", self.plan, "D-1",
                     "--session", self.MANAGER, "--holder", self.WORKER)
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("| [ ] route is on", "| [ ] — route is on", 1),
                              encoding="utf-8")
        self.reserve("D-1", self.WORKER)

    def test_a_recorded_hold_is_neither_ready_nor_claimable(self):
        # dependable dispatcher, #3192 TOOL-FAULT 7492035277: `--free` admitted S35-4w, whose
        # Progress said "[ ] blocked: receiving interface and writer reservation".
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()

        def set_d1(progress):
            lines = self.tasks.read_text(encoding="utf-8").splitlines(keepends=True)
            row = next(i for i, line in enumerate(lines) if line.startswith("| D-1"))
            cells = lines[row].rstrip("\n").split("|")
            cells[-2] = f" {progress} "
            lines[row] = "|".join(cells) + "\n"
            self.tasks.write_text("".join(lines), encoding="utf-8")

        for progress, expected in (
                ("[ ] blocked: receiving interface and writer reservation",
                 "WAITING D-1 blocked: receiving interface and writer reservation"),
                ("[ ] waiting on Plan 38 on release/17/main; Lead's by-id gate",
                 "WAITING D-1 on Plan 38 on release/17/main")):
            with self.subTest(progress=progress):
                set_d1(progress)
                result = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
                self.assertIn(expected, result)
                self.assertNotIn("READY D-1", result)
                self.refused("Progress records a hold", "task-claim", self.plan, "D-1",
                             "--session", self.MANAGER, "--holder", self.WORKER)
        set_d1("[ ]")
        self.assertIn("READY D-1", _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)))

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

    def test_task_ready_leaves_a_row_that_runs_on_the_owners_computer_to_the_owner(self):
        # Plan 126 TS-25 was admitted to a dispatcher though its scope says it runs on the
        # owner's computer (#3149 7515706965).
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("| demo.py |", "| demo.py; runs on the owner's computer |", 1),
                              encoding="utf-8")
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)),
                         ["WAITING D-1 on the owner: it runs on the owner's computer; "
                          "the orchestrator routes it to the Lead's owner list",
                          "0 ready, 0 held, 1 waiting, 0 to check"])

    def test_task_ready_leaves_tester_and_windows_rows_to_the_owner(self):
        # Plan 93 CD-5/CD-0L were repeatedly admitted although one needs a tester and the
        # other a real Windows machine (#2795 TOOL-FAULT 7576918217).
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        text = text.replace("| demo.py |", "| demo.py; run by a tester through a user test request |", 1)
        text = text.replace("| demo.py |", "| demo.py; on a Windows machine with Desktop installed |", 1)
        self.tasks.write_text(text, encoding="utf-8")
        reason = "on the owner: it requires a tester or a Windows machine; the orchestrator routes it to the Lead's owner list"
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)),
                         [f"WAITING D-1 {reason}", f"WAITING D-2 {reason}",
                          "0 ready, 0 held, 2 waiting, 0 to check"])

    def test_task_ready_held_lists_a_board_reservation_main_does_not_show(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        self.reserve("D-1", self.WORKER)
        before = self.snapshot()
        result = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, held=True))
        self.assertTrue(result[0].startswith(f"HELD D-1 by {self.WORKER} chat: none base: none state: unstarted act-on: "),
                        result)
        self.assertEqual(result[-1], "1 held, 1 open")
        self.assertEqual(self.snapshot(), before)

    def test_task_ready_plan_view_holds_a_board_reservation_main_does_not_show(self):
        """`task ready <plan>` lists what `task claim` would accept: a card the board reserves,
        whose Progress cell on main does not name the holder yet, is HELD, not READY (#3162
        TS-4 by h3-ts4-2; Plan 121 CC-13R, which the lane's `--held` already listed)."""
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        before = self.tasks.read_text(encoding="utf-8")
        self.reserve("D-1", self.WORKER)
        # The claim's progress PR has not reached main: the record shows no holder, the board does.
        self.tasks.write_text(before, encoding="utf-8")
        snapshot = self.snapshot()
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)),
                         [f"HELD D-1 by {self.WORKER}", "WAITING D-2 on D-1",
                          "0 ready, 1 held, 1 waiting, 0 to check"])
        self.refused("RESERVATION by " + self.WORKER, "task-claim", self.plan, "D-1",
                     "--session", self.MANAGER, "--holder", "worker-other")
        self.assertEqual(self.snapshot(), snapshot)

    def test_task_ready_never_offers_unreserved_worker_evidence_as_a_fresh_start(self):
        # Dependable #2795 FLAG 7570341302: EA-2a/EA-3a/EA-3c had proof posts but no
        # RESERVATION, so --free offered duplicate workers while their proof runs were live.
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        args = SimpleNamespace(plan=self.plan)
        for kind in ("READY-PROOF", "BLOCKED"):
            with self.subTest(kind=kind):
                body = self.message(kind, self.WORKER, "worker", f"{kind} D-1 on task/1/D-1",
                                    f"unreserved-{kind}")
                receipt = self.append_receipt(body)
                result = _dev_task_ready_lines(self.workspace, args)
                self.assertIn(f"CHECK D-1: {kind} comment {receipt.rsplit('-', 1)[-1]} from {self.WORKER} "
                              "has no RESERVATION; claim that worker before resuming or answering it; "
                              "do not start a duplicate", result)
                self.assertNotIn("READY D-1", result)
                state = self.state()
                state["comments"][str(self.board)].pop()
                self.set_state(state)
        self.reserve("D-1", self.WORKER)
        self.assertIn(f"HELD D-1 by {self.WORKER}", _dev_task_ready_lines(self.workspace, args))

    def test_task_ready_offers_answered_unreserved_worker_evidence_as_a_fresh_start(self):
        # A dead chat's RELEASE, or a later MERGED, answers its historical worker evidence. With
        # no current reservation or Progress holder, the card must admit a fresh holder (#3875).
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        args = SimpleNamespace(plan=self.plan)
        for evidence, answer in (("READY-PROOF", "RELEASE"), ("BLOCKED", "MERGED")):
            with self.subTest(evidence=evidence, answer=answer):
                body = self.message(evidence, self.WORKER, "worker",
                                    f"{evidence} D-1 on task/1/D-1", f"answered-{evidence}")
                self.append_receipt(body)
                self.append_receipt(f"run: x\nfrom: {self.ORCHESTRATOR}\nto: all\ntype: {answer}\n\n"
                                    f"{answer} D-1 answers the old worker")
                self.assertEqual(_dev_task_ready_lines(self.workspace, args),
                                 ["READY D-1", "1 ready, 0 held, 0 waiting, 0 to check"])
                lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, free=5))
                self.assertEqual(lines[-2:], [f"ADMIT START [{self.plan}] D-1",
                                              "0 held, chatgpt open 0 of 3, ember running 0; free 5, 1 admitted"],
                                 lines)
                state = self.state()
                del state["comments"][str(self.board)][-2:]
                self.set_state(state)

    def test_task_ready_reads_a_worker_proofs_card_from_its_evidence_line_not_its_prose(self):
        # Lead, 11 Dec 2026 (#3192 comment 7603940397): an EA-3a proof's prose mention of EA-3b
        # read as EA-3b evidence, so `task ready` emitted a phantom CHECK EA-3b and invited a
        # false RESERVATION. A worker post names its own card on the evidence line and nowhere else.
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        # D-2 depends on nothing, so its own line is READY unless a phantom CHECK hides it.
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | — |"), encoding="utf-8")
        args = SimpleNamespace(plan=self.plan)
        for kind in ("READY-PROOF", "BLOCKED"):
            with self.subTest(kind=kind):
                body = self.message(kind, self.WORKER, "worker",
                                    f"{kind} D-1 on task/1/D-1; the D-2 fixture is untouched",
                                    f"evidence-line-{kind}")
                receipt = self.append_receipt(body)
                result = _dev_task_ready_lines(self.workspace, args)
                # The evidence line's own card keeps the existing unreserved CHECK.
                self.assertIn(f"CHECK D-1: {kind} comment {receipt.rsplit('-', 1)[-1]} from {self.WORKER} "
                              "has no RESERVATION; claim that worker before resuming or answering it; "
                              "do not start a duplicate", result)
                # The prose mention is evidence for nothing: D-2 stays READY.
                self.assertIn("READY D-2", result)
                self.assertFalse([line for line in result if line.startswith("CHECK D-2")], result)
                state = self.state()
                state["comments"][str(self.board)].pop()
                self.set_state(state)

    def test_task_ready_reads_a_repo_first_ready_proofs_card_from_its_branch(self):
        # Follow-up (#3192 comment 7603940397): a repo-first proof names the repository first and
        # the card as its branch (`READY-PROOF <repo> task/<plan>/<card> <sha> …`, the shape
        # `_DEV_READY_PROOF` accepts), so the evidence line — not its leading token — carries the
        # card. It must still yield CHECK D-1, and a later prose mention of D-2 must not.
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        # D-2 depends on nothing, so its own line is READY unless a phantom CHECK hides it.
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                               "| D-2 Finish demo | N | — |"), encoding="utf-8")
        args = SimpleNamespace(plan=self.plan)
        body = self.message("READY-PROOF", self.WORKER, "worker",
                            f"READY-PROOF {self.REPOSITORY} task/{self.plan}/D-1 {'a' * 40} "
                            "python3 -m unittest test_demo: 1 passed claims left: none\n\n"
                            "D-2 follows once D-1 lands.",
                            "repo-first-evidence-line")
        receipt = self.append_receipt(body)
        result = _dev_task_ready_lines(self.workspace, args)
        # The branch names the card, so the existing unreserved CHECK still fires.
        self.assertIn(f"CHECK D-1: READY-PROOF comment {receipt.rsplit('-', 1)[-1]} from {self.WORKER} "
                      "has no RESERVATION; claim that worker before resuming or answering it; "
                      "do not start a duplicate", result)
        # The later prose mention is evidence for nothing: D-2 stays READY.
        self.assertIn("READY D-2", result)
        self.assertFalse([line for line in result if line.startswith("CHECK D-2")], result)

    def test_task_ready_skips_routed_rows(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        lines = self.tasks.read_text(encoding="utf-8").splitlines(keepends=True)
        row = next(i for i, line in enumerate(lines) if line.startswith("| D-1"))
        cells = lines[row].rstrip("\n").split("|")
        for progress in ("[~] routed: inherited and nonblocking (https://github.com/o/r/issues/1)",
                         "moved to Plan 121 (owner, 2 Dec 2026)",
                         "Deferred to Release 18; gate moved to Plan 75",
                         "Open"):
            with self.subTest(progress=progress):
                cells[-2] = f" {progress} "
                lines[row] = "|".join(cells) + "\n"
                self.tasks.write_text("".join(lines), encoding="utf-8")
                result = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
                self.assertFalse([line for line in result
                                  if line.startswith(("CHECK", "READY D-1"))], result)
        cells[-2] = " [ ] waiting on the R17 candidate's physical check; no-spend eligibility retained "
        lines[row] = "|".join(cells) + "\n"
        self.tasks.write_text("".join(lines), encoding="utf-8")
        result = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
        self.assertIn("WAITING D-1 on the R17 candidate's physical check", result)
        cells[-2] = " Release 17 "
        lines[row] = "|".join(cells) + "\n"
        self.tasks.write_text("".join(lines), encoding="utf-8")
        result = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
        self.assertIn("READY D-1", result)

    def test_task_ready_free_lane_held_wait_on_a_row_carried_to_a_later_release(self):
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        lines = self.tasks.read_text(encoding="utf-8").splitlines(keepends=True)
        row = next(i for i, line in enumerate(lines) if line.startswith("| D-1"))
        cells = lines[row].rstrip("\n").split("|")
        args = SimpleNamespace(plan=self.plan)
        for progress, expected in (
                ("Release 18 (owner, 5 Dec 2026) — [ ] after the cut", "WAITING D-1 on Release 18"),
                ("Release 18 (owner, 5 Dec 2026) — partial trace; 5 pass", "WAITING D-1 on Release 18"),
                ("Release 17 (owner, 5 Dec 2026) — [ ] carried in", "READY D-1")):
            with self.subTest(progress=progress):
                cells[-2] = f" {progress} "
                lines[row] = "|".join(cells) + "\n"
                self.tasks.write_text("".join(lines), encoding="utf-8")
                result = _dev_task_ready_lines(self.workspace, args)
                self.assertEqual(result[0], expected, result)
                if expected.startswith("WAITING"):
                    self.assertEqual(result[-1], "0 ready, 0 held, 2 waiting, 0 to check")
                # task claim is unchanged: the card is still claimable.
                self.assertTrue(self.invoke("task-claim", self.plan, "D-1", "--session", self.MANAGER,
                                            "--holder", "worker-1", dry_run=True).ok)

    def test_task_ready_authorizes_only_the_exact_continuation(self):
        # Plan 125 EA-2/EA-3: the owner authorized Release 18 work in dependable's existing lane
        # under one exact Lead decision. Only that repository/plan/release/card-family and source
        # may dispatch here; the same prose copied into any other context keeps waiting.
        from unittest import mock
        import otto_dev
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        decision = ("https://github.com/banodoco/astrid-dev/issues/2795"
                    "#issuecomment-7560166323")
        with self.inputs.open("a", encoding="utf-8") as handle:
            handle.write("\n**Release 18 continuation in the existing lane (owner directive, "
                         "9 Dec 2026):** EA-2 and EA-3 run here under "
                         f"[Lead decision]({decision}).\n")
        # The owner names families EA-2 and EA-3; the third card is not one of them.
        tasks = self.tasks.read_text(encoding="utf-8")
        tasks = tasks.replace("| D-1 Build demo |", "| EA-2a Preview prerequisites |")
        tasks = tasks.replace("| D-2 Finish demo |", "| D-9 Unnamed card |")
        self.tasks.write_text(tasks, encoding="utf-8")

        def set_progress(card, progress):
            lines = self.tasks.read_text(encoding="utf-8").splitlines(keepends=True)
            for index, line in enumerate(lines):
                if line.startswith(f"| {card} "):
                    cells = line.rstrip("\n").split("|")
                    cells[-2] = f" {progress} "
                    lines[index] = "|".join(cells) + "\n"
            self.tasks.write_text("".join(lines), encoding="utf-8")

        carried = "Release 18 (owner, 5 Dec 2026) — [ ] not started; $0 CPU-only"
        set_progress("EA-2a", carried)
        set_progress("D-9", carried)

        original = otto_dev._dev_context

        def lines(number=125, inputs=None):
            def context(workspace, args):
                ctx = original(workspace, args)
                ctx.number = number
                if inputs is not None:
                    ctx.inputs = inputs
                return ctx
            with mock.patch.object(otto_dev, "_dev_context", side_effect=context):
                return _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))

        # The pinned source and context: the named family dispatches in this lane.
        self.assertIn("READY EA-2a", lines())
        # The same section in another plan (the scratch plan's own number) is not this
        # authorization: the row keeps waiting.
        self.assertIn("WAITING EA-2a on Release 18", lines(number=133))
        # A card the continuation does not name is not admitted by copied text.
        self.assertIn("WAITING D-9 on Release 18", lines())
        # A different Lead-decision link is not the pinned source.
        wrong = self.inputs.read_text(encoding="utf-8").replace(decision, decision[:-4] + "0000")
        self.assertIn("WAITING EA-2a on Release 18", lines(inputs=wrong))

    def test_task_ready_a_held_authorized_continuation_stays_waiting_with_no_plan_branch(self):
        # Plan 125 EA-3b: an authorized Release 18 continuation whose Progress also records a hold
        # ("Release 18 (…) — [ ] waiting on the owner: …") must classify WAITING before the
        # repository/branch claim checks, though it names astrid-app, which this plan records no
        # plan branch for. The same row without the hold still CHECKs: branch checks are not weakened.
        from unittest import mock
        import otto_dev
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        decision = ("https://github.com/banodoco/astrid-dev/issues/2795"
                    "#issuecomment-7560166323")
        with self.inputs.open("a", encoding="utf-8") as handle:
            handle.write("\n**Release 18 continuation in the existing lane (owner directive, "
                         "9 Dec 2026):** EA-2 and EA-3 run here under "
                         f"[Lead decision]({decision}).\n")
        tasks = self.tasks.read_text(encoding="utf-8").replace(
            "| D-1 Build demo |", "| EA-3b Browser witness |").replace(
            "| D-2 Finish demo | N | D-1 |", "| D-2 Finish demo | N | EA-3b |")
        self.tasks.write_text(tasks, encoding="utf-8")
        lines = self.tasks.read_text(encoding="utf-8").splitlines(keepends=True)
        row = next(i for i, line in enumerate(lines) if line.startswith("| EA-3b"))
        cells = lines[row].rstrip("\n").split("|")
        # The card writes in astrid-app; the plan's Run start records a branch only in astrid-dev.
        cells[-4] = " astrid-app src/tools/video-editor/compositions/VisualClip.ts "

        original = otto_dev._dev_context

        def set_d1(progress):
            cells[-2] = f" {progress} "
            lines[row] = "|".join(cells) + "\n"
            self.tasks.write_text("".join(lines), encoding="utf-8")

            def context(workspace, args):
                ctx = original(workspace, args)
                ctx.number = 125
                return ctx

            with mock.patch.object(otto_dev, "_dev_context", side_effect=context):
                return _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))

        held = set_d1("Release 18 (Lead, 6 Dec 2026; continue fresh) — [ ] waiting on the owner: "
                      "real Safari venue and genuine HEVC-alpha CPU fixture; $0 CPU-only")
        self.assertEqual(
            held[0], "WAITING EA-3b on the owner: real Safari venue and genuine HEVC-alpha CPU fixture", held)
        self.assertNotIn("READY EA-3b", held)
        self.assertFalse([line for line in held if line.startswith("CHECK")], held)

        unheld = set_d1("Release 18 (Lead, 6 Dec 2026; continue fresh) — [ ] not started; $0 CPU-only")
        self.assertTrue(
            unheld[0].startswith("CHECK EA-3b: names astrid-app, where the plan records no plan branch"),
            unheld)

    def test_card_json_path_does_not_require_a_second_plan_branch(self):
        from otto_dev import _dev_card_repositories

        row = SimpleNamespace(outcome="Read config/astrid-runtime.json.", scope="machine_host.py")
        self.assertEqual(_dev_card_repositories(row), set())
        row.scope = "astrid-agent/config/astrid-runtime.json"
        self.assertEqual(_dev_card_repositories(row), {"astrid-agent"})
        row.outcome += " Change astrid-runtime."
        self.assertEqual(_dev_card_repositories(row), {"astrid-agent", "astrid-runtime"})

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

        # Prose alone is not READY: every reader (`--free`, the pulse, the orchestrator) sees one
        # state, CHECK, naming the orchestrator's step (Plan 67 CS-4, 8 Dec 2026).
        lines = depends("the owner's go")
        self.assertTrue(lines[0].startswith("CHECK D-1: check by hand: the owner's go; orchestrator: "),
                        lines[0])
        # The orchestrator's stamp confirms it: READY, with no note.
        lines = depends("the owner's go; checked by hand (dp-orchestrator, 8 Dec 2026: #1 1)")
        self.assertEqual(lines[0], "READY D-1")
        # A stamp does not hide a card id: D-2 still waits on D-1.
        self.assertEqual(depends("None", "D-1, the owner's go; checked by hand (x, 8 Dec: y)")[1],
                         "WAITING D-2 on D-1")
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

    def test_task_ready_reads_a_dependency_id_that_ends_its_sentence(self):
        # A Depends cell copied from a review finding ends its sentence ("…, PC-1.", Plan 121 R1.1,
        # #2691 7510052992): the stop is not part of the last id, in this plan or another.
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.claim()
        other = self.projects / "99-other"
        other.mkdir()
        (other / "plan.md").write_text("# Plan 99\n", encoding="utf-8")
        row = "| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |"
        (other / "tasks.md").write_text(TASKS.replace(row, row.replace("D-1", "CC-5") + "\n"
                                                      + row.replace("D-1", "CC-6").replace("[ ]", "[x]")),
                                        encoding="utf-8")
        original = self.tasks.read_text(encoding="utf-8")
        args = SimpleNamespace(plan=self.plan)
        for depends, waiting in (("D-1.", "D-1"), ("D-1;", "D-1"), ("Plan 99 CC-5.", "Plan 99 CC-5"),
                                 ("Plan 99 CC-6, CC-5.", "Plan 99 CC-5")):
            with self.subTest(depends=depends):
                self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |",
                                                       f"| D-2 Finish demo | N | {depends} |"), encoding="utf-8")
                self.assertEqual(_dev_task_ready_lines(self.workspace, args)[1], f"WAITING D-2 on {waiting}")
        self.tasks.write_text(original.replace("| D-2 Finish demo | N | D-1 |", "| D-2 Finish demo | N | D-9. |"),
                              encoding="utf-8")
        self.assertIn("D-9", _dev_task_ready_lines(self.workspace, args)[1])
        self.tasks.write_text(original, encoding="utf-8")

    def test_merge_with_its_own_changes_closes_on_exact_merged_proof(self):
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
        self.assertIn("review not recorded, claims left:", closed)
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

    def test_carried_open_note_allows_semicolons_but_not_later_state(self):
        # Plan 125 EA-3a/b/c carry "; $0 CPU-only" after their unclaimed state.
        self.define(two_tasks=True)
        self.claim()
        marker = "Release 17 (owner, 2 Dec 2026; continue fresh)"
        progress = f"{marker} — [ ] not started; $0 CPU-only"
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace("test_demo | [ ] |", f"test_demo | {progress} |", 1))
        claim = (self.plan, "D-1", "--session", self.MANAGER, "--holder", self.WORKER)
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertEqual(result.status, "dry-run")
        for suffix, error in (("; [x] other", "not an unclaimed cell"),
                              ("; holder: someone", "already held")):
            self.tasks.write_text(original.replace(
                "test_demo | [ ] |", f"test_demo | {progress}{suffix} |", 1), encoding="utf-8")
            self.refused(error, "task-claim", *claim)

    def test_plan_prefix_carries_over_a_listed_card(self):
        self.define(two_tasks=True)
        plan_text = (self.folder / "plan.md").read_text(encoding="utf-8")
        (self.folder / "plan.md").write_text(plan_text.replace("**Status:** queued", "**Status:** active"),
                                               encoding="utf-8")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        other = self.projects / "99-other"
        other.mkdir()
        (other / "plan.md").write_text(
            "# Plan 99\n\n**Vision role:** Foundational enabler — scratch fixture.\n",
            encoding="utf-8")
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
        (other / "plan.md").write_text(
            "# Plan 995\n\n**Vision role:** Foundational enabler — scratch fixture.\n",
            encoding="utf-8")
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
        (twin / "plan.md").write_text(
            "# Plan 994\n\n**Vision role:** Foundational enabler — scratch fixture.\n",
            encoding="utf-8")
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
        from unittest import mock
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
            (folder / "plan.md").write_text(
                f"# Plan {number}\n\n**Status:** {status}\n\n"
                "**Vision role:** Foundational enabler — scratch fixture.\n",
                encoding="utf-8")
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

    def test_a_dependency_closed_line_with_an_unknown_cleanup_clause_still_counts(self):
        # Plan 38's 38-02 MERGED post ends its closed line with a cleanup clause task close never
        # writes, so 38-L1 met "MERGED closed line does not match" though 38-02 had landed.
        # The dependency check asks whether the card landed; branch cleanup is not part of that.
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        state = self.state()
        post = next(c for c in state["comments"][str(self.board)]
                    if f"MERGED D-1 {merge}" in c["body"].splitlines())
        written = post["body"]

        def closed_line(edit):
            post["body"] = "\n".join(edit(line) if line.startswith("closed:") else line
                                      for line in written.splitlines())
            self.assertNotEqual(post["body"], written)
            self.set_state(state)

        # 38-02's real tail (#2693 7449754761), in place of task close's branch clause.
        closed_line(lambda line: re.sub(r"branch (?:deleted|retained at [0-9a-f]{40})$",
                                        "original task ref retained (verified); "
                                        "worker worktree cleanup unverified", line))
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # The merge evidence itself is still checked.
        closed_line(lambda line: line.replace(f"proof {proof} ", f"proof {ready} ", 1))
        self.refused("MERGED closed line does not match", "task-claim", *claim)

    def test_a_dependency_row_note_after_the_approval_does_not_break_its_closed_line(self):
        # RS1.3 of plan 126 carried "; continue <branch> <sha> ... see HANDOVER" after the claims
        # and approval that task accept wrote; TS-14 then read RS1 as unmerged.
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        state = self.state()
        post = next(c for c in state["comments"][str(self.board)]
                    if f"MERGED D-1 {merge}" in c["body"].splitlines())
        approval = "(approved by https://github.com/o/r/issues/1#issuecomment-5)"
        post["body"] = post["body"].replace("claims left: none,", f"claims left: none {approval},", 1)
        self.assertIn(approval, post["body"])
        self.set_state(state)
        row = self.tasks.read_text(encoding="utf-8")
        edited = row.replace("claims left: none", f"claims left: none {approval}", 1)
        self.tasks.write_text(edited, encoding="utf-8")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        noted = edited.replace(approval, f"{approval}; continue x/y task/1/D-1 {'a' * 40} (note); see HANDOVER", 1)
        self.assertNotEqual(noted, edited)
        self.tasks.write_text(noted, encoding="utf-8")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        # A note with no approval before it is still a claims mismatch.
        bare = row.replace("claims left: none", "claims left: none; see HANDOVER", 1)
        self.tasks.write_text(bare, encoding="utf-8")
        self.refused("MERGED closed line does not match", "task-claim", *claim)

    def test_a_dependency_postscript_cannot_change_the_closed_claims(self):
        # CR-4's row gained a dated orchestrator postscript after its manual MERGED closure.
        # The addition is later evidence; the original closed claims remain the dependency fact.
        self.define(two_tasks=True)
        self.claim()
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(
            f"PROOF {merge}: python3 -m unittest test_demo: 1 passed, exit 0")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        row = self.tasks.read_text(encoding="utf-8")
        postscript = row.replace(
            "claims left: none",
            "claims left: none Lanes run 123 confirmed the fixture-only repair "
            "(orchestrator, 9 Dec 2026)", 1)
        self.assertNotEqual(postscript, row)
        self.tasks.write_text(postscript, encoding="utf-8")
        self.assertEqual(self.invoke("task-claim", *claim, dry_run=True).status, "dry-run")
        altered = row.replace("claims left: none", "claims left: changed; none", 1)
        self.assertNotEqual(altered, row)
        self.tasks.write_text(altered, encoding="utf-8")
        self.refused("MERGED closed line does not match", "task-claim", *claim)

    def refused_role(self, diagnostic, name, *argv):
        """A role refusal in both modes that leaves every record and board unchanged."""
        before = self.snapshot()
        for dry_run in (True, False):
            result = self.invoke(name, *argv, dry_run=dry_run)
            self.assertFalse(result.ok, result.render())
            self.assertIn(diagnostic, result.render())
            self.assertEqual((result.changed, result.posted), ((), ()))
            self.assertEqual(self.snapshot(), before)

    ORCHESTRATOR = "dp-orchestrator"
    DISPATCHER = "dp-deployer"

    def lane(self, dispatcher=True, *, plans=None):
        """Turn the scratch plan into a lane plan: a brief with an orchestrator and, optionally, a
        dispatcher line, and a Run start that points at it."""
        from test_lane_briefs import brief

        text = brief("dp", releases="17", state="running", go="Given on 6 Dec 2026 by the owner",
                     rows=((self.folder.name, "17"),), option="chatgpt")
        text = text.replace(
            "| astrid-dev `main` |", f"| {self.REPOSITORY}: {self.plan_branch} |")
        text = text.replace("(../../../plans/66-alpha/tasks.md)",
                            f"(../../../plans/{self.folder.name}/tasks.md)")
        text = text.replace("**Orchestrator:** route X; session not yet started",
                            f"**Orchestrator:** mailbox `{self.ORCHESTRATOR}`")
        if dispatcher:
            plans = self.plan if plans is None else plans
            text = text.replace("## Standing rulings", (
                f"- **Dispatcher:** `{self.DISPATCHER}`. Plans: {plans}.\n\n## Standing rulings"), 1)
        briefs = self.releases / "17" / "briefs"
        briefs.mkdir(parents=True, exist_ok=True)
        (briefs / "dp.md").write_text(text, encoding="utf-8")
        run_start = ("**Run start:** Lane [dp](../../releases/17/briefs/dp.md): the brief records the "
                     "owner's go, authority and limits.\n")
        inputs = self.inputs.read_text(encoding="utf-8")
        start = inputs.index("**Run start:**")
        end = inputs.index("## Owner decisions")
        self.inputs.write_text(inputs[:start] + run_start + "\n" + inputs[end:], encoding="utf-8")
        # Readiness is recorded against the plan's files as they now stand.
        self.invoke("plan-ready", self.plan)

    def lane_plan(self, dispatcher=True):
        self.define()
        self.lane(dispatcher)
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]

    def two_plan_lane(self, dispatcher_extra="", claim_other=True):
        """A lane whose Dispatcher line covers this plan and a copy of it, in that order."""
        import shutil
        self.define(two_tasks=True)
        other = f"{int(self.plan) + 1}-wf3-scratch-two"
        shutil.copytree(self.folder, self.projects / other)
        self.other = str(int(self.plan) + 1)
        self.lane(plans=f"{self.other}, {self.plan}. At most 3 open writers and 1 new starts per tick{dispatcher_extra}")
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        text = brief_path.read_text(encoding="utf-8")
        row = next(line for line in text.splitlines() if line.startswith(f"| [Plan {self.plan[:2]}]"))
        text = text.replace(row, row + "\n" + row.replace(f"Plan {self.plan[:2]}", f"Plan {self.other[:2]}")
                            .replace(self.folder.name, other))
        brief_path.write_text(text, encoding="utf-8")
        # The copy takes the original's lane Run start; its board is its own.
        (self.projects / other / "inputs.md").write_text(self.inputs.read_text(encoding="utf-8"), encoding="utf-8")
        self.invoke("plan-ready", self.other)
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        if claim_other:
            self.accepted("plan-claim", self.other, "--session", self.ORCHESTRATOR)

    def record_agent_branch(self):
        """Record an astrid-agent plan branch beside astrid-dev's for each plan of the lane brief."""
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        brief_path.write_text(re.sub(rf"({re.escape(self.REPOSITORY)}: (project/\S+)) \|",
                                     r"\1; banodoco/astrid-agent: \2 |",
                                     brief_path.read_text(encoding="utf-8")), encoding="utf-8")

    def board_post(self, kind, sender, reply_to="none", body="", to="all"):
        """A mailbox post on this plan's board; its comment id."""
        identity = self.state()["next_comment"]
        self.append_receipt(f"run: r\nmessage_id: m{identity}\nfrom: worker\nfrom_session: {sender}\n"
                            f"to: {to}\nto_session: {to}\ntype: {kind}\nreply_to: {reply_to}\n\n{body}")
        return str(identity)

    def test_task_ready_lane_and_free_read_the_dispatcher_line_end_to_end(self):
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane()
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        # Lane order is the Dispatcher line's (the copy first); one start, the line's per-tick limit.
        self.assertEqual(lines[-2:], [f"ADMIT START [{self.other}] D-1",
                                      "0 held, chatgpt open 0 of 3, ember running 0; free 5, 1 admitted"], lines)
        # The same through a plan of the lane, and by path.
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, free=5))[-2],
                         f"ADMIT START [{self.other}] D-1")
        import contextlib
        import io
        from astrid_dev import _run_task_ready

        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(_run_task_ready(self.root, ["--lane", "dp", "--free", "5"]), 0)
        self.assertEqual(printed.getvalue().splitlines(), lines)
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(
            lane="releases/17/briefs/dp.md", free=0))[-1],
            "0 held, chatgpt open 0 of 3, ember running 0; free 0, 0 admitted")

    def test_task_ready_reads_an_old_deployer_line_label(self):
        # A lane brief written before the rename keeps the Deployer label; limits still read.
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane()
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        brief_path.write_text(brief_path.read_text(encoding="utf-8").replace(
            "- **Dispatcher:**", "- **Deployer:**", 1), encoding="utf-8")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertEqual(lines[-2], f"ADMIT START [{self.other}] D-1", lines)

    def test_one_unreadable_plan_is_skipped_by_name_and_the_rest_of_the_lane_dispatches(self):
        """Plan 157 without a board stopped the whole Steerable Motion lane (exit 2). A plan the lane
        read cannot use is named and skipped; its healthy neighbours are admitted as before."""
        import otto_dev
        from unittest import mock

        self.two_plan_lane()
        real = otto_dev._dev_board

        def board(ctx, *args, **kwargs):
            if ctx.number == int(self.other):
                raise ValueError(f"plan {self.other} has no board issue")
            return real(ctx, *args, **kwargs)

        attention = []
        with mock.patch.object(otto_dev, "_dev_board", board):
            lines = otto_dev._dev_task_ready_lines(
                self.workspace, SimpleNamespace(lane="dp", free=5, attention=attention))
        skipped = f"SKIPPED [{self.other}] plan not read, the rest of lane dp continues: plan {self.other} has no board issue"
        self.assertIn(f"FLAG {skipped}", lines)
        self.assertIn(skipped, attention)
        self.assertEqual(lines[-2:], [f"ADMIT START [{self.plan}] D-1",
                                      "0 held, chatgpt open 0 of 3, ember running 0; free 5, 1 admitted"], lines)

    def test_a_lane_with_no_readable_plan_still_refuses_and_names_each_reason(self):
        import otto_dev
        from unittest import mock

        self.two_plan_lane()

        def board(ctx, *args, **kwargs):
            raise ValueError(f"plan {ctx.number} has no board issue")

        with mock.patch.object(otto_dev, "_dev_board", board):
            with self.assertRaisesRegex(ValueError, rf"no readable plan: .*{self.other}: plan {self.other} has no board issue"
                                                   rf".*{self.plan}: plan {self.plan} has no board issue"):
                otto_dev._dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))

    def test_task_ready_lane_keeps_a_holder_a_duplicate_claims_release_does_not_drop(self):
        """The lane reader reads the plan board alone, so a duplicate RESERVATION on it and that
        claimant's own RELEASE must not drop the held card: `--held` still lists it under the real
        holder and `--free` does not offer it as a new start (Plan 17 38-L6, #2686 7606334471)."""
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        self.board_post("STATUS", self.DISPATCHER, body=f"RESERVATION D-1 holder: worker-dup\n\n"
                        f"<!-- otto:plan:{self.plan}:task:D-1:holder:worker-dup -->")
        self.board_post("RELEASE", self.ORCHESTRATOR, body="RELEASE D-1 holder: worker-dup\nreason: withdrawn")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", held=True))
        self.assertEqual(len(lines), 2, lines)
        self.assertTrue(lines[0].startswith(f"HELD [{self.plan}] D-1 by {self.WORKER} "), lines)
        self.assertEqual(lines[1], "1 held, 1 open", lines)
        free = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertFalse([line for line in free if line.startswith("ADMIT")], free)

    def test_task_ready_held_and_free_send_each_identical_read_once(self):
        """One `task ready --held` or `--free` run sends each GitHub read at most once and lists
        the same lines as reading one at a time (H3 dispatcher, #2696: 42 s past its 25 s limit)."""
        import contextlib
        import threading
        from collections import Counter
        from unittest import mock
        import otto.effects
        import otto_dev

        self.two_plan_lane()
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        send, lock = otto.effects.github_api, threading.Lock()

        def run(args, scope=otto_dev._dev_reads_once):
            reads = Counter()
            scheduled = set()
            prefetch = otto_dev._dev_prefetch

            def schedule(endpoints):
                endpoints = list(endpoints)
                with lock:
                    scheduled.update(endpoints)
                return prefetch(endpoints)

            def api(method, endpoint, payload=None, *, credentials=None):
                with lock:
                    reads[method, endpoint] += 1
                return send(method, endpoint, payload, credentials=credentials)

            with mock.patch.object(otto.effects, "github_api", api), \
                    mock.patch.object(otto_dev, "_dev_prefetch", schedule), \
                    mock.patch.object(otto_dev, "_dev_reads_once", scope):
                lines = otto_dev._dev_task_ready_lines(self.workspace, args)
                if getattr(args, "lane", None):
                    attempts = {url for _, url in reads if "/git/matching-refs/heads/task/" in url}
                    self.assertTrue(attempts and attempts <= scheduled)
                return lines, reads

        for args in (SimpleNamespace(lane="dp", held=True), SimpleNamespace(plan=self.plan, held=True),
                     SimpleNamespace(lane="dp", free=5)):
            lines, reads = run(args)
            self.assertTrue(any(line.startswith(f"HELD [{self.plan}] D-1 by {self.WORKER} ") or
                                line.startswith(f"HELD D-1 by {self.WORKER} ") for line in lines), lines)
            self.assertEqual({method for method, _ in reads}, {"GET"})
            self.assertEqual({read: count for read, count in reads.items() if count > 1}, {}, args)
            # Without the read-once scope the run reads one at a time, repeating board reads.
            sequential, again = run(args, contextlib.nullcontext)
            self.assertEqual(sequential, lines)
            self.assertEqual(set(again), set(reads))
            if getattr(args, "free", None) is not None:
                self.assertGreater(sum(again.values()), sum(reads.values()))

    def test_task_ready_held_skips_a_card_closed_on_main_with_its_reservation_unanswered(self):
        """A card whose row on main is `[x]` holds no writer, though no MERGED post answers its
        board RESERVATION (Plan 128 CR-7, ticked by #3444, held a dependable slot as stale)."""
        from datetime import datetime, timezone
        from otto_dev import _dev_task_ready_lines
        from task_flow import task_flow_lines

        def flow():
            return "\n".join(task_flow_lines(self.workspace, SimpleNamespace(
                lane="dp", hours=24, now=datetime.now(timezone.utc))))

        self.two_plan_lane()
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        held = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", held=True))
        self.assertEqual(held[-1], "1 held, 1 open", held)
        self.assertIn("working 1 (unstarted 1", flow())
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn(f"[ ] holder: {self.WORKER}", text)
        # Closed on main; the board's RESERVATION has no MERGED or RELEASE reply.
        self.tasks.write_text(text.replace(f"[ ] holder: {self.WORKER}", "[x] merged " + "a" * 40, 1),
                              encoding="utf-8")
        self.assertNotIn("type: MERGED", "\n".join(
            comment["body"] for comments in self.state()["comments"].values() for comment in comments))
        for args in (SimpleNamespace(lane="dp", held=True), SimpleNamespace(plan=self.plan, held=True)):
            self.assertEqual(_dev_task_ready_lines(self.workspace, args), ["0 held, 0 open"], args)
        free = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertFalse([line for line in free if line.startswith("HELD")], free)
        self.assertTrue(free[-1].startswith("0 held, chatgpt open 0 of 3, ember running 0; free 5, "), free)
        self.assertIn("working 0", flow())

    def test_task_flow_lane_shows_working_ready_free_and_idle_slots_end_to_end(self):
        from datetime import datetime, timezone
        from task_flow import task_flow_lines

        self.two_plan_lane()
        now = datetime.now(timezone.utc)
        lines = task_flow_lines(self.workspace, SimpleNamespace(lane="dp", hours=24, now=now))
        text = "\n".join(lines)
        self.assertIn("cap 3", text)
        self.assertIn("working 0", text)
        self.assertIn("free now 3  IDLE SLOTS", text)
        self.assertRegex(text, r"ready 2 \(")
        self.assertIn("last start none; last accept none", text)
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        text = "\n".join(task_flow_lines(self.workspace, SimpleNamespace(lane="dp", hours=24, now=now)))
        self.assertIn("working 1 (unstarted 1, active 0", text)
        self.assertIn("free now 2  IDLE SLOTS", text)
        self.assertRegex(text, rf"plan {self.plan}: working 1, idle-held 0, proof 0, ready \d")
        self.assertIn("total: 1 lane(s), open 1,", text)
        # Cap met: no free slot, no flag.
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace("At most 3 open", "At most 1 open"),
                         encoding="utf-8")
        text = "\n".join(task_flow_lines(self.workspace, SimpleNamespace(lane="dp", hours=24, now=now)))
        self.assertIn("free now 0\n", text)
        self.assertNotIn("IDLE SLOTS", text)
        # The command prints the same lines, and a release's account cap is shown when recorded.
        import contextlib
        import io
        from astrid_dev import _run_task_flow

        release = self.releases / "17.md"
        release.write_text(release.read_text(encoding="utf-8") + "\n**ChatGPT account:** at most 6 open writers.\n",
                           encoding="utf-8")
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(_run_task_flow(self.root, ["--lane", "dp"]), 0)
        self.assertIn("free now 0", printed.getvalue())
        self.assertIn("account cap 6, account open 1", printed.getvalue())

    def test_task_flow_and_pulse_mark_one_plan_whose_board_is_unresolved_and_claim_still_refuses(self):
        """One plan's board ambiguity must not blank the report (Plan 124 on the dependable lane,
        13 Dec 2026): flow and pulse mark that plan and count the rest; a claim still refuses."""
        from datetime import datetime, timezone
        from task_flow import task_flow_lines, task_pulse_lines

        self.two_plan_lane()
        brief = self.releases / "17" / "briefs" / "dp.md"
        text = brief.read_text(encoding="utf-8")
        line = next(line for line in text.splitlines()
                    if line.startswith(f"- **Manager board, Plan {self.other}:** "))
        # A second board link for the copy: its recorded board is now ambiguous.
        brief.write_text(text.replace(line, f"{line} and https://github.com/{self.REPOSITORY}/issues/999"),
                         encoding="utf-8")
        now = datetime.now(timezone.utc)
        text = "\n".join(task_flow_lines(self.workspace, SimpleNamespace(lane="dp", hours=24, now=now)))
        self.assertIn(f"plan {self.other}: board unresolved, not counted "
                      "(ambiguous recorded manager board link)", text)
        self.assertRegex(text, rf"plan {self.plan}: working 0, idle-held 0, proof 0, ready [1-9]")
        self.assertRegex(text, rf"ready [1-9] \({self.other}: \?, {self.plan}: [1-9]\)")
        self.assertIn("total: 1 lane(s), open 0,", text)
        pulse = "\n".join(task_pulse_lines(self.workspace, SimpleNamespace(
            lane="dp", hours=1, release="17", now=now)))
        self.assertIn(f"FLAG dp: BOARD UNRESOLVED: plan {self.other} (ambiguous recorded manager board "
                      "link) — orchestrator: record exactly one board link for it", pulse)
        self.assertIn(f"plan {self.other}: board unresolved, not counted", pulse)
        # Writes keep refusing an ambiguous board; the other plan still claims.
        self.refused("ambiguous recorded manager board link", "task-claim", self.other, "D-1",
                     "--session", self.DISPATCHER, "--holder", self.WORKER)
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)

    def account_lanes(self, account_cap, opens, resume=False):
        """Two dispatcher lanes of release 17: dp deploys the copy, dq this plan. `opens` is the open writers of the
        copy and of this plan (faked from the boards); `account_cap` None leaves the page as is."""
        from unittest import mock
        import otto_dev

        self.two_plan_lane()
        briefs = self.releases / "17" / "briefs"
        text = (briefs / "dp.md").read_text(encoding="utf-8")
        (briefs / "dq.md").write_text(text.replace("**Lane:** dp", "**Lane:** dq").replace(
            f"Plans: {self.other}, {self.plan}.", f"Plans: {self.plan}."), encoding="utf-8")
        (briefs / "dp.md").write_text(text.replace(
            f"Plans: {self.other}, {self.plan}.", f"Plans: {self.other}."), encoding="utf-8")
        page = self.releases / "17.md"
        page.write_text(re.sub(r"(?m)^- \*\*ChatGPT account:\*\*.*\n\n", "", page.read_text(encoding="utf-8")),
                        encoding="utf-8")
        if account_cap is not None:
            page.write_text(page.read_text(encoding="utf-8").replace("## Lanes\n", (
                "## Lanes\n\n- **ChatGPT account:** at most %d open writers across every lane "
                "with a Dispatcher line.\n" % account_cap), 1), encoding="utf-8")

        def holders(workspace, number, now):
            ctx = otto_dev._dev_context(workspace, SimpleNamespace(plan=str(number)))
            states = [{"card": f"A-{n}", "holder": f"h{n}", "chat": None, "base": None, "state": "active",
                       "ref": "r", "deliver": None, "resume": None, "at": now} for n in range({self.other: opens[0], self.plan: opens[1]}.get(str(number), 0))]
            if resume and str(number) == self.other:
                states.append({"card": "W-1", "holder": "hw", "chat": None, "base": None,
                               "state": "resume waiting", "ref": "r", "deliver": None, "resume": "7", "at": now})
            return ctx, states

        patch = mock.patch.object(otto_dev, "_dev_plan_holders", side_effect=holders)
        patch.start()
        self.addCleanup(patch.stop)

    def test_task_ready_and_pulse_lane_skip_a_listed_plan_that_is_not_active(self):
        """A lane plan nobody has claimed yet has no board: it is skipped and flagged once, and the
        lane's other plans still admit (Plan 128 CR-5, CR-8 stopped by plan 132)."""
        from datetime import datetime, timezone
        from otto_dev import _dev_task_ready_lines
        from task_flow import lane_flags, task_pulse_lines

        self.two_plan_lane(claim_other=False)
        flag = (f"FLAG dp: PLAN NOT ACTIVE: {self.other} — orchestrator: verify release pause, lane go and assignment "
                "before any claim. Stay on standby without authorization.")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertEqual(lines[0], flag, lines)
        self.assertEqual(lines[-2:], [f"ADMIT START [{self.plan}] D-1",
                                      "0 held, chatgpt open 0 of 3, ember running 0; free 5, 1 admitted"], lines)
        self.assertEqual(sum("PLAN NOT ACTIVE" in line for line in lines), 1)
        # The same through a plan of the lane, and for --held.
        self.assertIn(flag, _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, free=5)))
        self.assertIn(flag, _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", held=True)))
        # Single-plan mode still refuses.
        with self.assertRaisesRegex(ValueError, "requires an active authorized plan"):
            _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.other))
        pulse = task_pulse_lines(self.workspace, SimpleNamespace(
            lane="dp", hours=1, release="17", now=datetime.now(timezone.utc)))
        flagged = [line for line in pulse if "PLAN NOT ACTIVE" in line]
        self.assertEqual(len(flagged), 1, pulse)
        self.assertEqual(flagged[0].strip(), flag)
        self.assertTrue(lane_flags({"open": 0, "cap": 3, "free": 0, "ready": 0, "started": 0, "states": [],
                                    "accepted": 0, "proof_waits": [], "inactive": [7]}, 1)[0]
                        .startswith("PLAN NOT ACTIVE: 7"))

    def test_task_ready_free_account_count_skips_a_plan_another_lane_has_not_activated(self):
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane(claim_other=False)
        briefs = self.releases / "17" / "briefs"
        text = (briefs / "dp.md").read_text(encoding="utf-8")
        (briefs / "dq.md").write_text(text.replace("**Lane:** dp", "**Lane:** dq").replace(
            f"Plans: {self.other}, {self.plan}.", f"Plans: {self.plan}."), encoding="utf-8")
        (briefs / "dp.md").write_text(text.replace(
            f"Plans: {self.other}, {self.plan}.", f"Plans: {self.other}."), encoding="utf-8")
        page = self.releases / "17.md"
        page.write_text(re.sub(r"(?m)^- \*\*ChatGPT account:\*\*.*\n\n", "", page.read_text(encoding="utf-8")),
                        encoding="utf-8")
        page.write_text(page.read_text(encoding="utf-8").replace("## Lanes\n", (
            "## Lanes\n\n- **ChatGPT account:** at most 9 open writers across every lane "
            "with a Dispatcher line.\n"), 1), encoding="utf-8")
        import otto_dev
        from unittest import mock

        # The workspace also holds the repository's own lanes: read their plans as holding nothing.
        real = otto_dev._dev_plan_holders

        def holders(workspace, number, now):
            if str(number) in (self.plan, self.other):
                return real(workspace, number, now)
            return otto_dev._dev_context(workspace, SimpleNamespace(plan=str(number))), []

        with mock.patch.object(otto_dev, "_dev_plan_holders", side_effect=holders):
            lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dq", free=4))
        self.assertEqual(lines[-2:], [f"ADMIT START [{self.plan}] D-1",
                                      "0 held, chatgpt open 0 of 3, ember running 0; free 4, 1 admitted"
                                      ", account cap 9, account open 0"], lines)
        self.assertFalse([line for line in lines if "PLAN NOT ACTIVE" in line], lines)

    def test_task_ready_free_account_cap_reached_by_two_lanes_admits_nothing(self):
        from otto_dev import _dev_task_ready_lines

        self.account_lanes(4, (2, 2))
        for lane in ("dp", "dq"):
            lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane=lane, free=5))
            self.assertEqual(lines[-1], "2 held, chatgpt open 2 of 3, ember running 0; free 5, 0 admitted"
                                        ", account cap 4, account open 4", lines)
            self.assertFalse([line for line in lines if line.startswith("ADMIT")])

    def test_task_ready_free_account_cap_with_room_for_one_admits_the_resume_first(self):
        from otto_dev import _dev_task_ready_lines

        self.account_lanes(5, (1, 3), resume=True)
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertEqual([line for line in lines if line.startswith("ADMIT")],
                         [f"ADMIT RESUME [{self.other}] W-1 to hw reply: 7"], lines)
        self.assertEqual(lines[-1], "2 held, chatgpt open 1 of 3, ember running 0; free 5, 1 admitted"
                                    ", account cap 5, account open 4")

    def test_task_ready_free_without_an_account_line_ignores_other_lanes(self):
        from otto_dev import _dev_task_ready_lines

        # Unchanged admissions: the other lane's open writers do not count and the summary is the old one.
        self.account_lanes(None, (3, 0))
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dq", free=5))
        self.assertEqual(lines[-2:], [f"ADMIT START [{self.plan}] D-1",
                                      "0 held, chatgpt open 0 of 3, ember running 0; free 5, 1 admitted"])

    def test_task_ready_free_ember_holders_count_only_against_ember_cap(self):
        from unittest import mock
        import otto_dev

        self.account_lanes(9, (0, 0))
        briefs = self.releases / "17" / "briefs"
        dp_brief = briefs / "dp.md"
        dp_brief.write_text(
            dp_brief.read_text(encoding="utf-8").replace(
                "## Roles\n", "## Roles\n\n- **Ember:** on, at most 2 workers.\n", 1),
            encoding="utf-8",
        )
        # Make D-1 N-route and D-2 an independent X-route card on self.other so we test both N (Ember) and X (ChatGPT).
        other_tasks = self.projects / f"{self.other}-wf3-scratch-two" / "tasks.md"
        other_tasks.write_text(
            re.sub(r"(\| D-1 [^|]+\|)\s*\S+\s*(\|)", r"\1 N \2", other_tasks.read_text(encoding="utf-8"))
            .replace("| D-2 Finish demo | N | D-1 |", "| D-2 Finish demo | X | none |"),
            encoding="utf-8",
        )

        ember_count = [1]

        def holders(workspace, number, now):
            ctx = otto_dev._dev_context(workspace, SimpleNamespace(plan=str(number)))
            if str(number) == self.other:
                states = [
                    {"card": "A-1", "holder": "dp-A-1-1", "chat": None, "base": None, "state": "active",
                     "ref": "r", "deliver": None, "resume": None, "at": now},
                ] + [
                    {"card": f"E-{n}", "holder": f"dp-E-{n}-e1", "chat": None, "base": None, "state": "active",
                     "ref": "r", "deliver": None, "resume": None, "at": now}
                    for n in range(ember_count[0])
                ]
            elif str(number) == self.plan:
                states = [
                    {"card": f"C-{n}", "holder": f"dq-C-{n}-1", "chat": None, "base": None, "state": "active",
                     "ref": "r", "deliver": None, "resume": None, "at": now}
                    for n in range(8)
                ]
            else:
                states = []
            return ctx, states

        with mock.patch.object(otto_dev, "_dev_plan_holders", side_effect=holders):
            # Account ChatGPT cap (9) is full (1 in dp + 8 in dq), so X-route D-2 is not admitted,
            # while Ember has 1 of 2 open so N-route D-1 gets ADMIT EMBER even with free=0.
            lines = otto_dev._dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=0))
            admits = [line for line in lines if line.startswith("ADMIT")]
            self.assertEqual(admits, [f"ADMIT EMBER [{self.other}] D-1"], lines)
            self.assertEqual(
                lines[-1],
                "2 held, chatgpt open 1 of 3, ember running 1; free 0, 1 admitted, account cap 9, account open 9, ember cap 2",
                lines,
            )
            # With 2 Ember holders open, Ember is at cap (2/2), so D-1 is not admitted.
            ember_count[0] = 2
            lines_full = otto_dev._dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
            self.assertFalse([line for line in lines_full if line.startswith("ADMIT")], lines_full)
            self.assertEqual(
                lines_full[-1],
                "3 held, chatgpt open 1 of 3, ember running 2; free 5, 0 admitted, account cap 9, account open 9, ember cap 2",
                lines_full,
            )
            # `Ember: on` with no cap (owner, 8 Dec 2026): N cards go to Ember however many run.
            dp_brief.write_text(
                dp_brief.read_text(encoding="utf-8").replace("- **Ember:** on, at most 2 workers.\n", "- **Ember:** on\n"),
                encoding="utf-8",
            )
            lines_uncapped = otto_dev._dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=0))
            self.assertEqual(
                [line for line in lines_uncapped if line.startswith("ADMIT")],
                [f"ADMIT EMBER [{self.other}] D-1"],
                lines_uncapped,
            )
            self.assertEqual(
                lines_uncapped[-1],
                "3 held, chatgpt open 1 of 3, ember running 2; free 0, 1 admitted, account cap 9, account open 9, ember on",
                lines_uncapped,
            )

    def test_task_ready_lane_free_never_admits_a_row_carried_to_a_later_release(self):
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane()
        tasks = self.projects / f"{self.other}-wf3-scratch-two" / "tasks.md"
        text = tasks.read_text(encoding="utf-8")
        lines = text.splitlines(keepends=True)
        row = next(i for i, line in enumerate(lines) if line.startswith("| D-1"))
        cells = lines[row].rstrip("\n").split("|")
        cells[-2] = " Release 18 (owner, 5 Dec 2026) — [ ] after the cut "
        lines[row] = "|".join(cells) + "\n"
        tasks.write_text("".join(lines), encoding="utf-8")
        result = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertEqual(result[-2], f"ADMIT START [{self.plan}] D-1", result)

    def test_task_ready_lane_free_skips_a_two_repository_card_unless_the_line_lists_it(self):
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane()
        self.record_agent_branch()
        for folder in (self.folder, self.projects / f"{self.other}-wf3-scratch-two"):
            tasks = folder / "tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace(
                "| D-1 Build demo | N | — | demo.py |",
                "| D-1 Build demo | N | — | demo.py in astrid-dev and astrid-agent |"), encoding="utf-8")
        args = SimpleNamespace(lane="dp", free=5)
        self.assertNotIn("D-1", " ".join(_dev_task_ready_lines(self.workspace, args)))
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        brief_path.write_text(brief_path.read_text(encoding="utf-8").replace(
            "per tick", "per tick. Two-repository cards listed: D-1"), encoding="utf-8")
        self.assertIn(f"ADMIT START [{self.other}] D-1", _dev_task_ready_lines(self.workspace, args))

    def test_task_ready_lane_free_admits_every_two_repository_card_when_the_line_says_so(self):
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane()
        self.record_agent_branch()
        for folder in (self.folder, self.projects / f"{self.other}-wf3-scratch-two"):
            tasks = folder / "tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace(
                "| D-1 Build demo | N | — | demo.py |",
                "| D-1 Build demo | N | — | demo.py in astrid-dev and astrid-agent |"), encoding="utf-8")
        args = SimpleNamespace(lane="dp", free=5)
        self.assertNotIn("D-1", " ".join(_dev_task_ready_lines(self.workspace, args)))
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        brief_path.write_text(brief_path.read_text(encoding="utf-8").replace(
            "per tick", "per tick. It starts every two-repository card as one chat"), encoding="utf-8")
        self.assertIn(f"ADMIT START [{self.other}] D-1", _dev_task_ready_lines(self.workspace, args))

    def test_task_ready_lane_free_admits_a_card_whose_only_other_repository_is_a_link(self):
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane()
        self.record_agent_branch()
        for folder in (self.folder, self.projects / f"{self.other}-wf3-scratch-two"):
            tasks = folder / "tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace(
                "| D-1 Build demo | N | — | demo.py |",
                "| D-1 Build demo ([ask](https://github.com/banodoco/astrid-dev/issues/1#c2)) | N | — "
                "| demo.py in astrid-agent |"), encoding="utf-8")
        args = SimpleNamespace(lane="dp", free=5)
        self.assertIn(f"ADMIT START [{self.other}] D-1", _dev_task_ready_lines(self.workspace, args))

    def test_task_ready_checks_a_card_naming_a_repository_with_no_recorded_plan_branch(self):
        """Plan 128 CR-3 (#3345 7505674245): a card naming astrid-runtime was admitted, though the
        lane brief records the plan's branch only in Agent and App; nothing was there to start from."""
        from otto_dev import _dev_task_ready_lines

        self.two_plan_lane(". It starts every two-repository card as one chat")
        for folder in (self.folder, self.projects / f"{self.other}-wf3-scratch-two"):
            tasks = folder / "tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace(
                "| D-1 Build demo | N | — | demo.py |",
                "| D-1 Build demo (astrid-dev#3031) | N | — | demo.py in astrid-dev and astrid-agent |"),
                encoding="utf-8")
        check = (f"CHECK [{self.other}] D-1: names astrid-agent, where the plan records no plan branch; "
                 f"orchestrator: cut release/17/plan-{self.other} in astrid-agent and record it in "
                 "releases/17/briefs/dp.md Plans and order")
        free = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertIn(check, free)
        self.assertFalse([line for line in free if line.startswith("ADMIT")], free)
        self.assertIn(check.replace(f" [{self.other}]", "", 1),
                      _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.other)))
        # Recorded, the card is admitted; an issue reference names no repository the card writes.
        self.record_agent_branch()
        free = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertFalse([line for line in free if line.startswith("CHECK")], free)
        self.assertIn(f"ADMIT START [{self.other}] D-1", free)

    def test_retained_block_in_held_free_and_pulse(self):
        """38-L9 (#4212). A follow-up HOLD cancels the undelivered ruling on the same BLOCKED."""
        from otto_dev import _dev_task_ready_lines
        from task_flow import task_pulse_lines

        self.define()
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)

        def free():
            return _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))

        def pulse():
            return "\n".join(task_pulse_lines(self.workspace, SimpleNamespace(lane="dp", release=17, hours=1)))

        blocked = self.board_post("BLOCKED", self.WORKER)
        admit = f"ADMIT RESUME [{self.plan}] D-1 to {self.WORKER} reply: "
        old = self.board_post("RULING", self.ORCHESTRATOR, blocked, "Remains BLOCKED", self.WORKER)
        self.assertIn(admit + old, free())  # Legacy prose carries no disposition.
        self.board_post("RULING", self.ORCHESTRATOR, blocked, "disposition: HOLD", self.WORKER)
        self.board_post("ACK", self.DISPATCHER, old, "delivered: 11:00")
        held = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", held=True))
        self.assertIn(f"state: blocked act-on: {blocked}", held[0])
        self.assertEqual(held[-1], "1 held, 0 open")
        self.assertFalse(any(line.startswith(("ADMIT", "DELIVER")) for line in free()))
        self.assertNotIn("RESUME WAITING", pulse())
        resume = self.board_post("RESUME", self.ORCHESTRATOR, f"m{blocked}", "Continue", self.WORKER)
        self.assertIn(admit + resume, free())
        self.assertIn("RESUME WAITING: D-1", pulse())
        self.board_post("ACK", self.DISPATCHER, resume, "delivered: 11:02")
        self.assertNotIn("RESUME WAITING", pulse())
        self.assertEqual(free()[-1], "1 held, chatgpt open 1 of 3, ember running 0; free 5, 0 admitted")

    def test_task_ready_free_admits_a_recorded_release_lead_resume(self):
        """Plan 128 RS1.3a (#3345 7603792555): the recorded Lead can resume its held holder."""
        from otto_dev import _dev_task_ready_lines

        self.define()
        host_session = "omp-c0d4bfcf-3785-4e8c-8108-1467a51f4174"
        release = self.releases / "17.md"
        release.write_text(re.sub(
            r"(?m)^\*\*Release lead:\*\*.*$",
            f"**Release lead:** OMP session `{host_session}`, signing `{self.LEAD}`",
            release.read_text(encoding="utf-8")), encoding="utf-8")
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER,
                      "--holder", self.WORKER)
        blocked = self.board_post("BLOCKED", self.WORKER, body="BLOCKED D-1 needs the Lead's decision")
        resume = self.state()["next_comment"]
        self.append_receipt(
            f"run: r\nmessage_id: m{resume}\nfrom: {self.LEAD}\nfrom_session: {host_session}\n"
            f"to: worker\nto_session: {self.WORKER}\ntype: RESUME\nreply_to: {blocked}\n\n"
            "RESUME D-1: continue with the recorded fallback")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertIn(f"ADMIT RESUME [{self.plan}] D-1 to {self.WORKER} reply: {resume}", lines)

    def test_task_ready_free_admits_a_recorded_release_lead_decision(self):
        """38-L6 (#2693 7613438071): the Lead's DECISION answers the holder's BLOCKED directly;
        requiring a second orchestrator relay hides a valid card from the dispatcher."""
        from otto_dev import _dev_task_ready_lines

        self.define()
        host_session = "omp-c0d4bfcf-3785-4e8c-8108-1467a51f4174"
        release = self.releases / "17.md"
        release.write_text(re.sub(
            r"(?m)^\*\*Release lead:\*\*.*$",
            f"**Release lead:** OMP session `{host_session}`, signing `{self.LEAD}`",
            release.read_text(encoding="utf-8")), encoding="utf-8")
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER,
                      "--holder", self.WORKER)
        blocked = self.board_post("BLOCKED", self.WORKER, body="BLOCKED D-1 needs the Lead's decision")
        decision = self.state()["next_comment"]
        self.append_receipt(
            f"run: r\nmessage_id: m{decision}\nfrom: {self.LEAD}\nfrom_session: {host_session}\n"
            f"to: worker\nto_session: {self.WORKER}\ntype: DECISION\nreply_to: {blocked}\n\n"
            "DECISION D-1: continue with the bounded relocation repair")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertIn(f"ADMIT RESUME [{self.plan}] D-1 to {self.WORKER} reply: {decision}", lines)

    def test_task_ready_free_never_resumes_a_card_deferred_to_a_later_release(self):
        """Plan 94 94-G (#3191 7505608045): deferred to Release 18 with its holder released, its
        BLOCKED's answered RULING was admitted as a RESUME."""
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.lane(plans=None)
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        brief_path.write_text(brief_path.read_text(encoding="utf-8").replace(
            f"Plans: {self.plan}.", f"Plans: {self.plan}. At most 3 open writers and 1 new starts per tick."),
            encoding="utf-8")
        self.invoke("plan-ready", self.plan)
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        blocked = self.board_post("BLOCKED", self.WORKER, body="BLOCKED D-1 need a ruling")
        ruling = self.board_post("RULING", self.ORCHESTRATOR, reply_to=blocked, body="RULING D-1: defer it")
        args = SimpleNamespace(lane="dp", free=5)
        self.assertIn(f"ADMIT RESUME [{self.plan}] D-1 to {self.WORKER} reply: {ruling}",
                      _dev_task_ready_lines(self.workspace, args))
        text = self.tasks.read_text(encoding="utf-8")
        for progress in ("deferred to Release 18 with Plan 90; holder released; continue fresh",
                         "Release 18 (owner, 5 Dec 2026) — [ ] after the cut"):
            with self.subTest(progress=progress):
                self.tasks.write_text(text.replace(f"[ ] holder: {self.WORKER}", progress, 1), encoding="utf-8")
                lines = _dev_task_ready_lines(self.workspace, args)
                self.assertFalse([line for line in lines if line.startswith(("HELD", "ADMIT RESUME"))], lines)
                self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, held=True)),
                                 ["0 held, 0 open"])

    def test_task_ready_free_never_offers_a_carried_card_a_stale_reservation_still_holds(self):
        """87-I9 (#3192 7608398747): the row carried the card to Release 18 as a recorded hold and
        the orchestrator released the replacement's RESERVATION, but the stopped holder's own
        unreleased RESERVATION still held it: the lane reader offered a RESUME into a stopped chat
        that `task release` read the same board as having nothing left to free."""
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        blocked = self.board_post("BLOCKED", self.WORKER, body="BLOCKED D-1 need a ruling")
        self.board_post("RULING", self.ORCHESTRATOR, reply_to=blocked, body="RULING D-1: land it")
        self.board_post("STATUS", self.DISPATCHER, body=f"RESERVATION D-1 holder: worker-r2\n\n"
                        f"<!-- otto:plan:{self.plan}:task:D-1:holder:worker-r2 -->")
        self.board_post("RELEASE", self.ORCHESTRATOR, body="RELEASE D-1 holder: worker-r2\n"
                        "reason: waits on Release 18")
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn(f"[ ] holder: {self.WORKER}", text)
        carry = ("[ ] waiting on Release 18: carried (Lead DECISION, 9 Dec 2026). Its re-claim "
                 f"deadline passed with no re-claim; the replacement claims through `task claim`, "
                 f"and prior holder {self.WORKER} stopped")
        self.tasks.write_text(text.replace(f"[ ] holder: {self.WORKER}", carry, 1), encoding="utf-8")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", free=5))
        self.assertFalse([line for line in lines if line.startswith(("HELD", "ADMIT"))], lines)
        self.assertEqual(lines[-1], "0 held, chatgpt open 0 of 3, ember running 0; free 5, 0 admitted")
        # Asked about the plan alone, the carried row reads as waiting on its release, not as a holder.
        plan_lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
        self.assertTrue([line for line in plan_lines if line.startswith("WAITING D-1 on Release 18")],
                        plan_lines)
        # The release guard reads the same board the same way. The different-holder duplicate and
        # the RELEASE naming it answer only that claimant, so the incumbent reservation survives
        # and its own expected-holder release is the one that frees the account slot.
        self.refused(f"held by {self.WORKER} on the plan board, not worker-r2", "task-release", self.plan,
                     "D-1", "--session", self.ORCHESTRATOR, "--expected-holder", "worker-r2",
                     "--reason", "waits on Release 18")
        before = self.tasks.read_text(encoding="utf-8")
        result = self.invoke("task-release", self.plan, "D-1", "--session", self.ORCHESTRATOR,
                             "--expected-holder", self.WORKER, "--reason", "waits on Release 18")
        self.assertTrue(result.ok, result.render())
        # The carried cell is left as it is: the RELEASE alone answers the RESERVATION, no row edit.
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), before)
        self.assertEqual(len(result.posted), 1, result.render())
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\n",
                      self.state()["comments"][str(self.board)][-1]["body"])
        # Answered, nothing on the card is left to free.
        self.refused("no holder is recorded", "task-release", self.plan, "D-1", "--session",
                     self.ORCHESTRATOR, "--expected-holder", self.WORKER, "--reason", "already freed")

    def test_a_board_reservation_progress_no_longer_names_is_released_then_claimed_by_progress_holder(self):
        """Plan 63 US-1 (#3191 7505773715): Progress was re-pointed by hand to another holder with no
        RELEASE, so the board kept the old RESERVATION, `--held` read none of the new holder's posts,
        and neither holder could be released."""
        from otto_dev import _dev_task_ready_lines

        self.lane_plan()
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace(f"[ ] holder: {self.WORKER}", "[ ] retained; holder: worker-2", 1),
                              encoding="utf-8")
        held = SimpleNamespace(plan=self.plan, held=True)
        self.assertIn(f"CHECK D-1: the board RESERVATION names {self.WORKER}, Progress names worker-2; "
                      f"orchestrator: task release {self.plan} D-1 --expected-holder {self.WORKER}, then task "
                      f"claim {self.plan} D-1 --holder worker-2", _dev_task_ready_lines(self.workspace, held))
        self.refused("held by worker-2, not worker-3", "task-release", self.plan, "D-1", "--session",
                     self.ORCHESTRATOR, "--expected-holder", "worker-3", "--reason", "re-point")
        self.refused("no open RESERVATION by worker-2", "task-release", self.plan, "D-1", "--session",
                     self.ORCHESTRATOR, "--expected-holder", "worker-2", "--reason", "re-point")
        progress = self.tasks.read_text(encoding="utf-8")
        release = (self.plan, "D-1", "--session", self.ORCHESTRATOR, "--expected-holder", self.WORKER,
                   "--reason", "holder re-pointed to worker-2")
        result = self.invoke("task-release", *release)
        self.assertTrue(result.ok, result.render())
        # The RELEASE answers the board's RESERVATION; Progress, which names worker-2, is kept.
        self.assertEqual(len(result.posted), 1, result.render())
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), progress)
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\n",
                      self.state()["comments"][str(self.board)][-1]["body"])
        self.refused(f"held by worker-2, not {self.WORKER}", "task-release", *release)
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", "worker-2")
        lines = _dev_task_ready_lines(self.workspace, held)
        self.assertTrue(lines[0].startswith("HELD D-1 by worker-2 "), lines)
        self.assertFalse([line for line in lines if line.startswith("CHECK")], lines)

    def released_on_board_only(self, release_holder=None, reclaim=False):
        """A lane plan whose D-1 `task claim` gave to the worker, then a RELEASE of
        `release_holder` (default the worker) on the board, with main's Progress still
        `[ ] holder: <worker>`: the records PR that clears it has not landed. With `reclaim`
        the worker claims D-1 again after its RELEASE, so that RELEASE is older than the
        RESERVATION main's holder stands on."""
        self.define()
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        held = self.tasks.read_text(encoding="utf-8")
        self.assertIn(f"[ ] holder: {self.WORKER}", held)
        holder = release_holder or self.WORKER
        if release_holder:
            # Another holder's RESERVATION and RELEASE of the card on the board.
            self.board_post("STATUS", self.DISPATCHER, body=f"RESERVATION D-1 holder: {holder}\n\n"
                            f"<!-- otto:plan:{self.plan}:task:D-1:holder:{holder} -->")
        self.board_post("RELEASE", self.ORCHESTRATOR, body=f"RELEASE D-1 holder: {holder}\nreason: stopped\n"
                        f"<!-- otto:plan:{self.plan}:task:D-1:release:{holder} -->")
        if reclaim:
            self.board_post("STATUS", self.DISPATCHER, body=f"RESERVATION D-1 holder: {self.WORKER}\n\n"
                            f"<!-- otto:plan:{self.plan}:task:D-1:holder:{self.WORKER} -->")
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), held)

    def test_task_ready_a_board_release_of_mains_holder_frees_the_card(self):
        """Plan 63 US-1 stayed HELD after its holder's RELEASE until a records PR cleared
        `holder:` on main (#2696 7514295576). A RELEASE of main's holder, later than its
        RESERVATION, frees the card: READY, admitted by `--free`, claimable (Lead, 8 Dec 2026)."""
        from otto_dev import _dev_task_ready_lines

        self.released_on_board_only()
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan)),
                         ["READY D-1", "1 ready, 0 held, 0 waiting, 0 to check"])
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, free=5))
        self.assertEqual(lines[-2:], [f"ADMIT START [{self.plan}] D-1",
                                      "0 held, chatgpt open 0 of 3, ember running 0; free 5, 1 admitted"],
                         lines)
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", "worker-2")
        # The claim's record clears the released holder and names the new one.
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn("[ ] holder: worker-2 |", text)
        self.assertNotIn(f"holder: {self.WORKER}", text)
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))[0],
                         "HELD D-1 by worker-2")

    def test_task_ready_another_holders_board_release_frees_nothing(self):
        from otto_dev import _dev_task_ready_lines

        self.released_on_board_only(release_holder="worker-3")
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))[0],
                         f"HELD D-1 by {self.WORKER}")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, free=5))
        self.assertFalse([line for line in lines if line.startswith("ADMIT")], lines)
        self.refused(f"already held by {self.WORKER}", "task-claim", self.plan, "D-1",
                     "--session", self.DISPATCHER, "--holder", "worker-2")

    def test_task_ready_a_board_release_older_than_the_holders_reservation_frees_nothing(self):
        from otto_dev import _dev_task_ready_lines

        self.released_on_board_only(reclaim=True)
        self.assertEqual(_dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))[0],
                         f"HELD D-1 by {self.WORKER}")
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, free=5))
        self.assertFalse([line for line in lines if line.startswith("ADMIT")], lines)
        self.refused(f"already held by {self.WORKER}", "task-claim", self.plan, "D-1",
                     "--session", self.DISPATCHER, "--holder", "worker-2")

    def test_orchestrator_activates_a_dispatcher_lane_plan_with_no_manager(self):
        self.define()
        self.lane()
        self.refused_role("not recorded", "plan-claim", self.plan, "--session", self.WORKER)
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.assertIn("**Owner:** " + self.ORCHESTRATOR + "\n",
                      (self.folder / "plan.md").read_text(encoding="utf-8"))

    def test_lane_without_a_dispatcher_line_still_needs_a_manager(self):
        self.define()
        self.lane(dispatcher=False)
        self.refused("needs --manager", "plan-claim", self.plan, "--session", self.ORCHESTRATOR)

    def direct_lane_plan(self, *, direct=True):
        """An active lane plan with no Dispatcher line. The plan is claimed while a
        Manager line is recorded (the only way plan-claim activates it); afterwards the
        brief reads as the direct lanes do: no manager line, and — when `direct` — one
        **Execution mode:** direct line in Roles."""
        self.define()
        self.lane(dispatcher=False)
        brief_path = self.releases / "17" / "briefs" / "dp.md"
        text = brief_path.read_text(encoding="utf-8")
        manager_line = f"- **Manager:** Plan {int(self.plan)} `{self.MANAGER}`.\n"
        text = text.replace("## Standing rulings", manager_line + "\n## Standing rulings", 1)
        brief_path.write_text(text, encoding="utf-8")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR,
                      "--manager", self.MANAGER)
        self.board = self.state()["issues"][0]["number"]
        text = brief_path.read_text(encoding="utf-8")
        replacement = ("- **Execution mode:** direct — the orchestrator holds the manager "
                       "duties itself.\n" if direct else "")
        text = text.replace(manager_line, replacement, 1)
        brief_path.write_text(text, encoding="utf-8")

    def test_direct_mode_orchestrator_claims_and_releases_its_lanes_cards(self):
        self.direct_lane_plan()
        card = (self.plan, "D-1")
        # Another lane's orchestrator is not this lane's manager, direct mode or not.
        self.refused_role("not recorded for role manager", "task-claim", *card,
                          "--session", "other-lane-orchestrator", "--holder", self.WORKER)
        self.accepted("task-claim", *card, "--session", self.ORCHESTRATOR,
                      "--holder", self.WORKER)
        self.assertIn(f"[ ] holder: {self.WORKER}", self.tasks.read_text(encoding="utf-8"))
        result = self.invoke("task-release", *card, "--session", self.ORCHESTRATOR,
                             "--expected-holder", self.WORKER, "--reason", "direct lane check")
        self.assertTrue(result.ok, result.render())
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\n",
                      self.state()["comments"][str(self.board)][-1]["body"])

    def test_a_lane_without_direct_mode_still_refuses_the_orchestrator_at_task_claim(self):
        self.direct_lane_plan(direct=False)
        self.refused_role("not recorded for role manager", "task-claim", self.plan, "D-1",
                          "--session", self.ORCHESTRATOR, "--holder", self.WORKER)

    def test_direct_orchestrator_cannot_claim_a_task_on_another_lanes_plan(self):
        """Through the real `_dev_context`: two direct lanes in one workspace, each with its
        own recorded orchestrator. This lane's orchestrator is refused on the other lane's
        plan; each lane's own orchestrator claims its own plan's card."""
        import shutil

        from test_lane_briefs import brief

        OTHER_ORCHESTRATOR = "other-orchestrator"
        OTHER_MANAGER = "other-manager"

        def make_direct_lane(plan_number, folder, lane_name, orchestrator, manager):
            text = brief(lane_name, releases="17", state="running",
                         go="Given on 6 Dec 2026 by the owner",
                         rows=((folder.name, "17"),), option="chatgpt")
            text = text.replace("| astrid-dev `main` |",
                                f"| {self.REPOSITORY}: project/{folder.name} |")
            text = text.replace("(../../../plans/66-alpha/tasks.md)",
                                f"(../../../plans/{folder.name}/tasks.md)")
            text = text.replace("**Orchestrator:** route X; session not yet started",
                                f"**Orchestrator:** mailbox `{orchestrator}`")
            manager_line = f"- **Manager:** Plan {plan_number} `{manager}`.\n"
            text = text.replace("## Standing rulings",
                                manager_line + "\n## Standing rulings", 1)
            briefs = self.releases / "17" / "briefs"
            briefs.mkdir(parents=True, exist_ok=True)
            brief_path = briefs / f"{lane_name}.md"
            brief_path.write_text(text, encoding="utf-8")
            inputs = folder / "inputs.md"
            content = inputs.read_text(encoding="utf-8")
            run_start = (f"**Run start:** Lane [{lane_name}](../../releases/17/briefs/{lane_name}.md): "
                         "the brief records the owner's go, authority and limits.\n")
            start = content.index("**Run start:**")
            end = content.index("## Owner decisions")
            inputs.write_text(content[:start] + run_start + "\n" + content[end:], encoding="utf-8")
            ready = self.invoke("plan-ready", plan_number)
            self.assertTrue(ready.ok, ready.render())
            self.accepted("plan-claim", plan_number, "--session", orchestrator,
                          "--manager", manager)
            text = brief_path.read_text(encoding="utf-8")
            text = text.replace(manager_line,
                                "- **Execution mode:** direct — the orchestrator holds the manager "
                                "duties itself.\n", 1)
            brief_path.write_text(text, encoding="utf-8")

        self.define()
        other = str(int(self.plan) + 1)
        other_folder = self.projects / f"{other}-wf3-scratch-other"
        shutil.copytree(self.folder, other_folder)
        make_direct_lane(self.plan, self.folder, "dp", self.ORCHESTRATOR, self.MANAGER)
        make_direct_lane(other, other_folder, "dp2", OTHER_ORCHESTRATOR, OTHER_MANAGER)
        self.refused_role("not recorded for role manager", "task-claim", other, "D-1",
                          "--session", self.ORCHESTRATOR, "--holder", self.WORKER)
        self.accepted("task-claim", other, "D-1", "--session", OTHER_ORCHESTRATOR,
                      "--holder", self.WORKER)
        self.accepted("task-claim", self.plan, "D-1", "--session", self.ORCHESTRATOR,
                      "--holder", self.WORKER)

    def test_dispatcher_claims_only_its_plans_cards_and_cannot_start_a_review(self):
        self.lane_plan()
        card = (self.plan, "D-1")
        self.refused_role("not recorded for role dispatcher", "task-claim", *card,
                     "--session", self.ORCHESTRATOR, "--holder", self.WORKER)
        self.refused_role("not recorded for role dispatcher", "task-claim", *card,
                     "--session", self.WORKER, "--holder", self.WORKER)
        self.refused_role("not recorded for role dispatcher", "task-claim", *card,
                     "--session", self.MANAGER, "--holder", self.WORKER)
        # The refusal names the recorded dispatcher, so a spelling mismatch is visible.
        self.refused_role(f"recorded for this plan: `{self.DISPATCHER}`; pass that exact name",
                          "task-claim", *card, "--session", self.WORKER, "--holder", self.WORKER)
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.refused_role("not recorded for role manager", "review-start",
                     self.plan, "R", "--session", self.DISPATCHER, "--reviewer", self.REVIEWER,
                     "--base", self.base, "--head", merge)
        self.accepted("review-start", self.plan, "R", "--session", self.ORCHESTRATOR,
                      "--reviewer", self.REVIEWER, "--base", self.base, "--head", merge)

    def test_review_verdict_records_the_dispatchers_relay_on_the_orchestrators_request(self):
        """A ChatGPT reviewer chat cannot post: the dispatcher relays its verdict under its own run and
        the orchestrator records it (dispatcher.md; Plan 121 R, #2691 7510052992 was refused)."""
        from otto.boards import BoardMessage, format_message

        self.lane_plan()
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", self.plan, "R", "--session", self.ORCHESTRATOR,
                      "--reviewer", self.REVIEWER, "--base", self.base, "--head", merge)

        def post(kind, sender, body, *, role=None, to="core-orchestrator", name="m"):
            return format_message(BoardMessage(
                run="dp-deployer-run", message_id=name, from_role=role or sender, to_role=to,
                message_type=kind, reply_to=None, body=body, from_session=sender, to_session="all"),
                extra_types=self.workspace.config.board_type_extensions)

        body = (f"HOLD — reviewer `{self.REVIEWER}`, exact reviewed head {merge}.\n\n"
                "## Finding 1. Fix the edge\n"
                "Outcome: Fix the edge\nRoute: N\nScope: demo.py\nDepends on: D-1\n"
                "Focused proof: python3 -m unittest test_demo\nBlocking: yes\n")
        verdict = ("review-verdict", self.plan, "R", self.document,
                   "--session", self.ORCHESTRATOR, "--as", "manager")
        self.document.write_text(post("HOLD", self.WORKER, body), encoding="utf-8")
        self.refused("verdict is for a different run", *verdict)
        self.document.write_text(post("HOLD", self.DISPATCHER, body), encoding="utf-8")
        self.refused(f"REQUEST to {self.DISPATCHER} naming reviewer {self.REVIEWER}", *verdict)
        # Only the orchestrator's REQUEST to the dispatcher counts.
        ask = f"REQUEST: start one fresh reviewer chat as {self.REVIEWER} for row R. Signed"
        self.append_receipt(post("REQUEST", self.WORKER, ask, to=self.DISPATCHER, name="q1"))
        self.refused("naming reviewer", *verdict)
        self.append_receipt(post("REQUEST", self.ORCHESTRATOR, ask, role="core-orchestrator",
                                 to=self.DISPATCHER, name="q2"))
        # A pre-rename relay post carries the bare old role in `from:`; it is still the
        # dispatcher's relay attempt, refused here only for not naming the reviewer.
        self.document.write_text(post("HOLD", self.DISPATCHER, body.replace(f"`{self.REVIEWER}`", "x"), role="deployer"),
                                 encoding="utf-8")
        self.refused(f"must name the recorded reviewer {self.REVIEWER}", *verdict)
        self.document.write_text(post("HOLD", self.DISPATCHER, body), encoding="utf-8")
        self.accepted(*verdict)
        self.assertRegex(self.tasks.read_text(encoding="utf-8"),
                         r"(?m)^\| R .*verdict: HOLD \S+; findings: R1\.1 \|$")
        self.assertIn("| R1.1 Fix the edge (blocking) | N | D-1 |", self.tasks.read_text(encoding="utf-8"))
        # A finding goes back through ordinary admission. A review is never
        # offered as another author card, even when it still has rounds left.
        from unittest.mock import patch
        import task_dispatch
        self.lane(plans=f"{self.plan}. At most 2 open writers and 1 new starts per tick.\n- **Programmatic dispatch:** on\n- **Ember:** on")
        with patch.object(task_dispatch, "ROOT", self.root):
            report = task_dispatch.queue(SimpleNamespace(plan=int(self.plan)))
        self.assertIn((self.plan, "R1.1", "EMBER"), report["candidates"], report)
        self.assertTrue(any("verdict: HOLD" in line for line in report["attention"]), report)

    def test_orchestrator_claims_a_dispatcher_plan_card_only_as_its_own_holder(self):
        self.lane_plan()
        card = (self.plan, "D-1")
        self.refused_role("not recorded for role dispatcher", "task-claim", *card,
                     "--session", self.ORCHESTRATOR, "--holder", self.WORKER)
        self.accepted("task-claim", *card, "--session", self.ORCHESTRATOR,
                      "--holder", self.ORCHESTRATOR)

    def test_dispatcher_line_for_other_plans_leaves_this_plan_with_the_orchestrator(self):
        self.define(two_tasks=True)
        self.lane(plans="999")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        self.refused_role("not recorded for role manager", "task-claim", self.plan, "D-1",
                     "--session", self.DISPATCHER, "--holder", self.WORKER)
        self.accepted("task-claim", self.plan, "D-1", "--session", self.ORCHESTRATOR,
                      "--holder", self.WORKER)

    ACCEPT_REPLY = "python3 -m unittest test_demo: 1 passed; run 9"

    def accept_setup(self, claims="none", *, extra_commit=False, ready_body=None, orchestrator=False,
                     orchestrator_session="session_0orchestrator", posted_by_orchestrator=False):
        """A dispatcher lane with D-1 held by the worker, its task branch one commit ahead of the plan
        branch, a green run on that commit and the worker's READY-PROOF on the board. With
        `orchestrator`, the orchestrator holds D-1 as its own holder and posts the READY-PROOF from its
        real session id under its mailbox name."""
        self.lane_plan()
        if orchestrator:
            self.accepted("task-claim", self.plan, "D-1", "--session", self.ORCHESTRATOR,
                          "--holder", self.ORCHESTRATOR)
        else:
            self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER, "--holder", self.WORKER)
        file = self.root / "wf3-demo.py"
        file.write_text("# accept\n", encoding="utf-8")
        self.git("add", "wf3-demo.py")
        tree = self.git("write-tree")
        self.git("reset", "-q", "HEAD", "--", "wf3-demo.py")
        self.head = self.git("commit-tree", tree, "-p", self.base, "-m", "worker change",
                             "-m", f"Claude-Session: {self.WORKER}")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", self.base)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", self.head)
        state = self.state()
        self.actions_job(state, "9", self.head)
        self.set_state(state)
        by_orchestrator = orchestrator or posted_by_orchestrator
        sender, role = (orchestrator_session, self.ORCHESTRATOR) if by_orchestrator else (self.WORKER, "worker")
        self.message("READY-PROOF", sender, role,
                     (ready_body or "READY-PROOF {repo} {branch} {head} {tests} claims left: {claims}").format(
                         repo=self.REPOSITORY, branch=f"task/{self.plan}/D-1", head=self.head,
                         tests=self.ACCEPT_REPLY, claims=claims), "ready-accept-D-1")
        if by_orchestrator:
            # An orchestrator posts to the board directly, under its mailbox name (#2686 7529367727).
            self.append_receipt(self.document.read_text(encoding="utf-8"))
        else:
            self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                          "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        self.ready = self.state()["comments"][str(self.board)][-1]["html_url"]

    def accept_args(self, *extra, session=None):
        return (self.plan, "D-1", "--session", session or self.DISPATCHER, "--ready-proof", self.ready, *extra)

    def shared_run_setup(self):
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        agent, agent_branch = "banodoco/astrid-agent", f"{self.plan_branch}-agent"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            f"| {self.REPOSITORY}: {self.plan_branch} |",
            f"| {self.REPOSITORY}: {self.plan_branch}; {agent}: {agent_branch} |"), encoding="utf-8")
        other_head = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"), "-p", self.base,
                              "-m", "secondary metadata")
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}", other_head)
        state = self.state()
        state["task_refs"] = {f"{agent}:task/{self.plan}/D-1": f"{agent_branch}-task"}
        self.set_state(state)
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}-task", other_head)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/9"
        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF {agent} task/{self.plan}/D-1 {other_head} "
                     f"metadata exercised by the primary proof {run} claims left: none",
                     "ready-accept-D-1-shared-agent")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        other = self.state()["comments"][str(self.board)][-1]["html_url"]
        return agent, agent_branch, other, run, other_head

    def shared_run_ruling(self, agent, other, other_sha, *, sender=None, omit="", record=True):
        primary_id = self.ready.rsplit("-", 1)[1]
        other_id = other.rsplit("-", 1)[1]
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/9"
        body = (f"RULING D-1 accept: proofs {primary_id} and {other_id}; "
                f"{self.REPOSITORY} {self.head}; {agent} {other_sha}; primary run {run} exercises both")
        if omit:
            body = body.replace(omit, "")
        # A dependency read judges the ruling by the brief on main when it was posted.
        if record:
            self.record_brief(self.BRIEF_BEFORE)
        approved = self.ruling(sender=sender, body=body)
        self.post_at(approved, self.RULING_AT)
        return approved

    BRIEF_BEFORE, RULING_AT, BRIEF_AFTER = ("2026-12-11T21:53:58Z", "2026-12-12T09:59:20Z",
                                            "2026-12-12T21:31:08Z")

    def record_brief(self, when):
        """Commit the working lane brief onto origin/main, committed at `when`."""
        import os
        import subprocess

        brief = (self.releases / "17" / "briefs" / "dp.md").relative_to(self.root).as_posix()
        env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when,
                   GIT_INDEX_FILE=str(self.root.parent / "brief-index"))
        main = subprocess.run(["git", "rev-parse", "--verify", "-q", "refs/remotes/origin/main"],
                              cwd=self.root, text=True, capture_output=True).stdout.strip() or self.base

        def git(*args):
            result = subprocess.run(["git", *args], cwd=self.root, env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        git("read-tree", main)
        blob = git("hash-object", "-w", brief)
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{brief}")
        commit = git("commit-tree", git("write-tree"), "-p", main, "-m", f"brief at {when}")
        git("update-ref", "refs/remotes/origin/main", commit)

    def post_at(self, link, when):
        state = self.state()
        comment = next(item for item in state["comments"][str(self.board)] if item["html_url"] == link)
        comment["created_at"] = when
        self.set_state(state)

    def set_orchestrator(self, line):
        brief = self.releases / "17" / "briefs" / "dp.md"
        text = brief.read_text(encoding="utf-8")
        current = next(item for item in text.splitlines() if item.startswith("**Orchestrator:**"))
        brief.write_text(text.replace(current, f"**Orchestrator:** {line}"), encoding="utf-8")

    def plan_ref(self):
        return self.git("rev-parse", f"refs/remotes/origin/{self.plan_branch}")

    def refused_accept(self, diagnostic, *extra, session=None):
        ref = self.plan_ref()
        self.refused(diagnostic, "task-accept", *self.accept_args(*extra, session=session))
        self.assertEqual(self.plan_ref(), ref)

    def other_plan_commit(self):
        tree = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"), "-p", self.base,
                        "-m", "another card")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", tree)
        return tree

    def board_message(self, comment_id):
        from otto.boards import parse_message
        item = next(c for c in self.state()["comments"][str(self.board)] if c["id"] == comment_id)
        return parse_message(item["body"], extra_types=self.workspace.config.board_type_extensions)

    def test_accept_fast_forwards_closes_and_replies_to_the_reservation(self):
        from otto.boards import parse_message

        self.accept_setup()
        reservation = next(parse_message(c["body"], extra_types=self.workspace.config.board_type_extensions)
                           for c in self.state()["comments"][str(self.board)]
                           if "RESERVATION D-1" in c["body"])
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn(f"[x] merged {self.head}; READY-PROOF {self.ready};",
                      self.tasks.read_text(encoding="utf-8"))
        merged = parse_message(self.state()["comments"][str(self.board)][-1]["body"],
                               extra_types=self.workspace.config.board_type_extensions)
        self.assertEqual(merged.message_type, "MERGED")
        self.assertEqual(merged.reply_to, reservation.message_id)
        self.assertIn(f"MERGED D-1 {self.head}\nREADY-PROOF {self.ready}", merged.body)
        self.assertIsNone(__import__("otto_dev")._dev_open_reservation(
            __import__("otto_dev")._dev_context(self.workspace, __import__("types").SimpleNamespace(
                plan=self.plan, session=self.DISPATCHER)), __import__("otto_dev")._dev_board(
            __import__("otto_dev")._dev_context(self.workspace, __import__("types").SimpleNamespace(
                plan=self.plan, session=self.DISPATCHER))), "D-1"))

    def test_accept_is_allowed_to_the_orchestrator_and_refuses_other_sessions(self):
        self.accept_setup()
        for other in (self.WORKER, self.MANAGER):
            self.refused_accept("not recorded for role", session=other)
        self.accepted("task-accept", *self.accept_args(session=self.ORCHESTRATOR))

    def test_accept_refuses_when_behind_and_when_another_card_moved_the_branch_first(self):
        self.accept_setup()
        moved = self.other_plan_commit()
        self.refused_accept("behind")
        self.assertEqual(self.plan_ref(), moved)

    def test_accept_refuses_a_red_or_missing_run_and_a_wrong_tip(self):
        self.accept_setup()
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.set_state(state)
        self.refused_accept("not a green completed run")
        state["runs"]["9"]["conclusion"] = "success"
        state["runs"]["9"]["head_sha"] = self.base
        self.set_state(state)
        self.refused_accept("ran on")
        del state["runs"]["9"]
        self.set_state(state)
        self.refused_accept("is missing")
        state["runs"]["9"] = {"id": 9, "status": "completed", "conclusion": "success",
                              "head_sha": self.head, "run_attempt": 1}
        self.set_state(state)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", self.base)
        self.refused_accept("is not the tip")

    def test_accept_takes_a_run_on_a_proof_only_child_the_ready_proof_names(self):
        # Plan 94 RS1.5 (#2696 7491116003): the approved proof workflow lives on a one-commit child of
        # the task tip that changes only .github/workflows/, so the run's head is the child.
        def child(path, parent):
            file = self.root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("name: proof\n", encoding="utf-8")
            self.git("read-tree", parent)
            self.git("add", path)
            tree = self.git("write-tree")
            self.git("read-tree", "HEAD")
            file.unlink()
            return self.git("commit-tree", tree, "-p", parent, "-m", "proof only")

        self.accept_setup()
        workflow = child(".github/workflows/proof.yml", self.head)
        state = self.state()
        state["runs"]["9"]["head_sha"] = workflow
        self.set_state(state)
        # Not named in the READY-PROOF: refused as before.
        self.refused_accept(f"ran on {workflow}")
        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF {self.REPOSITORY} task/{self.plan}/D-1 {self.head} proof child {workflow} "
                     f"{self.ACCEPT_REPLY} claims left: none", "ready-accept-D-1-child")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        self.ready = self.state()["comments"][str(self.board)][-1]["html_url"]
        state = self.state()
        source = child("wf3-other.py", self.head)
        state["runs"]["9"]["head_sha"] = source
        self.set_state(state)
        self.refused_accept(f"ran on {source}")
        state["runs"]["9"]["head_sha"] = workflow
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_lists_a_red_run_and_claims_left_together_each_with_who_acts(self):
        self.accept_setup("Windows not run")
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.set_state(state)
        ref = self.plan_ref()
        for dry_run in (True, False):
            with self.subTest(dry_run=dry_run):
                result = self.invoke("task-accept", *self.accept_args(), dry_run=dry_run)
                self.assertFalse(result.ok, result.render())
                text = result.render()
                self.assertIn("not a green completed run", text)
                self.assertIn("— worker: ", text)
                self.assertIn("claims left 'Windows not run' is not none", text)
                self.assertIn("— orchestrator: ", text)
        self.assertEqual(self.plan_ref(), ref)

    def holder_post(self, kind, sender, reply_to, body):
        from otto.boards import BoardMessage, format_message

        return self.append_receipt(format_message(BoardMessage(
            run="x", message_id=f"{kind.lower()}-{len(self.state()['comments'][str(self.board)])}",
            from_role=sender, to_role="orchestrator", message_type=kind, reply_to=reply_to, body=body,
            from_session=sender, to_session=self.ORCHESTRATOR),
            extra_types=self.workspace.config.board_type_extensions))

    def test_accept_takes_an_earlier_holders_proof_the_current_holder_or_orchestrator_accepts(self):
        """Lead, 8 Dec 2026 (TS-5, #2090 7513556896; CR-3, #2795 7512746831): a READY-PROOF from an
        earlier holder of the card, released or re-pointed on the plan board, counts once the current
        holder or the orchestrator accepts it. Progress still naming the earlier holder is the board's
        lag, not a second holder."""
        self.accept_setup()
        self.append_receipt("run: x\nfrom: dp-orchestrator\nto: all\ntype: RELEASE\n\nRELEASE D-1 dead chat")
        self.append_receipt("run: x\nfrom: dp-deployer\nto: all\ntype: STATUS\n\n"
                            "RESERVATION D-1 holder: worker-b\n"
                            f"<!-- otto:plan:{int(self.plan)}:task:D-1:holder:worker-b -->")
        self.refused_accept(f"READY-PROOF is from {self.WORKER}, an earlier holder, but worker-b holds the card")
        # The orchestrator's RULING replying to the proof accepts it, as does the orchestrator's own accept.
        for extra, session in ((("--approved", self.ruling()), None), ((), self.ORCHESTRATOR)):
            result = self.invoke("task-accept", *self.accept_args(*extra, session=session), dry_run=True)
            self.assertEqual(result.status, "dry-run", result.render())
        # So does the current holder's ACK replying to it; an ACK from anyone else does not.
        proof = self.board_message(int(self.ready.rsplit("-", 1)[1]))
        self.holder_post("ACK", "worker-c", proof.message_id, "ACK D-1 proof")
        self.refused_accept("worker-b holds the card")
        self.holder_post("ACK", "worker-b", proof.message_id, "ACK D-1 proof")
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn(f"[x] merged {self.head}; READY-PROOF {self.ready};", self.tasks.read_text(encoding="utf-8"))

    def forward_merge(self, first, second):
        """A two-parent commit with the proven tree, as the orchestrator's forward-merge pushes it."""
        return self.git("commit-tree", f"{self.head}^{{tree}}", "-p", first, "-p", second, "-m", "forward-merge")

    def test_accept_takes_a_green_run_on_the_forward_merge_of_the_proof_onto_the_moved_plan_head(self):
        """Lead, 8 Dec 2026 (TS-13, #3162 7511024233): the plan branch moved after the proof, so a green
        hosted run on the orchestrator's forward-merge of the proven tip onto the current plan head counts
        as the proof, and the plan branch fast-forwards to that merge."""
        self.accept_setup()
        moved = self.other_plan_commit()
        self.refused_accept("behind")
        merge = self.forward_merge(moved, self.head)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", merge)
        state = self.state()
        self.actions_job(state, "11", merge, conclusion="failure")
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        self.refused_accept("needs --forward-run", "--forward-merge", merge)
        self.refused_accept("forward-merge run 11 is completed/failure", "--forward-merge", merge, "--forward-run", run)
        state["runs"]["11"].update(conclusion="success", head_sha=self.head)
        self.set_state(state)
        self.refused_accept(f"ran on {self.head}, not the merge {merge}", "--forward-merge", merge, "--forward-run", run)
        state["runs"]["11"]["head_sha"] = merge
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args("--forward-merge", merge, "--forward-run", run))
        self.assertEqual(self.plan_ref(), merge)
        self.assertIn(f"[x] merged {merge}; READY-PROOF {self.ready}; proof {run}; claims left: none",
                      self.tasks.read_text(encoding="utf-8"))
        merged = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"MERGED D-1 {merge}", merged)
        self.assertIn(f"forward-merge {merge}: proof tip {self.head} onto the plan head", merged)

    def test_accept_takes_a_forward_merge_while_the_task_branch_holds_a_misordered_merge_of_the_tip(self):
        """H3 TS-13 (#3149 7518256874): the orchestrator first pushed a merge with its parents reversed onto
        the task branch, which only a force push could undo. With the correct forward-merge, a task branch
        that still contains the proven tip does not void the proof; without one, the exact tip is still
        required."""
        self.accept_setup()
        moved = self.other_plan_commit()
        merge = self.forward_merge(moved, self.head)
        misordered = self.forward_merge(self.head, moved)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", misordered)
        self.refused_accept("is not the tip of")
        state = self.state()
        self.actions_job(state, "11", merge)
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        self.accepted("task-accept", *self.accept_args("--forward-merge", merge, "--forward-run", run))
        self.assertEqual(self.plan_ref(), merge)

    def test_accept_takes_a_red_proof_the_orchestrators_forward_merge_repaired(self):
        """H3 RS1.4 (#3149 7522337240): the proof run is red only on a manifest the worker could not
        regenerate; the orchestrator regenerated it in the forward-merge, whose run is green. Its
        RULING `repaired by forward-merge <sha>` lets that green run stand for the red proof."""
        self.accept_setup()
        moved = self.other_plan_commit()
        merge = self.forward_merge(moved, self.head)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", merge)
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.actions_job(state, "11", merge)
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        forward = ("--forward-merge", merge, "--forward-run", run)
        self.refused_accept("not a green completed run", *forward)
        # A ruling naming another merge repairs nothing.
        self.refused_accept("not a green completed run", *forward, "--approved",
                            self.ruling(body=f"RULING D-1 accept: repaired by forward-merge {moved[:12]}"))
        approved = self.ruling(body=f"RULING D-1 accept: repaired by forward-merge {merge[:12]}")
        # The repair needs the forward run green.
        state = self.state()
        state["runs"]["11"]["conclusion"] = "failure"
        self.set_state(state)
        self.refused_accept("forward-merge run 11 is completed/failure", *forward, "--approved", approved)
        state["runs"]["11"]["conclusion"] = "success"
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args(*forward, "--approved", approved))
        self.assertEqual(self.plan_ref(), merge)

    def test_accept_takes_a_proof_run_on_another_commit_the_orchestrators_forward_merge_repaired(self):
        """Plan 38 38-10W (#2686 7529367727): the counted proof ran red on a wrapper commit, not the tip.
        The orchestrator's forward-merge of the tip has a green run and a RULING `repaired by
        forward-merge <sha>`, so that run is the proof and the wrapper's commit no longer matters."""
        self.accept_setup()
        moved = self.other_plan_commit()
        merge = self.forward_merge(moved, self.head)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", merge)
        state = self.state()
        self.actions_job(state, "9", moved, conclusion="failure")
        self.actions_job(state, "11", merge)
        self.set_state(state)
        forward = ("--forward-merge", merge, "--forward-run",
                   f"https://github.com/{self.REPOSITORY}/actions/runs/11")
        self.refused_accept(f"Actions run 9 ran on {moved}", *forward)
        approved = self.ruling(body=f"RULING D-1 accept: repaired by forward-merge {merge[:12]}")
        self.accepted("task-accept", *self.accept_args(*forward, "--approved", approved))
        self.assertEqual(self.plan_ref(), merge)

    def test_accept_takes_the_proof_of_an_orchestrator_holding_the_card_as_its_own_holder(self):
        """Plan 94 ER-P1b (#2686 7529367727): the orchestrator holds the card under its mailbox name and
        posts the READY-PROOF from its real session id; the dispatcher accepts it."""
        self.accept_setup(orchestrator=True)
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_the_orchestrators_proof_for_a_unit_it_runs(self):
        """core 38-L9 (#2693 7664466377): the worker is an X unit in the orchestrator's container with
        no board identity, so the orchestrator posts its READY-PROOF. It counts once the orchestrator
        accepts it or the dispatcher passes the orchestrator's RULING on it; a plain dispatcher accept
        does not take it."""
        self.accept_setup(posted_by_orchestrator=True)
        self.refused_accept(f"but {self.WORKER} holds the card")
        result = self.invoke("task-accept", *self.accept_args(session=self.ORCHESTRATOR), dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

    def test_accept_takes_the_proof_of_an_orchestrator_on_a_local_session_id(self):
        """The H3 orchestrator moved to a Claude Code session on the owner's Mac (8 Dec 2026), whose id is
        not a cloud `session_` id; its READY-PROOF as its own holder is accepted all the same."""
        self.accept_setup(orchestrator=True, orchestrator_session="01a257d2-96ea-7000-913a-a4cb5b862afd")
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_a_red_forward_merge_run_ruled_with_no_new_failures_by_id(self):
        """H3 RS1.1 (#3149): the proof and every forward-merge run are red on the same base-red ids.
        The orchestrator's RULING compares the forward run itself by id with a base run; then it stands."""
        self.accept_setup()
        moved = self.other_plan_commit()
        merge = self.forward_merge(moved, self.head)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", merge)
        state = self.state()
        self.actions_job(state, "11", merge)
        state["runs"]["11"]["conclusion"] = "failure"
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        forward = ("--forward-merge", merge, "--forward-run", run)
        self.refused_accept("forward-merge run 11 is completed/failure", *forward)
        # A ruling on the proof alone, naming base run 7, does not cover the forward run.
        self.refused_accept("forward-merge run 11 is completed/failure", *forward, "--approved",
                            self.ruling(body="RULING D-1 accept: 0 new failures by id against run 7"))
        approved = self.ruling(body="RULING D-1 accept: forward run 11 has 0 new failures by id against base run 7")
        self.accepted("task-accept", *self.accept_args(*forward, "--approved", approved))
        self.assertEqual(self.plan_ref(), merge)

    def test_accept_refuses_a_forward_merge_run_from_another_workflow(self):
        # The forward run is the same proof re-run: any other green workflow on the merge is no proof.
        self.accept_setup()
        moved = self.other_plan_commit()
        merge = self.forward_merge(moved, self.head)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", merge)
        state = self.state()
        state["runs"]["9"].update(workflow_id=101, name="Focused proof")
        self.actions_job(state, "11", merge)
        state["runs"]["11"].update(workflow_id=202, name="execution-size")
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        self.refused_accept("is workflow 'execution-size', not the READY-PROOF run's 'Focused proof'",
                            "--forward-merge", merge, "--forward-run", run)
        state["runs"]["11"].update(workflow_id=101, name="Focused proof")
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args("--forward-merge", merge, "--forward-run", run))

    def test_accept_takes_a_forward_merge_run_from_another_workflow_the_ruling_names(self):
        """Plan 38 38-10W (#2696 7527103322): the proof is a Windows CI run, and a fourth Windows run is over
        the limit. The orchestrator's RULING names the Focused proof run on the merge, so that run stands."""
        self.accept_setup()
        moved = self.other_plan_commit()
        merge = self.forward_merge(moved, self.head)
        self.git("update-ref", f"refs/remotes/origin/task/{self.plan}/D-1", merge)
        state = self.state()
        state["runs"]["9"].update(workflow_id=101, name="CI")
        self.actions_job(state, "11", merge)
        state["runs"]["11"].update(workflow_id=202, name="Focused proof")
        self.set_state(state)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        forward = ("--forward-merge", merge, "--forward-run", run)
        self.refused_accept("or name run 11 in a RULING", *forward)
        # A ruling naming another run does not cover this one.
        self.refused_accept("is workflow 'Focused proof'", *forward, "--approved",
                            self.ruling(body="RULING D-1 accept: forward check is run 12"))
        approved = self.ruling(body="RULING D-1 accept: forward check is Focused proof run 11 on the merge")
        self.accepted("task-accept", *self.accept_args(*forward, "--approved", approved))
        self.assertEqual(self.plan_ref(), merge)

    def test_accept_refuses_a_forward_merge_whose_second_parent_is_not_the_proven_tip(self):
        self.accept_setup()
        moved = self.other_plan_commit()
        other = self.git("commit-tree", f"{self.head}^{{tree}}", "-p", self.base, "-m", "not the proven tip")
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/11"
        for merge, diagnostic in (
                (self.forward_merge(moved, other), f"second parent is {other[:12]}, not the proven tip {self.head[:12]}"),
                (self.forward_merge(self.head, moved), f"first parent is {self.head[:12]}, not the plan head {moved[:12]}"),
                (self.git("commit-tree", f"{self.head}^{{tree}}", "-p", self.head, "-m", "one parent"),
                 "has 1 parents, not two")):
            with self.subTest(diagnostic=diagnostic):
                state = self.state()
                self.actions_job(state, "11", merge)
                self.set_state(state)
                self.refused_accept(diagnostic, "--forward-merge", merge, "--forward-run", run)
                self.assertNotIn("[x] merged", self.tasks.read_text(encoding="utf-8"))

    def ruling(self, sender=None, body="RULING D-1 accept", role="orchestrator", ready=None):
        from otto.boards import BoardMessage, format_message

        proof = self.board_message(int((ready or self.ready).rsplit("-", 1)[1]))
        text = format_message(BoardMessage(
            run=proof.run, message_id=f"ruling-{len(self.state()['comments'][str(self.board)])}",
            from_role=role, to_role="dispatcher", message_type="RULING", reply_to=proof.message_id,
            body=body, from_session=sender or self.ORCHESTRATOR, to_session=self.DISPATCHER),
            extra_types=self.workspace.config.board_type_extensions)
        return self.append_receipt(text)

    def test_accept_takes_a_ruling_from_an_orchestrator_recorded_by_a_bare_session_uuid(self):
        """The H3 orchestrator on the owner's Mac (#2090 7534366486): the brief's Orchestrator line
        records its session as a bare UUID, and its RULING is the recorded orchestrator's."""
        self.accept_setup("Windows not run")
        local = "01a257d2-96ea-7000-913a-a4cb5b862afd"
        brief = self.releases / "17" / "briefs" / "dp.md"
        text = brief.read_text(encoding="utf-8")
        brief.write_text(text.replace(f"**Orchestrator:** mailbox `{self.ORCHESTRATOR}`",
                                      f"**Orchestrator:** mailbox `{self.ORCHESTRATOR}`: session `{local}`"),
                         encoding="utf-8")
        self.refused_accept("not a recorded orchestrator", "--approved",
                            self.ruling(sender="01a257d2-96ea-7000-913a-a4cb5b862aff"))
        self.accepted("task-accept", *self.accept_args("--approved", self.ruling(sender=local)))
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_a_ruling_from_an_orchestrator_recorded_by_an_ec2_instance_id(self):
        """EC2-hosted lane orchestrators (TOOL-FAULT #7937175746): the brief's Orchestrator line
        records an EC2 instance ID (`i-…`), and its RULING is accepted by `task accept --approved`."""
        from otto_dev import _dev_named_identities

        self.assertEqual(
            _dev_named_identities("EC2 host `i-0329d7a543e566939`, signing `steerable-motion-orchestrator`", "orchestrator"),
            {"i-0329d7a543e566939", "steerable-motion-orchestrator"},
        )
        self.assertEqual(_dev_named_identities("EC2 host i-01234567", "orchestrator"), {"i-01234567"})
        self.assertEqual(_dev_named_identities("EC2 host `i-0329d7a543e566939`", "manager"), set())
        self.assertEqual(_dev_named_identities("EC2 host `i-0123456` `i-0123456789abcdef01` `x-i-01234567`", "orchestrator"), set())

        self.accept_setup("Windows not run")
        ec2_host = "i-0329d7a543e566939"
        brief = self.releases / "17" / "briefs" / "dp.md"
        text = brief.read_text(encoding="utf-8")
        brief.write_text(text.replace(f"**Orchestrator:** mailbox `{self.ORCHESTRATOR}`",
                                      f"**Orchestrator:** EC2 host `{ec2_host}`, signing `{self.ORCHESTRATOR}`"),
                         encoding="utf-8")
        self.refused_accept("not a recorded orchestrator", "--approved",
                            self.ruling(sender="i-0329d7a543e566930"))
        self.accepted("task-accept", *self.accept_args("--approved", self.ruling(sender=ec2_host)))
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_a_lead_ruling_only_for_a_proof_routed_to_that_lead(self):
        """A silent-orchestrator fallback routes the proof to the Release Lead; the Lead rules and
        the recorded dispatcher still executes acceptance."""
        self.accept_setup("Windows not run")
        approved = self.ruling(sender="omp-c0d4bfcf-3785-4e8c-8108-1467a51f4174", role=self.LEAD)
        self.refused_accept("not a recorded orchestrator", "--approved", approved)
        state = self.state()
        proof = next(item for item in state["comments"][str(self.board)] if item["html_url"] == self.ready)
        proof["body"] = re.sub(r"(?m)^to:.*$", f"to: {self.LEAD}", proof["body"])
        proof["body"] = re.sub(r"(?m)^to_session:.*$", "to_session: all", proof["body"])
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args("--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_claims_left_needs_none_a_listed_phrase_or_a_ruling(self):
        self.accept_setup("Windows not run")
        self.refused_accept("Accepted claims left")
        self.refused_accept("must be a RULING post", "--approved", self.ready)
        self.refused_accept("not a recorded orchestrator", "--approved", self.ruling(sender=self.MANAGER))
        # A ruling replaces only the claims-left check: a red run still refuses.
        approved = self.ruling()
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.set_state(state)
        self.refused_accept("not a green completed run", "--approved", approved)
        state["runs"]["9"]["conclusion"] = "success"
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args("--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_a_red_run_the_orchestrator_ruled_has_no_new_failures_by_id(self):
        # H3 TS-9 (#2696 7496459218): the proof run fails exactly the ids its base fails, and the
        # focused-proof selectors cannot leave single ids out, so no green run is possible.
        self.accept_setup()
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.set_state(state)
        base = f"https://github.com/{self.REPOSITORY}/actions/runs/8"
        self.refused_accept("0 new failures by id")
        # The verdict without a base run, or naming only the proof's own run, compares nothing.
        self.refused_accept("not a green completed run", "--approved",
                            self.ruling(body="RULING D-1 accept: 0 new failures by id"))
        self.refused_accept("not a green completed run", "--approved", self.ruling(
            body=f"RULING D-1 accept: 0 new failures by id, run https://github.com/{self.REPOSITORY}/actions/runs/9"))
        # A manager's ruling is not the orchestrator's.
        self.refused_accept("not a recorded orchestrator", "--approved", self.ruling(
            sender=self.MANAGER, body=f"RULING D-1 accept: 0 new failures by id against base run {base}"))
        approved = self.ruling(body=f"RULING D-1 accept: 0 new failures by id against base run {base}")
        # A run still in progress has no failures to compare yet.
        self.set_run_status("in_progress")
        self.refused_accept("not a green completed run", "--approved", approved)
        self.set_run_status("completed")
        self.accepted("task-accept", *self.accept_args("--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)

    def set_run_status(self, status):
        state = self.state()
        state["runs"]["9"]["status"] = status
        self.set_state(state)

    FLAKY = "tests/core/test_timing.py::test_settles_within_deadline[slow]"
    FLAKY_TOO = "tests/core/test_timing.py::TestWatch::test_watch_wakes"
    REGRESSION = "tests/core/test_demo.py::test_renders"

    def red_jobs(self, *jobs):
        """Make run 9 red with these (name, log) jobs, beside a green one."""
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        listed = [{"id": 500, "name": "fast checks", "conclusion": "success"}]
        state["logs"] = {}
        for number, (name, log) in enumerate(jobs, start=501):
            listed.append({"id": number, "name": name, "conclusion": "failure"})
            state["logs"][str(number)] = log
        state["jobs"] = {"9": listed}
        self.set_state(state)

    def pytest_log(self, *failed):
        stamp = "2026-12-13T17:45:33.6682230Z "
        lines = [f"{node} PASSED [ 50%]" for node in ("tests/core/test_demo.py::test_other",)]
        lines += [f"{node} FAILED [100%]" for node in failed]
        lines += ["=========================== short test summary info ============================"]
        lines += [f"FAILED {node} - AssertionError: late" for node in failed]
        lines += [f"=================== {len(failed)} failed, 1 passed in 3.21s ==================="]
        return "".join(stamp + line + "\n" for line in lines)

    GATE_LOG = ("2026-12-13T17:27:35.1451930Z ##[error]unit requires successful dependencies: fast checks=success, "
                "unit shards=failure\n2026-12-13T17:27:35.1467436Z ##[error]Process completed with exit code 1.\n")

    def known_red_ruling(self, ids, *, sender=None, role=None, head=None, says="known red"):
        listed = "\n".join(f"- `{node}`" for node in ids)
        return self.ruling(sender=sender or self.LEAD, role=role or self.LEAD,
                           body=f"RULING D-1 {says} at {head or self.head}; accepted by id:\n{listed}")

    def test_accept_takes_a_red_run_whose_every_failure_the_leads_known_red_ruling_names(self):
        # R17 (Lead, 13 Dec 2026): a lane had to rerun its proof with a flaky id deselected and
        # withhold the original run because task accept had no way to cite the Lead's ruling.
        self.accept_setup()
        self.red_jobs(("unit shard 1 / 2 (ubuntu-latest)", self.pytest_log(self.FLAKY)),
                      ("unit shard 2 / 2 (ubuntu-latest)", self.pytest_log(self.FLAKY_TOO)),
                      ("unit", self.GATE_LOG))
        # Without a ruling nothing changes: a red run refuses.
        self.refused_accept("not a green completed run")
        ruling = self.known_red_ruling([self.FLAKY, self.FLAKY_TOO])
        self.accepted("task-accept", *self.accept_args("--known-red", ruling))
        self.assertEqual(self.plan_ref(), self.head)
        run = f"https://github.com/{self.REPOSITORY}/actions/runs/9"
        self.assertIn(f"proof {run}; claims left: none (known red per {ruling})",
                      self.tasks.read_text(encoding="utf-8"))
        merged = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"known red: proof {run} failed only 2 test id(s) the Lead's RULING {ruling} accepts: "
                      f"{self.FLAKY_TOO}, {self.FLAKY}\n", merged)
        self.assertIn(f"claims left: none (known red per {ruling}), branch retained at {self.head}", merged)

    def test_accept_refuses_a_known_red_run_with_any_failure_the_ruling_does_not_name(self):
        self.accept_setup()
        ruling = self.known_red_ruling([self.FLAKY])
        self.red_jobs(("unit shard 1 / 2 (ubuntu-latest)", self.pytest_log(self.FLAKY, self.REGRESSION)))
        self.refused_accept(f"fails 1 test id(s) the known-red RULING does not name: {self.REGRESSION}",
                            "--known-red", ruling)
        # A failing job whose log shows no test id (infra) is never covered, even beside named ids.
        self.red_jobs(("unit shard 1 / 2 (ubuntu-latest)", self.pytest_log(self.FLAKY)),
                      ("darwin native", "2026-12-13T17:27:35Z ##[error]The runner has received a shutdown signal.\n"))
        self.refused_accept("darwin native: no test ids (failure)", "--known-red", ruling)
        # A log cut off before pytest's final line may hide failures.
        self.red_jobs(("unit shard 1 / 2 (ubuntu-latest)", self.pytest_log(self.FLAKY).rsplit("\n", 2)[0] + "\n"))
        self.refused_accept("log cut off", "--known-red", ruling)

    def test_accept_refuses_a_known_red_ruling_off_the_exact_head_or_not_from_the_lead(self):
        self.accept_setup()
        self.red_jobs(("unit shard 1 / 2 (ubuntu-latest)", self.pytest_log(self.FLAKY)))
        # The ruling names another head, or does not say known red.
        self.refused_accept("must say `known red`, name the head", "--known-red",
                            self.known_red_ruling([self.FLAKY], head=self.base))
        self.refused_accept("must say `known red`, name the head", "--known-red",
                            self.known_red_ruling([self.FLAKY], says="accepted"))
        # The orchestrator's or a manager's ruling is not the Lead's: the red run still refuses.
        for sender, role in ((self.ORCHESTRATOR, "orchestrator"), (self.MANAGER, "manager")):
            self.refused_accept("not a green completed run", "--known-red",
                                self.known_red_ruling([self.FLAKY], sender=sender, role=role))
            self.refused_accept("must be a RULING from the recorded Release Lead", "--known-red",
                                self.known_red_ruling([self.FLAKY], sender=sender, role=role))
        # A run on another commit than the head refuses, ruling or not.
        ruling = self.known_red_ruling([self.FLAKY])
        state = self.state()
        state["runs"]["9"]["head_sha"] = self.base
        self.set_state(state)
        self.refused_accept(f"ran on {self.base}", "--known-red", ruling)
        self.refused_accept("a known-red run must be on the exact head", "--known-red", ruling)

    def test_known_red_ids_are_read_backticked_or_bare(self):
        import otto_dev

        self.assertEqual(otto_dev._dev_known_red_ids(
            f"known red: `{self.FLAKY}` and {self.FLAKY_TOO}, plus (tests/x.py::test_y). Not `scripts/x.py`."),
            {self.FLAKY, self.FLAKY_TOO, "tests/x.py::test_y"})

    def test_accept_reads_a_ready_proof_whose_tests_and_claims_left_follow_on_later_lines(self):
        # The close-task page asks for the fields, not one line: a worker that writes the run and
        # "Claims left:" as their own paragraphs has still named them.
        self.accept_setup("Windows not run", ready_body=(
            "READY-PROOF {repo} {branch} {head} — D-1. Exact task head verified.\n\n"
            "Proof: {tests}, terminal SUCCESS.\n\n"
            "Claims left: {claims}\n\nSigned: worker"))
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", "- **Accepted claims left:** `Windows not run`.\n\n## Standing rulings", 1),
            encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn("claims left: Windows not run", self.tasks.read_text(encoding="utf-8"))
        self.assertNotIn("Signed: worker", self.tasks.read_text(encoding="utf-8"))

    def test_accept_reads_claims_left_that_start_on_the_next_line(self):
        # Plan 126 TS-1 (#3149 7486506967): "claims left:" alone on its line, the claims below it.
        self.accept_setup("Windows not run", ready_body=(
            "READY-PROOF {repo} {branch} {head}\n\n"
            "Tests run: {tests}, terminal SUCCESS.\n\n"
            "claims left:\n{claims}\n\nSigned: worker"))
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", "- **Accepted claims left:** `Windows not run`.\n\n## Standing rulings", 1),
            encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn("claims left: Windows not run", self.tasks.read_text(encoding="utf-8"))

    def test_accept_reads_a_ready_proof_that_names_its_card_first_and_ends_the_sha_sentence(self):
        # Plan 126 TS-12 (#3149 7504850227): `READY-PROOF TS-12 <repo> <branch> <sha>. Contains …`,
        # its claims left followed by the chat's `acted on:` and `cursor:` lines.
        self.accept_setup("Windows not run", ready_body=(
            "READY-PROOF D-1 {repo} {branch} {head}. Contains the plan head; {tests}, terminal SUCCESS.\n"
            "claims left: {claims}\nacted on: RULING 7504618137\ncursor: 7504762541"))
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", "- **Accepted claims left:** `Windows not run`.\n\n## Standing rulings", 1),
            encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn("claims left: Windows not run", text)
        self.assertNotIn("acted on", text)

    def test_accept_reads_an_attempt_qualifier_and_uses_the_completed_run_not_stale_prose(self):
        # Plan 125 EA-2a (#3168 7570340183): "(second try)" must not hide the fields. The
        # comment said in progress before the run finished; the API's completed green run is authoritative.
        self.accept_setup("Windows not run", ready_body=(
            "READY-PROOF D-1 (second try) {repo} {branch} {head}; direct child. Cause: fixture background.\n"
            "Exact new tip {tests} in progress.\nclaims left: {claims}\n\n"
            "No green claim yet, no merge/PR.\n\nSigned: worker"))
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", "- **Accepted claims left:** `Windows not run`.\n\n## Standing rulings", 1),
            encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn("claims left: Windows not run", self.tasks.read_text(encoding="utf-8"))

    def test_accept_reads_claims_left_on_their_line_and_not_the_line_under_it(self):
        # TS-12 (#3149 7505312617): `claims left: screenshot` then an explanation on the next line.
        self.accept_setup("Windows not run", ready_body=(
            "READY-PROOF D-1 {repo} {branch} {head} {tests}\n"
            "claims left: {claims}\nWindows is owned by another card."))
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", "- **Accepted claims left:** `Windows not run`.\n\n## Standing rulings", 1),
            encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn("claims left: Windows not run", text)
        self.assertNotIn("owned by another card", text)

    def test_accept_refuses_a_ready_proof_that_names_another_card_first(self):
        # Plan 38 38-10 (#2693 7505622848) names its card before the short repository name.
        self.accept_setup(ready_body="READY-PROOF D-2 astrid-dev {branch} {head} {tests} claims left: {claims}")
        self.refused_accept("READY-PROOF names card D-2, not D-1")

    def test_accept_takes_an_exact_proof_with_another_run_label_or_the_branch_in_another_case(self):
        # The proof is a comment on the plan's own board, so a hand-typed `run:` label and a
        # lower-cased card id in the branch name are form, not substance (Plan 94's 94-L2).
        self.accept_setup()
        lower = f"task/{self.plan}/d-1"
        self.git("update-ref", f"refs/remotes/origin/{lower}", self.head)
        state = self.state()
        proof = state["comments"][str(self.board)][-1]
        header, body = proof["body"].split("\n\n", 1)
        proof["body"] = re.sub(r"(?m)^run: .*$", "run: another-label", header) + "\n\n" + body.replace(
            f"task/{self.plan}/D-1", lower, 1)
        self.set_state(state)
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_a_claims_left_phrase_the_lane_brief_lists(self):
        self.accept_setup("Windows not run")
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", "- **Accepted claims left:** `Windows not run`.\n\n## Standing rulings", 1),
            encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())

    def test_accept_refuses_while_a_review_stop_is_open(self):
        self.accept_setup()
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn("rounds used: 0 of 1", text)
        self.tasks.write_text(text.replace(
            "rounds used: 0 of 1", f"rounds used: 1 of 1; reviewer: {self.REVIEWER}; "
            f"repository: {self.REPOSITORY}; reviewed: {self.base}...{self.head}"), encoding="utf-8")
        self.refused_accept("review stop R is open")

    def test_accept_completes_a_pushed_but_not_closed_card_on_rerun(self):
        self.accept_setup()
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", self.head)
        self.accepted("task-accept", *self.accept_args())
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn(f"[x] merged {self.head};", self.tasks.read_text(encoding="utf-8"))

    def test_accept_refuses_a_released_holder_that_progress_still_names(self):
        self.accept_setup()
        claimed = self.tasks.read_text(encoding="utf-8")
        released = self.invoke("task-release", self.plan, "D-1", "--session", self.DISPATCHER,
                               "--expected-holder", self.WORKER, "--reason", "dead chat")
        self.assertTrue(released.ok, released.render())
        # A fresh checkout from before the release's progress PR merged still names the holder.
        self.tasks.write_text(claimed, encoding="utf-8")
        self.refused_accept(f"{self.WORKER} was released on the plan board")
        self.assertNotIn(f"[x] merged {self.head}", self.tasks.read_text(encoding="utf-8"))

    def test_accept_rerun_posts_a_merged_reply_that_failed_after_the_record(self):
        from otto.boards import parse_message

        self.accept_setup()
        self.accepted("task-accept", *self.accept_args())
        state = self.state()
        comments = state["comments"][str(self.board)]
        merged = comments.pop()
        self.assertIn(f"MERGED D-1 {self.head}", merged["body"])
        self.set_state(state)
        # The rerun posts the same MERGED again, replying to the RESERVATION; a second rerun is a
        # no-op (accepted() checks it).
        self.accepted("task-accept", *self.accept_args())
        extra = self.workspace.config.board_type_extensions
        comments = self.state()["comments"][str(self.board)]
        reservation = next(parse_message(c["body"], extra_types=extra) for c in comments
                           if "RESERVATION D-1" in c["body"])
        reposted = comments[-1]
        self.assertEqual(reposted["body"], merged["body"])
        self.assertEqual(parse_message(reposted["body"], extra_types=extra).reply_to, reservation.message_id)
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_with_a_ruling_keeps_long_claims_left_out_of_the_progress_cell(self):
        # 94-L2: a ruling approved claims left of several hundred characters, and accept refused
        # because the Progress cell would pass 600. The cell and MERGED post point at the READY-PROOF.
        claims = "native Windows power-loss and physical install " * 12
        self.accept_setup(claims.strip())
        approved = self.ruling()
        self.accepted("task-accept", *self.accept_args("--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)
        row = next(line for line in self.tasks.read_text(encoding="utf-8").splitlines() if line.startswith("| D-1"))
        self.assertIn(f"claims left: as listed in the READY-PROOF (approved by {approved})", row)
        merged = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"claims left: as listed in the READY-PROOF (approved by {approved})", merged)
        self.assertIn(f"READY-PROOF {self.ready}", merged)

    def test_accept_closes_a_two_repository_card_with_one_ready_proof_per_repository(self):
        # Plan 116's CS-12, CS-14 and CS-16 change astrid-agent and VibeComfy. Accept took one
        # repository, so the second READY-PROOF met an already closed card. A card depending on
        # it is then claimable.
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        agent, agent_branch = "banodoco/astrid-agent", f"{self.plan_branch}-agent"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            f"| {self.REPOSITORY}: {self.plan_branch} |",
            f"| {self.REPOSITORY}: {self.plan_branch}; {agent}: {agent_branch} |"), encoding="utf-8")
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}", self.base)
        state = self.state()
        self.actions_job(state, "10", self.head)
        self.set_state(state)

        def proof(identity):
            self.message("READY-PROOF", self.WORKER, "worker",
                         f"READY-PROOF {agent} task/{self.plan}/D-1 {self.head} "
                         "python3 -m unittest test_demo: 1 passed; run 10 claims left: none", identity)
            self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                          "--card", "D-1", "--as", "worker", "--session", self.WORKER)
            return self.state()["comments"][str(self.board)][-1]["html_url"]

        other = proof("ready-accept-D-1-agent")
        self.refused_accept("one READY-PROOF per repository", "--also-ready-proof", self.ready)
        self.accepted("task-accept", *self.accept_args("--also-ready-proof", other))
        self.assertEqual(self.plan_ref(), self.head)
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{agent_branch}"), self.head)
        comment = other.rsplit("-", 1)[1]
        also = f"also {agent}@{self.head} READY-PROOF #{comment} run 10; "
        expected = also + "claims left: none"
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn(expected, text)
        merged = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(expected, merged)
        claim = (self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-two")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

        # CS-4 (#2822 7535915412): the malformed writer put the issue-comment URL where the
        # dependency reader requires #id; a non-reference run is malformed too.
        malformed = f"also {agent}@{self.head} READY-PROOF {other} run not-a-run; "
        self.tasks.write_text(text.replace(also, malformed, 1), encoding="utf-8")
        state = self.state()
        comments = state["comments"][str(self.board)]
        comments[-1]["body"] = comments[-1]["body"].replace(also, malformed, 1)
        self.set_state(state)
        self.refused("record each other repository", "task-claim", *claim)
        # Normalizing only Progress is insufficient: the MERGED closed line is dependency evidence
        # too. Rerunning accept rewrites that line from the corrected row through the marker upsert.
        self.tasks.write_text(text, encoding="utf-8")
        self.refused("MERGED closed line does not match the recorded dependency evidence",
                     "task-claim", *claim)
        self.accepted("task-accept", *self.accept_args("--also-ready-proof", other))
        self.assertIn(expected, self.state()["comments"][str(self.board)][-1]["body"])
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

    def test_accept_shares_exact_primary_run_for_secondary_repository(self):
        """CS-8 (#3900 7621903820): a metadata-only secondary change is exercised by the primary
        repository's green run. The ruling binds both proofs, and dependency reads preserve that binding."""
        agent, agent_branch, other, run, other_head = self.shared_run_setup()
        approved = self.shared_run_ruling(agent, other, other_head)
        self.accepted("task-accept", *self.accept_args(
            "--also-ready-proof", other, "--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{agent_branch}"), other_head)
        comment = other.rsplit("-", 1)[1]
        also = f"also {agent}@{other_head} READY-PROOF #{comment} run {run}; "
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn(also, text)
        merged = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(also, merged)
        claim = (self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-two")
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

        # A previously accepted dependency cannot lend a now-red run or a withdrawn approval.
        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.set_state(state)
        self.refused("not the recorded canonical shared run", "task-claim", *claim)
        state["runs"]["9"]["conclusion"] = "success"
        ruling = next(item for item in state["comments"][str(self.board)] if item["html_url"] == approved)
        original = ruling["body"]
        ruling["body"] = original.replace(other_head, self.head)
        self.set_state(state)
        self.refused("not the recorded canonical shared run", "task-claim", *claim)
        ruling["body"] = original
        self.set_state(state)

        # A different URL is not the shared primary evidence, even when both records are changed together.
        stale = run.removesuffix("/9") + "/10"
        altered = also.replace(run, stale)
        self.tasks.write_text(text.replace(also, altered), encoding="utf-8")
        state = self.state()
        comments = state["comments"][str(self.board)]
        comments[-1]["body"] = comments[-1]["body"].replace(also, altered)
        self.set_state(state)
        self.refused("not the recorded canonical shared run", "task-claim", *claim)

    def test_shared_run_dependency_judges_the_ruling_by_the_orchestrator_recorded_when_posted(self):
        """CS-8 (#2696 7673579447): H3's orchestrator session rotated after its shared-run RULING.
        The dependency still stands on that ruling; a ruling no recorded orchestrator posted does not."""
        agent, _, other, _, other_head = self.shared_run_setup()
        approved = self.shared_run_ruling(agent, other, other_head)
        self.accepted("task-accept", *self.accept_args("--also-ready-proof", other, "--approved", approved))
        claim = (self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-two")

        # The lane rotates its orchestrator after the ruling: today's line no longer names its author.
        self.set_orchestrator("mailbox `h3-orchestrator`: session `session_011Rotated`")
        self.record_brief(self.BRIEF_AFTER)
        result = self.invoke("task-claim", *claim, dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

        # A ruling from a session no brief ever recorded is still refused.
        state = self.state()
        ruling = next(item for item in state["comments"][str(self.board)] if item["html_url"] == approved)
        original = ruling["body"]
        ruling["body"] = original.replace(f"from_session: {self.ORCHESTRATOR}",
                                          "from_session: session_011NeverRecorded")
        self.assertNotEqual(ruling["body"], original)
        self.set_state(state)
        self.refused("not the recorded canonical shared run", "task-claim", *claim)
        self.assertIn("session_011NeverRecorded, not a recorded orchestrator when it was posted",
                      repr(self.cause(claim)))

    def test_shared_run_dependency_refuses_a_ruling_from_an_orchestrator_recorded_only_later(self):
        agent, _, other, _, other_head = self.shared_run_setup()
        self.record_brief(self.BRIEF_BEFORE)
        # Today's line names the later session, so accept takes its ruling; main recorded it only
        # after the ruling was posted, so the dependency read refuses it.
        self.set_orchestrator(f"mailbox `{self.ORCHESTRATOR}`: session `session_011Later`")
        approved = self.shared_run_ruling(agent, other, other_head, sender="session_011Later", record=False)
        self.accepted("task-accept", *self.accept_args("--also-ready-proof", other, "--approved", approved))
        self.record_brief(self.BRIEF_AFTER)
        claim = (self.plan, "D-2", "--session", self.DISPATCHER, "--holder", "worker-two")
        self.refused("not the recorded canonical shared run", "task-claim", *claim)
        self.assertIn("session_011Later, not a recorded orchestrator when it was posted",
                      repr(self.cause(claim)))

    def cause(self, claim):
        """The inner refusal behind the dependency's shared-run refusal, read without a claim."""
        import otto_dev
        from types import SimpleNamespace as Args

        ctx = otto_dev._dev_context(self.workspace, Args(plan=claim[0], to=None))
        row = otto_dev._dev_task_row(ctx, "D-1")
        board = otto_dev._dev_board(ctx)
        run = otto_dev._dev_dependency_message(board.get("body") or "", "STATUS").run
        with self.assertRaises(ValueError) as caught:
            otto_dev._dev_dependency_merge(ctx, row, board, run)
        return caught.exception.__cause__

    def test_accept_shared_run_refuses_unbound_or_forward_evidence(self):
        agent, agent_branch, other, run, other_head = self.shared_run_setup()
        extra = ("--also-ready-proof", other)
        self.refused_accept("the run belongs to", *extra)

        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF {agent} task/{self.plan}/D-1 {other_head} "
                     "metadata only claims left: none", "ready-accept-D-1-no-run")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        missing = self.state()["comments"][str(self.board)][-1]["html_url"]
        self.refused_accept("names no Actions run", "--also-ready-proof", missing)

        approved = self.shared_run_ruling(agent, other, other_head)
        state = self.state()
        self.actions_job(state, "10", self.head)
        comments = state["comments"][str(self.board)]
        secondary = next(item for item in comments if item["html_url"] == other)
        original = secondary["body"]
        secondary["body"] = original.replace(run, run.removesuffix("/9") + "/10")
        self.set_state(state)
        self.refused_accept("the run belongs to", *extra, "--approved", approved)
        state = self.state()
        secondary = next(item for item in state["comments"][str(self.board)] if item["html_url"] == other)
        secondary["body"] = original
        self.set_state(state)

        other_id = other.rsplit("-", 1)[1]
        incomplete = self.shared_run_ruling(agent, other, other_head, omit=other_id)
        self.refused_accept("the run belongs to", *extra, "--approved", incomplete)
        wrong_sha = self.shared_run_ruling(agent, other, self.base)
        self.refused_accept("the run belongs to", *extra, "--approved", wrong_sha)
        wrong_run = self.shared_run_ruling(agent, other, other_head, omit=run)
        self.refused_accept("the run belongs to", *extra, "--approved", wrong_run)
        unauthorized = self.shared_run_ruling(agent, other, other_head, sender=self.MANAGER)
        self.refused_accept("not a recorded orchestrator", *extra, "--approved", unauthorized)

        state = self.state()
        state["runs"]["9"]["conclusion"] = "failure"
        self.set_state(state)
        self.refused_accept("not a green completed run", *extra, "--approved", approved)
        state = self.state()
        state["runs"]["9"].update(conclusion="success", head_sha=self.base)
        self.set_state(state)
        self.refused_accept("ran on", *extra, "--approved", approved)
        state = self.state()
        state["runs"]["9"]["head_sha"] = self.head
        self.set_state(state)
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}-task", self.base)
        self.refused_accept("is not the tip", *extra, "--approved", approved)
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}-task", other_head)

        moved = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"), "-p", other_head,
                         "-m", "another card in the secondary repository")
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}", moved)
        merge = self.forward_merge(moved, other_head)
        state = self.state()
        self.actions_job(state, "12", merge)
        self.set_state(state)
        forward = (*extra, "--also-forward", f"{agent}={merge}@12", "--approved", approved)
        self.refused_accept("the run belongs to", *forward)
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{agent_branch}"), moved)

    def test_accept_closes_a_three_repository_card_within_the_progress_limit(self):
        # H3 RS1.9: full-size board, comment and run ids, an approval and the existing holder's
        # RESERVATION all remain linked while each secondary run uses the compact RS1.7 form.
        from otto.boards import parse_message

        state = self.state()
        state["next_issue"] = 3162
        state["next_comment"] = 7520624757
        self.set_state(state)
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        primary_run, agent_run, app_run = "48135214469", "48135214470", "48135214471"
        state = self.state()
        state["runs"][primary_run] = state["runs"].pop("9")
        state["runs"][primary_run]["id"] = int(primary_run)
        ready_id = int(self.ready.rsplit("-", 1)[1])
        ready = next(c for c in state["comments"][str(self.board)] if c["id"] == ready_id)
        ready["body"] = ready["body"].replace("run 9", f"run {primary_run}")
        self.actions_job(state, agent_run, self.head)
        self.actions_job(state, app_run, self.head)
        self.set_state(state)

        agent, app = "banodoco/astrid-agent", "banodoco/astrid-app"
        agent_branch, app_branch = f"{self.plan_branch}-agent", f"{self.plan_branch}-app"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            f"| {self.REPOSITORY}: {self.plan_branch} |",
            f"| {self.REPOSITORY}: {self.plan_branch}; {agent}: {agent_branch}; {app}: {app_branch} |"),
            encoding="utf-8")
        for branch in (agent_branch, app_branch):
            self.git("update-ref", f"refs/remotes/origin/{branch}", self.base)

        def proof(repository, run_id, identity):
            self.message("READY-PROOF", self.WORKER, "worker",
                         f"READY-PROOF {repository} task/{self.plan}/D-1 {self.head} "
                         f"python3 -m unittest test_demo: 1 passed; run {run_id} claims left: none", identity)
            self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                          "--card", "D-1", "--as", "worker", "--session", self.WORKER)
            return self.state()["comments"][str(self.board)][-1]["html_url"]

        other = proof(agent, agent_run, "ready-accept-D-1-agent")
        third = proof(app, app_run, "ready-accept-D-1-app")
        extra = self.workspace.config.board_type_extensions
        reservation_comment = next(c for c in self.state()["comments"][str(self.board)]
                                   if f"RESERVATION D-1 holder: {self.WORKER}" in c["body"])
        reservation = parse_message(reservation_comment["body"], extra_types=extra)
        self.assertIn(f"[ ] holder: {self.WORKER}", self.tasks.read_text(encoding="utf-8"))
        approved = self.ruling()
        self.accepted("task-accept", *self.accept_args(
            "--also-ready-proof", other, "--also-ready-proof", third, "--approved", approved))

        primary = (f"[x] merged {self.head}; READY-PROOF {self.ready}; "
                   f"proof https://github.com/{self.REPOSITORY}/actions/runs/{primary_run}; ")
        also = "".join(
            f"also {repository}@{self.head} READY-PROOF #{link.rsplit('-', 1)[1]} run {run_id}; "
            for repository, link, run_id in ((agent, other, agent_run), (app, third, app_run)))
        expected = f"{primary}{also}claims left: none (approved by {approved})"
        row = next(line for line in self.tasks.read_text(encoding="utf-8").splitlines()
                   if line.startswith("| D-1"))
        progress = row.rsplit("|", 2)[1].strip()
        self.assertEqual(progress, expected)
        self.assertLessEqual(len(progress), 600, progress)
        for branch in (self.plan_branch, agent_branch, app_branch):
            self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{branch}"), self.head)

        merged = parse_message(self.state()["comments"][str(self.board)][-1]["body"], extra_types=extra)
        self.assertEqual(merged.reply_to, reservation.message_id)
        self.assertIn(f"closed: accepted by fast-forward, proof "
                      f"https://github.com/{self.REPOSITORY}/actions/runs/{primary_run} "
                      f"(READY-PROOF {self.ready}), {also}claims left: none (approved by {approved}), "
                      f"branch retained at {self.head}", merged.body)
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.DISPATCHER,
                             "--holder", "worker-two", dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

    def test_accept_still_refuses_progress_that_cannot_fit_after_compact_encoding(self):
        self.accept_setup("Windows not run")
        marker = f"Release 18 ({'x' * 560}) — [ ] not started"
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace(f"[ ] holder: {self.WORKER}",
                                           f"{marker}; holder: {self.WORKER}", 1), encoding="utf-8")
        self.refused_accept("Progress would exceed its 600-character cell limit",
                            "--approved", self.ruling())

    def test_accept_lands_each_repository_of_a_two_repository_card_on_its_own_forward_merge(self):
        # H3 RS1.7 (TOOL-FAULT #2696 7527975335): both plan branches moved after the proof, and
        # --forward-merge checks only the primary repository, so the App half could not land.
        # TS-15 (#2090 7540182163): the secondary record must use forward run 12, not worker run 10.
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        agent, agent_branch = "banodoco/astrid-agent", f"{self.plan_branch}-agent"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            f"| {self.REPOSITORY}: {self.plan_branch} |",
            f"| {self.REPOSITORY}: {self.plan_branch}; {agent}: {agent_branch} |"), encoding="utf-8")
        moved = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"), "-p", self.base,
                         "-m", "another card in the other repository")
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}", moved)
        merge = self.forward_merge(moved, self.head)
        state = self.state()
        self.actions_job(state, "10", self.head)
        self.actions_job(state, "12", merge)
        self.set_state(state)
        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF {agent} task/{self.plan}/D-1 {self.head} "
                     "python3 -m unittest test_demo: 1 passed; run 10 claims left: none", "ready-accept-D-1-agent")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        other = self.state()["comments"][str(self.board)][-1]["html_url"]
        self.refused_accept("does not contain", "--also-ready-proof", other)
        self.refused_accept("is not `<owner/repo>=", "--also-ready-proof", other, "--also-forward", "nonsense")
        self.refused_accept("has no --also-ready-proof", "--also-forward", f"{agent}={merge}@12")
        self.accepted("task-accept", *self.accept_args("--also-ready-proof", other,
                                                       "--also-forward", f"{agent}={merge}@12"))
        self.assertEqual(self.plan_ref(), self.head)
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{agent_branch}"), merge)
        comment = other.rsplit("-", 1)[1]
        expected = f"also {agent}@{merge} READY-PROOF #{comment} run 12; claims left: none"
        stale = f"also {agent}@{merge} READY-PROOF #{comment} run 10;"
        text = self.tasks.read_text(encoding="utf-8")
        self.assertIn(expected, text)
        self.assertNotIn(stale, text)
        merged = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(expected, merged)
        self.assertNotIn(stale, merged)
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.DISPATCHER,
                             "--holder", "worker-two", dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

    def test_accept_applies_primary_ruling_to_the_named_red_secondary_proof(self):
        """RS1.8 (#3900 7621762136) had no --also-forward. The ruling replied to the primary."""
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup(claims="requires approval")
        agent, agent_branch = "banodoco/astrid-app", f"{self.plan_branch}-app"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            f"| {self.REPOSITORY}: {self.plan_branch} |",
            f"| {self.REPOSITORY}: {self.plan_branch}; {agent}: {agent_branch} |"), encoding="utf-8")
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}", self.base)
        state = self.state()
        self.actions_job(state, "48554796219", self.head, conclusion="failure")
        self.set_state(state)
        run = f"https://github.com/{agent}/actions/runs/48554796219"
        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF {agent} task/{self.plan}/D-1 {self.head} "
                     f"focused run {run} claims left: none", "ready-accept-D-1-app")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        other = self.state()["comments"][str(self.board)][-1]["html_url"]
        extra = ("--also-ready-proof", other)
        self.refused_accept("not a green completed run", *extra)
        unrelated = self.ruling(body="RULING D-1 accept: run 9 has 0 new failures by id against base run 7")
        self.refused_accept("not a green completed run", *extra, "--approved", unrelated)
        approved = self.ruling(body=f"RULING D-1 accept: {run} against base run "
                                    f"https://github.com/{agent}/actions/runs/48165169150: 0 new failures by id")
        self.accepted("task-accept", *self.accept_args(*extra, "--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{agent_branch}"), self.head)

    def test_accept_takes_a_red_secondary_forward_merge_run_ruled_with_no_new_failures_by_id(self):
        """H3 RS1.8 (#3900 7621762136): a secondary forward run inherits the primary path's approved
        base-red comparison, while the same red run without that ruling remains refused."""
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        agent, agent_branch = "banodoco/astrid-app", f"{self.plan_branch}-app"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            f"| {self.REPOSITORY}: {self.plan_branch} |",
            f"| {self.REPOSITORY}: {self.plan_branch}; {agent}: {agent_branch} |"), encoding="utf-8")
        moved = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"), "-p", self.base,
                         "-m", "another card in the App repository")
        self.git("update-ref", f"refs/remotes/origin/{agent_branch}", moved)
        merge = self.forward_merge(moved, self.head)
        forward_run, base_run = "48554796219", "48165169150"
        state = self.state()
        self.actions_job(state, "10", self.head)
        self.actions_job(state, forward_run, merge, conclusion="failure")
        self.set_state(state)
        self.message("READY-PROOF", self.WORKER, "worker",
                     f"READY-PROOF {agent} task/{self.plan}/D-1 {self.head} "
                     "python3 -m unittest test_demo: 1 passed; run 10 claims left: none", "ready-accept-D-1-app")
        self.accepted("submit", "ready-proof", self.document, "--plan", self.plan,
                      "--card", "D-1", "--as", "worker", "--session", self.WORKER)
        other = self.state()["comments"][str(self.board)][-1]["html_url"]
        forward = ("--also-ready-proof", other, "--also-forward", f"{agent}={merge}@{forward_run}")
        self.refused_accept(f"forward-merge run {forward_run} is completed/failure", *forward)
        approved = self.ruling(
            ready=other,
            body=f"RULING D-1 accept: forward run {forward_run} has 0 new failures by id against base run {base_run}")
        self.accepted("task-accept", *self.accept_args(*forward, "--approved", approved))
        self.assertEqual(self.plan_ref(), self.head)
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{agent_branch}"), merge)

    def test_a_card_closed_by_accept_frees_the_card_that_depends_on_it(self):
        # Dependents read the MERGED post that task close writes; accept writes its own
        # closed line, so D-2 met "MERGED closed line does not match" after D-1 was accepted.
        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        self.accepted("task-accept", *self.accept_args())
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.DISPATCHER,
                             "--holder", "worker-two", dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())

    def test_task_ready_settles_an_accepted_card_closed_before_its_tick_reaches_main(self):
        # Plan 38's 38-09: task accept closed it on board #2693, its tick never reached main, and
        # `task ready 38` still showed it HELD and its dependents WAITING on it.
        from otto_dev import _dev_task_ready_lines

        original = self.define
        self.define = lambda **_: original(two_tasks=True)
        self.accept_setup()
        args = SimpleNamespace(plan=self.plan)
        self.assertEqual(_dev_task_ready_lines(self.workspace, args),
                         [f"HELD D-1 by {self.WORKER}", "WAITING D-2 on D-1",
                          "0 ready, 1 held, 1 waiting, 0 to check"])
        main = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-accept", *self.accept_args())
        merged = self.state()["comments"][str(self.board)][-1]
        self.assertIn(f"<!-- otto:plan:{self.plan}:task:D-1:merge:{self.head} -->", merged["body"])
        # The progress PR never lands: main's row is still the claim's `[ ] holder:`.
        self.tasks.write_text(main, encoding="utf-8")
        before = self.snapshot()
        self.assertEqual(_dev_task_ready_lines(self.workspace, args),
                         ["READY D-2", "1 ready, 0 held, 0 waiting, 0 to check"])
        self.assertEqual(self.snapshot(), before)
        # Claim agrees: D-2 is free, and the closed card is not offered again.
        result = self.invoke("task-claim", self.plan, "D-2", "--session", self.DISPATCHER,
                             "--holder", "worker-two", dry_run=True)
        self.assertEqual(result.status, "dry-run", result.render())
        self.tasks.write_text(main.replace(f"[ ] holder: {self.WORKER}", "[ ]"), encoding="utf-8")
        self.refused("closed on the plan board", "task-claim", self.plan, "D-1",
                     "--session", self.DISPATCHER, "--holder", "worker-two")

    def test_accept_says_when_this_session_cannot_push_the_plan_branch(self):
        # H3 TOOL-FAULT #3149 7483664491: the ref update failed with only "gh api PATCH ... failed (exit 1)".
        self.accept_setup()
        state = self.state()
        state["no_push"] = [self.REPOSITORY]
        self.set_state(state)
        with self.github_git(refuse="push: denied"):
            result = self.invoke("task-accept", *self.accept_args())
        self.assertEqual(result.status, "failed", result.render())
        self.assertIn("git push also failed: push -q: push: denied", result.render())
        self.assertIn(f"cannot push to {self.REPOSITORY}", result.render())
        self.assertIn("dispatcher", result.render())
        self.assertNotEqual(self.plan_ref(), self.head)

    def test_accept_pushes_the_fast_forward_when_the_rest_ref_write_is_refused(self):
        # h3-orchestrator, #3149 TOOL-FAULT 7 Dec 2026: the cloud proxy refused the REST ref PATCH
        # while `git push` worked, so CS-12 and TS-3 could not be accepted.
        self.accept_setup()
        state = self.state()
        state["no_push"] = [self.REPOSITORY]
        self.set_state(state)
        with self.github_git() as pushed:
            self.accepted("task-accept", *self.accept_args())
        self.assertEqual(pushed, [(f"https://github.com/{self.REPOSITORY}",
                                   f"{self.head}:refs/heads/{self.plan_branch}")])
        self.assertEqual(self.plan_ref(), self.head)

    def test_accept_takes_a_ruling_that_replies_by_the_proof_comment_id(self):
        from otto.boards import BoardMessage, format_message

        self.accept_setup("Windows not run")
        comment_id = self.ready.rsplit("-", 1)[1]
        proof = self.board_message(int(comment_id))
        ruling = self.append_receipt(format_message(BoardMessage(
            run=proof.run, message_id="ruling-by-comment-id", from_role="orchestrator", to_role="dispatcher",
            message_type="RULING", reply_to=comment_id, body="RULING D-1 accept",
            from_session=self.ORCHESTRATOR, to_session=self.DISPATCHER),
            extra_types=self.workspace.config.board_type_extensions))
        self.accepted("task-accept", *self.accept_args("--approved", ruling))
        self.assertEqual(self.plan_ref(), self.head)

    def test_close_posts_its_merged_reply_to_the_reservation(self):
        from otto.boards import parse_message

        head, merge, ready = self.closable()
        receipt = self.append_receipt(f"PROOF {merge}: 1 passed")
        self.accepted("task-close", self.plan, "D-1", "--merge", merge, "--run", receipt,
                      "--ready-proof", ready)
        comments = self.state()["comments"][str(self.board)]
        extra = self.workspace.config.board_type_extensions
        reservation = next(parse_message(c["body"], extra_types=extra) for c in comments
                           if "RESERVATION D-1" in c["body"])
        self.assertEqual(parse_message(comments[-1]["body"], extra_types=extra).reply_to,
                         reservation.message_id)

    def test_lane_without_a_dispatcher_line_keeps_the_manager_guards(self):
        self.define(two_tasks=True)
        self.lane(dispatcher=False)
        manager = f"dp-p{int(self.plan)}-manager"
        brief = self.releases / "17" / "briefs" / "dp.md"
        brief.write_text(brief.read_text(encoding="utf-8").replace(
            "## Standing rulings", f"- **Manager:** Plan {int(self.plan)} `{manager}`.\n\n"
            "## Standing rulings", 1), encoding="utf-8")
        self.refused("needs --manager", "plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR, "--manager", manager)
        self.board = self.state()["issues"][0]["number"]
        self.refused_role("not recorded for role manager", "task-claim", self.plan, "D-1",
                     "--session", self.ORCHESTRATOR, "--holder", self.WORKER)
        self.refused_role("not recorded for role manager", "task-claim", self.plan, "D-1",
                     "--session", self.DISPATCHER, "--holder", self.WORKER)
        self.accepted("task-claim", self.plan, "D-1", "--session", manager, "--holder", self.WORKER)

    def test_a_dispatcher_named_session_on_a_manager_line_is_not_a_manager(self):
        from otto_dev import _dev_named_identities

        line = "- **Manager:** Plan 66 `h3-deployer-manager`, `h3-p66-manager`"
        self.assertEqual(_dev_named_identities(line, "manager"), {"h3-p66-manager"})
        self.assertEqual(_dev_named_identities(line, "dispatcher"), {"h3-deployer-manager"})
        # The old role spelling still resolves to the same session.
        self.assertEqual(_dev_named_identities(line, "deployer"), {"h3-deployer-manager"})
        dispatcher_line = "- **Manager:** Plan 66 `h3-dispatcher-manager`, `h3-p66-manager`"
        self.assertEqual(_dev_named_identities(dispatcher_line, "manager"), {"h3-p66-manager"})
        self.assertEqual(_dev_named_identities(dispatcher_line, "dispatcher"), {"h3-dispatcher-manager"})

    def test_two_overlapping_claims_give_one_winner_and_cite_the_board_reservation(self):
        self.lane_plan()
        card = (self.plan, "D-1", "--session", self.DISPATCHER)
        # Both claimants start from the same checkout: the card is unclaimed in the record.
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-claim", *card, "--holder", "worker-a")
        # A fresh checkout does not yet show the first claim; the board does.
        self.tasks.write_text(before, encoding="utf-8")
        self.refused("RESERVATION by worker-a", "task-claim", *card, "--holder", "worker-b")
        # Its own holder asking again is a retry, not a second claimant.
        result = self.invoke("task-claim", *card, "--holder", "worker-a")
        self.assertTrue(result.ok, result.render())

    def test_a_release_or_merged_reply_frees_the_reservation(self):
        self.lane_plan()
        card = (self.plan, "D-1", "--session", self.DISPATCHER)
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-claim", *card, "--holder", "worker-a")
        for kind in ("RELEASE", "MERGED"):
            self.tasks.write_text(before, encoding="utf-8")
            self.refused("RESERVATION by worker-a", "task-claim", *card, "--holder", "worker-b")
            self.append_receipt(f"run: x\nfrom: dp-orchestrator\nto: all\ntype: {kind}\n\n"
                                f"{kind} D-1 reply to the reservation")
            result = self.invoke("task-claim", *card, "--holder", "worker-b")
            self.assertTrue(result.ok, result.render())
            # Re-reserve as worker-a for the next round only after releasing worker-b: a
            # different-holder duplicate cannot displace an open holder (#4013).
            self.tasks.write_text(before, encoding="utf-8")
            self.append_receipt("run: x\nfrom: dp-orchestrator\nto: all\ntype: RELEASE\n\n"
                                "RELEASE D-1 holder: worker-b")
            self.append_receipt("run: x\nfrom: dp-deployer\nto: all\ntype: STATUS\n\n"
                                "RESERVATION D-1 holder: worker-a\n"
                                f"<!-- otto:plan:{int(self.plan)}:task:D-1:holder:worker-a -->")

    def test_a_reservation_is_not_answered_by_a_release_or_merged_for_a_longer_card_id(self):
        # R1.1: `MERGED D-1.1` must not answer the RESERVATION for D-1 (Plan 70 has CC-12 and CC-12.1).
        self.lane_plan()
        card = (self.plan, "D-1", "--session", self.DISPATCHER)
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-claim", *card, "--holder", "worker-a")
        self.tasks.write_text(before, encoding="utf-8")
        for kind in ("MERGED", "RELEASE"):
            self.append_receipt(f"run: x\nfrom: dp-orchestrator\nto: all\ntype: {kind}\n\n"
                                f"{kind} D-1.1 {'a' * 40}")
            self.refused("RESERVATION by worker-a", "task-claim", *card, "--holder", "worker-b")

    def test_a_released_holder_can_claim_the_card_again(self):
        # H3 TS-M-agent (#2090 7506835181): the lane orchestrator's own claim was refused as
        # "already released". The holder's first RESERVATION marker is on the board, so the new
        # RESERVATION is keyed by the RELEASE it follows: it is posted and holds the card.
        from types import SimpleNamespace
        from otto_dev import _dev_task_ready_lines

        self.lane_plan()

        def posts(text):
            return sum(text in c["body"] for c in self.state()["comments"][str(self.board)])

        def held():
            return _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, held=True))

        card = (self.plan, "D-1", "--session", self.DISPATCHER)
        release = (*card, "--expected-holder", "h-d1-1", "--reason", "chat did not open")
        self.accepted("task-claim", *card, "--holder", "h-d1-1")
        for rounds in (1, 2):
            released = self.invoke("task-release", *release)
            self.assertTrue(released.ok, released.render())
            self.assertEqual(posts("RELEASE D-1 holder: h-d1-1\n"), rounds)
            self.assertEqual(held(), ["0 held, 0 open"])
            self.accepted("task-claim", *card, "--holder", "h-d1-1")
            self.assertEqual(posts("RESERVATION D-1 holder: h-d1-1"), rounds + 1)
            self.assertTrue(held()[0].startswith("HELD D-1 by h-d1-1 "), held())
            self.refused("RESERVATION by h-d1-1", "task-claim", *card, "--holder", "h-d1-9")
        # The lane orchestrator holding a card with no code to write, released and claimed again.
        self.assertTrue(self.invoke("task-release", *release).ok)
        mine = (self.plan, "D-1", "--session", self.ORCHESTRATOR)
        self.accepted("task-claim", *mine, "--holder", self.ORCHESTRATOR)
        released = self.invoke("task-release", *mine, "--expected-holder", self.ORCHESTRATOR, "--reason", "proof")
        self.assertTrue(released.ok, released.render())
        self.accepted("task-claim", *mine, "--holder", self.ORCHESTRATOR)
        self.assertTrue(held()[0].startswith(f"HELD D-1 by {self.ORCHESTRATOR} "), held())

    def test_two_holders_released_at_the_same_head_each_get_a_release(self):
        # R1.3: two failed starts in a row (no task branch, `head: none`) are both released.
        from types import SimpleNamespace
        from otto_dev import _dev_task_ready_lines

        self.lane_plan()
        card = (self.plan, "D-1", "--session", self.DISPATCHER)
        for holder in ("h-d1-1", "h-d1-2"):
            self.accepted("task-claim", *card, "--holder", holder)
            released = self.invoke("task-release", *card, "--expected-holder", holder, "--reason", "chat did not open")
            self.assertTrue(released.ok, released.render())
        comments = self.state()["comments"][str(self.board)]
        releases = [item["body"] for item in comments if "\ntype: RELEASE\n" in item["body"]]
        self.assertEqual(len(releases), 2, releases)
        for holder, body in zip(("h-d1-1", "h-d1-2"), releases):
            self.assertIn(f"RELEASE D-1 holder: {holder}\nreason: chat did not open\n"
                          f"branch: task/{int(self.plan)}/D-1\nhead: none\n", body)
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
        self.assertTrue(any(line.startswith("READY D-1") for line in lines), lines)
        held = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan, held=True))
        self.assertEqual(held, ["0 held, 0 open"])

    def test_release_returns_a_held_card_to_ready_with_its_head_posted(self):
        from types import SimpleNamespace
        from otto_dev import _dev_parse_message, _dev_rows, _dev_task_ready_lines

        self.lane_plan()
        card = (self.plan, "D-1")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        branch = f"task/{int(self.plan)}/D-1"
        self.git("update-ref", f"refs/remotes/origin/{branch}", head)
        release = (*card, "--session", self.DISPATCHER, "--reason", "dead chat")
        self.refused("held by", "task-release", *release, "--expected-holder", "worker-other")
        before = self.snapshot()
        dry = self.invoke("task-release", *release, "--expected-holder", self.WORKER, dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(self.snapshot(), before)
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        self.assertTrue(result.checked, result.render())
        # The task branch is kept: nothing moved it, and its head is on the board.
        self.assertEqual(self.git("rev-parse", f"refs/remotes/origin/{branch}"), head)
        rows = {row.task_id: row for row in _dev_rows(self.tasks.read_text(encoding="utf-8"))}
        self.assertEqual(rows["D-1"].progress, "[ ]")
        comments = self.state()["comments"][str(self.board)]
        reservation = next(item["body"] for item in comments
                           if f"RESERVATION D-1 holder: {self.WORKER}" in item["body"])
        posted = comments[-1]["body"]
        message = _dev_parse_message(self.workspace, posted)
        self.assertEqual(message.message_type, "RELEASE")
        self.assertEqual(message.from_session, self.DISPATCHER)
        self.assertEqual(message.reply_to, _dev_parse_message(self.workspace, reservation).message_id)
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\nreason: dead chat\n"
                      f"branch: {branch}\nhead: {head}\n", posted)
        lines = _dev_task_ready_lines(self.workspace, SimpleNamespace(plan=self.plan))
        self.assertTrue(any(line.startswith("READY D-1") for line in lines), lines)
        # A second release has nothing left to clear, and a new holder may claim the card.
        self.refused("no holder is recorded", "task-release", *release, "--expected-holder", self.WORKER)
        claim = self.invoke("task-claim", *card, "--session", self.DISPATCHER, "--holder", "worker-b")
        self.assertTrue(claim.ok, claim.render())

    def test_release_keeps_the_notes_written_after_the_holder(self):
        from otto_dev import _dev_rows

        self.lane_plan()
        card = (self.plan, "D-1")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        text = self.tasks.read_text(encoding="utf-8")
        held = f"[ ] holder: {self.WORKER}"
        self.assertIn(held, text)
        # Plan 09 09-B1: a ruling and a report recorded after the holder, naming a merged tree.
        note = "Lead ruling #2696; proof on the merged tree outstanding, no READY-PROOF yet"
        self.tasks.write_text(text.replace(held, f"{held}; {note}", 1), encoding="utf-8")
        release = (*card, "--session", self.DISPATCHER, "--reason", "chat limit warning")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        rows = {row.task_id: row for row in _dev_rows(self.tasks.read_text(encoding="utf-8"))}
        self.assertEqual(rows["D-1"].progress, f"[ ] — {note}")
        claim = self.invoke("task-claim", *card, "--session", self.DISPATCHER, "--holder", "worker-b")
        self.assertTrue(claim.ok, claim.render())

    def test_release_moves_notes_too_long_for_the_cell_onto_the_release_post(self):
        from otto_dev import _dev_rows

        self.lane_plan()
        card = (self.plan, "D-1")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        text = self.tasks.read_text(encoding="utf-8")
        held = f"[ ] holder: {self.WORKER}"
        # Plan 09 09-B1: a hand-written cell far past 600 characters.
        note = "Lead ruling #2696; " + "measured target accepted, margins unqualified; " * 20
        note = note.strip()
        self.assertGreater(len(note), 600)
        self.tasks.write_text(text.replace(held, f"{held}; {note}", 1), encoding="utf-8")
        release = (*card, "--session", self.DISPATCHER, "--reason", "chat limit warning")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        rows = {row.task_id: row for row in _dev_rows(self.tasks.read_text(encoding="utf-8"))}
        self.assertEqual(rows["D-1"].progress, "[ ] — notes before release are on the RELEASE post")
        posted = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\nreason: chat limit warning\n", posted)
        self.assertIn(f"notes: {note}\n", posted)
        claim = self.invoke("task-claim", *card, "--session", self.DISPATCHER, "--holder", "worker-b")
        self.assertTrue(claim.ok, claim.render())

    def test_claim_moves_notes_too_long_for_the_cell_onto_the_reservation_post(self):
        from otto_dev import _dev_rows

        self.lane_plan()
        card = (self.plan, "D-1")
        text = self.tasks.read_text(encoding="utf-8")
        rows = {row.task_id: row for row in _dev_rows(text)}
        # Plan 63 US-1: an open card with a hand-written note far past 600 characters.
        note = "R17 cut: ordered presses unqualified; " + "step one only, claims left carried; " * 20
        note = note.strip()
        self.assertGreater(len(note), 600)
        old = rows["D-1"].progress
        self.tasks.write_text(text.replace(f"| {old} |", f"| [ ] — {note} |", 1), encoding="utf-8")
        claim = self.invoke("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        self.assertTrue(claim.ok, claim.render())
        rows = {row.task_id: row for row in _dev_rows(self.tasks.read_text(encoding="utf-8"))}
        self.assertEqual(rows["D-1"].progress,
                         f"[ ] — notes before claim are on the RESERVATION post; holder: {self.WORKER}")
        posted = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"RESERVATION D-1 holder: {self.WORKER}\nnotes: {note}", posted)
        release = (*card, "--session", self.DISPATCHER, "--reason", "chat limit warning")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())

    def test_release_frees_a_card_held_only_by_its_board_reservation(self):
        self.lane_plan()
        card = (self.plan, "D-1")
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        # The claim's progress PR has not reached main: the record shows no holder, the board does.
        self.tasks.write_text(before, encoding="utf-8")
        release = (*card, "--session", self.DISPATCHER, "--reason", "chat died: sends gone on reopen")
        self.refused("held by " + self.WORKER + " on the plan board", "task-release", *release,
                     "--expected-holder", "worker-other")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        # Nothing in the record to clear; the RELEASE alone answers the RESERVATION.
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), before)
        posted = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\nreason: chat died", posted)
        self.refused("no holder is recorded", "task-release", *release, "--expected-holder", self.WORKER)
        claim = self.invoke("task-claim", *card, "--session", self.DISPATCHER, "--holder", "worker-b")
        self.assertTrue(claim.ok, claim.render())

    # --- A stale, unconfirmed board send (#6515) -------------------------------
    # An earlier `task release` bound the RELEASE marker in the shared store and
    # its comment never reached the board (`state='attempted'`,
    # `confirmation IS NULL`). Otto's custody layer re-raises on the retry — with
    # `operation-collision` when the reason/head changed, else `unknown` /
    # `confirmation` — so `_dev_comment` must recover while a fresh scan still
    # shows no marker, and keep refusing a confirmed row or a live marker.

    def stale_release_post(self, card, holder, reason):
        """One release whose store row is bound but whose comment never posts.

        The provider POST dies (`SendError("unknown")`) and its Dev recovery
        repost dies too, leaving the operation `attempted` with `confirmation IS
        NULL` and no marker on the board — the durable state #6515 describes. The
        store outlives the checkout that wrote it, and the retry in the incident
        died while *preparing* the effect, so it never reached the commit ledger;
        drop this attempt's ledger entry to reproduce a retry that gets that far.
        """
        import shutil
        import otto.effects
        import otto_dev
        from unittest import mock

        release = (self.plan, card, "--session", self.DISPATCHER,
                   "--expected-holder", holder, "--reason", reason)
        provider = otto.effects.github_api
        dev = otto_dev._dev_api
        seen = {"posted": False}

        def api(method, endpoint, payload=None, *, credentials=None):
            if method == "POST":
                seen["posted"] = True
                raise ValueError("simulated provider outage before the comment posted")
            return provider(method, endpoint, payload, credentials=credentials)

        def dev_api(method, endpoint, payload=None):
            if method == "POST":
                raise ValueError("simulated Dev repost outage")
            return dev(method, endpoint, payload)

        with mock.patch.object(otto.effects, "github_api", api), \
             mock.patch.object(otto_dev, "_dev_api", dev_api):
            receipt = self.invoke("task-release", *release)
        self.assertFalse(receipt.ok, receipt.render())
        self.assertTrue(seen["posted"], "the release never reached its provider POST")
        shutil.rmtree(self.root / ".otto", ignore_errors=True)
        return release

    def release_rows(self):
        """The RELEASE store rows: (operation_id, state, confirmation)."""
        import os
        import sqlite3

        with sqlite3.connect(os.environ["OTTO_BOARD_SEND_STORE"]) as db:
            return db.execute(
                "SELECT operation_id, state, confirmation FROM sends "
                "WHERE operation_id LIKE '%:release:%'").fetchall()

    def release_posts(self, card, holder, reason):
        needle = f"RELEASE {card} holder: {holder}\nreason: {reason}"
        return [item for item in self.state()["comments"][str(self.board)]
                if needle in item["body"]]

    def reservation_only_card(self):
        """Hold D-1 on the board alone: the release's POST is its only effect."""
        self.lane_plan()
        before = self.tasks.read_text(encoding="utf-8")
        self.accepted("task-claim", self.plan, "D-1", "--session", self.DISPATCHER,
                      "--holder", self.WORKER)
        # The claim's progress PR has not reached main: the record shows no
        # holder, the board does (`test_release_frees_a_card_held_only_by_...`).
        self.tasks.write_text(before, encoding="utf-8")

    def test_release_recovers_a_stale_unconfirmed_attempt_when_the_reason_changed(self):
        self.reservation_only_card()
        self.stale_release_post("D-1", self.WORKER, "chat did not open")
        self.assertEqual([(state, confirmation) for _, state, confirmation in self.release_rows()],
                         [("attempted", None)], self.release_rows())
        self.assertEqual(self.release_posts("D-1", self.WORKER, "chat did not open"), [])
        # The changed reason re-binds different content: the retry must recover
        # instead of dying as `operation-collision`.
        retry = self.invoke("task-release", self.plan, "D-1", "--session", self.DISPATCHER,
                            "--expected-holder", self.WORKER, "--reason", "dead chat")
        self.assertTrue(retry.ok, retry.render())
        self.assertEqual(len(self.release_posts("D-1", self.WORKER, "dead chat")), 1)

    def test_release_recovers_a_stale_unconfirmed_attempt_when_the_reason_matched(self):
        self.reservation_only_card()
        release = self.stale_release_post("D-1", self.WORKER, "chat did not open")
        # An identical reason makes Otto's lookup miss its own attempted row: the
        # retry must recover and post the RELEASE rather than refuse.
        retry = self.invoke("task-release", *release)
        self.assertTrue(retry.ok, retry.render())
        self.assertEqual(len(self.release_posts("D-1", self.WORKER, "chat did not open")), 1)

    def test_release_refuses_a_live_marker_with_different_content(self):
        self.reservation_only_card()
        marker = f"<!-- otto:plan:{int(self.plan)}:task:D-1:release:{self.WORKER} -->"
        self.append_receipt(f"RELEASE D-1 holder: {self.WORKER}\nreason: earlier run\n"
                            f"branch: task/{int(self.plan)}/D-1\nhead: none\n\n{marker}")
        result = self.invoke("task-release", self.plan, "D-1", "--session", self.DISPATCHER,
                             "--expected-holder", self.WORKER, "--reason", "dead chat")
        self.assertFalse(result.ok, result.render())
        self.assertIn("marker already exists with different content", result.render())
        self.assertEqual(self.release_posts("D-1", self.WORKER, "dead chat"), [])

    def test_release_repairs_a_marker_carrying_post_that_is_no_release(self):
        """#4080/8279896918: a hand-written narrative carrying the plain RELEASE marker
        (`**RELEASE `145/TH-3a`** — …`) reads as no RELEASE, so it answers no RESERVATION and its
        holder stays held; the marker's `(plan, card, holder)` key then refused the canonical
        `task release` that repairs it."""
        self.reservation_only_card()
        marker = f"<!-- otto:plan:{int(self.plan)}:task:D-1:release:{self.WORKER} -->"
        self.board_post("RELEASE", self.DISPATCHER,
                        body=f"**RELEASE `{int(self.plan)}/D-1`** — holder `{self.WORKER}` "
                             f"released under a ruling\n\n{marker}")
        result = self.invoke("task-release", self.plan, "D-1", "--session", self.DISPATCHER,
                             "--expected-holder", self.WORKER, "--reason", "dead chat")
        self.assertTrue(result.ok, result.render())
        self.assertEqual(len(self.release_posts("D-1", self.WORKER, "dead chat")), 1)
        self.refused("no holder is recorded", "task-release", self.plan, "D-1",
                     "--session", self.DISPATCHER, "--expected-holder", self.WORKER,
                     "--reason", "dead chat")

    def test_release_refuses_a_confirmed_store_row_with_no_live_marker(self):
        import json
        import os
        import sqlite3

        self.reservation_only_card()
        self.stale_release_post("D-1", self.WORKER, "chat did not open")
        # The exact post is durably confirmed: the retry must never duplicate it,
        # even though no marker is visible on the board.
        with sqlite3.connect(os.environ["OTTO_BOARD_SEND_STORE"]) as db:
            operation_id, attempt_id = db.execute(
                "SELECT operation_id, attempt_id FROM sends "
                "WHERE operation_id LIKE '%:release:%'").fetchone()
            db.execute(
                "UPDATE sends SET state='confirmed', confirmation=? WHERE operation_id=?",
                (json.dumps({"operation_id": operation_id, "binding_digest": "0" * 64,
                             "attempt_id": attempt_id, "provider_id": "1",
                             "url": "https://github.com/banodoco/astrid-dev/issues/1"
                                    "#issuecomment-1"}), operation_id))
        retry = self.invoke("task-release", self.plan, "D-1", "--session", self.DISPATCHER,
                            "--expected-holder", self.WORKER, "--reason", "dead chat")
        self.assertFalse(retry.ok, retry.render())
        self.assertIn("operation-collision", retry.render())
        self.assertEqual(self.release_posts("D-1", self.WORKER, "dead chat"), [])

    def test_release_frees_a_holder_whose_envelope_is_loosely_spaced(self):
        """#6493: a hand or brokered post may space its envelope loosely (`type:  STATUS `). The
        dispatcher's own reader holds such a card and reports `HELD … state: unstarted`, and the
        release path's own effects read it (`_dev_holder_reservations`), so `task release` must
        free the holder that post records instead of reporting no holder at all."""
        from types import SimpleNamespace
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        card = (self.plan, "D-1")
        before = self.tasks.read_text(encoding="utf-8")
        identity = self.state()["next_comment"]
        self.append_receipt(
            f"run: r18-agent-green\nmessage_id: ag-orch-reserved-{identity}\nfrom: manager\n"
            f"from_session: {self.DISPATCHER}\nto: all\nto_session: all\ntype:  STATUS \n"
            f"reply_to: none\n\nRESERVATION D-1 holder: {self.WORKER}\n\n"
            f"<!-- otto:plan:{int(self.plan)}:task:D-1:holder:{self.WORKER} -->")
        held = _dev_task_ready_lines(self.workspace, SimpleNamespace(lane="dp", held=True))
        self.assertTrue(held[0].startswith(f"HELD [{self.plan}] D-1 by {self.WORKER} "), held)
        self.assertIn("state: unstarted", held[0], held)
        release = (*card, "--session", self.DISPATCHER, "--reason", "chat never started")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        # The record on main holds no holder to clear; the RELEASE alone answers the RESERVATION.
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), before)
        posted = self.state()["comments"][str(self.board)][-1]["body"]
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\nreason: chat never started", posted)
        self.assertTrue(self.invoke("task-claim", *card, "--session", self.DISPATCHER,
                                    "--holder", "worker-b").ok)

    def test_a_batched_reservation_post_holds_every_card_it_names(self):
        """A dispatcher's batched RESERVATION post carries one marker per card. Reading only the
        first leaves the rest of the batch looking free to the lane reader while `task release`,
        `task claim` and `task_dispatch` still hold them (astrid-dev#6493)."""
        from types import SimpleNamespace
        from otto_dev import _dev_task_ready_lines

        self.define(two_tasks=True)
        self.lane(plans=f"{self.plan}. At most 3 open writers and 1 new starts per tick")
        self.accepted("plan-claim", self.plan, "--session", self.ORCHESTRATOR)
        self.board = self.state()["issues"][0]["number"]
        identity = self.state()["next_comment"]
        markers = "".join(
            f"\n\nRESERVATION {card} holder: {holder}\n\n"
            f"<!-- otto:plan:{int(self.plan)}:task:{card}:holder:{holder} -->"
            for card, holder in (("D-1", self.WORKER), ("D-2", "worker-b")))
        self.append_receipt(
            f"run: r18-agent-green\nmessage_id: ag-orch-batch-{identity}\nfrom: manager\n"
            f"from_session: {self.DISPATCHER}\nto: all\nto_session: all\ntype: STATUS\n"
            f"reply_to: none{markers}")
        held = [line for line in _dev_task_ready_lines(
            self.workspace, SimpleNamespace(lane="dp", held=True)) if line.startswith("HELD")]
        self.assertEqual([line.split(" by ")[0] for line in held],
                         [f"HELD [{self.plan}] D-1", f"HELD [{self.plan}] D-2"], held)
        self.assertIn(f"by {self.WORKER} ", held[0], held)
        self.assertIn("by worker-b ", held[1], held)
        # Each held card is its own release, and the batch's tail is not refused as unheld.
        released = self.invoke("task-release", self.plan, "D-2", "--session", self.DISPATCHER,
                               "--expected-holder", "worker-b", "--reason", "never started")
        self.assertTrue(released.ok, released.render())
        remaining = [line for line in _dev_task_ready_lines(
            self.workspace, SimpleNamespace(lane="dp", held=True)) if line.startswith("HELD")]
        self.assertEqual([line.split(" by ")[0] for line in remaining],
                         [f"HELD [{self.plan}] D-1"], remaining)

    def test_release_of_a_reservation_only_stale_hold_unblocks_accept(self):
        from types import SimpleNamespace
        from otto_dev import _dev_task_ready_lines

        self.accept_setup()
        stale = "worker-b"
        # The stale holder's reservation follows the earlier holder's release; an unreleased
        # duplicate must not re-point the card under the holder-preservation contract.
        self.board_post("RELEASE", self.DISPATCHER,
                        body=f"RELEASE D-1 holder: {self.WORKER}")
        self.board_post("STATUS", self.DISPATCHER, body=f"RESERVATION D-1 holder: {stale}\n\n"
                        f"<!-- otto:plan:{self.plan}:task:D-1:holder:{stale} -->")
        text = self.tasks.read_text(encoding="utf-8")
        progress = "[ ] fixed by the orchestrator; READY-PROOF is posted; the latest holder exited"
        self.tasks.write_text(text.replace(f"[ ] holder: {self.WORKER}", progress, 1), encoding="utf-8")
        held = SimpleNamespace(plan=self.plan, held=True)
        lines = _dev_task_ready_lines(self.workspace, held)
        self.assertTrue(lines[0].startswith(f"HELD D-1 by {stale} "), lines)
        self.refused_accept(f"READY-PROOF is from {self.WORKER}, an earlier holder, but {stale} "
                            "holds the card")
        release = (self.plan, "D-1", "--session", self.ORCHESTRATOR, "--reason", "holder exited")
        self.refused(f"held by {stale} on the plan board", "task-release", *release,
                     "--expected-holder", self.WORKER)
        result = self.invoke("task-release", *release, "--expected-holder", stale)
        self.assertTrue(result.ok, result.render())
        # The reservation is authoritative even when Progress has neither a holder nor an unclaimed cell.
        self.assertIn(progress, self.tasks.read_text(encoding="utf-8"))
        self.assertEqual(_dev_task_ready_lines(self.workspace, held), ["0 held, 0 open"])
        self.accepted("task-accept", *self.accept_args(session=self.ORCHESTRATOR))
        self.assertEqual(self.plan_ref(), self.head)
        self.assertIn(f"[x] merged {self.head}; READY-PROOF {self.ready};",
                      self.tasks.read_text(encoding="utf-8"))

    def test_release_frees_a_reservation_whose_row_no_longer_exists(self):
        # Plan 09 (#2687 7437235050): 09-B was split into 09-B1 and 09-B2 after its claim, and its
        # open RESERVATION held an account slot that `task release` refused to free.
        from otto_dev import _dev_parse_message

        self.lane_plan()
        card = (self.plan, "D-1")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        text = self.tasks.read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if line.startswith("| D-1 ")]
        self.assertEqual(len(rows), 1, text)
        without = text.replace(rows[0] + "\n", "", 1)
        self.tasks.write_text(without, encoding="utf-8")
        release = (*card, "--session", self.DISPATCHER, "--reason", "row split; no live chat")
        self.refused("held by " + self.WORKER + " on the plan board", "task-release", *release,
                     "--expected-holder", "worker-other")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        # No row to edit: the RELEASE alone answers the RESERVATION.
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), without)
        comments = self.state()["comments"][str(self.board)]
        reservation = next(item["body"] for item in comments
                           if f"RESERVATION D-1 holder: {self.WORKER}" in item["body"])
        message = _dev_parse_message(self.workspace, comments[-1]["body"])
        self.assertEqual(message.message_type, "RELEASE")
        self.assertEqual(message.reply_to, _dev_parse_message(self.workspace, reservation).message_id)
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\nreason: row split", message.body)
        # Answered, it has nothing left to release; a card with neither a row nor a RESERVATION refuses.
        self.refused("no row in tasks.md and no open RESERVATION", "task-release", *release,
                     "--expected-holder", self.WORKER)
        self.refused("no row in tasks.md and no open RESERVATION", "task-release", self.plan, "ZQ-9",
                     "--session", self.DISPATCHER, "--reason", "none", "--expected-holder", self.WORKER)

    def test_release_frees_a_rowless_reservation_a_different_holders_release_did_not_answer(self):
        # Plan 09 (#2687 7437235050): 09-B split into merged 09-B1/09-B2 after its claim. Its own
        # open RESERVATION still holds the account slot, and a RELEASE naming the split's holder
        # answers only that claim, so the incumbent's expected-holder release frees it with no row
        # to recreate (the shared mismatch `_dev_open_reservation` had with `_dev_holder_states`).
        self.lane_plan()
        card = (self.plan, "D-1")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        self.board_post("STATUS", self.DISPATCHER, body=f"RESERVATION D-1 holder: worker-split\n\n"
                        f"<!-- otto:plan:{self.plan}:task:D-1:holder:worker-split -->")
        self.board_post("RELEASE", self.ORCHESTRATOR, body="RELEASE D-1 holder: worker-split\n"
                        "reason: split into D-1a and D-1b")
        text = self.tasks.read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if line.startswith("| D-1 ")]
        self.assertEqual(len(rows), 1, text)
        without = text.replace(rows[0] + "\n", "", 1)
        self.tasks.write_text(without, encoding="utf-8")
        release = (*card, "--session", self.ORCHESTRATOR, "--reason", "row split; incumbent stopped")
        # The split's RELEASE answered worker-split only; the incumbent still holds the card.
        self.refused(f"held by {self.WORKER} on the plan board, not worker-split", "task-release", *release,
                     "--expected-holder", "worker-split")
        result = self.invoke("task-release", *release, "--expected-holder", self.WORKER)
        self.assertTrue(result.ok, result.render())
        # No row to edit: the RELEASE alone answers the incumbent's RESERVATION.
        self.assertEqual(self.tasks.read_text(encoding="utf-8"), without)
        self.assertEqual(len(result.posted), 1, result.render())
        self.assertIn(f"RELEASE D-1 holder: {self.WORKER}\n",
                      self.state()["comments"][str(self.board)][-1]["body"])

    def test_release_refuses_an_unlisted_session_a_closed_card_and_a_multiline_reason(self):
        self.lane_plan()
        card = (self.plan, "D-1")
        self.accepted("task-claim", *card, "--session", self.DISPATCHER, "--holder", self.WORKER)
        tail = ("--expected-holder", self.WORKER, "--reason", "dead chat")
        self.refused_role("not recorded for role", "task-release", *card,
                          "--session", self.WORKER, *tail)
        self.refused("one line", "task-release", *card, "--session", self.DISPATCHER,
                     "--expected-holder", self.WORKER, "--reason", "dead\nchat")
        original = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(original.replace(f"[ ] holder: {self.WORKER}", "[x] merged " + "a" * 40),
                              encoding="utf-8")
        try:
            self.refused("release an open non-review", "task-release", *card,
                         "--session", self.DISPATCHER, *tail)
        finally:
            self.tasks.write_text(original, encoding="utf-8")
        # The orchestrator may release too: the lane's named authority over this plan.
        released = self.invoke("task-release", *card, "--session", self.ORCHESTRATOR, *tail)
        self.assertTrue(released.ok, released.render())

    def test_health_and_closer_names_treat_a_dispatcher_session_as_a_duty_holder(self):
        import board_health
        from otto_dev import _dev_closer_mailbox

        self.assertTrue(board_health.HOURLY.search("h3-deployer"))
        self.assertTrue(_dev_closer_mailbox("h3-deployer"))
        self.assertFalse(_dev_closer_mailbox("h3-deployer", "manager"))
        # New session names carry the dispatcher spelling; both roles match both names.
        self.assertTrue(board_health.HOURLY.search("h3-dispatcher"))
        self.assertTrue(_dev_closer_mailbox("h3-dispatcher"))
        self.assertTrue(_dev_closer_mailbox("h3-deployer", "dispatcher"))
        self.assertTrue(_dev_closer_mailbox("h3-dispatcher", "deployer"))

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
        self.assertEqual(_dev_legacy_candidates("run 47409139509; Dev merge `2132125031`"),
                         [("", "2132125031")])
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
        (other / "plan.md").write_text(
            "# Plan 99\n\n**Vision role:** Foundational enabler — scratch fixture.\n",
            encoding="utf-8")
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

    def test_review_dependency_accepts_only_exact_record_correction_pr(self):
        # Plan 125 RS1.1/RS1.2 corrected plan records in #3786. They have no product merge or
        # proof-only receipt, but a HOLD at its round limit still needs those blocking rows closed.
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        plan_path = self.folder.relative_to(self.root).as_posix()
        verdict = (
            f"HOLD — exact reviewed head {merge}.\n\n"
            "### Finding 1. Correct the record\n"
            "Outcome: Correct the record\nRoute: N\n"
            f"Scope: {plan_path}/plan.md and {plan_path}/inputs.md\n"
            "Depends on: D-1\nFocused proof: read the corrected records\nBlocking: yes"
        )
        hold = self.message("HOLD", self.REVIEWER, "reviewer", verdict, "record-correction-hold")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        with self.tasks.open("a", encoding="utf-8") as handle:
            handle.write("| D-2 After review | N | R | demo.py | python3 -m unittest test_demo | [ ] |\n")
        original = self.tasks.read_text(encoding="utf-8")
        corrected = re.sub(
            r"(?m)^(\| R1\.1 .+ \| )\[ \]( \|)$",
            r"\1[x] record correction landed in astrid-dev#17: plan and inputs corrected\2",
            original)
        self.assertNotEqual(corrected, original)
        self.tasks.write_text(corrected, encoding="utf-8")
        self.document.write_text(hold, encoding="utf-8")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.MANAGER, "--as", "manager")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")

        record_merge = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                                "-p", self.base, "-m", "record correction")
        self.git("update-ref", "refs/remotes/origin/main", record_merge)
        state = self.state()
        state["pull_files"] = {"17": [
            {"filename": f"{plan_path}/tasks.md"}, {"filename": f"{plan_path}/plan.md"},
            {"filename": f"{plan_path}/inputs.md"}, {"filename": "demo.py"},
        ]}
        # An unmerged PR is refused before its file set is considered at all.
        state["pulls"]["17"] = {
            "merged": False, "merge_commit_sha": record_merge,
            "base": {"ref": "main", "repo": {"full_name": self.REPOSITORY}},
        }
        self.set_state(state)
        self.refused("not merged into the canonical branch", "task-claim", *claim)

        state["pulls"]["17"]["merged"] = True
        state["pulls"]["17"]["base"]["ref"] = "release/18/main"
        self.set_state(state)
        self.refused("not merged into the canonical branch", "task-claim", *claim)

        state["pulls"]["17"]["base"]["ref"] = "main"
        self.set_state(state)
        self.refused("files do not exactly match", "task-claim", *claim)

        state["pull_files"]["17"] = state["pull_files"]["17"][:3]
        self.set_state(state)
        self.accepted("task-claim", *claim)

    def test_review_finding_record_correction_accepts_the_plans_own_evidence_markdown(self):
        # Plan 100 RS1.1-RS1.11 (#5351): a blocking review finding whose fix repairs the plan's
        # own evidence has no product merge, so its record-only PR may touch `evidence/*.md`
        # inside the same plan directory — and nothing outside it.
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        plan_path = self.folder.relative_to(self.root).as_posix()
        evidence = self.folder / "evidence"
        evidence.mkdir()
        (evidence / "nf-2.md").write_text("# Findings\n\nCorrected.\n", encoding="utf-8")
        verdict = (
            f"HOLD — exact reviewed head {merge}.\n\n"
            "### Finding 1. Correct the evidence record\n"
            "Outcome: Correct the evidence record\nRoute: N\n"
            f"Scope: {plan_path}/plan.md and {plan_path}/evidence/nf-2.md\n"
            "Depends on: D-1\nFocused proof: read the corrected evidence\nBlocking: yes"
        )
        hold = self.message("HOLD", self.REVIEWER, "reviewer", verdict, "evidence-correction-hold")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        with self.tasks.open("a", encoding="utf-8") as handle:
            handle.write("| D-2 After review | N | R | demo.py | python3 -m unittest test_demo | [ ] |\n")
        original = self.tasks.read_text(encoding="utf-8")
        corrected = re.sub(
            r"(?m)^(\| R1\.1 .+ \| )\[ \]( \|)$",
            r"\1[x] record correction landed in astrid-dev#17: plan and evidence corrected\2",
            original)
        self.assertNotEqual(corrected, original)
        self.tasks.write_text(corrected, encoding="utf-8")
        self.document.write_text(hold, encoding="utf-8")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.MANAGER, "--as", "manager")
        claim = (self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")

        record_merge = self.git("commit-tree", self.git("rev-parse", f"{self.base}^{{tree}}"),
                                "-p", self.base, "-m", "record correction")
        self.git("update-ref", "refs/remotes/origin/main", record_merge)
        files = [{"filename": f"{plan_path}/tasks.md"},
                 {"filename": f"{plan_path}/plan.md"},
                 {"filename": f"{plan_path}/evidence/nf-2.md"}]
        state = self.state()
        state["pull_files"] = {"17": list(files)}
        state["pulls"]["17"] = {
            "merged": True, "merge_commit_sha": record_merge,
            "base": {"ref": "main", "repo": {"full_name": self.REPOSITORY}},
        }
        self.set_state(state)

        # A file outside the plan directory is never one of the finding's plan records.
        for leaked in ({"filename": "scripts/otto_dev.py"},
                       {"filename": f"{plan_path}/evidence/../../notes.md"}):
            with self.subTest(leaked=leaked["filename"]):
                state = self.state()
                state["pull_files"]["17"] = [*files, leaked]
                self.set_state(state)
                self.refused("files do not exactly match", "task-claim", *claim)

        # The plan's own evidence markdown is accepted.
        state = self.state()
        state["pull_files"]["17"] = list(files)
        self.set_state(state)
        self.accepted("task-claim", *claim)

    def test_fresh_review_ignores_closed_prior_findings_without_product_merges(self):
        # Plan 125 RS1 round 2 (#2795 7578208842): record-only, carried and declined findings
        # have no product merge, but must not prevent a fresh review of the integrated result.
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        original = self.tasks.read_text(encoding="utf-8")
        two_rounds = original.replace("Review rounds (at most 1 round)",
                                      "Review rounds (at most 2 rounds)").replace(
            "rounds used: 0 of 1", "rounds used: 0 of 2")
        self.assertNotEqual(two_rounds, original)
        self.tasks.write_text(two_rounds, encoding="utf-8")
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))

        started = self.tasks.read_text(encoding="utf-8")
        review_line = next(line for line in started.splitlines() if line.startswith("| R Review rounds"))
        cells = review_line.split("|")
        cells[3] = " D-1, R1.1, R1.2, R1.3 "
        cells[-2] = (cells[-2].rstrip() + "; verdict: HOLD "
                     "https://github.com/banodoco/astrid-dev/issues/3168#issuecomment-1; "
                     "findings: R1.1,R1.2,R1.3 ")
        findings = (
            "| R1.1 Correct the record | N | D-1 | plans/01-demo/plan.md | Read the record | "
            "[x] record correction landed in astrid-dev#17: plan corrected |\n"
            "| R1.2 Carry the implementation | N | D-1 | demo.py | python3 -m unittest test_demo | "
            "[x] carried to Release 18: exact finding and proof retained |\n"
            "| R1.3 Decline existing coverage | N | D-1 | demo.py | python3 -m unittest test_demo | "
            "[x] declined: existing coverage is sufficient |\n")
        prior = started.replace(review_line, findings + "|".join(cells), 1)
        self.tasks.write_text(prior.replace(
            "[x] carried to Release 18: exact finding and proof retained |", "[ ] |"), encoding="utf-8")
        self.refused("unmerged covered cards R1.2", "review-start",
                     *self.review_args("reviewer-2", merge))

        self.tasks.write_text(prior, encoding="utf-8")
        self.accepted("review-start", *self.review_args("reviewer-2", merge))
        self.assertIn("rounds used: 2 of 2; reviewer: reviewer-2;",
                      self.tasks.read_text(encoding="utf-8"))

    def closed_demo_card(self):
        """D-1 closed on a merge in the reviewed range; returns that merge."""
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        return merge

    def test_review_start_leaves_a_card_carried_to_a_later_release_out(self):
        # Plan 126 R (13 Dec 2026): RS1.15, carried to Release 18 as `[ ] waiting on Release 18`,
        # was refused as an unmerged covered card of the Release 17 final review.
        merge = self.closed_demo_card()
        original = self.tasks.read_text(encoding="utf-8")
        carried = ("| D-2 Later demo | N | — | demo.py | python3 -m unittest test_demo | {progress} |\n"
                   "| R Review rounds")
        ruling = "carried (Lead RULING https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-1)"
        for progress, diagnostic in (
                ("[ ] ", "unmerged covered cards D-2"),
                # A carry to the plan's own release is still this release's work.
                (f"Release 17 (Lead, 13 Dec 2026; continue fresh) — [ ] waiting on Release 17: {ruling}",
                 "unmerged covered cards D-2"),
                (f"[ ] waiting on Release 17: {ruling}", "unmerged covered cards D-2"),
                # A marker and a hold naming different releases carry nowhere.
                (f"Release 17 (Lead, 13 Dec 2026; continue fresh) — [ ] waiting on Release 18: {ruling}",
                 "unmerged covered cards D-2"),
                ("[ ] waiting on the owner: Release 18 placement", "unmerged covered cards D-2"),
                ("[ ] blocked: carried to Release 18 later", "unmerged covered cards D-2")):
            with self.subTest(progress=progress):
                self.tasks.write_text(original.replace(
                    "| R Review rounds", carried.format(progress=progress), 1), encoding="utf-8")
                self.refused(diagnostic, "review-start", *self.review_args(self.REVIEWER, merge))
        for progress in (
                f"Release 18 (Lead, 13 Dec 2026; continue fresh) — [ ] waiting on Release 18: {ruling}",
                f"[ ] waiting on Release 18: {ruling}"):
            with self.subTest(progress=progress):
                self.tasks.write_text(original.replace(
                    "| R Review rounds", carried.format(progress=progress), 1), encoding="utf-8")
                self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
                started = self.tasks.read_text(encoding="utf-8")
                self.assertIn(f"rounds used: 1 of 1; reviewer: {self.REVIEWER};", started)
                # The carried card itself is left as it was.
                self.assertIn(f"| {progress} |", started)

    def test_review_start_counts_a_spent_review_stop_whose_findings_merged_or_carried(self):
        # Plan 126 R (13 Dec 2026): RS1 used 2 of 2 rounds and held; its findings RS1.1 to RS1.14
        # merged and RS1.15 was carried to Release 18, but RS1 never ticked, so R refused
        # "unmerged covered cards RS1, RS1.15".
        merge = self.closed_demo_card()
        original = self.tasks.read_text(encoding="utf-8")
        link = "https://github.com/banodoco/astrid-dev/issues/3162#issuecomment-1"
        spent = (f"rounds used: 2 of 2; reviewer: rs1-reviewer-2; repository: {self.REPOSITORY}; "
                 f"reviewed: {self.base}...{merge}; verdict: HOLD {link}; findings: RS1.1,RS1.2")
        carried = ("Release 18 (Lead, 13 Dec 2026; continue fresh) — [ ] waiting on Release 18: "
                   "carried (Lead RULING https://github.com/banodoco/astrid-dev/issues/2696#issuecomment-1)")
        rows = ("| RS1 Review stop (at most 2 rounds) | S | D-1 | read-only | "
                "Inspect candidate and focused proof | {stop} |\n"
                "| RS1.1 Fix the edge (blocking) | N | none | demo.py | python3 -m unittest test_demo | "
                "{first} |\n"
                "| RS1.2 Tighten the spelling (nonblocking) | N | none | demo.py | "
                "python3 -m unittest test_demo | {second} |\n"
                "| R Review rounds")
        merged = f"[x] merged {merge}; proof by D-1; claims left: none"

        def write(stop=spent, first=merged, second=carried):
            self.tasks.write_text(original.replace(
                "| R Review rounds", rows.format(stop=stop, first=first, second=second), 1),
                encoding="utf-8")

        for values, diagnostic in (
                # A finding still open in this release keeps its stop unmerged.
                ({"second": "[ ] "}, "unmerged covered cards RS1, RS1.2"),
                # So does one carried to the plan's own release.
                ({"second": carried.replace("Release 18", "Release 17")},
                 "unmerged covered cards RS1, RS1.2"),
                ({"first": "[ ] holder: w"}, "unmerged covered cards RS1, RS1.1"),
                # The last round is still open: no verdict yet.
                ({"stop": spent.split("; verdict:", 1)[0]}, "unmerged covered cards RS1"),
                # A HOLD with a round left is not spent.
                ({"stop": spent.replace("rounds used: 2 of 2", "rounds used: 1 of 2")},
                 "unmerged covered cards RS1"),
                # Its findings: line names a finding the table does not have.
                ({"stop": spent.replace("RS1.1,RS1.2", "RS1.1,RS1.2,RS1.3")},
                 "unmerged covered cards RS1")):
            with self.subTest(**values):
                write(**values)
                self.refused(diagnostic, "review-start", *self.review_args(self.REVIEWER, merge))
        write()
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        started = self.tasks.read_text(encoding="utf-8")
        self.assertIn(f"rounds used: 1 of 1; reviewer: {self.REVIEWER};", started)
        # RS1 and its carried finding keep their records.
        self.assertIn(f"| {spent} |", started)
        self.assertIn(f"| {carried} |", started)

    def test_a_carried_review_row_keeps_its_release_and_plan_prefix(self):
        # Plan 31's R16-31-R (#2696 7487785989): review verdict refused "reviews exist only as R or
        # RS rows" for a review row carried from Release 16.
        from otto_dev import _DEV_REVIEW

        for card in ("R", "RS1", "RS2b", "R16-31-R", "R16-31-RS1"):
            self.assertTrue(_DEV_REVIEW.fullmatch(card), card)
        for card in ("R16-31-R1.1", "R16-31-B", "R16-31-6", "R1.2", "D-1", "R16-R"):
            self.assertFalse(_DEV_REVIEW.fullmatch(card), card)

    def test_review_verdict_accepts_a_carried_review_row(self):
        self.define()
        self.claim()
        text = self.tasks.read_text(encoding="utf-8")
        carried = re.sub(r"(?m)^\| R (.+)$", r"| R16-1-R \1", text)
        self.assertNotEqual(carried, text)
        self.tasks.write_text(carried, encoding="utf-8")
        from otto_dev import _dev_context, _dev_review_row
        from types import SimpleNamespace
        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        row, used, maximum = _dev_review_row(ctx, "R16-1-R")
        self.assertEqual(row.task_id, "R16-1-R")

    def review_by_hand(self, card, *, accept_link=True):
        """The R row, renamed to card, records its one round by hand before review start existed
        (Plan 31's R16-31-R, #2696 7491028325). Returns the ACCEPT receipt, written to the file."""
        self.define()
        self.claim()
        hold = self.append_receipt("HOLD — two findings on the original heads.")
        body = ("REVIEW RECEIPT — same-review disposition, round 1/1\n"
                "The original reviewer returned **ACCEPT for R1.1** after the fix merged.")
        receipt = self.append_receipt(body)
        recorded = f"[#{self.board}]({receipt})" if accept_link else "the lane board"
        progress = (f"[ ] Round 1/1; original [HOLD]({hold}), then same-review disposition "
                    f"**ACCEPT for R1.1** recorded on {recorded}. No new review round was run.")
        text = self.tasks.read_text(encoding="utf-8")
        carried = re.sub(r"(?m)^\| R (.+)\| rounds used: 0 of 1 \|$",
                         lambda hit: f"| {card} {hit[1]}| {progress} |", text)
        self.assertNotEqual(carried, text)
        self.tasks.write_text(carried, encoding="utf-8")
        self.document.write_text(body + "\n", encoding="utf-8")
        return receipt

    def test_review_verdict_closes_a_carried_row_recorded_by_hand_on_its_receipt(self):
        # #2696 7491755265: R16-31-R ran its round before review start; it closes on its receipt.
        receipt = self.review_by_hand("R16-1-R")
        with self.tasks.open("a", encoding="utf-8") as handle:
            handle.write("| D-2 After review | N | R16-1-R | demo.py | python3 -m unittest test_demo | [ ] |\n")
        claim = ("task-claim", self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")
        self.refused("unmerged dependencies R16-1-R", *claim)
        verdict = ("review-verdict", self.plan, "R16-1-R", self.document,
                   "--session", self.MANAGER, "--as", "manager")
        body = self.document.read_text(encoding="utf-8")
        self.document.write_text("ACCEPT — a verdict nobody recorded.\n", encoding="utf-8")
        self.refused(f"the file must be the text of the ACCEPT receipt {receipt}", *verdict)
        self.document.write_text(body, encoding="utf-8")
        result = self.accepted(*verdict)
        self.assertEqual(result.posted, ())
        self.assertIn(f"| [x] Round 1/1; verdict: ACCEPT {receipt} |",
                      self.tasks.read_text(encoding="utf-8"))
        self.accepted(*claim)

    def rs1_dependency_by_hand(self, *, maximum=1, recorded="1/1", used="1 of 1"):
        """A Plan 93 RS1 historical ACCEPT cell and a dependent card ready to claim."""
        self.define()
        self.claim()
        body = ("REVIEW RECEIPT — historical round\n"
                "The Lead explicitly returned **ACCEPT** for the recorded round.")
        receipt = self.append_receipt(body)
        progress = (f"[x] Round {recorded}; verdict: ACCEPT {receipt} "
                    "(the Lead's explicit ACCEPT receipt for this historical dependency). "
                    "R16-P93-RS1 #675 at 1c15a85a9 on plan-93; "
                    f"rounds used: {used}")
        text = self.tasks.read_text(encoding="utf-8")
        carried = re.sub(r"(?m)^\| R (.+)\| rounds used: 0 of 1 \|$",
                         lambda hit: f"| RS1 {hit[1]}| {progress} |", text)
        label = "round" if maximum == 1 else "rounds"
        carried = carried.replace("RS1 Review rounds (at most 1 round)",
                                  f"RS1 Review rounds (at most {maximum} {label})")
        self.assertNotEqual(carried, text)
        self.tasks.write_text(carried + "| D-2 After review | N | RS1 | demo.py | "
                              "python3 -m unittest test_demo | [ ] |\n", encoding="utf-8")
        return ("task-claim", self.plan, "D-2", "--session", self.MANAGER,
                "--holder", "worker-2")

    def test_review_dependency_accepts_a_carried_rs1_round_with_matching_counter(self):
        # Plan 93 CD-3 (#3853): the verified historical RS1 ACCEPT and its matching
        # trailing rounds-used metadata satisfy the dependency without rewriting the cell.
        claim = self.rs1_dependency_by_hand()
        self.accepted(*claim)

    def test_review_dependency_refuses_a_carried_rs1_round_with_mismatched_counter(self):
        # The counter's maximum agrees, but its used round differs from Round 1/2.
        claim = self.rs1_dependency_by_hand(maximum=2, recorded="1/2", used="2 of 2")
        self.refused("review dependency needs a recorded round and verdict", *claim)

    def review_closed_on_rows(self, *, hold_link=True, used="1 of 1", findings=True,
                              open_finding=None):
        """Plan 140's RS1 shape: a review closed at its round limit on its own finding rows, with
        no review-start record (review, step 6; HOLD #4873 7925190084). Returns the claim args."""
        self.define()
        self.claim()
        hold = self.append_receipt(self.message(
            "HOLD", self.REVIEWER, "reviewer",
            "HOLD\n\nPlan 140 RS1, round 1 of 1. Do not freeze this contract.",
            "review-closed-on-rows"))
        number = hold.rsplit("-", 1)[1]
        linked = f"HOLD [#{number}]({hold})" if hold_link else "a HOLD nobody recorded"
        progress = (f"[x] rounds used: {used} — closed per review.md §6: all blocking findings of "
                    f"{linked} individually closed; no extra round")
        text = self.tasks.read_text(encoding="utf-8")
        closed = re.sub(r"(?m)^\| R (.+)\| rounds used: 0 of 1 \|$",
                        lambda hit: f"| RS1 {hit[1]}| {progress} |", text)
        self.assertNotEqual(closed, text)
        rows = ""
        if findings:
            for identity, cell in (("RS1.1-pack", "[x] merged 6448b39b8424"),
                                   ("RS1.1-agent", "[x] merged 4a9c4802f976"),
                                   ("RS1.2", "[ ] blocking" if open_finding == "RS1.2"
                                    else "[x] merged banodoco/Steerable-Motion#113")):
                rows += (f"| {identity} Finding | X | RS1 | demo.py | "
                         f"python3 -m unittest test_demo | {cell} |\n")
        self.tasks.write_text(closed + rows + "| D-2 After review | N | RS1 | demo.py | "
                              "python3 -m unittest test_demo | [ ] |\n", encoding="utf-8")
        return ("task-claim", self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")

    def test_review_dependency_admits_a_review_closed_on_its_rows_at_the_limit(self):
        # #4873 7925190084: RS1 reached its one round and returned HOLD; review start and review
        # verdict both refuse, so the row closes on its kept finding rows (review, step 6),
        # including split ids such as RS1.1-pack.
        claim = self.review_closed_on_rows()
        self.accepted(*claim)

    def test_review_dependency_refuses_a_review_closed_with_an_open_finding_row(self):
        claim = self.review_closed_on_rows(open_finding="RS1.2")
        self.refused("review dependency needs a recorded round and verdict", *claim)

    def test_review_dependency_refuses_a_review_closed_with_no_finding_rows(self):
        claim = self.review_closed_on_rows(findings=False)
        self.refused("review dependency needs a recorded round and verdict", *claim)

    def test_review_dependency_refuses_a_review_closed_with_a_round_left(self):
        claim = self.review_closed_on_rows(used="0 of 1")
        self.refused("review dependency needs a recorded round and verdict", *claim)

    def test_review_dependency_refuses_a_review_closed_without_its_hold_link(self):
        claim = self.review_closed_on_rows(hold_link=False)
        self.refused("review dependency needs a recorded round and verdict", *claim)

    def review_closed_on_rows_bare_r(self, *, open_finding=None):
        """Plan 142's R shape (#4080): the review row's id is bare `R`, so its findings are
        `R1.n`, not `<id>.n`. Its last finding is expressly nonblocking, so it may stay open."""
        self.define()
        self.claim()
        hold = self.append_receipt(self.message(
            "HOLD", self.REVIEWER, "reviewer",
            "HOLD\n\nPlan 142 R, round 1 of 1. Do not freeze this contract.",
            "review-closed-on-rows-bare-r"))
        number = hold.rsplit("-", 1)[1]
        progress = (f"[x] rounds used: 1 of 1 — closed per review.md §6: all blocking findings of "
                    f"HOLD [#{number}]({hold}) individually closed; no extra round")
        text = self.tasks.read_text(encoding="utf-8")
        closed = re.sub(r"(?m)^\| R (.+)\| rounds used: 0 of 1 \|$",
                        lambda hit: f"| R {hit[1]}| {progress} |", text)
        self.assertNotEqual(closed, text)
        rows = "| R1.1 Closed finding | X | R | demo.py | python3 -m unittest test_demo | " \
               "[x] merged 6448b39b8424 |\n"
        if open_finding:
            rows += (f"| {open_finding} Still open | X | R | demo.py | "
                     f"python3 -m unittest test_demo | [ ] |\n")
        else:
            rows += ("| R1.2 Closed finding | X | R | demo.py | python3 -m unittest test_demo | "
                     "[x] merged 4a9c4802f976 |\n"
                     "| R1.3 Not gating (nonblocking) | N | R | demo.py | "
                     "python3 -m unittest test_demo | [ ] |\n")
        self.tasks.write_text(closed + rows + "| D-2 After review | N | R | demo.py | "
                              "python3 -m unittest test_demo | [ ] |\n", encoding="utf-8")
        return ("task-claim", self.plan, "D-2", "--session", self.MANAGER, "--holder", "worker-2")

    def test_review_dependency_admits_a_bare_r_review_closed_on_its_rows(self):
        # #4080: a bare `R` review closes on its own `R1.n` rows; the open finding it names as
        # nonblocking does not stand in for a blocking one (Plan 142 R, R1.13).
        claim = self.review_closed_on_rows_bare_r()
        self.accepted(*claim)

    def test_review_dependency_refuses_a_bare_r_review_with_an_open_blocking_row(self):
        claim = self.review_closed_on_rows_bare_r(open_finding="R1.2")
        self.refused("review dependency needs a recorded round and verdict", *claim)

    def test_review_verdict_refuses_a_round_recorded_by_hand_without_an_accept_link(self):
        self.review_by_hand("R16-1-R", accept_link=False)
        self.refused("R16-1-R: invalid rounds used counter", "review-verdict", self.plan, "R16-1-R",
                     self.document, "--session", self.MANAGER, "--as", "manager")

    def test_review_verdict_refuses_a_round_recorded_by_hand_on_a_row_not_carried(self):
        self.review_by_hand("R")
        self.refused("R: invalid rounds used counter", "review-verdict", self.plan, "R",
                     self.document, "--session", self.MANAGER, "--as", "manager")

    def test_review_start_treats_a_card_a_closed_stop_covered_as_order_only(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        # D-0 closed with an older prose record and no "merged <sha>".
        original = self.tasks.read_text(encoding="utf-8")
        rows = ("| D-0 Earlier demo | N | — | demo.py | python3 -m unittest test_demo | "
                "[x] Landed on the plan branch in an earlier session. |\n"
                "| RS1 Review stop (at most 1 round) | S | {stop} | read-only | "
                "Inspect candidate and focused proof | [x] rounds used: 1 of 1. Accepted. |\n")
        final = original.replace("| R Review rounds (at most 1 round) | S | all other tasks |",
                                  "| R Review rounds (at most 1 round) | S | D-0, RS1, D-1 |")
        self.assertNotEqual(final, original)
        # No closed review stop covers D-0: it still needs a recorded merge.
        self.tasks.write_text(final.replace("| R Review rounds", rows.format(stop="D-1")
                                            + "| R Review rounds"), encoding="utf-8")
        self.refused("D-0: covered card has no recorded merge", "review-start",
                     *self.review_args(self.REVIEWER, merge))
        # The closed RS1 covered D-0, so for R it is only an ordering dependency.
        self.tasks.write_text(final.replace("| R Review rounds", rows.format(stop="D-0")
                                            + "| R Review rounds"), encoding="utf-8")
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        self.assertIn(f"reviewer: {self.REVIEWER};", self.tasks.read_text(encoding="utf-8"))

    def test_review_start_accepts_a_covered_proof_only_dependency(self):
        # A proof-only card pushed nothing, so the review has no merge to find for it: its row,
        # MERGED post and accepted receipt are the whole dependency, exactly as
        # `_dev_dependency_merge` reads them for a claiming card.
        receipt = self.push_nothing_card()
        self.accepted("task-close", self.plan, "D-1", "--receipt", receipt,
                      "--claims-left", "no merge exists by design")
        _head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        self.assertIn(f"reviewer: {self.REVIEWER};", self.tasks.read_text(encoding="utf-8"))

    def test_review_start_refuses_a_covered_proof_only_dependency_whose_record_disagrees(self):
        receipt = self.push_nothing_card()
        self.accepted("task-close", self.plan, "D-1", "--receipt", receipt,
                      "--claims-left", "no merge exists by design")
        state = self.state()
        closure = next(post for post in state["comments"][str(self.board)]
                       if "MERGED D-1 proof-only" in post["body"])
        closure["body"] = closure["body"].replace("no branch (nothing pushed)",
                                                  "branch retained at deadbeef", 1)
        self.set_state(state)
        _head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        self.refused("MERGED closed line does not match the recorded dependency evidence",
                     "review-start", *self.review_args(self.REVIEWER, merge))

    def test_task_ready_names_a_review_row_due_once_its_rows_close(self):
        # Plan 128 RS1 sat unstarted after CR-3 closed because review rows were never listed
        # (Lead, zoom-out 8 Dec 2026). A due round now reads "REVIEW RS1 due".
        from otto_dev import _dev_task_ready_lines

        self.define()
        self.claim()
        stop = ("| RS1 Review stop (at most 1 round) | S | D-1 | read-only | "
                "Inspect candidate and focused proof | [ ] rounds used: 0 of 1 |\n")
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("| R Review rounds", stop + "| R Review rounds", 1),
                              encoding="utf-8")

        def review_lines():
            return [line for line in _dev_task_ready_lines(
                self.workspace, SimpleNamespace(plan=self.plan, posts=[])) if line.startswith("REVIEW")]

        self.assertEqual(review_lines(), [])  # D-1 is still open
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.assertEqual(review_lines(),
                         ["REVIEW RS1 due: D-1 closed; start round 1 with `review start` this tick"])
        # A round already started is not due again.
        text = self.tasks.read_text(encoding="utf-8")
        self.tasks.write_text(text.replace("[ ] rounds used: 0 of 1 |", "rounds used: 1 of 1; reviewer: r |", 1),
                              encoding="utf-8")
        self.assertEqual(review_lines(), [])

    def test_review_start_covers_a_card_closed_through_its_plan_merged_into_release(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, plan_tip = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        # release/17/main is cut at the base and moves on; the plan branch is
        # then merged into it, and D-1 closes on that merge.
        release = self.releases / "17.md"
        body, cut = re.subn(
            r"(?m)^(\| astrid-dev \| \x60release/17/main\x60 \| release \| )[^|\n]+( \| open \|)$",
            rf"\g<1>{self.base}\g<2>", release.read_text(encoding="utf-8"))
        self.assertEqual(cut, 1)
        release.write_text(body, encoding="utf-8")
        tree = self.git("rev-parse", f"{plan_tip}^{{tree}}")
        moved = self.git("commit-tree", f"{self.base}^{{tree}}", "-p", self.base, "-m", "release change")
        landing = self.git("commit-tree", tree, "-p", moved, "-p", plan_tip, "-m", "merge plan branch")
        self.git("update-ref", "refs/remotes/origin/release/17/main", landing)
        proof = self.append_receipt(f"PROOF {landing}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, landing, proof))
        self.assertIn(f"[x] merged {landing};", self.tasks.read_text(encoding="utf-8"))
        self.assertIn(f"plan tip {plan_tip} merged into release/17/main",
                      self.state()["comments"][str(self.board)][-1]["body"])

        # The merge left release/17/main: the plan was not merged into it.
        self.git("update-ref", "refs/remotes/origin/release/17/main", moved)
        self.refused("D-1: covered merge is not in the reviewed range", "review-start",
                     *self.review_args(self.REVIEWER, plan_tip))
        self.git("update-ref", "refs/remotes/origin/release/17/main", landing)
        # The plan tip is before the reviewed range.
        later = self.git("commit-tree", tree, "-p", plan_tip, "-m", "later plan change")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", later)
        self.refused("D-1: covered merge is not in the reviewed range", "review-start",
                     self.plan, "R", "--session", self.MANAGER, "--reviewer", self.REVIEWER,
                     "--base", plan_tip, "--head", later)
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", plan_tip)

        self.accepted("review-start", *self.review_args(self.REVIEWER, plan_tip))
        self.assertIn(f"reviewed: {self.base}...{plan_tip}", self.tasks.read_text(encoding="utf-8"))

    def test_review_start_reads_main_where_the_plan_branch_was_never_cut(self):
        """Plan 121 R (#2696 7507604226): astrid-dev's release/17/plan-121 was never cut; R17-0's
        recorded merge lives on no branch and its change reached main squashed as #2717."""
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        # The plan branch is gone; main holds the same change as one squashed commit.
        squash = self.git("commit-tree", f"{merge}^{{tree}}", "-p", self.base, "-m", "squash D-1 (#1)")
        self.git("update-ref", "refs/remotes/origin/main", squash)
        self.git("update-ref", "-d", f"refs/remotes/origin/{self.plan_branch}")
        self.refused(f"fetch recorded plan branch origin/{self.plan_branch}", "review-start",
                     *self.review_args(self.REVIEWER, squash))
        release = self.releases / "17.md"
        body, rows = re.subn(r"(?m)^(\| astrid-dev \| \x60release/17/main\x60 \| release \| [^\n]*\n)",
                             lambda found: f"{found[1]}| astrid-dev | `{self.plan_branch}` | plan {int(self.plan)} | "
                             "not yet cut | open |\n", release.read_text(encoding="utf-8"))
        self.assertEqual(rows, 1)
        release.write_text(body, encoding="utf-8")
        # A head that is not on main is refused.
        other = self.git("commit-tree", f"{self.base}^{{tree}}", "-p", self.base, "-m", "elsewhere")
        self.refused("is not yet cut; review a head on fetched origin/main", "review-start",
                     *self.review_args(self.REVIEWER, other))
        self.accepted("review-start", *self.review_args(self.REVIEWER, squash))
        self.assertIn(f"reviewed: {self.base}...{squash}", self.tasks.read_text(encoding="utf-8"))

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

    def test_review_start_reconciles_only_the_bound_open_round(self):
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        parent, _ = self.candidate(self.base, self.WORKER, self.WORKER)
        tree = self.git("rev-parse", parent + "^{tree}")
        child = self.git("commit-tree", tree, "-p", parent, "-m", "proof metadata")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", child)
        ready = self.ready_proof("D-1", self.WORKER, child)
        proof = self.append_receipt(f"PROOF {child}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, child, proof))

        def record(kind, body, previous=None):
            text = self.message(kind, self.MANAGER, "manager", body, kind.lower() + "-trace")
            if previous:
                text = text.replace("reply_to: none", "reply_to: " + previous.split("-")[-1])
            else:
                text = text.replace("to_session: " + self.MANAGER, "to_session: " + self.REVIEWER)
            return self.append_receipt(text)

        request = record("REQUEST", f"R review of {self.base}...{parent}")
        review = record("REVIEW", f"ACCEPT R round 1 of 1 by {self.REVIEWER} "
                        f"{self.base}...{parent} tree {tree}", request)
        binding = record("NOTE", f"CONFIRMED {review} {parent} {child} {tree}\n\n"
                         f"Signed: {self.REVIEWER}", review)
        refs = [request, review, binding]
        ids = [ref.split("-")[-1] for ref in refs]
        args = self.review_args(self.REVIEWER, child)
        self.refused("missing one-of-one", "review-start", *args, "--reconcile", *ids)
        open_round = "[ ] rounds used: 1 of 1. " + " ".join(f"[evidence]({ref})" for ref in refs)
        self.tasks.write_text(self.tasks.read_text().replace("rounds used: 0 of 1", open_round))
        self.refused("review at maximum", "review-start", *args)
        self.refused("ordered receipts", "review-start", *args, "--reconcile", *reversed(ids))
        self.refused("original manager", "review-start", *self.review_args("wrong", child),
                     "--reconcile", *ids)
        other = self.git("commit-tree", self.base + "^{tree}", "-p", parent, "-m", "different tree")
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", other)
        self.refused("identical tree", "review-start", *self.review_args(self.REVIEWER, other),
                     "--reconcile", *ids)
        self.git("update-ref", f"refs/remotes/origin/{self.plan_branch}", child)
        saved = self.state()
        altered = self.state()
        note = altered["comments"][str(self.board)][-1]
        note["body"] = note["body"].replace(parent, "0" * 40)
        self.set_state(altered)
        self.refused("accepted parent", "review-start", *args, "--reconcile", *ids)
        self.set_state(saved)
        self.accepted("review-start", *args, "--reconcile", *ids)
        self.assertIn(f"rounds used: 1 of 1; reviewer: {self.REVIEWER};", self.tasks.read_text())
        self.assertNotIn("verdict:", self.tasks.read_text())
        self.message("ACCEPT", self.REVIEWER, "reviewer", f"ACCEPT {child}", "final-accept")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")
        self.refused("already closed", "review-start", *args, "--reconcile", *ids)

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
            # No READY-PROOF: the merge in range still counts and commit
            # trailers still name the authors.
            self.refused("wrote covered code", "review-start",
                         *self.review_args("covered-trailer-author", second_merge))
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

    def test_verdict_reads_a_dependency_id_that_ends_its_sentence(self):
        # Plan 121 R (#2691 7510052992): "Depends on: CC-4, RS1, CC-13D, CC-13-14, PC-1." was read
        # as the unknown card `PC-1.`. The stop ends the sentence; it is not part of the id.
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        args = (self.plan, "R", self.document, "--session", self.REVIEWER, "--as", "reviewer")

        def write_verdict(*dependencies):
            findings = "\n\n".join(
                f"## Finding {n}. Fix edge {n}\nOutcome: Fix edge {n}\nRoute: N\nScope: demo.py\n"
                f"Depends on: {depends}\nFocused proof: python3 -m unittest test_demo\nBlocking: yes"
                for n, depends in enumerate(dependencies, 1))
            self.message("HOLD", self.REVIEWER, "reviewer",
                         f"HOLD — exact reviewed head {merge}.\n\n{findings}", "review-dependency-stop")

        # A stop does not hide an unknown id or a finding that depends on itself.
        for depends in ("D-9.", "R1.1;"):
            with self.subTest(depends=depends):
                write_verdict(depends)
                self.refused("unknown or circular review dependency", "review-verdict", *args)
        write_verdict("D-1.", "D-1, R1.1.", "None.")
        self.accepted("review-verdict", *args)
        recorded = self.tasks.read_text(encoding="utf-8")
        self.assertIn("| R1.2 Fix edge 2 (blocking) | N | D-1, R1.1. |", recorded)
        self.assertIn("| R1.3 Fix edge 3 (blocking) | N | None. |", recorded)

    def test_verdict_resolves_intra_document_finding_dependencies(self):
        # Plan 122 R (#2686 7595712462): a reviewer refers to Finding 1, whose row is R1.1.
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
                         "review-numbered-finding-dependencies")

        args = (self.plan, "R", self.document, "--session", self.REVIEWER, "--as", "reviewer")
        submit = ("verdict", self.document, "--plan", self.plan, "--row", "R",
                  "--session", self.REVIEWER, "--as", "reviewer")
        for dependencies, diagnostic in (
                (("Finding 2", "Finding 1"), "circular review dependency"),
                (("Finding 1",), "unknown or circular review dependency"),
                (("Finding 9",), "unknown or circular review dependency"),
                (("unknown-card",), "unknown or circular review dependency")):
            with self.subTest(dependencies=dependencies):
                write_verdict(dependencies)
                self.refused(diagnostic, "review-verdict", *args)
                self.refused(diagnostic, "submit", *submit)

        dependencies = ("D-1.", "Finding 1.", "Finding 2, D-1", "Finding 1")
        write_verdict(dependencies)
        self.accepted("review-verdict", *args)
        self.accepted("submit", *submit)
        recorded = self.tasks.read_text(encoding="utf-8")
        for n, depends in enumerate(dependencies, 1):
            self.assertEqual(recorded.count(f"| R1.{n} Fix edge {n} (blocking) |"), 1)
            self.assertIn(f"| R1.{n} Fix edge {n} (blocking) | N | {depends} |", recorded)
        self.check()

    def test_verdict_refiles_linked_manager_dispositions_at_round_limit(self):
        # Plan 122 R (#2686 7595712462): Finding 1's prose dependency was resolved into
        # I15, I16 in the manager's linked R1.1 disposition; Finding 2 still says Finding 1.
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        dependencies = (
            "a core decision on correcting a pushed plan branch",
            "Finding 1.", "none.", "none.")
        findings = [
            f"### Finding {n}. Fix edge {n}\n"
            f"Outcome: Fix edge {n}\nRoute: N\nScope: demo.py\nDepends on: {depends}\n"
            "Focused proof: python3 -m unittest test_demo\nBlocking: yes"
            for n, depends in enumerate(dependencies, 1)
        ]
        original = self.message(
            "HOLD", self.REVIEWER, "reviewer",
            f"HOLD — exact reviewed head {merge}.\n\n" + "\n\n".join(findings),
            "review-recorded-manager-dispositions")
        args = (self.plan, "R", self.document, "--session", self.REVIEWER, "--as", "reviewer")
        self.refused("R1.1: finding has unknown or circular review dependency",
                     "review-verdict", *args)

        # Model the already-filed historical verdict and the manager's summarized, merged rows.
        marker = f"<!-- otto:plan:{int(self.plan)}:review:R:round:1:verdict -->"
        link = self.append_receipt(original + "\n\n" + marker)
        recorded = self.tasks.read_text(encoding="utf-8")
        recorded = recorded.replace(
            f"reviewed: {self.base}...{merge} |",
            f"reviewed: {self.base}...{merge}; verdict: HOLD {link}; "
            "findings: R1.1,R1.2,R1.3,R1.4 |", 1)
        lines = recorded.splitlines(keepends=True)
        review_line = next(n for n, line in enumerate(lines) if line.startswith("| R Review"))
        recorded_dependencies = ("D-1", "R1.1", "none", "none")
        lines[review_line + 1:review_line + 1] = [
            f"| R1.{n} Manager disposition {n} ([review finding {n}]({link})) | N | "
            f"{depends} | summarized scope {n} | summarized proof {n} | [x] merged disposition |\n"
            for n, depends in enumerate(recorded_dependencies, 1)
        ]
        recorded = "".join(lines)
        manager_args = (self.plan, "R", self.document,
                        "--session", self.MANAGER, "--as", "manager")
        variants = (
            (recorded.replace(f"[review finding 1]({link})",
                              "[review finding 1](https://example.test/unrelated)", 1),
             "R1.1: finding has unknown or circular review dependency"),
            (recorded.replace("| N | D-1 | summarized scope 1 |",
                              "| N | missing-card | summarized scope 1 |", 1),
             "R1.1: finding has unknown or circular review dependency"),
            (recorded.replace("| N | D-1 | summarized scope 1 |",
                              "| N | R1.2 | summarized scope 1 |", 1),
             "circular review dependency"),
            (recorded.replace("| N | D-1 | summarized scope 1 |",
                              "| X | D-1 | summarized scope 1 |", 1),
             "finding R1.1 already exists with different card fields"),
        )
        for altered, diagnostic in variants:
            with self.subTest(diagnostic=diagnostic):
                self.assertNotEqual(altered, recorded)
                self.tasks.write_text(altered, encoding="utf-8")
                self.refused(diagnostic, "review-verdict", *manager_args)
        self.tasks.write_text(recorded, encoding="utf-8")
        self.accepted("review-verdict", *manager_args)
        closed = self.tasks.read_text(encoding="utf-8")
        self.assertIn("[x] rounds used: 1 of 1;", closed)
        for n in range(1, 5):
            self.assertIn(f"| R1.{n} Manager disposition {n} "
                          f"([review finding {n}]({link})) |", closed)
        self.check()

    def test_verdict_keeps_a_finding_row_a_recorded_ruling_rescoped(self):
        # Plan 136 RS1.1 and R1.3 (#4341 7757382364, 7757606322): a Lead ruling changed a
        # finding card after the review (route, dependencies, scope, outcome) and the row was
        # then disposed. Replaying the original verdict keeps a row whose Outcome cell records
        # that Lead's RULING; any other difference, or a dangling citation, still refuses.
        self.define()
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        proof = self.append_receipt(f"PROOF {merge}: python3 -m unittest test_demo: 1 passed")
        self.accepted("task-close", *self.close_args("D-1", ready, merge, proof))
        self.accepted("review-start", *self.review_args(self.REVIEWER, merge))
        fields = ("Scope: demo.py\nDepends on: none\nFocused proof: python3 -m unittest test_demo\n"
                  "Blocking: {}")
        findings = [
            "### Finding 1. Fix the edge\nOutcome: Fix the edge\nRoute: X\n"
            + fields.format("yes"),
            "### Finding 2. Note the edge\nOutcome: Note the edge\nRoute: S\n"
            + fields.format("no"),
            "### Finding 3. Keep the edge\nOutcome: Keep the edge\nRoute: N\n"
            + fields.format("no"),
        ]
        original = self.message(
            "HOLD", self.REVIEWER, "reviewer",
            f"HOLD — exact reviewed head {merge}.\n\n" + "\n\n".join(findings),
            "review-rescoped-findings")
        marker = f"<!-- otto:plan:{int(self.plan)}:review:R:round:1:verdict -->"
        link = self.append_receipt(original + "\n\n" + marker)
        ruling = self.append_receipt(self.message(
            "RULING", self.LEAD, "release-17-lead",
            "RULING R: R1.1 is declined; R1.2 moves to the App adapter.", "rescoped-finding-ruling"))
        self.document.write_text(original, encoding="utf-8")
        recorded = self.tasks.read_text(encoding="utf-8")
        recorded = recorded.replace(
            f"reviewed: {self.base}...{merge} |",
            f"reviewed: {self.base}...{merge}; verdict: HOLD {link}; "
            "findings: R1.1,R1.2,R1.3 |", 1)
        lines = recorded.splitlines(keepends=True)
        review_line = next(n for n, line in enumerate(lines) if line.startswith("| R Review"))
        rescoped = (
            f"| R1.1 Fix the edge elsewhere (blocking) rescoped by {ruling} | N | D-1 | "
            "disposition scope | disposition proof | declined: carried under the ruling |\n",
            # The reviewer's route; the outcome, scope and proof moved.
            f"| R1.2 Note the edge in the App adapter (nonblocking) rescoped by {ruling} | S | "
            "none | App adapter | App test | [x] SWN-2b accepted; evidence |\n",
            "| R1.3 Keep the edge (nonblocking) | N | none | demo.py | "
            "python3 -m unittest test_demo | [x] merged; claims left: none |\n",
        )
        lines[review_line + 1:review_line + 1] = rescoped
        recorded = "".join(lines)
        args = (self.plan, "R", self.document, "--session", self.MANAGER, "--as", "manager")
        unrecorded = (
            # A difference without the ruling mark: in the route, or in another card field.
            (recorded.replace(f" (blocking) rescoped by {ruling}", " (blocking)", 1),
             "finding R1.1 already exists with different card fields"),
            (recorded.replace(f" (nonblocking) rescoped by {ruling}", " (nonblocking)", 1),
             "finding R1.2 already exists with different card fields"),
            # The mark belongs in the Outcome cell, not anywhere else in the row.
            (recorded.replace(f" (blocking) rescoped by {ruling} | N | D-1 | disposition scope",
                              f" (blocking) | N | D-1 | disposition scope rescoped by {ruling}",
                              1),
             "finding R1.1 already exists with different card fields"),
            # A ruling that does not exist on this repository is not a record.
            (recorded.replace(ruling, ruling.rsplit("-", 1)[0] + "-999999", 1),
             "comment unavailable"),
            # The rescoped row's own dependencies are still validated.
            (recorded.replace(f" rescoped by {ruling} | N | D-1 | disposition scope",
                              f" rescoped by {ruling} | N | missing-card | disposition scope",
                              1),
             "R1.1: finding has unknown or circular review dependency"),
        )
        for altered, diagnostic in unrecorded:
            with self.subTest(diagnostic=diagnostic):
                self.assertNotEqual(altered, recorded)
                self.tasks.write_text(altered, encoding="utf-8")
                self.refused(diagnostic, "review-verdict", *args)
        self.tasks.write_text(recorded, encoding="utf-8")
        result = self.accepted("review-verdict", *args)
        self.assertEqual(result.posted, ())
        closed = self.tasks.read_text(encoding="utf-8")
        self.assertIn(f"[x] rounds used: 1 of 1; reviewer: {self.REVIEWER};", closed)
        self.assertIn(f"verdict: HOLD {link}; findings: R1.1,R1.2,R1.3 |", closed)
        # Every rescoped row is kept exactly as it was.
        review_line = next(n for n, line in enumerate(closed.splitlines(keepends=True))
                           if line.startswith("| R Review"))
        self.assertEqual(closed.splitlines(keepends=True)[review_line + 1:review_line + 4],
                         list(rescoped))

        # Completion reconciles the closed round with its linked verdict on the same terms.
        from otto_dev import (_dev_board, _dev_board_run, _dev_context, _dev_dependency_review,
                              _dev_task_row, _dev_verified_review_record)
        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        board = _dev_board(ctx)
        ranges = _dev_verified_review_record(
            self.workspace, ctx, board, _dev_task_row(ctx, "R"))
        self.assertEqual(ranges, [(self.REPOSITORY, merge)])
        # A nonblocking rescoped row still does not count as an open blocking finding, even open.
        opened = closed.replace("App test | [x] SWN-2b accepted; evidence |", "App test | [ ] |", 1)
        self.assertNotEqual(opened, closed)
        self.tasks.write_text(opened, encoding="utf-8")
        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        board = _dev_board(ctx)
        _dev_dependency_review(ctx, _dev_task_row(ctx, "R"), board,
                               _dev_board_run(self.workspace, board))
        tampered = closed.replace(f" (nonblocking) rescoped by {ruling}", " (nonblocking)", 1)
        self.tasks.write_text(tampered, encoding="utf-8")
        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        with self.assertRaisesRegex(ValueError, "R1.2: finding card fields differ"):
            _dev_verified_review_record(
                self.workspace, ctx, board, _dev_task_row(ctx, "R"))
        self.tasks.write_text(closed, encoding="utf-8")
        self.check()

    def test_rescoped_finding_cards_reconcile_on_their_plan_136_texts(self):
        # The reviewer's exact cards, RS1 Finding 1 (#4450 7669255025) and R Finding 3 (#4450
        # 7676398618), against the exact cells of the rows a recorded ruling later changed.
        self.define()
        self.claim()
        ruling = self.append_receipt(self.message(
            "RULING", self.LEAD, "release-17-lead",
            "RULING Plan 136: the RS1 disposition is approved as one re-scope.", "fit-ruling"))
        from otto_dev import _dev_context, _dev_finding_reconciled, _dev_verdict_document

        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))

        def card(text):
            message, verdict, findings = _dev_verdict_document(self.workspace, self.message(
                "HOLD", self.REVIEWER, "reviewer", "HOLD Plan 136 round 1 of 1.\n\n" + text,
                "fit-verdict"))
            finding = findings[0]
            blocking = finding["blocking"].casefold() in {"yes", "blocking", "true"}
            return finding, finding["outcome"] + (" (blocking)" if blocking else " (nonblocking)")

        def row(outcome, **cells):
            values = dict(task_id="RS1.1", route="N", depends_on="none", scope="", proof="")
            return SimpleNamespace(outcome=outcome, **{**values, **cells})

        # The reviewer's own card, as filed, needs no mark.
        finding, outcome = card(RS1_FINDING_1)
        self.assertTrue(_dev_finding_reconciled(
            ctx, row(outcome, route=finding["route"], depends_on=finding["depends on"],
                     scope=finding["scope"], proof=finding["focused proof"]),
            finding, outcome, False))
        # The Lead's ruling moved RS1.1 from route X with no dependency to a disposition of
        # three cards: only the row naming that ruling is kept.
        current = dict(depends_on="SWN-2b, SWN-4, SWN-4a", scope="disposition scope",
                       proof="disposition proof")
        self.assertTrue(_dev_finding_reconciled(
            ctx, row(f"{outcome} rescoped by {ruling}", **current), finding, outcome, False))
        self.assertFalse(_dev_finding_reconciled(ctx, row(outcome, **current), finding, outcome, False))

        # Filed as the round's third finding; parsed here on its own. Only its outcome changed.
        finding, outcome = card(R_FINDING_3.replace("## Finding 3.", "## Finding 1.", 1))
        self.assertTrue(_dev_finding_reconciled(
            ctx, row(f"{R1_3_OUTCOME} rescoped by {ruling}"), finding, outcome, False))
        self.assertFalse(_dev_finding_reconciled(ctx, row(R1_3_OUTCOME), finding, outcome, False))
        # A comment that is no ruling of the recorded Lead or orchestrator is not a record.
        verdict_link = self.append_receipt(self.message(
            "HOLD", self.REVIEWER, "reviewer", "HOLD Plan 136 R round 1 of 1.", "fit-verdict"))
        manager_ruling = self.append_receipt(self.message(
            "RULING", self.MANAGER, "manager", "RULING R1.3: keep the row.", "fit-manager-ruling"))
        for citation in (verdict_link, manager_ruling):
            with self.subTest(citation=citation):
                with self.assertRaisesRegex(ValueError, "is not a RULING or DECISION from the "
                                                       "recorded Lead or orchestrator"):
                    _dev_finding_reconciled(
                        ctx, row(f"{outcome} rescoped by {citation}"), finding, outcome, False)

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

    def test_completion_reads_dev_records_on_main_and_a_product_tip_on_the_release_branch(self):
        # Plan 137's shape: the lane brief records a plan branch per repository,
        # astrid-dev records land on main (agent/shared/pipeline.md) whatever the
        # release record's Cut at says, and the product repository landed by
        # direct merge with no plan PR at all.
        import subprocess

        self.define()
        branch = f"release/17/plan-{self.plan}"
        self.inputs.write_text(
            self.inputs.read_text(encoding="utf-8").replace(
                f"- **Release and landing:** {self.REPOSITORY}: {self.plan_branch} into main",
                f"- **Release and landing:** {self.REPOSITORY}: {branch} into main; "
                f"banodoco/astrid-agent: {branch} into release/17/main"),
            encoding="utf-8")
        self.plan_branch = branch
        self.accepted("plan-ready", self.plan)
        self.claim()
        self.reserve("D-1", self.WORKER)
        head, merge = self.candidate(self.base, self.WORKER, self.WORKER)
        ready = self.ready_proof("D-1", self.WORKER, head)
        state = self.state()
        self.actions_job(state, "90001", merge)
        self.set_state(state)
        self.accepted("task-close", *self.close_args(
            "D-1", ready, merge, f"https://github.com/{self.REPOSITORY}/actions/runs/90001"))

        # The product repository's checkout carries the same scratch DAG.
        agent = self.root.parent / "astrid-agent"
        agent.mkdir()

        def agent_git(*args):
            result = subprocess.run(["git", *args], cwd=agent, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result.stdout.strip()

        agent_git("init", "-q", "-b", "main")
        agent_git("remote", "add", "origin", "https://github.com/banodoco/astrid-agent.git")
        agent_git("fetch", "-q", str(self.root), "+refs/remotes/origin/*:refs/remotes/origin/*")
        self.accepted("review-start", self.plan, "R", "--session", self.MANAGER,
                      "--reviewer", self.REVIEWER, "--repository", self.REPOSITORY,
                      "--base", self.base, "--head", merge,
                      "--range", f"banodoco/astrid-agent={self.base}...{merge}={agent}")
        self.message("ACCEPT", self.REVIEWER, "reviewer",
                     f"ACCEPT — exact reviewed head {merge}.", "accept-landing")
        self.accepted("review-verdict", self.plan, "R", self.document,
                      "--session", self.REVIEWER, "--as", "reviewer")

        # The product plan tip is already on release/17/main; the recorded
        # astrid-dev Cut at does not contain the records merge.
        release_tip = self.git("commit-tree", self.git("rev-parse", f"{merge}^{{tree}}"),
                               "-p", merge, "-m", "release 17 main")
        self.git("update-ref", "refs/remotes/origin/release/17/main", release_tip)
        state = self.state()
        state["commit_repositories"] = {merge: [self.REPOSITORY]}
        state["pulls"]["4651"] = {
            "merged": True, "merge_commit_sha": merge,
            "head": {"ref": branch, "sha": merge, "repo": {"full_name": self.REPOSITORY}},
            "base": {"ref": "main", "repo": {"full_name": self.REPOSITORY}},
        }
        self.set_state(state)
        self.accepted("plan-complete", self.plan, "--session", self.MANAGER,
                      "--pr", f"https://github.com/{self.REPOSITORY}/pull/4651")
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        plan_text = (self.folder / "plan.md").read_text(encoding="utf-8")
        self.assertIn("**Status:** done", plan_text)
        self.assertIn(f"**Completion evidence:** "
                      f"https://github.com/banodoco/astrid-agent/compare/{merge}...{release_tip}; "
                      f"https://github.com/{self.REPOSITORY}/pull/4651", plan_text)
        self.check()

    def test_combined_review_closes_dependent_row_from_recorded_source(self):
        # Plan 94's final Release 17 review ran once as combined RS1/R round 2.
        # R must inherit that recorded verdict, not start a third review or invent R2 findings.
        self.define()
        self.claim()
        body = (f"HOLD — final combined RS1/R review of {self.base}.\n\n"
                "### Finding 1. Fix the edge\n"
                "Outcome: Fix the edge\nRoute: N\nScope: demo.py\nDepends on: D-1\n"
                "Focused proof: python3 -m unittest test_demo\nBlocking: yes\n\n"
                f"<!-- otto:plan:{self.plan}:review:RS1:round:2:verdict -->")
        # The legacy first combined round was marked under R, so no RS1 round-1 marker exists.
        self.message("HOLD", self.REVIEWER, "reviewer", body, "combined-round-2")
        verdict = self.append_receipt(self.document.read_text(encoding="utf-8"))
        source_progress = (
            f"[x] rounds used: 2 of 2; reviewer: {self.REVIEWER}; "
            f"repository: {self.REPOSITORY}; reviewed: {self.base}...{self.base}; "
            f"verdict: HOLD {verdict}; findings: RS1.1")
        lines = self.tasks.read_text(encoding="utf-8").splitlines()
        review = next(index for index, line in enumerate(lines)
                      if line.startswith("| R Review rounds"))
        lines[review:review + 1] = [
            "| RS1 Review round 2 (at most 2 rounds) | S | D-1 | read-only | "
            f"Inspect candidate | {source_progress} |",
            "| R Review rounds (at most 2 rounds); same combined RS1/R review | S | RS1 | "
            "read-only | Inspect candidate | blocked; rounds used: 1 of 2 |",
            "| RS1.1 Fix the edge (blocking) | N | D-1 | demo.py | "
            "python3 -m unittest test_demo | [x] merged; claims left: none |",
        ]
        self.tasks.write_text("\n".join(lines) + "\n", encoding="utf-8")
        args = (self.plan, "R", self.document, "--session", self.MANAGER,
                "--as", "manager", "--shared-row", "RS1")
        before = self.snapshot()
        dry = self.invoke("review-verdict", *args, dry_run=True)
        self.assertTrue(dry.ok, dry.render())
        self.assertEqual(dry.posted, ())
        self.assertEqual(self.snapshot(), before)
        comments = sum(len(items) for items in self.state()["comments"].values())
        result = self.accepted("review-verdict", *args)
        self.assertEqual(result.posted, ())
        self.assertEqual(comments, sum(len(items) for items in self.state()["comments"].values()))
        text = self.tasks.read_text(encoding="utf-8")
        self.assertEqual(text.count(source_progress), 2)

        # Completion verifies R through the exact source row, reviewer, marker and findings.
        from otto_dev import (_dev_board, _dev_context, _dev_task_row,
                              _dev_verified_review_record)
        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        ranges = _dev_verified_review_record(
            self.workspace, ctx, _dev_board(ctx), _dev_task_row(ctx, "R"))
        self.assertEqual(ranges, [(self.REPOSITORY, self.base)])
        self.tasks.write_text(text.replace("[x] merged; claims left: none", "[ ]", 1),
                              encoding="utf-8")
        open_finding = self.invoke("review-verdict", *args, dry_run=True)
        self.assertFalse(open_finding.ok, open_finding.render())
        self.assertIn("RS1.1: finding needs a merged or declined disposition",
                      open_finding.render())
        self.tasks.write_text(text.replace("RS1.1", "RS1.2"), encoding="utf-8")
        nonzero_offset = self.invoke("review-verdict", *args, dry_run=True)
        self.assertFalse(nonzero_offset.ok, nonzero_offset.render())
        self.assertIn("RS1: missing earlier review verdict for finding IDs",
                      nonzero_offset.render())
        self.tasks.write_text(text, encoding="utf-8")
        # Tamper R only; the RS1 source remains authoritative.
        source, target = text.split("| R Review", 1)
        target = target.replace(f"reviewer: {self.REVIEWER}; repository:",
                                "reviewer: another-reviewer; repository:", 1)
        self.tasks.write_text(source + "| R Review" + target, encoding="utf-8")
        ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
        with self.assertRaisesRegex(ValueError, "same combined review record"):
            _dev_verified_review_record(
                self.workspace, ctx, _dev_board(ctx), _dev_task_row(ctx, "R"))

    def test_completion_accepts_a_lead_waived_review_row(self):
        # A Lead or Owner may close a review row with no round started: the ticked Progress states
        # `waived` and cites the ruling it rests on (Plan 135 R row, RULING R345.1). A bare
        # `rounds used: 0 of 1` cell is not a waiver and is still refused.
        self.define()
        self.claim()
        from otto_dev import (_dev_board, _dev_context, _dev_task_row,
                              _dev_verified_review_record)

        def verified():
            ctx = _dev_context(self.workspace, SimpleNamespace(plan=self.plan))
            return _dev_verified_review_record(
                self.workspace, ctx, _dev_board(ctx), _dev_task_row(ctx, "R"))

        with self.assertRaisesRegex(ValueError, "R: review has no started round"):
            verified()
        text = self.tasks.read_text(encoding="utf-8")
        waived = text.replace(
            "| rounds used: 0 of 1 |",
            "| [x] rounds used: 0 of 1 — waived/subsumed post-freeze "
            "(RULING R345.1, 24 Dec 2026); plan is non-gating |")
        self.assertNotEqual(waived, text)
        self.tasks.write_text(waived, encoding="utf-8")
        self.assertEqual(verified(), [])
        bare = waived.replace(
            "[x] rounds used: 0 of 1 — waived/subsumed post-freeze "
            "(RULING R345.1, 24 Dec 2026); plan is non-gating",
            "[x] rounds used: 0 of 1 — closed early")
        self.tasks.write_text(bare, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "R: review has no started round"):
            verified()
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
        # A linked manager disposition may summarize the reviewer's wording; completion
        # reconciles that recorded disposition rather than requiring identical card text.
        link = re.search(r"\bverdict: HOLD ([^\s;,)<]+)", original)[1]
        dispositions = original
        for n in (1, 2):
            row = re.search(rf"(?m)^\| R1\.{n} .+$", dispositions)[0]
            progress = row.split("|")[-2].strip()
            disposition = (
                f"| R1.{n} Manager disposition {n} ([review finding {n}]({link})) | N | D-1 | "
                f"summarized scope {n} | summarized proof {n} | {progress} |")
            dispositions = dispositions.replace(row, disposition, 1)
        self.tasks.write_text(dispositions, encoding="utf-8")
        self.accepted("plan-complete", *complete)
        self.assertEqual(self.state()["issues"][0]["state"], "closed")
        self.assertIn("**Status:** done", (self.folder / "plan.md").read_text(encoding="utf-8"))
        self.check()

    def move_fixture(self, boards=(17, 18)):
        """Release 17 and 18 pages with the owner's ruling; a Lead board for each release in
        `boards`. Release 17's is opened by hand, its title repeated ahead of the header."""
        from otto.boards import BoardMessage, format_message

        self.define()
        source = self.releases / "17.md"
        target = self.releases / "18.md"
        ruling = f"owner, 1 Dec 2026: Plan {self.plan} moves to Release 18."
        text = source.read_text(encoding="utf-8").replace("## Rulings\n",
            f"## Rulings\n\n- {ruling}\n", 1)
        source.write_text(text, encoding="utf-8")
        state = self.state()
        for release in boards:
            number = state["next_issue"]
            state["next_issue"] += 1
            header = format_message(BoardMessage(
                run=f"release-{release}", message_id=f"board-{release}",
                from_role="lead", to_role="all", message_type="STATUS",
                reply_to=None, body="Scratch release board.",
                from_session=self.LEAD, to_session="all"),
                extra_types=self.workspace.config.board_type_extensions)
            title = f"board: release {release} lead"
            state["issues"].append({"number": number, "state": "open", "title": title,
                                    "body": f"{title}\n{header}" if release == 17 else header})
            state["comments"][str(number)] = []
        self.set_state(state)
        args = (self.plan, "--session", self.LEAD, "--to", "18", "--date", "1 Dec 2026",
                "--continue", "fresh")
        return source, target, ruling, args

    def test_move_posts_to_a_receiving_release_with_no_lead_board_yet(self):
        _, target, ruling, args = self.move_fixture(boards=(17,))
        self.accepted("plan-move", *args, "--ruling", ruling)
        self.assertIn(f"[Plan {self.plan}]", target.read_text(encoding="utf-8"))
        self.assertEqual(sum(len(items) for items in self.state()["comments"].values()), 1)
        self.check()

    def test_move_refuses_when_the_source_lead_board_is_missing(self):
        _, _, ruling, args = self.move_fixture(boards=(18,))
        self.refused_role("expected exactly one recorded board 'board: release 17 lead'",
                          "plan-move", *args, "--ruling", ruling)

    def test_move_projects_release_carry_before_posting(self):
        source, target, ruling, args = self.move_fixture()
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

    def test_move_posts_to_the_lead_boards_when_the_plan_records_its_own_board(self):
        """The Lead boards are found by title: a plan's recorded board link (Plan 125's
        `Plan board, Plan 125: #3168`) names the plan's board, not a Lead board."""
        _, target, ruling, args = self.move_fixture()
        state = self.state()
        number = state["next_issue"]
        state["next_issue"] += 1
        state["issues"].append({"number": number, "state": "open", "body": "Plan board.",
                                "title": f"board: release 17 plan {self.plan}"})
        state["comments"][str(number)] = []
        self.set_state(state)
        self.inputs.write_text(self.inputs.read_text(encoding="utf-8").replace(
            "- **Check-ins:**", f"- **Board:** https://github.com/{self.REPOSITORY}/issues/{number}\n"
            "- **Check-ins:**", 1), encoding="utf-8")
        self.accepted("plan-move", *args, "--ruling", ruling)
        self.assertIn("(from Release 17, owner, 1 Dec 2026; continue fresh)", target.read_text(encoding="utf-8"))
        comments = self.state()["comments"]
        self.assertEqual(comments[str(number)], [])
        self.assertEqual(sum(len(items) for items in comments.values()), 2)

    def test_move_strips_the_destination_markers_on_the_moved_plans_rows(self):
        """A row carried to the destination already (`Release 18 (…) — `) would name the plan's own
        release once the plan moves there, which release-carry refuses. The move drops that prefix
        and keeps everything else, so each row reads closed or open exactly as before."""
        import board_health
        from otto_dev import (_DEV_HOLDER, _DEV_RECORDED_HOLD, _dev_closed, _dev_rows,
                              _dev_unclaimed_progress)

        source, target, ruling, args = self.move_fixture()
        sha = "a" * 40
        marker = "Release 18 (Lead, 6 Dec 2026; continue fresh) — "
        closed = (f"[x] {marker}merged {sha}; READY-PROOF "
                  "https://github.com/banodoco/astrid-dev/issues/1#issuecomment-1001; "
                  "proof https://github.com/banodoco/astrid-dev/actions/runs/9; claims left: none")
        cells = {
            "D-1": f"{marker}[ ] not started; $0 CPU-only",
            "D-2": closed,
            "D-3": f"{marker}[ ] not started; holder: worker-wf3-test",
            "D-4": "Release 18 (Lead RULING 7607395725, 11 Dec 2026) — [ ] waiting on the owner: a venue",
            "D-5": "Release 19 (owner, 1 Dec 2026; continue fresh) — [ ] not started",
        }
        rows = "".join(f"| {card} Demo part | N | — | demo.py | python3 -m unittest test_demo | {cell} |\n"
                       for card, cell in cells.items())
        original = self.tasks.read_text(encoding="utf-8").replace(
            "| D-1 Build demo | N | — | demo.py | python3 -m unittest test_demo | [ ] |\n", rows, 1)
        self.tasks.write_text(original, encoding="utf-8")
        before = {row.task_id: row.progress for row in _dev_rows(original)}
        self.accepted("plan-move", *args, "--ruling", ruling)
        moved = self.tasks.read_text(encoding="utf-8")
        after = {row.task_id: row.progress for row in _dev_rows(moved)}
        self.assertEqual(after, {
            **before,
            "D-1": "[ ] not started; $0 CPU-only",
            "D-2": closed.replace(marker, "", 1),
            "D-3": "[ ] not started; holder: worker-wf3-test",
            "D-4": "[ ] waiting on the owner: a venue",
        })
        # Only those Progress cells changed, byte for byte.
        self.assertEqual(moved, original.replace(marker, "").replace(
            "Release 18 (Lead RULING 7607395725, 11 Dec 2026) — ", ""))
        def reads(card, progress):
            """Closed, held, on hold or open, in the order `task claim` asks; and board health's tick."""
            row = SimpleNamespace(task_id=card, progress=progress)
            held = _DEV_HOLDER.search(progress)
            hold = None if held else _DEV_RECORDED_HOLD.match(progress)
            state = ("closed" if _dev_closed(row) else f"held by {held[1]}" if held
                     else f"hold {hold[1]} {hold[2].strip()}" if hold
                     else "open" if _dev_unclaimed_progress(progress) else "not a claimable cell")
            return state, board_health._done(progress)

        expected = {"D-1": "open", "D-2": "closed", "D-3": "held by worker-wf3-test",
                    "D-4": "hold waiting on the owner: a venue", "D-5": "open", "R": "not a claimable cell"}
        for card in before:
            with self.subTest(card=card):
                self.assertEqual(reads(card, after[card]), reads(card, before[card]))
                self.assertEqual(reads(card, after[card])[0], expected[card])
        self.assertIn("(from Release 17, owner, 1 Dec 2026; continue fresh)", target.read_text(encoding="utf-8"))
        self.check()


class DevTaskPulseLaneTests(unittest.TestCase):
    def setUp(self):
        from unittest import mock

        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.workspace = SimpleNamespace(root=Path(root.name))
        self.releases = self.workspace.root / get_workspace().relative_path("releases")
        self.releases.mkdir(parents=True)
        for release, cap in ((17, 9), (18, 4)):
            (self.releases / f"{release}.md").write_text(
                f"**State:** Draft\n- **ChatGPT account:** at most {cap} open writers.\n", encoding="utf-8")
        split = mock.patch("otto_dev._dev_split_active_plans", return_value=([], [1]))
        split.start()
        self.addCleanup(split.stop)

    def brief(self, release, name, listed):
        path = self.releases / str(release) / "briefs" / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"**Lane:** {name}\n**Releases:** {listed}\n\n## Roles\n\n"
                        "- **Dispatcher:** `dp`. Plans: 1. At most 2 open writers and 1 new starts per tick.\n",
                        encoding="utf-8")
        return path.relative_to(self.workspace.root).as_posix()

    def pulse(self, lane, release=None):
        from task_flow import task_pulse_lines

        return task_pulse_lines(self.workspace, SimpleNamespace(lane=lane, release=release, hours=1))

    def test_explicit_lane_outside_default_release_uses_its_own_cap(self):
        path = self.brief(18, "portable", "18")
        for lane in (path, "portable"):
            with self.subTest(lane=lane):
                lines = self.pulse(lane)
                self.assertIn("open 0 of 4", lines[1])
                self.assertTrue(any(line.startswith("lane portable:") for line in lines))
        with self.assertRaisesRegex(ValueError, "release 17"):
            self.pulse(path, release=17)
        with self.assertRaisesRegex(ValueError, "release 17"):
            self.pulse(None)

    def test_continuing_lane_prefers_default_unless_release_is_given(self):
        self.brief(16, "core", "16, continuing in 17, continuing in 18")
        self.assertIn("open 0 of 9", self.pulse("core")[1])
        self.assertIn("open 0 of 4", self.pulse("core", release="18")[1])

    def test_duplicate_lane_name_needs_a_path_or_release(self):
        self.brief(17, "core", "17")
        path = self.brief(18, "core", "18")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.pulse("core")
        self.assertIn("open 0 of 4", self.pulse(path)[1])
        self.assertIn("open 0 of 9", self.pulse("core", release=17)[1])

    def flow(self, release=None):
        from task_flow import task_flow_lines

        return task_flow_lines(self.workspace, SimpleNamespace(lane=None, release=release, hours=1))

    def test_flow_reads_the_named_release_and_its_account_cap(self):
        self.brief(17, "core", "17")
        self.brief(18, "portable", "18")
        default = self.flow()
        self.assertEqual([line for line in default if line.startswith("lane ")], ["lane core"])
        self.assertIn("account cap 9", default[-1])
        named = self.flow(release=18)
        self.assertEqual([line for line in named if line.startswith("lane ")], ["lane portable"])
        self.assertIn("account cap 4", named[-1])

    def test_flow_and_pulse_commands_take_release(self):
        from unittest import mock
        from astrid_dev import _run_task_flow
        import contextlib
        import io
        import task_flow

        seen = []
        record = lambda workspace, options: seen.append(options) or ["ok"]
        with mock.patch("otto.config.load_workspace", return_value=self.workspace), \
                mock.patch.object(task_flow, "task_flow_lines", record), \
                mock.patch.object(task_flow, "task_pulse_lines", record), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(_run_task_flow(self.workspace.root, ["--release", "18"]), 0)
            self.assertEqual(_run_task_flow(self.workspace.root, []), 0)
            self.assertEqual(_run_task_flow(self.workspace.root, ["--lane", "core", "--release", "17"], pulse=True), 0)
            for bad in (["--release"], ["--release", "x"], ["--release", "0"], ["--release", "17", "--release", "18"]):
                self.assertEqual(_run_task_flow(self.workspace.root, bad), 2, bad)
        self.assertEqual([(o.lane, o.release) for o in seen], [(None, 18), (None, None), ("core", 17)])
        self.assertIn("[--release N]", err.getvalue())


class DevReportHelpTests(unittest.TestCase):
    def test_group_and_action_help_discover_reports_without_a_workspace(self):
        from contextlib import redirect_stdout
        from io import StringIO
        import astrid_dev

        for group, actions in (("task", ("pulse", "flow", "ready", "landing-scope")),
                               ("release", ("contributions", "contribution-request"))):
            for action in (None, *actions):
                args = [group] + ([action] if action else []) + ["--help"]
                with self.subTest(args=args), redirect_stdout(StringIO()) as output:
                    try:
                        code = astrid_dev.main(args, root=Path("no-such-workspace"))
                    except SystemExit as exc:
                        code = exc.code
                    self.assertEqual(code, 0)
                    for name in (actions if action is None else [action]):
                        self.assertIn(name, output.getvalue())


class DevTaskFlowReadTests(unittest.TestCase):
    """Flow and pulse share the read-once scope used by task ready, across the whole command."""

    def measure_reads(self, function):
        import contextlib
        from collections import Counter
        from datetime import datetime, timezone
        from unittest import mock
        import otto_dev
        import release_contributions
        import task_flow

        calls = Counter()
        board_endpoint = "/repos/banodoco/astrid-dev/issues/10"
        comments_endpoint = board_endpoint + "/comments?page=1"
        board = {"number": 10, "comments": 0}
        ctx = SimpleNamespace(number=1, lane={"lane": "core"}, rows=[])

        def send(method, endpoint, payload=None):
            calls[method, endpoint] += 1
            return {}

        def fake_board(context):
            otto_dev._dev_api("GET", board_endpoint)
            return board

        def fake_comments(context, board):
            otto_dev._dev_api("GET", comments_endpoint)
            return ()

        def fake_ready_run(workspace, args):
            # The nested task-ready query needs the same board evidence as lane_flow.
            nested_board = otto_dev._dev_board(ctx)
            otto_dev._dev_comments(ctx, nested_board)
            return []

        with contextlib.ExitStack() as stack:
            for patch in (
                    mock.patch.object(task_flow, "lane_briefs", return_value=[(Path("core.md"), "brief")]),
                    mock.patch.object(task_flow, "account_cap", return_value=None),
                    mock.patch.object(release_contributions, "collect", return_value=[]),
                    mock.patch.object(release_contributions, "flags", return_value=[]),
                    mock.patch.object(otto_dev, "_dev_api_send", side_effect=send),
                    mock.patch.object(otto_dev, "_dev_lane_limits", return_value=([1], 3, 1, "")),
                    mock.patch.object(otto_dev, "_dev_split_active_plans", return_value=([1], [])),
                    mock.patch.object(otto_dev, "_dev_context", return_value=ctx),
                    mock.patch.object(otto_dev, "_dev_board", side_effect=fake_board),
                    mock.patch.object(otto_dev, "_dev_comments", side_effect=fake_comments),
                    mock.patch.object(otto_dev, "_dev_board_posts", return_value=[]),
                    mock.patch.object(otto_dev, "_dev_role_ids", return_value=set()),
                    mock.patch.object(otto_dev, "_dev_push_repositories",
                                      return_value=["banodoco/astrid-dev"]),
                    mock.patch.object(otto_dev, "_dev_done_cards", return_value=set()),
                    mock.patch.object(otto_dev, "_dev_task_ready_run", side_effect=fake_ready_run)):
                stack.enter_context(patch)
            args = SimpleNamespace(lane=None, hours=24, now=datetime(2026, 12, 10, tzinfo=timezone.utc),
                                   release=17)
            function(SimpleNamespace(), args)
        return calls

    def test_flow_and_pulse_read_each_board_endpoint_once(self):
        from collections import Counter
        import task_flow

        expected = Counter({
            ("GET", "/repos/banodoco/astrid-dev/issues/10"): 1,
            ("GET", "/repos/banodoco/astrid-dev/issues/10/comments?page=1"): 1,
        })
        for function in (task_flow.task_flow_lines, task_flow.task_pulse_lines):
            with self.subTest(function=function.__name__):
                self.assertEqual(self.measure_reads(function), expected)


class DevBulletedReadyProofTests(unittest.TestCase):
    """CR-4 and CR-3d (Plan 128) posted a two-repository READY-PROOF as one comment with a bullet per
    repository; accept read one repository per comment and refused it (#2696 TOOL-FAULT)."""

    BODY = (
        "READY-PROOF CR-3d\n"
        "- banodoco/astrid-runtime task/128/CR-3d " + "b" * 40 + " \u2014 [CI 1](https://github.com/banodoco/astrid-runtime/actions/runs/1), 1,391 passed.\n"
        "- banodoco/astrid-agent task/128/CR-3d " + "a" * 40 + " \u2014 [CI 2](https://github.com/banodoco/astrid-agent/actions/runs/2), 27 passed.\n\n"
        "claims left: merged-tree proof.\n")

    def test_each_repository_takes_its_own_block_in_turn(self):
        import otto_dev

        first = otto_dev._dev_ready_bulleted(self.BODY)
        self.assertTrue(first.startswith("READY-PROOF CR-3d banodoco/astrid-runtime task/128/CR-3d " + "b" * 40))
        self.assertTrue(otto_dev._DEV_READY_PROOF.search(first))
        second = otto_dev._dev_ready_bulleted(self.BODY, ("banodoco/astrid-runtime",))
        self.assertTrue(second.startswith("READY-PROOF CR-3d banodoco/astrid-agent task/128/CR-3d " + "a" * 40))
        match = otto_dev._DEV_READY_PROOF.search(second)
        self.assertEqual(match[3], "a" * 40)
        self.assertIn("merged-tree proof", match[5])
        self.assertIsNone(otto_dev._dev_ready_bulleted(
            self.BODY, ("banodoco/astrid-runtime", "banodoco/astrid-agent")))

    def test_a_one_bullet_proof_is_read(self):
        import otto_dev

        body = ("READY-PROOF EA-3c\n"
                "- astrid-agent release/18/ea3c-parity-fixture " + "c" * 40 + " hosted Lanes run 9: witness PASSED.\n"
                "claims left: (1) one timeout id unconfirmed until a rerun.\n")
        block = otto_dev._dev_ready_bulleted(body)
        self.assertTrue(block.startswith("READY-PROOF EA-3c banodoco/astrid-agent release/18/ea3c-parity-fixture "))
        match = otto_dev._DEV_READY_PROOF.search(block)
        self.assertEqual(match[3], "c" * 40)
        self.assertIn("unconfirmed until a rerun", match[5])

    def test_a_single_block_proof_is_not_rewritten(self):
        import otto_dev

        self.assertIsNone(otto_dev._dev_ready_bulleted(
            "READY-PROOF banodoco/astrid-agent task/1/X " + "a" * 40 + " 1 passed claims left: none"))


class DevTaskReadyHoldersTests(unittest.TestCase):
    """`task ready --held/--free/--lane` reads: holder states from plan-board posts, and capacity."""
    PLAN, ORCH, DISPATCHER = 66, "h3-orchestrator", "h3-deployer"

    def setUp(self):
        from datetime import datetime, timezone
        self.now = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        self.next_id = 1000
        self.comments = []

    def post(self, kind, sender, to="h3-orchestrator", reply_to="none", body="", minutes_ago=10, from_="worker"):
        from datetime import timedelta
        self.next_id += 1
        text = (f"run: r\nmessage_id: m{self.next_id}\nfrom: {from_}\nfrom_session: {sender}\nto: manager\n"
                f"to_session: {to}\ntype: {kind}\nreply_to: {reply_to}\n\n{body}")
        self.comments.append({"id": self.next_id, "body": text,
                              "created_at": (self.now - timedelta(minutes=minutes_ago)).isoformat()})
        return str(self.next_id)

    def reserve(self, card, holder, chat=True, minutes_ago=30):
        marker = f"<!-- otto:plan:{self.PLAN}:task:{card}:holder:{holder} -->"
        reservation = self.post("STATUS", self.DISPATCHER, body=f"RESERVATION {card} holder: {holder}\n\n{marker}",
                                minutes_ago=minutes_ago)
        if chat:
            self.post("ACK", self.DISPATCHER, reply_to=reservation, body="chat: https://chatgpt.com/c/x\nbase: abc123",
                      minutes_ago=minutes_ago - 1)
        return reservation

    def blocked_id(self, holder):
        return next(str(c["id"]) for c in reversed(self.comments) if f"from_session: {holder}\n" in c["body"]
                    and "type: BLOCKED" in c["body"])

    def states(self):
        from otto_dev import _dev_board_posts, _dev_holder_states
        found = _dev_holder_states(_dev_board_posts(self.comments), self.PLAN, {self.ORCH}, self.now)
        return {item["card"]: item for item in found}

    def test_task_ready_held_shows_each_state(self):
        self.reserve("A-1", "h-a1", chat=False)
        self.reserve("A-2", "h-a2")
        self.reserve("A-3", "h-a3", minutes_ago=300)
        self.reserve("A-4", "h-a4")
        self.post("BLOCKED", "h-a4", body="BLOCKED A-4 need a ruling")
        self.reserve("A-5", "h-a5")
        self.post("READY-PROOF", "h-a5", body="READY-PROOF")
        self.reserve("A-6", "h-a6", minutes_ago=300)
        self.post("MESSAGE", self.DISPATCHER, to="h-a6", body="post STATUS now")
        found = self.states()
        self.assertEqual({card: item["state"] for card, item in found.items()},
                         {"A-1": "unstarted", "A-2": "active", "A-3": "stale", "A-4": "blocked",
                          "A-5": "proof", "A-6": "nudged"})
        self.assertEqual((found["A-2"]["chat"], found["A-2"]["base"]), ("https://chatgpt.com/c/x", "abc123"))

    def test_hourly_pulse_flags_only_proofs_still_waiting_even_across_the_window(self):
        from otto_dev import _dev_board_posts
        from task_flow import flow_stats, lane_flags

        self.reserve("A-1", "h-a1", minutes_ago=160)
        self.post("READY-PROOF", "h-a1", body="READY-PROOF", minutes_ago=135)
        self.post("RESUME", self.ORCH, to="h-a1", body="go", minutes_ago=60)
        self.reserve("A-2", "h-a2", minutes_ago=100)
        self.post("READY-PROOF", "h-a2", body="READY-PROOF", minutes_ago=90)
        for hours in (1, 3):
            stats = flow_stats(_dev_board_posts(self.comments), self.PLAN, {self.ORCH}, self.now, hours=hours)
            self.assertEqual(stats["open_proof_waits"], [90])
            lane = dict(stats, plans={self.PLAN: stats}, open=1, cap=1, free=0, ready=0)
            self.assertIn("PROOF WAITING: 1 READY-PROOF", " ".join(lane_flags(lane, hours)))

    def test_inactive_queue_does_not_recommend_activation_or_filling_slots(self):
        from task_flow import lane_flags

        flags = lane_flags({"inactive": [140, 141], "plans": {}, "free": 4, "ready": 0}, 1)
        self.assertEqual(len(flags), 1)
        self.assertIn("standby", flags[0])
        self.assertNotIn("run plan claim", flags[0])

    def test_pulse_counts_distinct_cards_by_plan_and_reports_incomplete_coverage(self):
        from task_flow import _pulse_cards

        def event(card, what):
            return {"card": card, "what": what}

        plans = {142: {"events": [event("A", "started"), event("A", "released"),
                                  event("A", "started"), event("A", "merged")]},
                 141: {"events": [event("B", "claimed by worker")]},
                 140: {"events": [event("A", "started"), event("A", "READY-PROOF")]}}
        self.assertEqual(_pulse_cards(plans), "  distinct cards (active plans): started 2 (142/A, 140/A), "
                         "repeat starts 1, accepted 1 (142/A)")
        plans[143] = {"board_error": "offline"}
        self.assertIn("partial, unknown plans 143", _pulse_cards(plans))
        self.assertIn("started 0, repeat starts 0, accepted 0", _pulse_cards({141: plans[141]}))

    def test_task_pulse_lists_what_happened_per_plan_and_flags_each_level(self):
        from otto_dev import _dev_board_posts
        from task_flow import flow_stats, lane_flags, render_pulse

        # A-1: claimed, started, blocked, answered, proof, merged, all inside the 3 h window.
        a1 = self.reserve("A-1", "h-a1", minutes_ago=170)
        self.post("BLOCKED", "h-a1", body="BLOCKED A-1 need a ruling", minutes_ago=150)
        self.post("RULING", self.ORCH, to="h-a1", reply_to=self.blocked_id("h-a1"), body="RULING go", minutes_ago=140)
        self.post("READY-PROOF", "h-a1", body="READY-PROOF", minutes_ago=100)
        self.post("MERGED", self.DISPATCHER, reply_to=a1, body="MERGED A-1\n", minutes_ago=90)
        # A-2: started by its own ACK (a manager-lane chat), then silent: stale.
        a2 = self.reserve("A-2", "h-a2", chat=False, minutes_ago=400)
        self.post("ACK", "h-a2", reply_to=a2, body="chat: https://chatgpt.com/c/own", minutes_ago=399)
        # Outside the window: counts nothing.
        self.reserve("A-3", "h-a3", minutes_ago=500)
        self.post("RELEASE", self.DISPATCHER, body="RELEASE A-3 holder: h-a3", minutes_ago=400)
        stats = flow_stats(_dev_board_posts(self.comments), self.PLAN, {self.ORCH}, self.now, hours=3)
        self.assertEqual([(e["card"], e["what"]) for e in stats["events"]],
                         [("A-1", "claimed by h-a1"), ("A-1", "started"), ("A-1", "BLOCKED"),
                          ("A-1", "RULING from the orchestrator"), ("A-1", "READY-PROOF"), ("A-1", "merged")])
        self.assertEqual({k: stats[k] for k in ("started", "proofs", "accepted", "blocked", "answered", "released")},
                         {"started": 1, "proofs": 1, "accepted": 1, "blocked": 1, "answered": 1, "released": 0})
        stats["ready"] = 2
        lane = {"name": "h3", "cap": 1, "plans": {self.PLAN: stats}, "states": stats["states"], "ready": 2,
                "open": 2, "free": 0, "proof_to_merge": stats["proof_to_merge"],
                "proof_waits": stats["proof_waits"], **{k: stats[k] for k in
                                                        ("started", "proofs", "accepted", "blocked", "answered", "released")}}
        text = "\n".join(render_pulse([lane], self.now, 3, cap=1))
        self.assertIn("release: started 1, proofs 1, accepted 1, blocked 1, answered 1, released 0; open 2 of 1", text)
        self.assertIn("FLAG over the account cap: 2 open of 1", text)
        self.assertIn("FLAG h3: OVER CAP: 2 open of 1", text)
        self.assertIn("FLAG h3: SILENT CHATS: A-2", text)
        self.assertIn(f"  plan {self.PLAN}: started 1,", text)
        self.assertIn("A-2 stale", text)
        short = "\n".join(render_pulse([lane], self.now, 3, events=1))
        self.assertIn(f"distinct cards (active plans): started 1 ({self.PLAN}/A-1), "
                      f"repeat starts 0, accepted 1 ({self.PLAN}/A-1)", short)
        self.assertIn("    09:30 A-1 BLOCKED", text)
        self.assertIn("    10:30 A-1 merged", text)
        # A free slot beside ready work with no start is the idle-capacity fault.
        lane.update(open=0, free=1, started=0)
        self.assertIn("IDLE SLOTS: 1 free and 2 ready", "\n".join(render_pulse([lane], self.now, 3)))
        # Every flag names who clears it; an empty queue names the cards waiting on a hand check.
        self.assertTrue(all(" — orchestrator: " in flag or " — dispatcher: " in flag
                            for flag in lane_flags(lane, 3)), lane_flags(lane, 3))
        lane.update(ready=0, hand=["CS-4"])
        self.assertIn("EMPTY QUEUE: no READY card for a free slot; waiting only on a hand check: CS-4 — "
                      "orchestrator: card check (step 4)", "\n".join(render_pulse([lane], self.now, 3)))

    def test_explicit_chat_correction_preserves_proof_and_activity(self):
        # #2822/7635384878 corrects the dispatcher's own start after a session handoff.
        reservation = self.reserve("A-1", "h-a1", chat=False)
        ack = self.post("ACK", self.DISPATCHER, reply_to=reservation,
                        body="chat: https://chatgpt.com/c/83eb\nbase: org/repo", minutes_ago=29)
        self.post("READY-PROOF", "h-a1", body="READY-PROOF OK", minutes_ago=20)
        before = self.states()["A-1"]
        self.assertEqual(before["state"], "proof")
        new = "chat: https://chatgpt.com/c/83ed\nbase: " + "a" * 40
        correction = f"CORRECTION to #2822/{ack} only.\n{new}"
        for reply, body in [(reservation, new), ("999", correction),
                            (reservation, correction.replace(ack, "999")),
                            (reservation, correction.replace("chat:", "old:")),
                            (reservation, correction + "\nbase: org/repo")]:
            self.post("ACK", "new-session", reply_to=reply, body=body)
        self.post("ACK", "other", reply_to=reservation, body=correction)
        self.comments[-1]["body"] = self.comments[-1]["body"].replace("from: worker", "from: unrelated")
        self.assertEqual(self.states()["A-1"], before)
        self.post("ACK", "new-session", reply_to=reservation, body=correction)
        self.assertEqual(self.states()["A-1"], dict(before, chat="https://chatgpt.com/c/83ed", base="a" * 40))

    def test_start_correction_alone_cannot_start_a_chat_or_clear_a_nudge(self):
        reservation = self.reserve("A-1", "h-a1", chat=False)
        new = "chat: https://chatgpt.com/c/83ed\nbase: " + "a" * 40
        self.post("ACK", self.DISPATCHER, reply_to=reservation, body=f"CORRECTION to #2822/999.\n{new}")
        self.assertEqual(self.states()["A-1"]["state"], "unstarted")
        ack = self.post("ACK", self.DISPATCHER, reply_to=reservation, minutes_ago=9,
                        body="chat: https://chatgpt.com/c/83eb\nbase: old")
        self.post("MESSAGE", self.DISPATCHER, to="h-a1", minutes_ago=8)
        prior = self.states()["A-1"]
        self.assertEqual(prior["state"], "nudged")
        self.post("ACK", self.DISPATCHER, reply_to=reservation, body=f"CORRECTION to #2822/{ack}.\n{new}",
                  minutes_ago=1)
        self.assertEqual(self.states()["A-1"], dict(prior, chat="https://chatgpt.com/c/83ed", base="a" * 40))

    def test_first_start_ack_discards_only_messages_before_this_chat_started(self):
        # RS1.8 (#3162 7639859893): a role held the reservation, but its session posted
        # the start. A MESSAGE to that role while it had no chat was not a writer nudge.
        reservation = self.reserve("A-1", self.ORCH, chat=False, minutes_ago=180)
        self.post("MESSAGE", self.DISPATCHER, to=self.ORCH, body="other card", minutes_ago=90)
        ack = "chat: https://chatgpt.com/c/fresh\nbase: abc123"
        self.post("ACK", "session-1", reply_to="999", body=ack, minutes_ago=8)
        self.assertEqual(self.states()["A-1"]["state"], "unstarted")
        self.post("ACK", "session-1", reply_to=reservation, body=ack, minutes_ago=7)
        found = self.states()["A-1"]
        self.assertEqual((found["state"], found["chat"], found["base"]),
                         ("active", "https://chatgpt.com/c/fresh", "abc123"))
        self.post("MESSAGE", self.DISPATCHER, to=self.ORCH, body="post STATUS now", minutes_ago=6)
        nudged = self.states()["A-1"]
        self.assertEqual(nudged["state"], "nudged")
        for sender, reply in (("session-1", reservation), (self.ORCH, "999"), (self.ORCH, f"m{reservation}")):
            self.post("ACK", sender, reply_to=reply, body=ack, minutes_ago=2)
            self.assertEqual(self.states()["A-1"], nudged)
        self.post("STATUS", self.ORCH, body="working", minutes_ago=1)
        self.assertEqual(self.states()["A-1"]["state"], "active")

    def test_start_ack_preserves_stops_and_duplicate_does_not_refresh_a_stale_chat(self):
        for card, holder, stop in (("A-1", "h-a1", "READY-PROOF"), ("A-2", "h-a2", "BLOCKED")):
            reservation = self.reserve(card, holder, chat=False, minutes_ago=120)
            self.post(stop, holder, body=stop, minutes_ago=90)
            self.post("ACK", self.DISPATCHER, reply_to=reservation, body="chat: https://chatgpt.com/c/late")
        reservation = self.reserve("A-3", "h-a3", minutes_ago=100)
        self.post("ACK", self.DISPATCHER, reply_to=reservation, body="chat: https://chatgpt.com/c/x\nbase: abc123")
        self.assertEqual({card: item["state"] for card, item in self.states().items()},
                         {"A-1": "proof", "A-2": "blocked", "A-3": "stale"})

    def test_holder_recording_a_fresh_unit_is_activity_and_a_replay_is_not(self):
        # h3 TS-19a round 2 (#3162 7664395762): the holder recorded a new X unit on its own
        # reservation and the card still read stale.
        for card, holder, chat in (("A-1", "h-a1", "x:fresh-2"), ("A-2", "h-a2", "x:first")):
            reservation = self.reserve(card, holder, chat=False, minutes_ago=200)
            self.post("ACK", holder, reply_to=reservation, minutes_ago=190, body="chat: x:first\nbase: abc")
            self.post("ACK", holder, reply_to=reservation, minutes_ago=5, body=f"chat: {chat}\nbase: def")
        found = self.states()
        self.assertEqual({card: (item["state"], item["chat"]) for card, item in found.items()},
                         {"A-1": ("active", "x:first"), "A-2": ("stale", "x:first")})

    def test_cloud_orchestrator_holding_cards_by_role_name(self):
        # h3-orchestrator claims TS-19a and TS-19b under its role name, while its board posts carry
        # its Claude session ID in from_session and the role in from (#2696, 13 Dec 2026).
        from datetime import timedelta
        from otto_dev import _dev_board_posts, _dev_holder_states

        def cloud(kind, body, minutes_ago, reply_to="none"):
            self.next_id += 1
            self.comments.append({"id": self.next_id, "created_at": (
                self.now - timedelta(minutes=minutes_ago)).isoformat(), "body": (
                f"run: r\nmessage_id: m{self.next_id}\nfrom: {self.ORCH}\nfrom_session: session_X\n"
                f"to: lead\nto_session: all\ntype: {kind}\nreply_to: {reply_to}\n\n{body}")})
            return str(self.next_id)

        for card in ("A-1", "A-2"):
            self.reserve(card, self.ORCH, minutes_ago=200)
        cloud("STATUS", "A-1 and A-2 units running", 5)
        cloud("READY-PROOF", "READY-PROOF A-1 head abc", 4)

        def states(orchestrators):
            return {item["card"]: item["state"] for item in _dev_holder_states(
                _dev_board_posts(self.comments), self.PLAN, orchestrators, self.now)}

        # Its STATUS is holder activity; its proof stops only the card it names.
        self.assertEqual(states({self.ORCH}), {"A-1": "proof", "A-2": "active"})
        # A `from` that is not a recorded orchestrator never stands in for the holder.
        self.assertEqual(states(set()), {"A-1": "stale", "A-2": "stale"})

    def test_task_ready_held_reads_a_start_ack_the_holder_posted_itself(self):
        # Plan 09 09-B1 (#2687 7489999539): in a manager lane the chat acknowledged its own
        # RESERVATION with its chat and base; after the switch the dispatcher saw `chat: none`.
        reservation = self.reserve("A-1", "h-a1", chat=False, minutes_ago=30)
        self.post("ACK", "h-a1", reply_to=reservation, minutes_ago=29,
                  body="ACK A-1\nchat: https://chatgpt.com/c/own\nbase: def456\n\nStopping now.")
        found = self.states()["A-1"]
        self.assertEqual((found["chat"], found["base"], found["state"]),
                         ("https://chatgpt.com/c/own", "def456", "active"))

    def test_task_flow_counts_and_medians_over_a_synthetic_board(self):
        from otto_dev import _dev_board_posts
        from task_flow import flow_stats

        # A-1: claimed 100 min ago, started at 98, proof at 60, accepted at 40.
        self.reserve("A-1", "h-a1", minutes_ago=100)
        self.post("READY-PROOF", "h-a1", body="READY-PROOF", minutes_ago=60)
        self.post("MERGED", self.DISPATCHER, body="MERGED A-1\n", minutes_ago=40)
        # A-2: blocked.  A-3: stale (claimed 300 min ago, silent).  A-4: released.
        self.reserve("A-2", "h-a2", minutes_ago=50)
        self.post("BLOCKED", "h-a2", body="BLOCKED A-2 need a ruling", minutes_ago=20)
        self.reserve("A-3", "h-a3", minutes_ago=300)
        self.reserve("A-4", "h-a4", minutes_ago=30, chat=False)
        self.post("RELEASE", self.DISPATCHER, body="RELEASE A-4 holder: h-a4", minutes_ago=5)
        # A-5: proof posted 30 min ago, unanswered.
        self.reserve("A-5", "h-a5", minutes_ago=45)
        self.post("READY-PROOF", "h-a5", body="READY-PROOF", minutes_ago=30)
        posts = _dev_board_posts(self.comments)
        out = flow_stats(posts, self.PLAN, {self.ORCH}, self.now, hours=24)
        self.assertEqual({s["card"]: s["state"] for s in out["states"]},
                         {"A-2": "blocked", "A-3": "stale", "A-5": "proof"})
        # Starts (start ACK posted): A-1, A-2, A-3 and A-5; A-4 never started.
        self.assertEqual((out["started"], out["proofs"], out["accepted"], out["released"]), (4, 2, 1, 1))
        self.assertEqual(out["last_start"]["card"], "A-5")
        self.assertEqual((self.now - out["last_start"]["at"]).total_seconds() / 60, 44)
        self.assertEqual((out["last_accept"]["card"], (self.now - out["last_accept"]["at"]).total_seconds() / 60),
                         ("A-1", 40))
        self.assertEqual(out["claim_to_proof"], [40])
        self.assertEqual(out["proof_to_merge"], [20])
        # A-1's proof waited 20 min for its MERGED; A-5's has waited 30 min so far.
        self.assertEqual(sorted(out["proof_waits"]), [20, 30])
        # A 45-minute window drops A-1's start (99) and proof (60) but keeps its merge (40).
        short = flow_stats(posts, self.PLAN, {self.ORCH}, self.now, hours=0.75)
        self.assertEqual((short["started"], short["proofs"], short["accepted"], short["released"]), (1, 1, 1, 1))
        self.assertEqual(short["claim_to_proof"], [40])
        # An orchestrator's RESUME answers a proof; a stranger's does not.
        self.post("RESUME", "someone-else", to="h-a5", body="go", minutes_ago=10)
        self.post("RESUME", self.ORCH, to="h-a5", body="go", minutes_ago=4)
        again = flow_stats(_dev_board_posts(self.comments), self.PLAN, {self.ORCH}, self.now)
        self.assertEqual(sorted(again["proof_waits"]), [20, 26])

    def test_task_flow_counts_a_start_ack_with_no_reply_to_from_the_lane(self):
        # #2696: dependable's start ACKs carry `reply_to: none`; HF-4445 and QJ-1 showed unstarted
        # with "started 0". The report counts them; the shared holder reader (admission) does not.
        from otto_dev import _dev_board_posts
        from task_flow import flow_stats

        self.reserve("HF-4445", "dep-hf4445", chat=False, minutes_ago=40)
        self.reserve("QJ-1", "dep-qj1", chat=False, minutes_ago=35)
        self.post("ACK", self.DISPATCHER, minutes_ago=30,
                  body="Started HF-4445 as dep-hf4445\nchat: x:6b15ded1-c414\nbase: " + "a" * 40)
        # QJ-1's dispatcher claimed by name and acknowledges from its Claude Cloud session id.
        self.post("ACK", "session_01abc", from_=self.DISPATCHER, minutes_ago=20,
                  body="ACK start record, holder dep-qj1, route X. chat: n:qj1-unit\nbase: " + "b" * 40)
        # Not starts: no chat token, a stranger's ACK, and a lane ACK naming no held card or holder.
        self.reserve("A-9", "h-a9", chat=False, minutes_ago=25)
        self.post("ACK", self.DISPATCHER, minutes_ago=15, body="ACK A-9 queued, chat: none yet")
        self.post("ACK", "someone-else", minutes_ago=14, body="A-9 chat: x:not-ours")
        self.post("ACK", self.DISPATCHER, minutes_ago=13, body="ACK B-2 chat: x:other-card")
        posts = _dev_board_posts(self.comments)
        out = flow_stats(posts, self.PLAN, {self.ORCH}, self.now, hours=24)
        self.assertEqual(out["started"], 2)
        self.assertEqual((out["last_start"]["card"], (self.now - out["last_start"]["at"]).total_seconds() / 60),
                         ("QJ-1", 20))
        self.assertEqual({s["card"]: s["state"] for s in out["states"]},
                         {"HF-4445": "active", "QJ-1": "active", "A-9": "unstarted"})
        self.assertEqual({card: item["state"] for card, item in self.states().items()},
                         {"HF-4445": "unstarted", "QJ-1": "unstarted", "A-9": "unstarted"})

    def test_task_flow_counts_a_mid_line_chat_token_and_keeps_the_strict_start_first(self):
        # #2696: h3 writes "…start: chat: x:<id>" mid-line; its last start (CS-T1) read 12 h old.
        from otto_dev import _dev_board_posts
        from task_flow import flow_stats

        self.reserve("CS-T0", "h3-cst0", minutes_ago=800)
        cs_t1 = self.reserve("CS-T1", "h3-cst1", chat=False, minutes_ago=50)
        self.post("ACK", self.ORCH, reply_to=cs_t1, minutes_ago=45,
                  body="CS-T1 h3-cst1 start: chat: x:0d4c2f7e-cs-t1 base " + "b" * 40)
        # A later lenient ACK for a card the strict path already started counts nothing more.
        self.post("ACK", self.ORCH, minutes_ago=40, body="CS-T1 restart: chat: x:again")
        out = flow_stats(_dev_board_posts(self.comments), self.PLAN, {self.ORCH}, self.now, hours=3)
        self.assertEqual(out["started"], 1)
        self.assertEqual((out["last_start"]["card"], (self.now - out["last_start"]["at"]).total_seconds() / 60),
                         ("CS-T1", 45))
        self.assertEqual([(e["card"], e["what"]) for e in out["events"] if e["what"] == "started"],
                         [("CS-T1", "started")])

    def test_task_ready_held_reads_a_start_ack_that_names_its_chat_as_a_link(self):
        reservation = self.reserve("A-1", "h-a1", chat=False)
        self.post("ACK", self.DISPATCHER, reply_to=reservation,
                  body="Started A-1 as h-a1: https://chatgpt.com/c/6b15ded1-c414. Bases: agent a1ddb142.")
        found = self.states()["A-1"]
        self.assertEqual((found["state"], found["chat"], found["base"]),
                         ("active", "https://chatgpt.com/c/6b15ded1-c414", None))
        # A link in an ACK to something else, or in another kind of post, starts nothing.
        other = self.reserve("A-2", "h-a2", chat=False)
        self.post("STATUS", self.DISPATCHER, reply_to=other, body="see https://chatgpt.com/c/zz")
        self.post("ACK", self.DISPATCHER, reply_to="999", body="https://chatgpt.com/c/zz")
        self.assertEqual(self.states()["A-2"]["state"], "unstarted")

    def test_task_ready_held_ignores_a_resume_from_anyone_but_the_orchestrator(self):
        self.reserve("A-1", "h-a1")
        self.post("READY-PROOF", "h-a1", body="READY-PROOF")
        self.post("RESUME", "someone-else", to="h-a1", body="continue")
        self.assertEqual(self.states()["A-1"]["state"], "proof")
        resume = self.post("RESUME", self.ORCH, to="h-a1", body="continue")
        self.assertEqual(self.states()["A-1"]["state"], "resume waiting")
        self.post("ACK", self.DISPATCHER, reply_to=resume, body="admitted: 12:00")
        self.assertEqual(self.states()["A-1"]["state"], "resume admitted")
        self.post("ACK", self.DISPATCHER, reply_to=resume, body="delivered: 12:01")
        self.assertEqual(self.states()["A-1"]["state"], "active")

    def test_task_ready_held_release_or_merged_reply_ends_the_hold(self):
        self.reserve("A-1", "h-a1")
        self.reserve("A-2", "h-a2")
        self.reserve("A-3", "h-a3")
        self.post("RELEASE", self.ORCH, body="RELEASE A-1 dead chat")
        self.post("MERGED", self.DISPATCHER, body="MERGED A-2 at abc")
        self.post("STATUS", self.ORCH, body="RELEASE A-3 in prose only")
        self.assertEqual(set(self.states()), {"A-3"})

    def test_task_ready_held_a_duplicate_claims_reservation_and_release_keep_the_holder(self):
        """A RESERVATION for a card another holder already holds is the claim `task claim` refuses
        (`_dev_reservation_problems`), so it must not re-point the card, and that claimant's own
        RELEASE must not end the holder's hold: the card keeps the holder and the state its own
        posts gave it (Plan 17 38-L6, #2686 7606334471: a withdrawn duplicate self-claim left the
        real holder with no state, so the lane reader dropped the card)."""
        self.reserve("A-1", "h-a1")
        self.post("BLOCKED", "h-a1", body="BLOCKED A-1 need a ruling")
        self.post("STATUS", self.DISPATCHER, body=f"RESERVATION A-1 holder: h-other\n\n"
                                                f"<!-- otto:plan:{self.PLAN}:task:A-1:holder:h-other -->")
        self.post("RELEASE", self.ORCH, body="RELEASE A-1 holder: h-other")
        found = self.states()["A-1"]
        self.assertEqual((found["holder"], found["state"]), ("h-a1", "blocked"))
        # The holder's own RELEASE still ends the hold.
        self.post("RELEASE", self.ORCH, body="RELEASE A-1 holder: h-a1")
        self.assertEqual(self.states(), {})

    def test_board_closures_read_only_the_tools_merge_marker_and_rebuild_its_tick(self):
        from otto_dev import _dev_board_closures, _dev_board_posts, _dev_closure_progress

        sha, run = "a" * 40, "https://github.com/o/r/actions/runs/9"
        ready = "https://github.com/o/r/issues/1#issuecomment-5"
        marker = f"<!-- otto:plan:{self.PLAN}:task:A-1:merge:{sha} -->"
        accepted = self.post("MERGED", self.DISPATCHER, body=(
            f"MERGED A-1 {sha}\nREADY-PROOF {ready}\n{marker}\nclosed: accepted by fast-forward, proof {run} "
            f"(READY-PROOF {ready}), claims left: none, branch retained at {sha}"))
        self.comments[-1]["html_url"] = f"https://github.com/o/r/issues/2#issuecomment-{accepted}"
        # A MERGED post by hand (no marker), another plan's marker, and a marker outside a MERGED post.
        self.post("MERGED", self.DISPATCHER, body="MERGED A-2 at abc")
        self.post("MERGED", self.DISPATCHER, body=f"MERGED A-3 {sha}\n<!-- otto:plan:67:task:A-3:merge:{sha} -->")
        self.post("STATUS", self.DISPATCHER, body=f"<!-- otto:plan:{self.PLAN}:task:A-4:merge:{sha} -->")
        found = _dev_board_closures(_dev_board_posts(self.comments), self.PLAN)
        self.assertEqual(set(found), {"A-1"})
        self.assertEqual((found["A-1"]["merge"], found["A-1"]["url"]),
                         (sha, f"https://github.com/o/r/issues/2#issuecomment-{accepted}"))
        self.assertEqual(_dev_closure_progress(found["A-1"]),
                         f"[x] merged {sha}; READY-PROOF {ready}; proof {run}; claims left: none")
        # task close's closed line, and one the tool does not write.
        closed = {"merge": sha, "closed": f"closed: proof {run} (READY-PROOF {ready}), review not recorded, "
                                          "claims left: none stated, branch deleted"}
        self.assertEqual(_dev_closure_progress(closed),
                         f"[x] merged {sha}; READY-PROOF {ready}; proof {run}; claims left: none stated")
        self.assertIsNone(_dev_closure_progress({"merge": sha, "closed": "closed: by hand"}))

    def test_task_ready_held_a_merged_longer_card_id_does_not_end_the_hold(self):
        self.reserve("X-12", "h-x12")
        self.reserve("X-12.1", "h-x121")
        self.post("MERGED", self.DISPATCHER, body=f"MERGED X-12.1 {'a' * 40}")
        self.assertEqual(set(self.states()), {"X-12"})
        self.post("RELEASE", self.ORCH, body="RELEASE X-12.10 holder: h-other")
        self.assertEqual(set(self.states()), {"X-12"})
        self.post("MERGED", self.DISPATCHER, body="MERGED X-12")
        self.assertEqual(set(self.states()), set())

    def test_task_ready_held_a_blocked_holder_reply_needs_an_admission(self):
        # A blocked chat is idle, so it is not an open writer, and its reply waits for a slot.
        for number in range(1, 7):
            self.reserve(f"A-{number}", f"h-a{number}")
            self.post("BLOCKED", f"h-a{number}", body="BLOCKED")
            self.post("RESUME", self.ORCH, to=f"h-a{number}", body="answer")
        found = self.states()
        self.assertEqual([item["deliver"] for item in found.values()], [None] * 6)
        self.assertEqual({item["state"] for item in found.values()}, {"blocked, reply waiting"})
        self.assertTrue(all(line.startswith("ADMIT RESUME") for line in self.admissions(6, 6)))

    def test_task_ready_free_blocked_holders_are_not_open_and_replies_go_before_starts(self):
        for number in range(1, 5):
            self.reserve(f"A-{number}", f"h-a{number}")
        for number in (5, 6):
            self.reserve(f"A-{number}", f"h-a{number}")
            self.post("BLOCKED", f"h-a{number}", body="BLOCKED")
        self.assertEqual(self.admissions(6, 6), ["ADMIT START [66] B-1", "ADMIT START [66] B-2"])
        ruling = self.post("RULING", self.ORCH, to=self.DISPATCHER, body="RULING", reply_to=self.blocked_id("h-a6"))
        self.assertEqual(self.admissions(6, 6), [f"ADMIT RESUME [66] A-6 to h-a6 reply: {ruling}",
                                                 "ADMIT START [66] B-1"])
        # Admitted, it counts as open until delivered, then it is active.
        self.post("ACK", self.DISPATCHER, reply_to=ruling, body="admitted: 12:00")
        self.assertEqual(self.states()["A-6"]["state"], "resume admitted")
        self.post("ACK", self.DISPATCHER, reply_to=ruling, body="delivered: 12:01")
        self.assertEqual(self.states()["A-6"]["state"], "active")

    def test_retained_block_only_a_matching_instruction_reopens(self):
        from otto_dev import _dev_board_posts, _dev_holder_states

        def state():
            return _dev_holder_states(_dev_board_posts(self.comments), self.PLAN, {self.ORCH},
                                      self.now, leads={"lead"})[0]

        self.reserve("A-1", "worker")
        blocked = self.post("BLOCKED", "worker")
        old = self.post("RESUME", self.ORCH, "worker", blocked)
        self.post("ACK", self.DISPATCHER, reply_to=old, body="admitted: 12:00")
        self.post("ANSWER", self.ORCH, "other", blocked, "disposition: HOLD")
        self.post("RULING", "other", "worker", blocked, "disposition: HOLD")
        self.assertEqual(state()["state"], "resume admitted")
        hold = self.post("DECISION", "lead", "worker", "m" + blocked, "disposition: HOLD\nKeep stopped")
        self.post("STATUS", "worker", body="Still waiting")
        self.post("ACK", self.DISPATCHER, reply_to=old, body="delivered: 12:01")
        self.post("ACK", self.DISPATCHER, reply_to=hold, body="delivered: 12:02")
        self.post("RESUME", self.ORCH, "worker", hold)
        self.post("RESUME", "lead", "worker")
        self.post("RESUME", self.ORCH, "other", blocked)
        self.post("ANSWER", self.ORCH, "worker", blocked, "Continue\ndisposition: RESUME")
        self.post("ANSWER", self.ORCH, "other", blocked, "disposition: RESUME")
        self.post("DECISION", "other", "worker", blocked, "disposition: RESUME")
        self.assertEqual((state()["state"], state()["resume"], state()["deliver"]), ("blocked", None, None))
        current = self.post("BLOCKED", "worker")
        self.post("RESUME", self.ORCH, "worker", blocked)
        self.post("ANSWER", self.ORCH, "worker", blocked, "disposition: RESUME")
        self.assertEqual((state()["state"], state()["ref"]), ("blocked", current))
        new = self.post("ANSWER", self.ORCH, "worker", current, "disposition: RESUME")
        self.assertEqual(state()["resume"], new)
        self.post("ACK", self.DISPATCHER, reply_to=new, body="admitted: 12:03")
        self.assertEqual(state()["state"], "resume admitted")
        self.post("ACK", self.DISPATCHER, reply_to=new, body="delivered: 12:04")
        self.assertEqual(state()["state"], "active")

    def test_retained_block_does_not_transfer_to_replacement(self):
        self.reserve("A-1", "worker")
        old = self.post("BLOCKED", "worker")
        self.post("RULING", self.ORCH, "worker", old, "disposition: HOLD")
        self.reserve("A-1", "worker")
        self.assertEqual(self.states()["A-1"]["state"], "blocked")
        self.post("RELEASE", self.ORCH, body="RELEASE A-1 holder: worker")
        self.reserve("A-1", "replacement")
        new = self.post("BLOCKED", "replacement")
        self.post("RULING", self.ORCH, "replacement", old, "disposition: RESUME")
        self.post("RESUME", self.ORCH, "replacement", old)
        self.assertEqual(self.states()["A-1"]["state"], "blocked")
        answer = self.post("ANSWER", self.ORCH, "replacement", new, "Continue")
        self.assertEqual(self.states()["A-1"]["resume"], answer)

    def test_task_ready_held_a_holder_status_after_blocked_is_active_again(self):
        self.reserve("A-1", "h-a1")
        self.post("BLOCKED", "h-a1", body="BLOCKED need a venue", minutes_ago=8)
        self.post("ANSWER", self.ORCH, to="h-a1", body="use the hosted venue", minutes_ago=6)
        self.assertEqual(self.states()["A-1"]["state"], "blocked")
        self.post("STATUS", "h-a1", body="proof run started", minutes_ago=4)
        found = self.states()["A-1"]
        self.assertEqual((found["state"], found["deliver"]), ("active", None))
        self.post("STATUS", self.ORCH, to="h-a1", body="noted", minutes_ago=3)
        self.post("READY-PROOF", "h-a1", body="READY-PROOF", minutes_ago=2)
        self.assertEqual(self.states()["A-1"]["state"], "proof")

    def test_task_ready_held_a_delivered_ruling_on_a_blocked_card_is_active_again(self):
        # Plan 67 CS-3 (#3149): the orchestrator's RULING answered the BLOCKED and the dispatcher's
        # `delivered:` ACK confirmed it in the chat, yet the card still read blocked.
        self.reserve("A-1", "h-a1")
        blocked = self.post("BLOCKED", "h-a1", body="BLOCKED need a ruling", minutes_ago=9)
        ruling = self.post("RULING", self.ORCH, to=self.DISPATCHER, reply_to=blocked,
                           body="RULING A-1: refuse the case", minutes_ago=7)
        self.post("RULING", "someone-else", to=self.DISPATCHER, reply_to=blocked, body="RULING", minutes_ago=7)
        self.assertEqual(self.states()["A-1"]["state"], "blocked, reply waiting")
        # Admitted is not delivered (it counts as open), and a delivery of another post does not count.
        self.post("ACK", self.DISPATCHER, reply_to=ruling, body="admitted: 12:00", minutes_ago=6)
        self.post("ACK", self.DISPATCHER, reply_to="999", body="delivered: 12:00", minutes_ago=6)
        self.assertEqual(self.states()["A-1"]["state"], "resume admitted")
        delivered = self.post("ACK", self.DISPATCHER, reply_to=ruling, body="delivered: 12:01", minutes_ago=5)
        found = self.states()["A-1"]
        self.assertEqual((found["state"], found["deliver"], found["ref"]), ("active", None, delivered))
        # A later BLOCKED blocks the card again.
        self.post("BLOCKED", "h-a1", body="BLOCKED again", minutes_ago=2)
        self.assertEqual(self.states()["A-1"]["state"], "blocked")

    def test_task_ready_held_goes_stale_after_sixty_minutes(self):
        from otto_dev import _DEV_STALE_MINUTES

        self.assertEqual(_DEV_STALE_MINUTES, 60)
        # The ACK follows its RESERVATION by a minute, so these last posts are 59 and 61 minutes old.
        self.reserve("A-1", "h-a1", minutes_ago=60)
        self.reserve("A-2", "h-a2", minutes_ago=62)
        found = {card: item["state"] for card, item in self.states().items()}
        self.assertEqual(found, {"A-1": "active", "A-2": "stale"})

    def test_task_ready_held_a_recent_push_keeps_a_quiet_chat_active(self):
        from datetime import timedelta
        from otto_dev import _dev_board_posts, _dev_holder_states

        self.reserve("A-1", "h-a1", minutes_ago=200)
        self.reserve("A-2", "h-a2", minutes_ago=200)
        posts = _dev_board_posts(self.comments)
        pushes = {"A-1": self.now - timedelta(minutes=30)}
        found = {item["card"]: item["state"]
                 for item in _dev_holder_states(posts, self.PLAN, {self.ORCH}, self.now, pushes)}
        self.assertEqual(found, {"A-1": "active", "A-2": "stale"})

    def test_task_ready_held_a_holder_status_after_blocked_keeps_an_undelivered_resume(self):
        self.reserve("A-1", "h-a1")
        self.post("BLOCKED", "h-a1", body="BLOCKED need a ruling", minutes_ago=8)
        resume = self.post("RESUME", self.ORCH, to="h-a1", body="use the hosted venue", minutes_ago=6)
        self.post("STATUS", "h-a1", body="still waiting", minutes_ago=4)
        found = self.states()["A-1"]
        self.assertEqual((found["state"], found["deliver"]), ("active", resume))
        self.post("ACK", self.DISPATCHER, reply_to=resume, body="delivered: 12:00", minutes_ago=2)
        found = self.states()["A-1"]
        self.assertEqual((found["state"], found["deliver"]), ("active", None))

    def test_task_ready_held_a_late_delivered_ack_does_not_hide_the_holders_next_stop(self):
        # Plan 126, 7 Dec 2026: the dispatcher ACKed delivery after the chats had already answered
        # their RESUMEs, and READY-PROOF and BLOCKED read as active.
        for card, holder, stop in (("A-1", "h-a1", "READY-PROOF"), ("A-2", "h-a2", "BLOCKED")):
            self.reserve(card, holder)
            self.post("BLOCKED", holder, body="BLOCKED need a ruling", minutes_ago=9)
            resume = self.post("RESUME", self.ORCH, to=holder, body="go", minutes_ago=8)
            self.post("ACK", self.DISPATCHER, reply_to=resume, body="admitted: 11:52", minutes_ago=7)
            self.post(stop, holder, reply_to=resume, body=stop, minutes_ago=5)
            self.post("ACK", self.DISPATCHER, reply_to=resume, body="delivered: 11:53", minutes_ago=2)
        found = self.states()
        self.assertEqual((found["A-1"]["state"], found["A-1"]["deliver"]), ("proof", None))
        self.assertEqual((found["A-2"]["state"], found["A-2"]["deliver"]), ("blocked", None))

    def test_task_ready_held_reads_acks_that_reply_by_message_id(self):
        reservation = self.reserve("A-1", "h-a1", chat=False)
        self.post("ACK", self.DISPATCHER, reply_to=f"m{reservation}", body="chat: https://chatgpt.com/c/y\nbase: def")
        self.assertEqual((self.states()["A-1"]["state"], self.states()["A-1"]["chat"]),
                         ("active", "https://chatgpt.com/c/y"))
        self.post("READY-PROOF", "h-a1", body="READY-PROOF")
        resume = self.post("RESUME", self.ORCH, to="h-a1", body="go")
        self.post("ACK", self.DISPATCHER, reply_to=f"m{resume}", body="admitted: 12:00")
        self.assertEqual(self.states()["A-1"]["state"], "resume admitted")
        self.post("ACK", self.DISPATCHER, reply_to=f"m{resume}", body="delivered: 12:01")
        self.assertEqual(self.states()["A-1"]["state"], "active")

    def test_task_ready_held_not_stale_with_a_push_in_a_recorded_code_repository(self):
        from datetime import timedelta
        from unittest import mock
        import otto_dev
        from unittest import mock

        self.reserve("A-1", "h-a1", minutes_ago=200)
        ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=self.PLAN)
        pushed = (self.now - timedelta(minutes=20)).isoformat().replace("+00:00", "Z")

        def api(method, path):
            if path.startswith("/repos/banodoco/astrid-agent/branches/task/66/A-1"):
                return {"commit": {"commit": {"committer": {"date": pushed}}}}
            if path.startswith("/repos/banodoco/vibecomfy/"):
                raise RuntimeError("403")
            raise ValueError("404 branch not found")

        pairs = {"banodoco/vibecomfy": "release/17/plan-66", "banodoco/astrid-agent": "release/17/plan-66"}
        with mock.patch.object(otto_dev, "_dev_branch_pairs", return_value=pairs), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            push = otto_dev._dev_branch_push(ctx, "A-1")
            self.assertIsNone(otto_dev._dev_branch_push(ctx, "A-9"))
        self.assertEqual(push, self.now - timedelta(minutes=20))
        found = otto_dev._dev_holder_states(otto_dev._dev_board_posts(self.comments), self.PLAN,
                                            {self.ORCH}, self.now, {"A-1": push})
        self.assertEqual([item["state"] for item in found], ["active"])
        self.assertEqual(self.states()["A-1"]["state"], "stale")

    def test_task_ready_held_reads_a_push_to_a_later_attempt_branch(self):
        from datetime import timedelta
        from unittest import mock
        import otto_dev

        ctx = SimpleNamespace(repository="banodoco/astrid-dev", number=self.PLAN)
        pushed = (self.now - timedelta(minutes=15)).isoformat().replace("+00:00", "Z")
        older = (self.now - timedelta(minutes=300)).isoformat().replace("+00:00", "Z")

        def api(method, path):
            if path == "/repos/banodoco/astrid-agent/git/matching-refs/heads/task/66/A-1-":
                return [{"ref": "refs/heads/task/66/A-1-2", "object": {"sha": "b2"}},
                        {"ref": "refs/heads/task/66/A-1-old", "object": {"sha": "zz"}}]
            if path == "/repos/banodoco/astrid-agent/commits/b2":
                return {"commit": {"committer": {"date": pushed}}}
            if path == "/repos/banodoco/astrid-agent/commits/zz":
                return {"commit": {"committer": {"date": (self.now).isoformat()}}}
            if path == "/repos/banodoco/astrid-agent/branches/task/66/A-1":
                return {"commit": {"commit": {"committer": {"date": older}}}}
            raise ValueError("404 not found")

        pairs = {"banodoco/astrid-agent": "release/17/plan-66"}
        with mock.patch.object(otto_dev, "_dev_branch_pairs", return_value=pairs), \
                mock.patch.object(otto_dev, "_dev_api", side_effect=api):
            # The newest of the bare branch and its numbered attempts; other suffixes are not attempts.
            self.assertEqual(otto_dev._dev_branch_push(ctx, "A-1"), self.now - timedelta(minutes=15))
            # A card whose id is a prefix of another (A-1 / A-10) never reads the other's branch.
            self.assertIsNone(otto_dev._dev_branch_push(ctx, "A-9"))

    def admissions(self, cap, free, per_tick=2, candidates=("B-1", "B-2", "B-3")):
        from otto_dev import _dev_admissions
        states = [dict(item, plan=self.PLAN) for item in self.states().values()]
        return _dev_admissions(states, cap, per_tick, free, [(self.PLAN, card) for card in candidates])

    def test_task_ready_free_five_open_with_cap_six_admits_one(self):
        for number in range(1, 6):
            self.reserve(f"A-{number}", f"h-a{number}")
        self.assertEqual(self.admissions(6, 3), ["ADMIT START [66] B-1"])
        self.assertEqual(self.admissions(6, 0), [])

    def test_task_ready_free_admits_resumes_before_starts_oldest_first(self):
        for number in (1, 2):
            self.reserve(f"A-{number}", f"h-a{number}")
            self.post("READY-PROOF", f"h-a{number}", body="READY-PROOF")
        self.post("RESUME", self.ORCH, to="h-a2", body="go")
        self.post("RESUME", self.ORCH, to="h-a1", body="go")
        admitted = self.admissions(6, 4)
        self.assertEqual([line.split()[1] for line in admitted], ["RESUME", "RESUME", "START", "START"])
        self.assertEqual(admitted[0].split()[3], "A-2")

    def test_task_ready_free_counts_an_admitted_undelivered_resume_as_open(self):
        for number in range(1, 6):
            self.reserve(f"A-{number}", f"h-a{number}")
        self.reserve("A-6", "h-a6")
        self.post("READY-PROOF", "h-a6", body="READY-PROOF")
        resume = self.post("RESUME", self.ORCH, to="h-a6", body="go")
        self.post("ACK", self.DISPATCHER, reply_to=resume, body="admitted: now")
        self.assertEqual(self.admissions(6, 6), [])
        self.post("ACK", self.DISPATCHER, reply_to=resume, body="delivered: now")
        self.assertEqual(self.admissions(6, 6), [])

    def test_task_ready_free_seventh_resume_stays_queued_until_a_slot_opens(self):
        for number in range(1, 7):
            self.reserve(f"A-{number}", f"h-a{number}")
        self.reserve("A-7", "h-a7")
        self.post("READY-PROOF", "h-a7", body="READY-PROOF")
        self.post("RESUME", self.ORCH, to="h-a7", body="go")
        self.assertEqual(self.admissions(6, 6), [])
        self.post("MERGED", self.DISPATCHER, body="MERGED A-1")
        self.assertEqual(len(self.admissions(6, 6)), 1)
        self.assertIn("ADMIT RESUME", self.admissions(6, 6)[0])

    def test_task_ready_free_limits_new_starts_per_tick(self):
        self.assertEqual(len(self.admissions(6, 6, per_tick=2)), 2)

    def test_task_ready_lane_limits_come_from_the_dispatcher_line(self):
        from otto_dev import _dev_lane_limits
        text = ("# Lane\n\n## Roles\n\n- **Dispatcher:** `h3-deployer` (pilot). Plans: 66, 67 and 116. "
                "At most 6 open writers and 2 new starts per 10-minute tick.\n")
        order, cap, per_tick, _ = _dev_lane_limits(text)
        self.assertEqual((order, cap, per_tick), ([66, 67, 116], 6, 2))
        with self.assertRaises(ValueError):
            _dev_lane_limits(text.replace("At most 6 open writers and 2 new starts", "No limits"))
        # An explicit no-cap line is unlimited (None), never a guess from absence.
        uncapped = text.replace("At most 6 open writers and 2 new starts",
                                "No cap on open writers and no cap on new starts")
        self.assertEqual(_dev_lane_limits(uncapped)[:3], ([66, 67, 116], None, None))
        self.assertEqual(_dev_lane_limits(uncapped.replace("No cap on open writers and no cap on new starts",
                                                           "none open writers and none new starts"))[:3],
                         ([66, 67, 116], None, None))
        # Each limit stands alone: a numeric cap with uncapped starts (and the reverse) parses.
        self.assertEqual(_dev_lane_limits(text.replace("2 new starts", "no cap on new starts"))[:3],
                         ([66, 67, 116], 6, None))
        self.assertEqual(_dev_lane_limits(text.replace("At most 6 open writers", "No cap on open writers"))[:3],
                         ([66, 67, 116], None, 2))
        # Both forms at once is ambiguous and refuses.
        with self.assertRaises(ValueError):
            _dev_lane_limits(text.replace("2 new starts", "2 new starts and no cap on new starts"))

    def test_task_ready_free_no_cap_admits_every_candidate(self):
        for number in range(1, 6):
            self.reserve(f"A-{number}", f"h-a{number}")
        admitted = self.admissions(None, None, per_tick=None)
        self.assertEqual([line.split()[1] for line in admitted], ["START", "START", "START"])
        # An explicit free count or per-tick limit still bounds an uncapped lane.
        self.assertEqual(len(self.admissions(None, 2, per_tick=None)), 2)
        self.assertEqual(len(self.admissions(None, None, per_tick=1)), 1)
        self.assertEqual(len(self.admissions(6, None, per_tick=None)), 1)


class DevReviewCompactFindingsTests(unittest.TestCase):
    """Compact `findings: R1.1..R1.N` encoding keeps multi-repo review cells under 600 chars."""

    def test_parse_and_format_finding_ids(self):
        from otto_dev import _dev_format_finding_ids, _dev_parse_finding_ids

        ids = [f"R1.{n}" for n in range(1, 20)]
        self.assertEqual(_dev_format_finding_ids(ids), ",".join(ids))
        self.assertEqual(_dev_format_finding_ids(ids, compact=True), "R1.1..R1.19")
        self.assertEqual(_dev_parse_finding_ids("R1.1..R1.19"), ids)
        self.assertEqual(_dev_parse_finding_ids("R1.1,R1.2,R1.3"), ["R1.1", "R1.2", "R1.3"])
        self.assertEqual(_dev_parse_finding_ids("RS1.8..RS1.10"), ["RS1.8", "RS1.9", "RS1.10"])
        # Non-consecutive lists stay explicit; reversed ranges never expand.
        self.assertEqual(_dev_format_finding_ids(["R1.1", "R1.3"], compact=True), "R1.1,R1.3")
        self.assertEqual(_dev_parse_finding_ids("R1.19..R1.1"), ["R1.19..R1.1"])

    def test_verdict_record_compacts_three_repo_19_findings_within_600_chars(self):
        from types import SimpleNamespace
        from otto_dev import (
            _DEV_REVIEW_RECORD,
            _dev_parse_finding_ids,
            _dev_review_stop_spent,
            _dev_rows,
            _dev_verdict_record,
        )

        started = (
            "rounds used: 1 of 1; reviewer: timeline-fit-138-R-reviewer-1; "
            f"repository: banodoco/astrid-dev; reviewed: {'a' * 40}...{'b' * 40}; "
            f"repository: banodoco/astrid-agent; reviewed: {'c' * 40}...{'d' * 40}; "
            f"repository: banodoco/astrid-app; reviewed: {'e' * 40}...{'f' * 40}"
        )
        tasks = (
            "| Task / outcome | Route | Depends on | Scope | Focused proof | Progress |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| R Review the integrated candidate (at most 1 round) | S | PG-5 | read-only | check | {started} |\n"
        )
        row = next(item for item in _dev_rows(tasks) if item.task_id == "R")
        ids = [f"R1.{n}" for n in range(1, 20)]
        findings = [
            {
                "outcome": f"Fix item {n}",
                "route": "N",
                "depends on": "PG-5",
                "scope": f"src/item_{n}.py",
                "focused proof": f"pytest tests/test_item_{n}.py",
                "blocking": "yes" if n <= 9 else "no",
            }
            for n in range(1, 20)
        ]
        ctx = SimpleNamespace(tasks=tasks, rows=[row])
        link = "https://github.com/banodoco/astrid-dev/issues/4452#issuecomment-7880293909"
        rendered = _dev_verdict_record(None, (ctx, row, 1, 1, None, None, "HOLD", findings, ids, None), link)

        rows = {item.task_id: item for item in _dev_rows(rendered)}
        review_progress = rows["R"].progress
        self.assertLessEqual(len(review_progress), 600, review_progress)
        self.assertIn("; findings: R1.1..R1.19", review_progress)
        self.assertNotIn("R1.1,R1.2", review_progress)
        for n in range(1, 20):
            self.assertIn(f"R1.{n}", rows)

        matched = _DEV_REVIEW_RECORD.fullmatch("[x] " + review_progress)
        self.assertIsNotNone(matched, review_progress)
        self.assertEqual(_dev_parse_finding_ids(matched[5]), ids)

        # _dev_review_stop_spent expands compact ranges: open middle finding keeps stop open,
        # closing all 19 findings marks the stop spent.
        ctx_open = SimpleNamespace(
            repository="banodoco/astrid-dev", number=138, tasks=rendered, rows=_dev_rows(rendered))
        self.assertFalse(_dev_review_stop_spent(ctx_open, rows["R"]))
        all_closed = rendered.replace(" | [ ] |", " | [x] merged |")
        closed_rows = _dev_rows(all_closed)
        self.assertTrue(_dev_review_stop_spent(
            SimpleNamespace(repository="banodoco/astrid-dev", number=138,
                            tasks=all_closed, rows=closed_rows),
            next(item for item in closed_rows if item.task_id == "R"),
        ))
        reopened = all_closed.replace(
            "| R1.10 Fix item 10 (nonblocking) | N | PG-5 | src/item_10.py | pytest tests/test_item_10.py | [x] merged |",
            "| R1.10 Fix item 10 (nonblocking) | N | PG-5 | src/item_10.py | pytest tests/test_item_10.py | [ ] |",
            1,
        )
        reopened_rows = _dev_rows(reopened)
        self.assertFalse(_dev_review_stop_spent(
            SimpleNamespace(repository="banodoco/astrid-dev", number=138,
                            tasks=reopened, rows=reopened_rows),
            next(item for item in reopened_rows if item.task_id == "R"),
        ))


class DevCarriedRecordsCloseTests(unittest.TestCase):
    """Carried-plan astrid-dev cards still land on main by records PR (Plan 91 AG-2 / AG-1d)."""

    def _ctx_and_row(self, scope):
        from types import SimpleNamespace
        ctx = SimpleNamespace(
            repository="banodoco/astrid-dev",
            number=91,
            release=18,
            workspace=SimpleNamespace(),
        )
        row = SimpleNamespace(
            task_id="AG-2",
            outcome="Record required checks",
            scope=scope,
            progress="[ ] open",
        )
        return ctx, row

    def test_carried_astrid_dev_card_with_run_closes_via_records_pr_on_main(self):
        from types import SimpleNamespace
        from unittest import mock
        import otto_dev as dev

        sha = "a" * 40
        head = "b" * 40
        run_url = "https://github.com/banodoco/astrid-dev/actions/runs/50630540391"
        receipt_url = "https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-7889415004"
        pr_url = "https://github.com/banodoco/astrid-dev/pull/5127"
        ctx, row = self._ctx_and_row("astrid-dev ci/required-checks.json")
        args = SimpleNamespace(
            landed=f"banodoco/astrid-dev@{sha}",
            run=run_url,
            receipt=receipt_url,
            ready_proof=None,
            claims_left="none",
            review=None,
            session="agent-green-orchestrator",
        )
        with mock.patch.object(dev, "_dev_carried_card_releases", return_value={17}), \
             mock.patch.object(dev, "_dev_records_landing", return_value=(head, pr_url)) as rec_land, \
             mock.patch.object(dev, "_dev_close_run", return_value=run_url) as close_run, \
             mock.patch.object(dev, "_dev_records_landing_receipt", return_value=(receipt_url, None)) as rec_rcpt, \
             mock.patch.object(dev, "_dev_prior_landing", side_effect=AssertionError("must not take prior landing")), \
             mock.patch.object(dev, "_dev_close_session", return_value="agent-green-orchestrator"), \
             mock.patch.object(dev, "_dev_board", return_value={"number": 4932}):
            _ctx, _row, _board, progress, closed = dev._dev_close_landed(ctx.workspace, ctx, row, args, [])
        rec_land.assert_called_once_with(ctx, row, "banodoco/astrid-dev", sha)
        close_run.assert_called_once_with(ctx, "banodoco/astrid-dev", head, run_url, [], require_green=True)
        rec_rcpt.assert_called_once_with(ctx, row, receipt_url)
        self.assertIn(f"[x] landed banodoco/astrid-dev@{sha} on main; proof {run_url};", progress)
        self.assertIn(f"records PR {pr_url} on main", closed)

    def test_carried_product_card_still_rejects_run_flag(self):
        from types import SimpleNamespace
        from unittest import mock
        import otto_dev as dev

        sha = "a" * 40
        ctx, row = self._ctx_and_row("astrid-agent tests/test_demo.py")
        args = SimpleNamespace(
            landed=f"banodoco/astrid-agent@{sha}",
            run="https://github.com/banodoco/astrid-agent/actions/runs/1",
            receipt="https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-1",
        )
        with mock.patch.object(dev, "_dev_carried_card_releases", return_value={17}):
            with self.assertRaisesRegex(ValueError, "--landed uses --receipt, not --run"):
                dev._dev_close_landed(ctx.workspace, ctx, row, args, [])

    def test_carried_astrid_dev_card_without_run_keeps_prior_landing_path(self):
        from types import SimpleNamespace
        from unittest import mock
        import otto_dev as dev

        sha = "a" * 40
        receipt_url = "https://github.com/banodoco/astrid-dev/issues/4418#issuecomment-1"
        ctx, row = self._ctx_and_row("astrid-dev plans/demo.md")
        args = SimpleNamespace(
            landed=f"banodoco/astrid-dev@{sha}",
            run=None,
            receipt=receipt_url,
            ready_proof=None,
            claims_left="prior landing",
            review=None,
            session="agent-green-orchestrator",
        )
        with mock.patch.object(dev, "_dev_carried_card_releases", return_value={17}), \
             mock.patch.object(dev, "_dev_prior_landing", return_value=("banodoco/astrid-dev", sha, "release/17/main")) as prior, \
             mock.patch.object(dev, "_dev_landing_receipt", return_value=receipt_url), \
             mock.patch.object(dev, "_dev_records_landing", side_effect=AssertionError("must not take records landing")), \
             mock.patch.object(dev, "_dev_close_session", return_value="agent-green-orchestrator"), \
             mock.patch.object(dev, "_dev_board", return_value={"number": 4932}):
            _ctx, _row, _board, progress, closed = dev._dev_close_landed(ctx.workspace, ctx, row, args, [])
        prior.assert_called_once()
        self.assertIn("on release/17/main", progress)
        self.assertIn("prior landing release/17/main", closed)

class DevApiCredentialFallbackTests(unittest.TestCase):
    """With no mintable token a read falls back to the brokered reader and a write to the
    broker-served `gh`, or refuses when no equivalent subcommand exists (#5476)."""

    def test_a_read_without_credentials_uses_the_brokered_reader(self):
        import os
        from unittest import mock

        import gh_cache
        import otto_dev

        seen = []
        sentinel = object()
        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0"}, clear=False), \
                mock.patch.object(otto_dev, "_dev_api_credentials",
                                  side_effect=ValueError("no token")), \
                mock.patch.object(gh_cache, "get",
                                  side_effect=lambda endpoint: seen.append(endpoint) or sentinel):
            self.assertIs(otto_dev._dev_api_send("GET", "/repos/o/r"), sentinel)
        self.assertEqual(seen, ["/repos/o/r"])

    def test_a_write_without_credentials_still_raises_without_a_gh_equivalent(self):
        import os
        from unittest import mock

        import otto_dev

        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0"}, clear=False), \
                mock.patch.object(otto_dev, "_dev_api_credentials",
                                  side_effect=ValueError("no token")):
            with self.assertRaisesRegex(ValueError, "Dev API writes"):
                otto_dev._dev_api_send(
                    "PATCH", "/repos/o/r/issues/comments/1", {"body": "x"})

    def test_a_comment_post_without_credentials_uses_the_brokered_issue_command(self):
        import os
        from unittest import mock

        import otto_dev

        endpoint = "/repos/banodoco/astrid-dev/issues/5476/comments"
        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0"}, clear=False), \
                mock.patch.object(otto_dev, "_dev_api_credentials",
                                  side_effect=ValueError("no token")), \
                mock.patch("subprocess.run",
                           return_value=mock.Mock(stdout="https://github.com/banodoco/astrid-dev"
                                                          "/issues/5476#issuecomment-8173309448\n")) as run:
            result = otto_dev._dev_api_send("POST", endpoint, {"body": "CLAIM x"})
        self.assertEqual(run.call_args.args[0],
                         ["gh", "issue", "comment", "5476", "--repo", "banodoco/astrid-dev",
                          "--body-file", "-"])
        self.assertEqual(run.call_args.kwargs["input"], "CLAIM x")
        self.assertEqual(result, {"html_url": "https://github.com/banodoco/astrid-dev/issues/5476"
                                             "#issuecomment-8173309448",
                                  "body": "CLAIM x", "id": 8173309448})

    def test_an_unconfirmed_comment_post_is_refused_not_recorded(self):
        import os
        from unittest import mock

        import otto_dev

        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0"}, clear=False), \
                mock.patch.object(otto_dev, "_dev_api_credentials",
                                  side_effect=ValueError("no token")), \
                mock.patch("subprocess.run", return_value=mock.Mock(stdout="")):
            with self.assertRaisesRegex(ValueError, "no confirmed comment"):
                otto_dev._dev_api_send(
                    "POST", "/repos/banodoco/astrid-dev/issues/1/comments", {"body": "x"})

    def test_a_close_without_credentials_uses_the_brokered_issue_command(self):
        import os
        from unittest import mock

        import otto_dev

        endpoint = "/repos/banodoco/astrid-dev/issues/5205"
        calls = []
        with mock.patch.dict(os.environ, {"ASTRID_GH_CACHE": "0"}, clear=False), \
                mock.patch.object(otto_dev, "_dev_api_credentials",
                                  side_effect=ValueError("no token")), \
                mock.patch.object(otto_dev, "_dev_api",
                                  side_effect=lambda method, path, payload=None: {"state": "closed"}) as api, \
                mock.patch("subprocess.run",
                           side_effect=lambda command, **kw: calls.append(command) or mock.Mock()):
            result = otto_dev._dev_api_send(
                "PATCH", endpoint, {"state": "closed", "state_reason": "completed"})
        self.assertEqual(result, {"state": "closed"})
        self.assertEqual(calls, [["gh", "issue", "close", "5205", "--repo", "banodoco/astrid-dev",
                                  "--reason", "completed"]])
        api.assert_called_once_with("GET", endpoint)


class DevApiPayloadEncodingTests(unittest.TestCase):
    """A Dev REST write hands Otto's transport a serialized JSON body (#5476).

    `otto.effects.github_api` passes its `payload` straight to `http.client`,
    which accepts only bytes or text, so a mapping body makes every
    `task close`/`plan complete` PATCH die as "GitHub board request could not
    be verified" (Otto catches the TypeError). Dev must encode like Otto's own
    board effects do.
    """

    ENDPOINT = "/repos/banodoco/astrid-dev/issues/comments/8052108311"

    def _send(self, payload):
        from unittest import mock

        import otto_dev

        sent = []

        def transport(method, endpoint, body=None, *, credentials=None):
            # http.client refuses a mapping; only bytes or text reach the wire.
            if not isinstance(body, (bytes, str)):
                raise TypeError("can't concat str to bytes")
            sent.append((method, endpoint, body))
            return {"id": 8052108311,
                    "html_url": "https://github.com/banodoco/astrid-dev/issues/5476"
                                "#issuecomment-8052108311"}

        with mock.patch("otto.effects.github_api", side_effect=transport), \
                mock.patch.object(otto_dev, "_dev_api_credentials", return_value=object()):
            result = otto_dev._dev_api_send("PATCH", self.ENDPOINT, payload)
        return result, sent

    def test_a_write_reaches_the_transport_as_json_bytes(self):
        import json

        result, sent = self._send({"body": "line one"})
        method, endpoint, body = sent[0]
        self.assertEqual((method, endpoint), ("PATCH", self.ENDPOINT))
        self.assertIsInstance(body, bytes)
        self.assertEqual(json.loads(body), {"body": "line one"})
        self.assertEqual(result["id"], 8052108311)

    def test_a_non_ascii_body_is_encoded_as_ascii_bytes(self):
        import json

        _result, sent = self._send({"body": "café — ünïcode"})
        body = sent[0][2]
        body.decode("ascii")  # never a latin-1 mangling of the declared UTF-8 JSON
        self.assertEqual(json.loads(body), {"body": "café — ünïcode"})


class AstridDevCleanMainStagingTests(unittest.TestCase):
    """Running `astrid_dev.py task accept|close|claim|release` on a clean `main` checkout
    stages the `tasks.md` edit onto a local `records/...` branch via a temporary worktree
    so `scripts/task_dispatch.py:current()` never sees a dirty controller tree."""

class AstridDevTransitionInPlaceTests(unittest.TestCase):
    """Running `astrid_dev.py task accept|close|claim|release` runs the transition in the checkout it
    was given and writes only the record it names: `task close` and `task accept` post the close on
    the plan board, the row's tick travels with the next record that touches the file, and there is
    no records branch, temporary worktree or staging line to land a tick on its own. A checkout on
    `main`, dirty or clean, is not a reason to stage the edit somewhere else."""

    TASKS_BEFORE = (
        "# Tasks\n\n"
        "| ID | Outcome | Route | Scope | Depends on | Focused proof | Progress |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        "| EX-4 | Upgrade flow | X | `agent/` | — | `pytest` | [ ] |\n"
    )
    TASKS_AFTER = TASKS_BEFORE.replace("| [ ] |", "| [x] merged " + "a" * 40 + "; READY-PROOF #4870/1; proof run; claims left: none |")

    def _init_repo(self, branch="main"):
        import subprocess

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "astrid-dev"
        root.mkdir()
        tasks = root / "plans" / "141-steerable-motion-external-h3-upgrade" / "tasks.md"
        tasks.parent.mkdir(parents=True)
        tasks.write_text(self.TASKS_BEFORE, encoding="utf-8")
        for cmd in (
            ["git", "init", "-q", "-b", branch],
            ["git", "config", "user.name", "Test User"],
            ["git", "config", "user.email", "test@example.com"],
            ["git", "remote", "add", "origin", "https://github.com/banodoco/astrid-dev.git"],
            ["git", "add", "."],
            ["git", "commit", "-q", "-m", "initial"],
        ):
            subprocess.run(cmd, cwd=root, check=True, capture_output=True, text=True)
        return root, tasks

    def _git(self, root, *args):
        import subprocess

        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout.strip()

    def test_task_accept_writes_the_tick_in_the_checkout_and_creates_no_branch(self):
        import contextlib
        import io
        from unittest import mock
        import astrid_dev
        from otto.transitions import Receipt

        root, tasks = self._init_repo("main")
        head_before = self._git(root, "rev-parse", "HEAD")
        seen_roots = []

        def fake_invoke(workspace, name, argv):
            seen_roots.append(workspace.root.resolve())
            self.assertEqual(name, "task-accept")
            target = workspace.root / "plans" / "141-steerable-motion-external-h3-upgrade" / "tasks.md"
            target.write_text(self.TASKS_AFTER, encoding="utf-8")
            return Receipt(transition=name, checked=("accept-checks",), changed=(str(target),))

        out = io.StringIO()
        with mock.patch("otto.config.load_workspace", side_effect=lambda p, **kw: SimpleNamespace(root=Path(p))), \
             mock.patch("otto.transitions.invoke", side_effect=fake_invoke), \
             contextlib.redirect_stdout(out):
            code = astrid_dev.main(
                ["task", "accept", "141", "EX-4", "--session", "steerable-motion-orchestrator",
                 "--ready-proof", "https://github.com/banodoco/astrid-dev/issues/4870#issuecomment-1"],
                root=root,
            )

        self.assertEqual(code, 0)
        # The transition ran in the checkout it was given, and its edit is that checkout's change.
        self.assertEqual(seen_roots, [root.resolve()])
        self.assertEqual(tasks.read_text(encoding="utf-8"), self.TASKS_AFTER)
        self.assertEqual(self._git(root, "rev-parse", "HEAD"), head_before)
        self.assertIn("plans/141-steerable-motion-external-h3-upgrade/tasks.md",
                      self._git(root, "status", "--porcelain"))
        self.assertEqual(self._git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/records/"), "")
        self.assertEqual(len(self._git(root, "worktree", "list", "--porcelain").split("\n\n")), 1)
        self.assertNotIn("records branch:", out.getvalue())

    def test_a_dirty_main_checkout_still_runs_the_transition_in_place(self):
        import contextlib
        import io
        from unittest import mock
        import astrid_dev
        from otto.transitions import Receipt

        root, _tasks = self._init_repo("main")
        (root / "notes.md").write_text("uncommitted scratch\n", encoding="utf-8")
        seen_roots = []

        def fake_invoke(workspace, name, argv):
            seen_roots.append(workspace.root.resolve())
            target = workspace.root / "plans" / "141-steerable-motion-external-h3-upgrade" / "tasks.md"
            target.write_text(self.TASKS_AFTER, encoding="utf-8")
            return Receipt(transition=name, changed=(str(target),))

        out = io.StringIO()
        with mock.patch("otto.config.load_workspace", side_effect=lambda p, **kw: SimpleNamespace(root=Path(p))), \
             mock.patch("otto.transitions.invoke", side_effect=fake_invoke), \
             contextlib.redirect_stdout(out):
            code = astrid_dev.main(["task", "accept", "141", "EX-4"], root=root)

        self.assertEqual(code, 0)
        self.assertEqual(seen_roots, [root.resolve()])
        self.assertEqual(self._git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/records/"), "")
        self.assertNotIn("records branch:", out.getvalue())

    def test_refused_or_noop_transition_leaves_the_checkout_unmoved(self):
        import contextlib
        import io
        from unittest import mock
        import astrid_dev
        from otto.transitions import Receipt

        root, _tasks = self._init_repo("main")
        for label, receipt in (
            ("refused", Receipt(transition="task-accept", missing=("behind",))),
            ("noop", Receipt(transition="task-accept", checked=("accept-checks",))),
        ):
            with self.subTest(label):
                out = io.StringIO()
                with mock.patch("otto.config.load_workspace", side_effect=lambda p, **kw: SimpleNamespace(root=Path(p))), \
                     mock.patch("otto.transitions.invoke", return_value=receipt), \
                     contextlib.redirect_stdout(out):
                    code = astrid_dev.main(["task", "accept", "141", "EX-4"], root=root)
                self.assertEqual(code, int(not receipt.ok))
                self.assertEqual(self._git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/records/"), "")
                self.assertEqual(self._git(root, "status", "--porcelain"), "")
                self.assertEqual(len(self._git(root, "worktree", "list", "--porcelain").split("\n\n")), 1)
                self.assertNotIn("records branch:", out.getvalue())

    def test_dry_run_writes_nothing(self):
        import contextlib
        import io
        from unittest import mock
        import astrid_dev
        from otto.transitions import Receipt

        root, tasks = self._init_repo("main")
        seen_roots = []

        def dry_invoke(workspace, name, argv):
            seen_roots.append(workspace.root.resolve())
            return Receipt(transition=name, dry_run=True, checked=("accept-checks",))

        out = io.StringIO()
        with mock.patch("otto.config.load_workspace", side_effect=lambda p, **kw: SimpleNamespace(root=Path(p))), \
             mock.patch("otto.transitions.invoke", side_effect=dry_invoke), \
             contextlib.redirect_stdout(out):
            code = astrid_dev.main(["task", "accept", "141", "EX-4", "--dry-run"], root=root)
        self.assertEqual(code, 0)
        self.assertEqual(seen_roots, [root.resolve()])
        self.assertEqual(tasks.read_text(encoding="utf-8"), self.TASKS_BEFORE)
        self.assertEqual(self._git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/records/"), "")
        self.assertEqual(self._git(root, "status", "--porcelain"), "")


if __name__ == "__main__":
    unittest.main()
