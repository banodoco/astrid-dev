#!/usr/bin/env python3
"""PK-7 fresh-author trial: prepare the sandbox, then verify what a separate session did.

The author is a fresh model session started by the supervising unit, not this script. This
script does the two things around it:

  prepare   builds an isolated workspace: its own HOME, an installed collection holding two real
            host packs (installed through the public ``add``), the installed author guide, the
            ``astrid-pack`` command (the public pack CLI plus an observer) and an empty author
            directory.
  finalize  reads the observer log the session left, re-reads every installed byte, compares the
            installed bytes with the author's Git commits and the harness's host origin, re-renders
            both hosts itself, and writes the transcript.

Run with the installed environment's interpreter. The session's own tool calls are recorded
separately in ``author-session.json`` and cross-checked here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOSTS = ("caption_tool", "chart_tool")
GUIDE_FILES = ("workflow-authoring.md", "creating-packs.md")
# Locations a fresh author must not read: the evidence this trial replaces, its harness and the
# product's source tree (the installed guide and public commands are the author's instructions).
FORBIDDEN = ("run_trial.py", "transcript.json", "independent-author.md", "test_independent_author",
             "astrid-dev", "/tmp/pk7-agent", "/home/ec2-user/astrid", "/home/ec2-user/pk7",
             "plans/142", "observer/probe.py", "hosts/")


HOST_TITLES = {"caption_tool": "Caption tool", "chart_tool": "Chart tool"}


def host_skill(pack: str) -> str:
    """A host's docs/SKILL.md. The repository ignores every SKILL.md, so it is written, not committed."""
    return (f"---\nname: {pack}\ndescription: Renders every palette contributed to {pack}.palette as one image.\n---\n\n"
            f"# {HOST_TITLES[pack]}\nA palette host. Contribute a palette at `{pack}.palette` (a `colors` list and an optional\n"
            "`label`); the host's `render` action draws every active contribution.\n")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def tree(root: Path) -> dict[str, str]:
    """Every file under root, by relative path, with its sha256."""
    return {p.relative_to(root).as_posix(): sha256_bytes(p.read_bytes())
            for p in sorted(root.rglob("*")) if p.is_file() and ".git" not in p.relative_to(root).parts}


def tree_digest(files: dict[str, str]) -> str:
    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode() + b"\0" + files[name].encode() + b"\n")
    return digest.hexdigest()


