"""Declared generated views, their sources, and stale-view diagnostics."""
from pathlib import Path
import posixpath
import subprocess
import os
import re
from typing import Callable
from urllib.parse import quote

from otto import views as _otto_views
from otto.views import (
    View as _OttoView, BLOCK_MARKER, _blank_fences, _block_regions,
    _index_parts, _owner_body, _render_block, _with_marker, expected,
    rebase_links, touched,
)

from agent_documents import AGENT_SOURCE_ROOT, discover_documents, routing_table_headers
from workspace import get_workspace
from records import PROJECTS, RELEASES, VISION, GAPS, RELEASE_ID, TEMPLATE_ROOTS

MARKER_PREFIX = get_workspace().marker_prefix


def View(name: str, sources: tuple[str, ...], target: str,
         render: Callable[[Path], str], region: bool | str | None = False) -> _OttoView:
    """Bind the legacy Dev constructor to Otto's string-region view type."""
    if region is True:
        region = "vision-summary"
    elif region is False:
        region = None
    return _OttoView(name, sources, target, render, region, marker_prefix=MARKER_PREFIX)


def _vision(root: Path) -> str:
    from export_public_vision import build, render_readme
    page = build(root, "0000000000000000000000000000000000000000")
    return render_readme(root, page)


def _root_readme(root: Path) -> str:
    from export_public_vision import build, render_root_readme
    page = build(root, "0000000000000000000000000000000000000000")
    return render_root_readme((root / "README.md").read_text(encoding="utf-8"), page)


def _root_statement(root: Path) -> str:
    from export_public_vision import build
    text = (root / "README.md").read_text(encoding="utf-8")
    start, end = "<!-- vision-statement:start -->", "<!-- vision-statement:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        return text
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    title = build(root, "0000000000000000000000000000000000000000")["vision"]["title"]
    return before + start + "\n" + f"**{title}.**" + "\n" + end + after


def _checks(root: Path) -> str:
    import sys
    result = subprocess.run([sys.executable, str(root / "scripts/astrid_dev.py"), "list"],
                            cwd=root, check=True, capture_output=True, text=True)
    return "# Registered checks\n\n" + "\n".join(f"- `{line}`" for line in result.stdout.splitlines()) + "\n"


def _catalog(root: Path) -> str:
    from records import projects
    path = root / f"{PROJECTS}/index.md"
    text = path.read_text(encoding="utf-8")
    start, end = "<!-- plan-catalog:start -->", "<!-- plan-catalog:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"view plan-catalog: {PROJECTS}/index.md must contain exactly one <!-- plan-catalog:start --> line and one <!-- plan-catalog:end --> line around the table; restore them")
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    lines = ["| Plan | Project | Goal | Status | Owner | Estimate | Waiting on |",
             "|---|---|---|---|---|---:|---|"]
    for row in projects(root):
        folder = re.search(r"\(([^/]+)/plan\.md\)", row[6]).group(1)
        values = [rebase_links(v, Path(PROJECTS) / folder, Path(PROJECTS)) for v in row[:6]]
        lines.append("| " + " | ".join([row[6], *values]) + " |")
    return before + start + "\n" + "\n".join(lines) + "\n" + end + after


def _status_definitions(root: Path) -> str:
    from lifecycle import definitions
    path = root / f"{PROJECTS}/index.md"
    text = path.read_text(encoding="utf-8")
    start, end = "<!-- status-definitions:start -->", "<!-- status-definitions:end -->"
    if text.count(start) != 1 or text.count(end) != 1:
        return text
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + "\n" + definitions() + "\n" + end + after


def release_membership(briefs: list[dict]) -> dict[str, list[dict]]:
    """Assign releases to their next shipping minor or major version."""
    result: dict[str, list[dict]] = {}
    pending = []
    minor = 0
    for brief in sorted(briefs, key=lambda b: int(b["number"])):
        pending.append(brief)
        if brief["kind"] in ("minor", "major"):
            if brief["kind"] == "minor":
                minor += 1
                version = f"0.{minor}"
            else:
                version = "1.0"
            result.setdefault(version, []).extend(pending)
            pending = []
    if pending:
        result.setdefault(f"0.{minor + 1}" if minor < 9 else "1.0", []).extend(pending)
    return result


def _strategy(root: Path, version: str) -> str:
    from records import release_brief
    text = (root / "strategy.md").read_text(encoding="utf-8")
    start, end = f"<!-- strategy-{version}:start -->", f"<!-- strategy-{version}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.find(start) > text.find(end):
        raise ValueError(f"view strategy-{version}: target must contain exactly one ordered {start} and {end} pair; restore them in strategy.md")
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    briefs = []
    for path in (root / RELEASES).glob("*.md"):
        if re.fullmatch(RELEASE_ID, path.stem):
            body = path.read_text(encoding="utf-8")
            brief = release_brief(body, strict=False, root=root)
            if brief["number"] and re.fullmatch(RELEASE_ID, brief["number"]):
                briefs.append(brief)
    releases = release_membership(briefs).get(version, [])
    links = []
    for brief in releases:
        milestone = brief["kind"] in ("minor", "major")
        label = f"Release {brief['number']}"
        if milestone:
            label += f" — {brief['title']}"
        link = f"[{label}]({RELEASES}/{brief['number']}.md)"
        if milestone:
            link += f" ({brief['state']})"
        links.append(link)
    generated = "**Releases:** " + " · ".join(links) + "\n" if links else ""
    # Release-linked plans remain in their owning briefs. Show strategic
    # targets without a draft allocation, and flag late allocations.
    from project_query import load_projects, filter_projects
    targets = filter_projects(load_projects(root, briefs=briefs), pending=True, milestone=version)
    unallocated = [item for item in targets if item["target_source"] == "explicit" and not item["draft_releases"]]
    late = [item for item in targets if item["late_allocation"]]
    for label, items in (("Targeted projects (not allocated)", unallocated), ("Later release allocation — review target", late)):
        if items:
            project_links = [f"[Plan {item['id']}]({PROJECTS}/{item['folder']}/plan.md)" for item in items]
            generated += ("\n" if generated else "") + f"**{label}:** " + " · ".join(project_links) + "\n"
    return before + start + "\n" + generated + end + after


# Release-candidate testing guide: one shared page whose five regions refresh
# from releases/*.md whenever a release is cut, opened or published. The
# selection rule lives in _release_candidates_data; each region is a plain
# View so docs.yml's refresh-generated job keeps docs/test-a-release.md current.
RELEASE_CANDIDATE_TARGET = "docs/test-a-release.md"
RELEASE_CANDIDATE_REGIONS = (
    "release-candidates-status",
    "release-candidates-mac",
    "release-candidates-linux",
    "release-candidates-windows",
    "release-candidates-report",
)
RELEASE_CANDIDATE_FALLBACK = (
    "Nothing is frozen for testing right now. "
    "The current release is at [astrid.haus](https://astrid.haus).")
# A cut SHA is a complete commit id; the 40-hex bound is what makes an
# unfinished page ("not yet set", a partial tuple) read as not frozen.
_CUT_SHA = re.compile(r"^[0-9a-f]{40}$")
_CUT_FIELD = re.compile(r"^\*\*Cut:\*\*[ \t]*(.*)$", re.M)


def _release_header(text: str) -> str:
    """A brief's header: everything before its first `## ` section."""
    return re.split(r"^## ", text, maxsplit=1, flags=re.M)[0]


def _cut_value(text: str) -> str | None:
    """The header's `**Cut:**` value: "" absent, None when the fields conflict.

    A release is re-cut in place, so several `**Cut:**` lines can accumulate.
    Conflicting values are ambiguous; returning None keeps the release out of the
    frozen set rather than advertising one cut's SHAs as if it were pinned.
    """
    values = [match.group(1).strip() for match in _CUT_FIELD.finditer(_release_header(text))]
    if not values:
        return ""
    return values[0] if len(set(values)) == 1 else None


def _cut_sha(cut: str | None, label: str) -> str | None:
    """The single 40-hex commit named by `label` in a Cut line, else None.

    A re-cut can leave one component named twice. Only one distinct SHA is
    unambiguous; two different SHAs for a component, or a missing field, are not
    a frozen tuple.
    """
    if not cut:
        return None
    matches = {match.group(1).lower() for match in
               re.finditer(rf"(?i)(?<![\w-]){label}[ \t]+`?([0-9a-f]{{40}})`?(?![\w-])", cut)}
    return matches.pop() if len(matches) == 1 else None