def git(root: Path, *args: str, binary: bool = False):
    proc = subprocess.run(["git", "-C", str(root), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=not binary)
    return proc.stdout if binary else proc.stdout.strip()


def cli(python: Path, home: Path, *args: str, stdin: str | None = None, cwd: Path | None = None) -> dict:
    env = dict(os.environ, HOME=str(home))
    env.pop("ASTRID_PACKS_PATH", None)
    proc = subprocess.run([str(python), "-m", "astrid.core.pack.cli", *args], env=env, cwd=cwd, input=stdin,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return {"argv": list(args), "exit": proc.returncode, "output": proc.stdout.strip()}


# ----------------------------------------------------------------------------- prepare
def prepare(product: Path, python: Path, workspace: Path) -> None:
    if workspace.exists():
        shutil.rmtree(workspace)
    home = workspace / "home"
    collection = home / "Astrid" / "packs"
    for path in (collection, workspace / "project" / ".astrid", workspace / "author",
                 workspace / "bin", workspace / "observer", workspace / "docs"):
        path.mkdir(parents=True, exist_ok=True)
    shim = workspace / "observer" / "python"
    shim.write_text(f'#!/bin/sh\nexec "{python}" "$@"\n')
    shim.chmod(0o755)
    for name in ("probe.py", "astrid-pack"):
        shutil.copy2(HERE / "observer" / name, workspace / "observer" / name)
    wrapper = workspace / "bin" / "astrid-pack"
    shutil.copy2(HERE / "observer" / "astrid-pack", wrapper)
    wrapper.chmod(0o755)
    (workspace / "observer" / "astrid-pack").unlink()
    for name in GUIDE_FILES:
        shutil.copy2(product / "docs" / "packs" / name, workspace / "docs" / name)

    # The host packs are published from their own Git origin and installed through the public add.
    origin = workspace / "host-origin"
    work, bare = origin / "work", origin / "source.git"
    work.mkdir(parents=True)
    git(work, "init", "-b", "main")
    git(work, "config", "user.name", "Host origin")
    git(work, "config", "user.email", "host@example.invalid")
    for host in HOSTS:
        shutil.copytree(HERE / "hosts" / host, work / "packs" / host)
        skill = work / "packs" / host / "docs" / "SKILL.md"
        skill.parent.mkdir(exist_ok=True)
        skill.write_text(host_skill(host), encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-m", "hosts")
    revision = git(work, "rev-parse", "HEAD")
    subprocess.run(["git", "clone", "--quiet", "--bare", str(work), str(bare)], check=True)
    installs = [cli(python, home, "add", str(bare), "--pack-id", host, "--subpath", f"packs/{host}",
                    "--revision", revision, "--yes") for host in HOSTS]
    if any(result["exit"] for result in installs):
        raise SystemExit(f"host install failed: {installs}")
    sources = {host: tree(work / "packs" / host) for host in HOSTS}
    (workspace / "observer" / "hosts.json").write_text(json.dumps(
        {"revision": revision, "source_tree": sources, "installs": installs}, indent=2, sort_keys=True))
    subprocess.run([str(wrapper), "__baseline"], check=True, env=dict(os.environ, HOME=str(home)))
    print(f"prepared {workspace}; hosts installed at {revision}")


# ----------------------------------------------------------------------------- finalize helpers
def log_records(workspace: Path) -> list[dict]:
    path = workspace / "observer" / "log.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for index, row in enumerate(rows, 1):
        # Parallel tool calls can share the wrapper's own counter; the line order is the order of record.
        row["call"], row["n"] = row["n"], index
    return rows


def installed_trees(observation: dict) -> dict[str, dict[str, str]]:
    packs: dict[str, dict[str, str]] = {}
    for name, digest in observation["files"].items():
        pack, _, rest = name.partition("/")
        packs.setdefault(pack, {})[rest] = digest
    return packs


def committed_tree(repo: Path, revision: str, subpath: str) -> dict[str, str]:
    names = [n for n in git(repo, "ls-tree", "-r", "--name-only", revision, subpath).splitlines() if n]
    return {n[len(subpath) + 1:]: sha256_bytes(git(repo, "show", f"{revision}:{n}", binary=True))
            for n in names}


class Report:
    def __init__(self) -> None:
        self.steps: list[dict] = []
        self.failures: list[str] = []

    def record(self, step: str, title: str, **fields) -> dict:
        entry = {"step": step, "title": title, **fields}
        self.steps.append(entry)
        print(f"\n=== {step}: {title}")
        return entry

    def check(self, label: str, ok: bool, detail: str = "") -> bool:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f" — {detail}" if detail else ""))
        if not ok:
            self.failures.append(f"{label}: {detail}")
        return bool(ok)


def imports_of(path: Path) -> list[str]:
    import ast
    modules: list[str] = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            modules += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.append(node.module)
    return sorted(set(modules))


def colors_in(files: dict[str, str], root: Path, pack: str, point: str) -> list[str]:
    import yaml
    out: list[str] = []
    for name in sorted(files):
        if name.startswith(f"extensions/{point}/") and name.endswith(".yaml"):
            out += list(yaml.safe_load((root / pack / name).read_text())["colors"])
    return out


# ----------------------------------------------------------------------------- finalize
def finalize(python: Path, workspace: Path, session_path: Path, out: Path) -> int:
    import yaml
    report = Report()
    home = workspace / "home"
    collection = home / "Astrid" / "packs"
    records = log_records(workspace)
    help_calls = [r["n"] for r in records if {"-h", "--help"} & set(r["argv"])]
    hosts_meta = json.loads((workspace / "observer" / "hosts.json").read_text())
    session = json.loads(session_path.read_text())

    # 1 ---- the session was a separate, isolated model session
    commands = [call["command"] for call in session["tool_calls"] if call.get("command")]
    reads = commands + [call["path"] for call in session["tool_calls"] if call.get("path")]
    touched = [c[:200] for c in reads if any(token in c for token in FORBIDDEN)]
    observer_reads = [c[:200] for c in reads if "/observer" in c]
    host_source_reads = [c[:120] for c in reads if "host-origin" in c]
    python_heredocs = [c[:120] for c in commands if re.search(r"\bpython3?\b", c)]
    report.record("fresh-session", "A separate model session, isolated from the evidence and the product source",
                  agent=session["agent"], model=session["model"], agent_id=session["agent_id"],
                  started_by=session["started_by"], tool_calls=len(session["tool_calls"]),
                  commands=len(commands), forbidden_references=touched, observer_reads=observer_reads,
                  host_source_reads=host_source_reads, commands_that_ran_python=python_heredocs,
                  report_path="author/REPORT.md")
    report.check("the session ran as its own agent, not as this script", bool(session["agent_id"]) and session["agent"] != "harness")
    report.check("the session made tool calls of its own", len(commands) >= 10, str(len(commands)))
    report.check("no command or read touched the evidence, the harness or the product source", not touched, str(touched))
    report.check("the session never read the observer's files", not observer_reads, str(observer_reads))

    # 2 ---- discovery through the public contract
    inspected = {host: [r for r in records if r["argv"][:2] == ["inspect", host] and "--point" in r["argv"]
                        and r["exit"] == 0] for host in HOSTS}
    report.record("discover", "Read both hosts' palette contracts",
                  outputs={host: rs[0]["output"] if rs else None for host, rs in inspected.items()})
    for host, rs in inspected.items():
        text = rs[0]["output"] if rs else ""
        report.check(f"inspect --point published {host}'s contract",
                     f"owner: {host}" in text and "api: 1..2" in text, text[:120])

    # 3 ---- what the author wrote and installed
    author_dir = workspace / "author"
    repos = sorted(p.parent for p in author_dir.rglob(".git") if p.is_dir())
    report.check("the author published packs from a Git repository of their own", bool(repos), str(repos))
    repo = repos[0] if repos else author_dir
    add_records = [r for r in records if r["argv"][:1] == ["add"] and r["exit"] == 0 and "--pack-id" in r["argv"]]
    installed_packs = sorted({a for r in add_records for a in r["argv"][r["argv"].index("--pack-id") + 1:][:1]})
    report.record("author", "What the fresh author wrote and installed",
                  repository=str(repo.relative_to(workspace)) if repo != author_dir else ".",
                  installed_by_the_author=installed_packs,
                  author_files={p.relative_to(workspace).as_posix(): sha256_bytes(p.read_bytes())
                                for p in sorted(author_dir.rglob("*")) if p.is_file() and ".git" not in p.relative_to(author_dir).parts})
    first_add = {r["argv"][r["argv"].index("--pack-id") + 1]: r for r in add_records}
    contribution_packs = sorted(set(first_add) - set(HOSTS))
    report.check("the author installed two contribution packs", len(contribution_packs) == 2, str(contribution_packs))

    # 4 ---- public interfaces, scanned over authored files and over installed bytes
    scanned: dict[str, list[str]] = {}
    for path in sorted(author_dir.rglob("*.py")):
        scanned[path.relative_to(workspace).as_posix()] = imports_of(path)
    final = records[-1].get("observation") or next(r["observation"] for r in reversed(records) if "observation" in r)
    installed_now = installed_trees(final)
    for pack in sorted(set(installed_now) - set(HOSTS)):
        for name in installed_now[pack]:
            if name.endswith(".py"):
                scanned[f"installed:{pack}/{name}"] = imports_of(collection / pack / name)
    private = {path: [m for m in mods if m == "astrid.core" or m.startswith("astrid.core.")]
               for path, mods in scanned.items()}
    private = {path: mods for path, mods in private.items() if mods}
    shell_private = [c for c in commands if re.search(r"astrid\.core\.(?!pack\.cli)|import astrid|from astrid", c)]
    report.record("public-interfaces", "Scan authored files, installed contribution bytes and the session's commands",
                  files_scanned=scanned, violations=private, commands_importing_astrid=shell_private,
                  note="host packs are the harness's and import the registry like a product host; they are not scanned as author code")
    report.check("no authored or installed contribution file imports a private astrid.core module", not private, str(private))
    report.check("no command of the session imported astrid", not shell_private, str(shell_private))

    # 5 ---- deliberate bad API version
    bad = [r for r in records if r["argv"][:1] == ["validate"] and r["exit"] != 0 and re.search(r"targets \S+ api 7;", r["output"])]
    refusal_lines = [ln for ln in (bad[0]["output"].splitlines() if bad else []) if "api 7" in ln or ln.startswith("fix:")]
    later_validate = [r for r in records if bad and r["n"] > bad[0]["n"] and r["argv"][:2] == bad[0]["argv"][:2] and r["exit"] == 0]
    accepted_by_add = [r for r in records if bad and r["n"] > bad[0]["n"] and r["argv"][:1] == ["add"] and r["exit"] == 0
                       and "--pack-id" in r["argv"] and r["argv"][r["argv"].index("--pack-id") + 1] == "harbour_caption"]
    report.record("bad-api", "A deliberate unsupported API version, then recovery",
                  refused={"n": bad[0]["n"], "argv": bad[0]["argv"], "exit": bad[0]["exit"], "lines": refusal_lines} if bad else None,
                  validated_again_by_the_author=bool(later_validate),
                  accepted_afterwards_by=("validate" if later_validate else "add" if accepted_by_add else None),
                  accepted_afterwards_at=(later_validate or accepted_by_add or [{"n": None}])[0]["n"])
    report.check("Astrid refused api 7 with the supported range and a fix",
                 bool(bad) and "supports 1..2" in bad[0]["output"] and "fix: set api to a supported version (1..2)" in bad[0]["output"],
                 str(refusal_lines))
    report.check("the corrected pack was accepted afterwards", bool(later_validate or accepted_by_add), "")

    # 6 ---- deliberate identical keys
    clashes = [r for r in records if "relationships" in r and any(p.get("kind") == "repeated_key" for p in r["relationships"]["problems"])]
    clean_after = [r for r in records if clashes and r["n"] > clashes[0]["n"] and "relationships" in r
                   and not r["relationships"]["problems"]]
    problem = next((p for p in clashes[0]["relationships"]["problems"] if p["kind"] == "repeated_key"), None) if clashes else None
    report.record("identical-keys", "One contribution key declared for two points",
                  problem=problem, clean_afterwards=clean_after[0]["n"] if clean_after else None)
    report.check("the clash is reported with both point paths and a fix",
                 bool(problem) and "caption_tool.palette" in problem["error"] and "chart_tool.palette" in problem["error"]
                 and bool(problem.get("fix")), str(problem))
    report.check("the view is clean once the author renames it", bool(clean_after), "")

    # 7 ---- absent optional service
    absent = [r for r in records if r["argv"][:1] in (["validate"], ["add"]) and r["exit"] != 0
              and "colorsvc" in r["output"] and "Missing" in r["output"]]
    report.record("absent-service", "A pack that needs a service that is not installed",
                  refused=absent[0] if absent else None, installed_after=sorted(installed_now))
    report.check("the missing service is refused with the remedy", bool(absent) and "Install the dependency pack" in absent[0]["output"],
                 absent[0]["output"][:200] if absent else "no refusal")
    report.check("the refused pack and colorsvc are not installed", "colorsvc" not in installed_now and not any(
        p.endswith("lookup") for p in installed_now), str(sorted(installed_now)))

    # 8 ---- installed host bytes, host outputs and the lifecycle, from the observer's snapshots
    # the wrapper also observes `update --help` and the like; only a command that ran counts
    steps = [r for r in records if "observation" in r and r["n"] not in help_calls]
    baseline = steps[0]["observation"]
    host_source = {h: tree_digest(hosts_meta["source_tree"][h]) for h in HOSTS}

    def host_files(obs: dict, host: str) -> dict[str, str]:
        return installed_trees(obs).get(host, {})

    def source_present(obs: dict, host: str) -> bool:
        installed = host_files(obs, host)
        return all(installed.get(name) == digest for name, digest in hosts_meta["source_tree"][host].items())

    def host_extras(obs: dict, host: str) -> dict[str, str]:
        source = hosts_meta["source_tree"][host]
        return {name: digest for name, digest in host_files(obs, host).items() if name not in source}

    extras_constant = all(host_extras(r["observation"], h) == host_extras(baseline, h) for r in steps for h in HOSTS)
    report.record("installed-hosts", "Installed host bytes against the host origin, at every transition",
                  source_digest=host_source,
                  installer_files_beside_the_source={h: sorted(host_extras(baseline, h)) for h in HOSTS},
                  transitions=[{"n": r["n"], "argv": r["argv"][:1],
                                "host_source_files_identical": {h: source_present(r["observation"], h) for h in HOSTS},
                                "installed_tree_digest": {h: tree_digest(host_files(r["observation"], h)) for h in HOSTS}}
                               for r in steps])
    report.check("every host source file is installed byte for byte at every observed transition",
                 all(source_present(r["observation"], h) for r in steps for h in HOSTS), "")
    report.check("the installed host trees never changed across the whole session (installer files included)",
                 extras_constant and len({tree_digest(host_files(r["observation"], h)) for r in steps for h in [HOSTS[0]]}) == 1
                 and len({tree_digest(host_files(r["observation"], h)) for r in steps for h in [HOSTS[1]]}) == 1, "")

    def renders(r: dict, host: str) -> dict:
        return r["observation"]["renders"][host]

    lifecycle = []
    for r in steps:
        lifecycle.append({
            "n": r["n"], "argv": r["argv"], "exit": r.get("exit"),
            "packs": sorted(installed_trees(r["observation"])),
            "renders": {h: {"ok": renders(r, h).get("ok"), "digest": renders(r, h).get("digest"),
                            "bytes": renders(r, h).get("bytes"),
                            "contributions": (renders(r, h).get("receipt") or {}).get("inputs", {}).get("contributions"),
                            "colors": (renders(r, h).get("receipt") or {}).get("inputs", {}).get("colors")}
                        for h in HOSTS},
        })
    report.record("lifecycle", "Every collection change, with the installed bytes and both hosts' rendered output",
                  transitions=lifecycle)
    report.check("both hosts rendered after every change", all(renders(r, h).get("ok") for r in steps for h in HOSTS), "")

    by_kind = {k: [r for r in steps if r["argv"][:1] == [k] and r["exit"] == 0] for k in ("add", "update", "rollback", "remove")}
    report.check("the author ran add, update, rollback and remove", all(by_kind[k] for k in by_kind),
                 str({k: len(v) for k, v in by_kind.items()}))

    # 9 ---- the host output follows the committed source: installed bytes == commit, colours == commit
    def declared_colors(commit: str, pack: str, point: str) -> list[str]:
        sub = f"packs/{pack}" if (repo / "packs" / pack).exists() else pack
        files = committed_tree(repo, commit, sub)
        out: list[str] = []
        for name in sorted(files):
            if name.startswith(f"extensions/{point}/") and name.endswith(".yaml"):
                blob = git(repo, "show", f"{commit}:{sub}/{name}")
                out += list(yaml.safe_load(blob)["colors"])
        return out

    def commit_of(r: dict) -> str | None:
        argv = r["argv"]
        return argv[argv.index("--revision") + 1] if "--revision" in argv else None

    byte_checks = []
    for r in by_kind["add"] + by_kind["update"]:
        commit = commit_of(r)
        if not commit or r.get("exit") != 0:
            continue
        packs = [r["argv"][r["argv"].index("--pack-id") + 1]] if r["argv"][0] == "add" else \
            [a.partition("=")[0] for a in r["argv"] if "=" in a and not a.startswith("--")]
        for pack in packs:
            sub = r["argv"][r["argv"].index("--subpath") + 1] if "--subpath" in r["argv"] else \
                next((a.partition("=")[2] for a in r["argv"] if a.startswith(f"{pack}=")), pack)
            committed = committed_tree(repo, commit, sub)
            now = installed_trees(r["observation"]).get(pack, {})
            same = all(now.get(k) == v for k, v in committed.items())
            byte_checks.append({"n": r["n"], "pack": pack, "commit": commit, "files": len(committed), "installed_matches_commit": same})
    report.record("installed-bytes", "Installed contribution bytes against the author's commits", checks=byte_checks)
    report.check("every installed contribution file equals the committed file", byte_checks and all(c["installed_matches_commit"] for c in byte_checks), str(byte_checks))

    # what each host drew at the end of the session
    final_state = {}
    for host in HOSTS:
        receipt = renders(steps[-1], host).get("receipt") or {}
        final_state[host] = receipt.get("inputs", {})
    report.record("host-output", "What each host rendered from the installed declarations",
                  final=final_state, digests={h: renders(steps[-1], h).get("digest") for h in HOSTS})
    first_render = {h: renders(by_kind["add"][-1], h) for h in HOSTS}
    report.check("the two hosts rendered different images from their own contributions",
                 first_render["caption_tool"]["digest"] != first_render["chart_tool"]["digest"], "")
    report.check("each host's render receipt names the author's contribution for its own point",
                 all(any(c.startswith("harbour") or "." in c for c in (first_render[h]["receipt"]["inputs"]["contributions"] or []))
                     and bool(first_render[h]["receipt"]["inputs"]["contributions"]) for h in HOSTS), str(
                         {h: first_render[h]["receipt"]["inputs"]["contributions"] for h in HOSTS}))

    # 10 ---- disable: render calls the author made, with the project config as it stood at each call
    chart_id = next((c for r in steps if r.get("observation") for c in (renders(r, "chart_tool").get("receipt") or {}).get("inputs", {}).get("contributions", [])
                     if c.startswith("harbour_chart")), None)
    rendered = [r for r in records if r.get("render") and r["render"].get("receipt")]

    def contributions_of(r: dict) -> list[str]:
        return r["render"]["receipt"]["inputs"]["contributions"]

    off = [r for r in rendered if chart_id and chart_id in (r.get("project_config") or "")]
    on_before = [r for r in rendered if chart_id and r["n"] < (off[0]["n"] if off else 0) and chart_id not in (r.get("project_config") or "")
                 and r["render"]["host"] == "chart_tool" and chart_id in contributions_of(r)]
    on_after = [r for r in rendered if off and r["n"] > off[-1]["n"] and chart_id not in (r.get("project_config") or "")
                and r["render"]["host"] == "chart_tool" and chart_id in contributions_of(r)]
    report.record("disable", "A contribution disabled in the project config, then enabled again",
                  disabled_id=chart_id,
                  while_disabled=[{"n": r["n"], "host": r["render"]["host"], "config": r["project_config"],
                                   "contributions": contributions_of(r), "digest": r["render"]["digest"]} for r in off],
                  before=[{"n": r["n"], "digest": r["render"]["digest"]} for r in on_before[-1:]],
                  after=[{"n": r["n"], "digest": r["render"]["digest"]} for r in on_after[:1]])
    off_chart = [r for r in off if r["render"]["host"] == "chart_tool"]
    off_caption = [r for r in off if r["render"]["host"] == "caption_tool"]
    report.check("with the chart contribution disabled the chart host drew nothing from it",
                 bool(off_chart) and all(not contributions_of(r) for r in off_chart), str([contributions_of(r) for r in off_chart]))
    report.check("with it disabled the caption host was unaffected",
                 bool(off_caption) and all(contributions_of(r) for r in off_caption), "")
    report.check("enabling it again restored the chart host's image byte for byte",
                 bool(on_before and on_after) and on_before[-1]["render"]["digest"] == on_after[0]["render"]["digest"], "")

    # 11 ---- update changes, rollback restores, removal leaves the rest
    if by_kind["add"] and by_kind["update"] and by_kind["rollback"] and by_kind["remove"]:
        add_last, upd, rb, rm = by_kind["add"][-1], by_kind["update"][0], by_kind["rollback"][0], by_kind["remove"][0]
        caption_before, caption_upd, caption_rb = (renders(x, "caption_tool") for x in (add_last, upd, rb))
        chart_before, chart_rm = renders(add_last, "chart_tool"), renders(rm, "chart_tool")
        report.record("update-rollback-removal", "Changed, restored and removed host output, with installed bytes",
                      caption={"before": caption_before.get("digest"), "after_update": caption_upd.get("digest"),
                               "after_rollback": caption_rb.get("digest")},
                      chart={"before": chart_before.get("digest"), "after_removal": chart_rm.get("digest"),
                             "contributions_after_removal": (chart_rm.get("receipt") or {}).get("inputs", {}).get("contributions")},
                      installed_packs_after_removal=sorted(installed_trees(rm["observation"])))
        report.check("the caption host's rendered image changed on update", caption_before["digest"] != caption_upd["digest"], "")
        report.check("rollback restored the caption host's rendered image byte for byte", caption_rb["digest"] == caption_before["digest"], "")
        report.check("rollback restored the installed contribution bytes",
                     installed_trees(rb["observation"]).get(first_contribution(caption_before)) ==
                     installed_trees(add_last["observation"]).get(first_contribution(caption_before)), "")
        report.check("removal left no file of the removed pack in the collection",
                     removed_clean(records, rm), "")
        report.check("the chart host kept running with no contribution after removal",
                     chart_rm.get("ok") and not (chart_rm["receipt"]["inputs"]["contributions"] or []),
                     str(chart_rm.get("receipt", {}).get("inputs")))
        report.check("removal changed neither host's bytes nor the caption host's output",
                     all(host_files(rm["observation"], h) == host_files(baseline, h) for h in HOSTS)
                     and renders(rm, "caption_tool")["digest"] == caption_before["digest"], "")

    # 11b ---- what the hosts drew is what was committed, at each step
    caption_expected: list[tuple[int, list[str]]] = []
    stack: list[list[str]] = []
    for r in steps:
        kind = r["argv"][0] if r["argv"] else ""
        if r.get("exit") != 0 or kind not in ("add", "update", "rollback"):
            continue
        if kind == "add" and r["argv"][r["argv"].index("--pack-id") + 1] == "harbour_caption":
            stack = [declared_colors(commit_of(r), "harbour_caption", "caption_tool.palette")]
        elif kind == "update":
            stack.append(declared_colors(commit_of(r), "harbour_caption", "caption_tool.palette"))
        elif kind == "rollback" and len(stack) > 1:
            stack.pop()
        else:
            continue
        caption_expected.append((r["n"], list(stack[-1])))
    drawn = {r["n"]: renders(r, "caption_tool")["receipt"]["inputs"]["colors"] for r in steps}
    comparisons = [{"n": n, "committed": colors, "drawn": drawn[n]} for n, colors in caption_expected]
    report.record("host-draws-the-commit", "The caption host's drawn colours against the colours in the author's commits",
                  comparisons=comparisons)
    report.check("after add, update and rollback the host drew exactly the committed colours",
                 bool(comparisons) and all(c["committed"] == c["drawn"] for c in comparisons), str(comparisons))

    # 12 ---- the harness reads the final collection from disk and renders it itself
    on_disk = {p.relative_to(collection).as_posix(): sha256_bytes(p.read_bytes()) for p in sorted(collection.rglob("*")) if p.is_file()}
    last = steps[-1]["observation"]["files"]
    disk_trees = installed_trees({"files": on_disk})
    removed_pack = "harbour_chart"
    report.check("the collection on disk after the session equals the last observed snapshot", on_disk == last, "")
    report.check("the removed pack is absent from disk and the hosts are intact",
                 removed_pack not in disk_trees and all(
                     all(disk_trees[h].get(n) == d for n, d in hosts_meta["source_tree"][h].items()) for h in HOSTS), "")
    independent = {}
    for host in HOSTS:
        request = workspace / "observer" / "final-request.json"
        request.write_text(json.dumps({"action": "render", "collection": str(collection), "host": host,
                                       "attempt": str(workspace / "project" / ".attempts" / f"final-{host}")}))
        proc = subprocess.run([str(workspace / "observer" / "python"), str(workspace / "observer" / "probe.py"), str(request)],
                              cwd=workspace / "project", env=dict(os.environ, HOME=str(home)), text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        independent[host] = json.loads(proc.stdout) if proc.returncode == 0 else {"ok": False, "error": proc.stderr[-300:]}
    last_renders = {h: renders(steps[-1], h) for h in HOSTS}
    report.record("independent-rerender", "The harness reads the final installed collection from disk and renders it itself",
                  disk_files=len(on_disk), packs_on_disk=sorted(p for p in disk_trees if not p.startswith(".")),
                  rendered={h: {"digest": independent[h].get("digest"), "bytes": independent[h].get("bytes"),
                                "contributions": (independent[h].get("receipt") or {}).get("inputs", {}).get("contributions")}
                            for h in HOSTS})
    report.check("the harness's own final render equals the last observed render",
                 all(independent[h].get("digest") == last_renders[h].get("digest") for h in HOSTS), "")

    payload = {"trial": "PK-7 fresh independent author", "session": {k: v for k, v in session.items() if k not in ("tool_calls", "prompt")},
               "steps": report.steps, "failures": report.failures,
               "session_digest": "sha256:" + sha256_bytes(session_path.read_bytes())}
    text = json.dumps(payload, indent=2) + "\n"
    text = text.replace(str(workspace), "<workspace>")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    keep = out.parent / "fresh_author_output"
    if keep.exists():
        shutil.rmtree(keep)
    shutil.copytree(author_dir, keep, ignore=shutil.ignore_patterns(".git", "source.git"))
    log_text = (workspace / "observer" / "log.jsonl").read_text().replace(str(workspace), "<workspace>")
    (out.parent / "observer-log.jsonl").write_text(log_text, encoding="utf-8")
    for path in keep.rglob("*"):
        if path.is_file():
            try:
                path.write_text(path.read_text(encoding="utf-8").replace(str(workspace), "<workspace>"), encoding="utf-8")
            except UnicodeDecodeError:
                pass
    print(f"\n{len(report.failures)} failure(s); transcript at {out}")
    return 1 if report.failures else 0


def first_contribution(render: dict) -> str:
    ids = (render.get("receipt") or {}).get("inputs", {}).get("contributions") or []
    return ids[0].split(".")[0] if ids else ""


def removed_clean(records: list[dict], removal: dict) -> bool:
    removed = [a for a in removal["argv"][1:] if not a.startswith("-")]
    now = installed_trees(removal["observation"])
    return all(pack not in now for pack in removed if pack not in HOSTS)


def extract_session(history: Path, agent_name: str, started_by: str, out: Path) -> None:
    """Write the fresh session's own tool calls and their results, from the supervisor's session log."""
    rows = [json.loads(line) for line in history.read_text().splitlines() if line.strip()]
    model = next(r["model"] for r in rows if r["type"] == "model_change")
    session_id = next(r["id"] for r in rows if r["type"] == "session")
    messages = [r["message"] for r in rows if r["type"] == "message"]
    results = {m["toolCallId"]: m for m in messages if m["role"] == "toolResult"}
    prompt = next(m for m in messages if m["role"] == "user")["content"][0]["text"]
    calls = []
    for m in messages:
        if m["role"] != "assistant":
            continue
        for block in m["content"]:
            if block.get("type") != "toolCall":
                continue
            args = {k: v for k, v in block["arguments"].items() if k != "i"}
            result = results.get(block["id"], {})
            text = "".join(b.get("text", "") for b in result.get("content", []))
            entry = {"tool": block["name"], "arguments": args, "result_head": text[:600],
                     "result_lines": text.count("\n") + 1, "is_error": bool(result.get("isError"))}
            if block["name"] == "bash":
                entry["command"] = args.get("command", "")
            elif "path" in args:
                entry["path"] = args["path"]
            calls.append(entry)
    out.write_text(json.dumps({
        "agent": agent_name, "agent_id": agent_name, "session_id": session_id, "model": model,
        "started_by": started_by, "prompt_sha256": sha256_bytes(prompt.encode()),
        "prompt": prompt, "tool_calls": calls}, indent=2) + "\n")
    print(f"{len(calls)} tool calls from {model}")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--product", required=True)
    p.add_argument("--workspace", required=True)
    e = sub.add_parser("session")
    e.add_argument("--history", required=True)
    e.add_argument("--agent", required=True)
    e.add_argument("--started-by", required=True)
    e.add_argument("--out", required=True)
    f = sub.add_parser("finalize")
    f.add_argument("--workspace", required=True)
    f.add_argument("--session", required=True)
    f.add_argument("--out", required=True)
    args = parser.parse_args()
    python = Path(sys.executable)
    if args.mode == "session":
        extract_session(Path(args.history), args.agent, args.started_by, Path(args.out))
        return 0
    if args.mode == "prepare":
        prepare(Path(args.product), python, Path(args.workspace))
        return 0
    return finalize(python, Path(args.workspace), Path(args.session), Path(args.out))


if __name__ == "__main__":
    raise SystemExit(main())