def _cut_date(cut: str | None) -> str:
    """The Cut line's date label: text before its first parenthesis, dash or repo list."""
    if not cut:
        return ""
    return re.split(r"\s*[\(—]|\s+--\s+|:\s+", cut, maxsplit=1)[0].strip()


def _release_branch_cut(text: str) -> bool:
    """Whether a `## Branches` table has a 40-hex `release` row; a malformed draft reads as no."""
    from otto.markdown import section_by_heading, split_table_row
    body = section_by_heading(text, "Branches", missing="none")
    if not body:
        return False
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = split_table_row(line)
        if len(cells) == 5 and cells[2] == "release" and _CUT_SHA.fullmatch(cells[3].lower()):
            return True
    return False


def _release_label(brief: dict) -> str:
    title = (brief.get("title") or "").strip()
    return f"Release {brief['number']} — {title}" if title else f"Release {brief['number']}"


def _release_link(number: str) -> str:
    """The brief link relative to the tester guide, so a moved RELEASES root still resolves."""
    base = Path(RELEASE_CANDIDATE_TARGET).parent.as_posix()
    return posixpath.relpath(f"{RELEASES}/{number}.md", base) + "#intent"


def _release_candidates_data(root: Path) -> dict:
    """Classify releases for the `release-candidates-*` regions of the tester guide.

    Only releases numbered above the highest `State: Released` page are
    candidates, so stale Drafts (Release 15) never appear. A candidate is
    *frozen* only when its `**Cut:**` line carries all three 40-hex SHAs; a
    draft whose `release/<N>/main` row is cut is *in progress*; anything else
    (a planned page whose cut is `not yet set`) is ignored. `primary` is the
    lowest-numbered frozen release.

    The App SHA must come from `releases/<N>.md`'s `**Cut:**` line, NOT from
    `public/install-manifest.json`'s `app.sha`: `astrid-app/scripts/installer/pin.mjs`
    never updates `app.sha`, so the manifest does not follow a cut.
    """
    from records import release_brief
    briefs = []
    for path in sorted((root / RELEASES).glob("*.md")):
        if not re.fullmatch(RELEASE_ID, path.stem):
            continue
        try:
            text = path.read_text(encoding="utf-8")
            brief = release_brief(text, strict=False, root=root)
        except (OSError, UnicodeError, ValueError):
            # A page mid-edit must not stop the guide from refreshing at all.
            continue
        number = brief.get("number")
        if not number or not re.fullmatch(r"[0-9]+", str(number)):
            continue
        brief["number_int"] = int(number)
        brief["text"] = text
        brief["cut"] = _cut_value(text)
        briefs.append(brief)
    briefs.sort(key=lambda brief: brief["number_int"])
    released = [brief for brief in briefs if brief.get("state") == "Released"]
    latest_released = released[-1] if released else None
    floor = latest_released["number_int"] if latest_released else None
    candidates = [brief for brief in briefs
                  if brief.get("state") == "Draft" and (floor is None or brief["number_int"] > floor)]
    for brief in candidates:
        cut = brief["cut"]
        brief["app_sha"] = _cut_sha(cut, "App")
        brief["agent_sha"] = _cut_sha(cut, "Agent")
        brief["runtime_sha"] = _cut_sha(cut, "Runtime")
        brief["cut_date"] = _cut_date(cut)
        brief["frozen"] = all(brief[key] for key in ("app_sha", "agent_sha", "runtime_sha"))
        brief["in_progress"] = not brief["frozen"] and _release_branch_cut(brief["text"])
    frozen = [brief for brief in candidates if brief["frozen"]]
    return {
        "briefs": briefs,
        "candidates": candidates,
        "frozen": frozen,
        "in_progress": [brief for brief in candidates if brief["in_progress"]],
        "latest_released": latest_released,
        "primary": frozen[0] if frozen else None,
    }


def _release_candidate_region(root: Path, region: str, body: str) -> str:
    """Replace one ordered marker pair of the tester guide, preserving its prose."""
    text = (root / RELEASE_CANDIDATE_TARGET).read_text(encoding="utf-8")
    start, end = f"<!-- {region}:start -->", f"<!-- {region}:end -->"
    if text.count(start) != 1 or text.count(end) != 1 or text.find(start) > text.find(end):
        raise ValueError(f"view {region}: target must contain exactly one ordered {start} and {end} "
                         f"pair; restore them in {RELEASE_CANDIDATE_TARGET}")
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    return before + start + "\n" + body + end + after


def _release_candidates_status(root: Path) -> str:
    data = _release_candidates_data(root)
    lines: list[str] = []
    if data["frozen"]:
        for brief in data["frozen"]:
            number = brief["number"]
            line = (f"**Frozen for testing, not yet approved for release:** "
                    f"[{_release_label(brief)}]({_release_link(number)})")
            if brief["cut_date"]:
                line += f" (cut {brief['cut_date']})"
            lines.append(line)
            highlight = " ".join((brief.get("highlight") or "").split())
            if highlight:
                lines += ["", highlight]
            lines += ["", "<details>", "<summary>Exact versions</summary>", "",
                      f"- Branch: `release/{number}/main`",
                      f"- App: `{brief['app_sha']}`",
                      f"- Agent: `{brief['agent_sha']}`",
                      f"- Runtime: `{brief['runtime_sha']}`",
                      f"- [Default packs](https://github.com/banodoco/astrid-app/blob/{brief['app_sha']}/public/install-manifest.json)",
                      "", "</details>"]
    else:
        lines.append(RELEASE_CANDIDATE_FALLBACK)
    if data["in_progress"]:
        lines.append("")
        for brief in data["in_progress"]:
            number = brief["number"]
            lines.append(f"**Also in progress (not frozen):** "
                         f"[{_release_label(brief)}]({_release_link(number)}) "
                         f"(`release/{number}/main`) — changes daily and may not start.")
    latest = data["latest_released"]
    if latest is not None:
        lines += ["", f"**Live now on [astrid.haus](https://astrid.haus):** "
                      f"[{_release_label(latest)}]({_release_link(latest['number'])})."]
    return _release_candidate_region(root, "release-candidates-status", "\n".join(lines) + "\n")


def _release_candidates_mac(root: Path) -> str:
    primary = _release_candidates_data(root)["primary"]
    if primary is None:
        body = RELEASE_CANDIDATE_FALLBACK + "\n"
    else:
        number = primary["number"]
        body = (
            "**Step 1 — Clone the app repository and start the separate copy:**\n\n"
            "```sh\n"
            "git clone --depth 1 https://github.com/banodoco/astrid-app.git astrid-release-tool &&\n"
            "  cd astrid-release-tool &&\n"
            f"  scripts/astrid-release/astrid-release release/{number}/main\n"
            "```\n\n"
            "**Step 2 — Manage or stop this separate copy later:**\n\n"
            "```sh\n"
            f"scripts/astrid-release/astrid-release status release/{number}/main\n"
            f"scripts/astrid-release/astrid-release update release/{number}/main\n"
            f"scripts/astrid-release/astrid-release stop release/{number}/main\n"
            "```\n\n"
            "Before reporting, run `status` and compare its commits with **Exact versions** above "
            "(a branch can move during a re-cut before this page refreshes). If you already built "
            "this branch before, run `update` first and follow its rebuild steps if it refuses.\n")
    return _release_candidate_region(root, "release-candidates-mac", body)


def _release_candidates_linux(root: Path) -> str:
    primary = _release_candidates_data(root)["primary"]
    if primary is None:
        body = RELEASE_CANDIDATE_FALLBACK + "\n"
    else:
        app = primary["app_sha"]
        manifest = f"https://raw.githubusercontent.com/banodoco/astrid-app/{app}/public/install-manifest.json"
        body = (
            "**Step 1 — Update Astrid on your computer:**\n\n"
            "```sh\n"
            f"curl -fsSL https://raw.githubusercontent.com/banodoco/astrid-app/{app}/public/install | \\\n"
            f"  ASTRID_INSTALL_MANIFEST_URL={manifest} \\\n"
            "  sh -s -- --update --yes --no-browser\n"
            "```\n\n"
            "If [astrid.haus](https://astrid.haus) opens in your browser, close it — that is the "
            "current release, not the test version. Continue to step 2.\n\n"
            "**Step 2 — Start the matching editor locally:**\n\n"
            "```sh\n"
            "git clone --no-checkout https://github.com/banodoco/astrid-app.git astrid-test-app &&\n"
            "  cd astrid-test-app &&\n"
            f"  git checkout --detach {app} &&\n"
            "  npx -y npm@11 ci &&\n"
            "  npm run dev:local\n"
            "```\n\n"
            "Keep this terminal open while testing. Do not run `npm run update` in this folder — "
            "it switches the editor back to the current published release.\n")
    return _release_candidate_region(root, "release-candidates-linux", body)


def _release_candidates_windows(root: Path) -> str:
    primary = _release_candidates_data(root)["primary"]
    if primary is None:
        body = RELEASE_CANDIDATE_FALLBACK + "\n"
    else:
        app = primary["app_sha"]
        manifest = f"https://raw.githubusercontent.com/banodoco/astrid-app/{app}/public/install-manifest.json"
        body = (
            "**Step 1 — Update Astrid on your computer (PowerShell):**\n\n"
            "```powershell\n"
            "$prevManifestUrl = $env:ASTRID_INSTALL_MANIFEST_URL\n"
            "try {\n"
            f"  $env:ASTRID_INSTALL_MANIFEST_URL = '{manifest}'\n"
            f"  & ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/banodoco/astrid-app/{app}/public/install.ps1'))) "
            "--update --yes --no-browser\n"
            "} finally {\n"
            "  if ($null -eq $prevManifestUrl) {\n"
            "    Remove-Item Env:ASTRID_INSTALL_MANIFEST_URL -ErrorAction SilentlyContinue\n"
            "  } else {\n"
            "    $env:ASTRID_INSTALL_MANIFEST_URL = $prevManifestUrl\n"
            "  }\n"
            "}\n"
            "```\n\n"
            "If [astrid.haus](https://astrid.haus) opens in your browser, close it — that is the "
            "current release, not the test version. Continue to step 2.\n\n"
            "**Step 2 — Start the matching editor locally (PowerShell):**\n\n"
            "```powershell\n"
            "& {\n"
            "  $ErrorActionPreference = 'Stop'\n"
            "  git clone --no-checkout https://github.com/banodoco/astrid-app.git astrid-test-app\n"
            "  if ($LASTEXITCODE -ne 0) { throw 'git clone failed; make sure astrid-test-app does not already exist.' }\n"
            "  Push-Location -LiteralPath 'astrid-test-app' -ErrorAction Stop\n"
            "  try {\n"
            f"    git checkout --detach {app}\n"
            "    if ($LASTEXITCODE -ne 0) { throw 'git checkout failed.' }\n"
            "    npx -y npm@11 ci\n"
            "    if ($LASTEXITCODE -ne 0) { throw 'npm ci failed.' }\n"
            "    npm run dev:local\n"
            "  } finally {\n"
            "    Pop-Location\n"
            "  }\n"
            "}\n"
            "```\n\n"
            "Keep this terminal open while testing. Do not run `npm run update` in this folder — "
            "it switches the editor back to the current published release.\n")
    return _release_candidate_region(root, "release-candidates-windows", body)


# The doctor bundle redacts common patterns, not every personal detail; say so
# plainly so a tester inspects the archive before posting it publicly.
_REDACTION_NOTE = (
    "The bundle command saves `astrid-doctor.zip` in your current folder using pattern-based "
    "redaction for common paths, usernames, and secrets. Check the files inside before posting "
    "publicly, and remove anything private.\n")
_ISSUE_TEMPLATE = "https://github.com/banodoco/astrid-dev/issues/new"


def _issue_link(**params: str) -> str:
    """A new-issue link whose values are percent-encoded, so parentheses never leak."""
    query = "&".join(f"{quote(key, safe='')}={quote(value, safe='')}"
                     for key, value in params.items())
    return f"{_ISSUE_TEMPLATE}?{query}"


def _release_candidates_report(root: Path) -> str:
    primary = _release_candidates_data(root)["primary"]
    if primary is None:
        body = (
            RELEASE_CANDIDATE_FALLBACK + "\n\n"
            f"- **[Tell us how it went]({_issue_link(template='observation.yml')})** "
            "— what worked, what felt awkward, even if nothing broke.\n"
            f"- **[Something broke]({_issue_link(template='bug.yml')})** "
            "— crashes, errors, or stuck steps.\n\n"
            "**Diagnostics on Mac, Linux or Windows:**\n\n"
            "```sh\n"
            "astrid doctor --bundle\n"
            "```\n\n"
            + _REDACTION_NOTE)
    else:
        number, app = primary["number"], primary["app_sha"]
        short, slug = app[:8], f"release-{number}-main"
        body = (
            f"- **[Tell us how it went]({_issue_link(template='observation.yml', title=f'observation: Release {number} test', version=f'Release {number} ({short})')})** "
            "— what worked, what felt awkward, even if nothing broke.\n"
            f"- **[Something broke]({_issue_link(template='bug.yml', version=f'Release {number} ({short})')})** "
            "— crashes, errors, or stuck steps.\n\n"
            "**Diagnostics on Mac** (the `astrid` command on your PATH is still your live install — "
            "use these instead):\n\n"
            "```sh\n"
            f"scripts/astrid-release/astrid-release status release/{number}/main\n"
            f"HOME=~/astrid-release/{slug}/home ~/astrid-release/{slug}/program/run-astrid doctor --bundle\n"
            "```\n\n"
            "**Diagnostics on Linux or Windows:**\n\n"
            "```sh\n"
            "astrid doctor --bundle\n"
            "```\n\n"
            + _REDACTION_NOTE)
    return _release_candidate_region(root, "release-candidates-report", body)


RELEASE_CANDIDATE_VIEWS = (
    View("release-candidates-status", (f"{RELEASES}/*.md",), RELEASE_CANDIDATE_TARGET,
         _release_candidates_status, "release-candidates-status"),
    View("release-candidates-mac", (f"{RELEASES}/*.md",), RELEASE_CANDIDATE_TARGET,
         _release_candidates_mac, "release-candidates-mac"),
    View("release-candidates-linux", (f"{RELEASES}/*.md",), RELEASE_CANDIDATE_TARGET,
         _release_candidates_linux, "release-candidates-linux"),
    View("release-candidates-windows", (f"{RELEASES}/*.md",), RELEASE_CANDIDATE_TARGET,
         _release_candidates_windows, "release-candidates-windows"),
    View("release-candidates-report", (f"{RELEASES}/*.md",), RELEASE_CANDIDATE_TARGET,
         _release_candidates_report, "release-candidates-report"),
)


ROLE_INDEX_TARGETS = (
    f"{AGENT_SOURCE_ROOT}/roles/leader.md",
    f"{AGENT_SOURCE_ROOT}/roles/dispatcher.md",
    f"{AGENT_SOURCE_ROOT}/roles/manager.md",
    f"{AGENT_SOURCE_ROOT}/roles/orchestrator.md",
    f"{AGENT_SOURCE_ROOT}/roles/optimiser.md",
    f"{AGENT_SOURCE_ROOT}/roles/planner.md",
    f"{AGENT_SOURCE_ROOT}/roles/worker.md",
)


def _agent_index(root: Path, target: str, *, shared: bool = False) -> str:
    """Render navigation from the same parsed documents used by skill builds."""
    from otto.workstreams import role_sections

    root = root.resolve()
    shared = shared or target == f"{AGENT_SOURCE_ROOT}/README.md"
    region = "shared-workstreams" if shared else "workstreams"
    role = None if target == f"{AGENT_SOURCE_ROOT}/README.md" else Path(target).stem
    before, after = _index_parts((root / target).read_text(encoding="utf-8"), target, region)

    def link(document):
        if document.root == root:
            return quote(Path(os.path.relpath(document.path, (root / target).parent)).as_posix(), safe="/")
        return quote(document.canonical_id, safe=":/-._~")

    content = role_sections(role, discover_documents(root), link=link)[region]
    return before + f"<!-- {region}:start -->\n" + content + f"\n<!-- {region}:end -->" + after


# A separately configured gaps root may lie outside the vision directory.
VISION_SOURCES = (VISION + "/**",) + (() if Path(GAPS).is_relative_to(VISION) else (GAPS + "/**",)) + (
    f"{PROJECTS}/*/plan.md", f"{PROJECTS}/priority.md")

VIEWS = (
    View("public-vision", VISION_SOURCES, f"{VISION}/README.md", _vision),
    View("root-vision-summary", VISION_SOURCES, "README.md", _root_readme, "vision-summary"),
    View("root-vision-statement", (f"{VISION}/intro.md",), "README.md", _root_statement, "vision-statement"),
    View("plan-catalog", (f"{PROJECTS}/*/plan.md", f"{PROJECTS}/priority.md"), f"{PROJECTS}/index.md", _catalog, "plan-catalog"),
    View("status-definitions", ("scripts/lifecycle.py",), f"{PROJECTS}/index.md", _status_definitions, "status-definitions"),
    View("check-catalog", ("scripts/checks.py",), "docs/checks.md", _checks),
) + tuple(
    View(f"workstream-index-{Path(target).stem}",
         ((Path(target).with_suffix("") / "*.md").as_posix(),),
         target, lambda root, target=target: _agent_index(root, target), "workstreams")
    for target in ROLE_INDEX_TARGETS
) + tuple(View(f"strategy-{version}", (f"{RELEASES}/*.md", f"{PROJECTS}/*/plan.md", f"{PROJECTS}/priority.md"), "strategy.md",
               lambda root, version=version: _strategy(root, version), f"strategy-{version}")
          for version in [*(f"0.{n}" for n in range(1, 10)), "1.0"]) + RELEASE_CANDIDATE_VIEWS


def otto_index_views(root: Path) -> tuple[_OttoView, ...]:
    """Otto's built-in agent indexes for every target Dev declares no copy of.

    Otto owns the shared-workstream indexes outright: its declaration reads both
    the role and shared folders, so Dev keeps no rival copy. Return the built-ins
    Dev does not declare so its own sync, check and preflight still cover them.
    """
    from agent_documents import skill_config_for_root
    declared = {view.name for view in VIEWS}
    indexes, _ = _otto_views.workstream_index_views(
        Path(root), skill_config_for_root(root), marker_prefix=MARKER_PREFIX)
    return tuple(view for view in indexes if view.name not in declared)


def check_view(view: _OttoView, root: Path) -> list[str]:
    return _otto_views.check_view(view, root, hint="run python3 scripts/astrid_dev.py sync",
                                  generic=False)


def check(root: Path) -> list[str]:
    declared, errors = views_for(root)
    return [*errors, *(message for view in declared for message in check_view(view, root))]


def sync(root: Path) -> list[str]:
    root = root.resolve()
    declared, errors = views_for(root)
    if errors:
        raise ValueError("shared blocks: " + "; ".join(errors))
    return _otto_views.sync(root, declared)


BLOCK_COPY_ROOTS = (AGENT_SOURCE_ROOT + "/", *(path + "/" for path in TEMPLATE_ROOTS), "docs/")
BLOCK_COPY_HISTORY = ("docs/ledger/", "docs/handoffs/")


def block_views(root: Path) -> tuple[tuple[_OttoView, ...], list[str]]:
    """Return one View per `block:<name>` copy region of tracked Markdown, and the errors found.

    Each copy is filled from the single `block-source:<name>` owner region. Problems are returned,
    never raised, so one bad marker cannot stop unrelated checks.
    """
    root = root.resolve()
    try:
        listing = subprocess.run(["git", "ls-files", "-z", "*.md"], cwd=root, check=True, capture_output=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return (), []
    owners: dict[str, list[str]] = {}
    copies: list[tuple[str, str]] = []
    errors: list[str] = []
    for path in sorted(p for p in listing.decode("utf-8").split("\0") if p):
        full = root / path
        if full.is_symlink() or not full.is_file():
            continue
        try:
            regions = _block_regions(full.read_text(encoding="utf-8"), path)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        for kind, name in regions:
            if kind == "block-source":
                owners.setdefault(name, []).append(path)
                if ("block", name) in regions:
                    errors.append(f"{path}: block {name} has a copy region inside its own owner file; remove the block:{name} region")
            elif not path.startswith(BLOCK_COPY_ROOTS) or path.startswith(BLOCK_COPY_HISTORY):
                errors.append(f"{path}: block {name} copy is not allowed here; put copies only under {', '.join(BLOCK_COPY_ROOTS[:-1])} or docs/, "
                              "never in docs/ledger/ or docs/handoffs/ (history)")
            else:
                copies.append((name, path))
    for name, paths in sorted(owners.items()):
        if len(paths) > 1:
            errors.append(f"block {name}: {len(paths)} owners ({', '.join(paths)}); keep exactly one block-source:{name} region")
    result = []
    for name, path in copies:
        if name not in owners:
            errors.append(f"{path}: block {name} has no owner; add a block-source:{name} region to the file that owns the rule")
        elif len(owners[name]) == 1 and path != owners[name][0]:
            result.append(View(f"block-{name}-{path}", (owners[name][0],), path,
                               lambda root, name=name, owner=owners[name][0], path=path: _render_block(root, name, owner, path),
                               f"block:{name}"))
    return tuple(result), errors


def _agent_routing_errors(root: Path, documents, blocks: tuple[_OttoView, ...] | None) -> list[str]:
    """Refuse authored policy copies; generated regions need one verified owner.

    Their content is checked by check_view and replaced by sync. Preflight must
    still permit regeneration after the canonical policy changes.
    """
    owner = f"{AGENT_SOURCE_ROOT}/shared/run-contract.md"
    texts = {(Path(AGENT_SOURCE_ROOT) / doc.relative).as_posix():
             doc.path.read_text(encoding="utf-8") for doc in documents if doc.origin != "otto"}
    errors = []
    if len(routing_table_headers(texts.get(owner, ""))) != 1:
        errors.append(f"{owner}: route policy must have exactly one route-to-model-family table")
    for path, text in texts.items():
        headers = routing_table_headers(text)
        if path == owner or not headers:
            continue
        if blocks is None:
            blocks, _ = block_views(root)
        copies = [view for view in blocks if view.target == path
                  and view.region == "block:routing" and view.sources == (owner,)]
        valid_copy = False
        if len(copies) == 1:
            region = _block_regions(text, path).get(("block", "routing"))
            valid_copy = (region is not None
                          and all(region[1] <= offset < region[2] for offset in headers))
        if not valid_copy:
            errors.append(f"{path}: competing route-to-model-family table; "
                          f"link directly to {owner}#routing-and-bindings instead")
    return errors


def agent_index_errors(root: Path, blocks: tuple[_OttoView, ...] | None = None) -> list[str]:
    """Preflight every canonical index before any generated target is written."""
    declared = tuple(view for view in VIEWS
                     if (view.target in ROLE_INDEX_TARGETS and view.region in ("workstreams", "shared-workstreams"))
                     or (view.target == f"{AGENT_SOURCE_ROOT}/README.md" and view.region == "shared-workstreams"))
    if not declared:
        return []  # A caller may select only unrelated views.
    root = root.resolve()
    try:
        documents = discover_documents(root)
        targets = {view.target for view in declared if view.region == "workstreams"}
        errors = []
        for document in documents:
            if document.kind == "workstream" and document.relative.parts[0] == "roles":
                role = document.relative.parts[1]
                parent = f"{AGENT_SOURCE_ROOT}/roles/{role}.md"
                if parent not in targets:
                    errors.append(f"{AGENT_SOURCE_ROOT}/{document.relative.as_posix()}: unregistered parent {parent}; "
                                  "declare its generated index target before adding workstreams")
        for view in declared:
            try:
                _index_parts((root / view.target).read_text(encoding="utf-8"), view.target, view.region)
            except (OSError, UnicodeError, ValueError) as exc:
                errors.append(str(exc))
        errors.extend(_agent_routing_errors(root, documents, blocks))
        return errors
    except (OSError, UnicodeError, ValueError) as exc:
        return [f"agent indexes: {exc}"]


def release_carry_views(root: Path) -> tuple[_OttoView, ...]:
    """One Moved-in-and-out view per unpublished release page; published pages are never regenerated."""
    import release_carry
    try:
        numbers = sorted(release_carry.open_pages(root))
    except OSError:
        return ()
    return tuple(View(f"release-carry-{n}", (f"{RELEASES}/*.md", f"{PROJECTS}/*/tasks.md"), f"{RELEASES}/{n}.md",
                      lambda root, n=n: release_carry.page(root, n), "release-carry") for n in numbers)


def views_for(root: Path) -> tuple[tuple[_OttoView, ...], list[str]]:
    """Dev's declared views, Otto's agent indexes, the shared-block copies and any block errors."""
    found, errors = block_views(root)
    return (tuple(VIEWS) + otto_index_views(root) + found + release_carry_views(root),
            [*errors, *agent_index_errors(root, found)])
