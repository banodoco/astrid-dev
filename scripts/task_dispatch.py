"""One Astrid programmatic dispatcher pass. Preview by default. See docs/task-dispatch.md."""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import contextlib
import copy
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
import hashlib
import fcntl
import inspect
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import uuid


def otto_pin_problem(root=None, *, require_pin=False):
    """One line naming the fix when the installed Otto is a git install of another commit than
    otto.toml pins, else None.

    A dispatcher pass fast-forwards its own checkout onto new code and reruns that code in a fresh
    process, so an `otto.toml` pin bump lands under a Python whose installed Otto is still the old
    commit; the new code then dies with a bare `ImportError` (RM#1/8093570591, 26 Dec 2026). This is
    checked before the `otto` imports below and again after a fast-forward, so the pass names the
    fix (or repairs it) instead of failing opaquely. Editable and non-git installs are deliberate and
    left alone, exactly as `astrid_dev.otto_pin_problem` does. Only a repair of a known stale git
    install must prove the new pin, even if the old metadata disappeared during setup."""
    import json
    import tomllib
    from importlib.metadata import PackageNotFoundError, distribution

    root = Path(root or Path(__file__).resolve().parent.parent)
    unverified = f"cannot verify the installed Otto pin for {sys.executable}" if require_pin else None
    try:
        pinned = tomllib.loads((root / "otto.toml").read_text())["otto"]["commit"]
        direct = json.loads(distribution("banodoco-otto").read_text("direct_url.json") or "{}")
    except (OSError, KeyError, ValueError, PackageNotFoundError):
        return unverified
    installed = (direct.get("vcs_info") or {}).get("commit_id")
    if not installed or (direct.get("dir_info") or {}).get("editable"):
        return unverified
    if installed == pinned:
        return None
    return (f"Otto {installed[:12]} is installed for {sys.executable}, but otto.toml pins "
            f"{pinned[:12]}; from the astrid-dev checkout root run: "
            f"bash env/otto-setup.sh --python {shlex.quote(sys.executable)}")


def install_pinned_otto(root=None):
    """Repair this interpreter's git install or return the reason the pass must stop."""
    root = Path(root or Path(__file__).resolve().parent.parent)
    # Never resolve a venv symlink to its base Python. The wake's PATH and VIRTUAL_ENV
    # may name a lane environment that must retain a different pin.
    python = Path(sys.executable)
    if not python.is_absolute():
        return "cannot run env/otto-setup.sh without an absolute controller Python"
    env = os.environ.copy()
    env["PATH"] = str(python.parent) + os.pathsep + env.get("PATH", os.defpath)
    if sys.prefix != sys.base_prefix:
        env["VIRTUAL_ENV"] = sys.prefix
    else:
        env.pop("VIRTUAL_ENV", None)
    # A pip destination inherited from a lane can redirect even an explicit `python -m pip`.
    for key in ("PIP_PYTHON", "PIP_TARGET", "PIP_PREFIX", "PIP_ROOT", "PIP_USER"):
        env.pop(key, None)
    setup = subprocess.run(["bash", str(root / "env/otto-setup.sh"), "--python", sys.executable],
                           cwd=root, env=env, check=False)
    if setup.returncode:
        return f"env/otto-setup.sh exited {setup.returncode} for {sys.executable}"
    return otto_pin_problem(root, require_pin=True)


# Checked before the `otto` imports: a pass on a checkout whose committed pin is not installed fails
# with the exact remediation rather than an `ImportError` from code the pin moved. It repairs itself
# once first: the committed pin is installed and the same command re-run in a fresh process, so a
# scheduled pass heals a checkout whose install lagged a pin bump instead of dying on every pass.
BOOTSTRAP_PIN_REPAIR_ENV = "ASTRID_BOOTSTRAP_PIN_REPAIR"


def bootstrap_pin_guard():
    """Install this checkout's committed Otto pin and re-run the command, once, when the pin is not
    the one installed for this interpreter. A pin that already matches is left alone.

    The one-shot guard (`BOOTSTRAP_PIN_REPAIR_ENV`) bounds that to a single repair, so a re-run
    whose pin is *still* stale exits loud rather than looping; a repair that fails exits loud with
    the installer's reason. This mirrors `fast_forward`'s install-then-exec shape."""
    problem = otto_pin_problem()
    if not problem:
        return
    if os.environ.get(BOOTSTRAP_PIN_REPAIR_ENV):
        raise SystemExit(problem)
    print(f"{problem}; installing otto.toml's pin and rerunning", file=sys.stderr, flush=True)
    if (reason := install_pinned_otto()):
        raise SystemExit(f"{problem} (installing the pin failed: {reason})")
    sys.stdout.flush()
    # The same interpreter options, script and arguments: only the repair guard changes.
    original = getattr(sys, "orig_argv", None) or [sys.executable, *sys.argv]
    os.execve(sys.executable, [sys.executable, *original[1:]],
              dict(os.environ, **{BOOTSTRAP_PIN_REPAIR_ENV: "1"}))


bootstrap_pin_guard()

from otto.config import load_workspace
from otto.transitions import invoke
import otto.runtime.routing as otto_routing

import dispatch_breaker
import dispatch_guard
import ember_runner as runner
import glm_runner as modal
import native_results
import landing_scope
import otto_dev as dev
from records import (authority_digest, authority_document, authority_excess, document_digest, lane_authority, lane_brief,
                     lane_dispatcher, lane_operative_sha256, parse_authority_maximum, section)

lane_deployer = lane_dispatcher
from workspace import ROOT, REPOSITORY_ENV, _origin_identity, get_workspace, repository_identity


@dataclass(frozen=True)
class Job:
    spec: runner.CardSpec
    holder: str
    provider: str
    model: str
    effort: str | None
    paths: tuple[str, ...]
    expected_base: str = ""
    native: bool = False
    integrate: bool = False
    authority: str = ""
    codex_config: str = ""
    key_env: str = ""
    modal_binding: dict | None = None  # DeepSeek Flash spend ledger for an N card.
    retry_tip: str = ""  # A permitted retry starts on, and replaces only, this preserved task tip.
    fork_base: str = ""  # Where that preserved branch joins the destination.
    timeout_seconds: int | None = None  # A permitted per-card worker budget; None keeps the runner default.
    managed_profile: str = ""
    also: tuple = ()  # One job per other repository of a card that spans several (the grant's `also`).
    reserved: bool = False  # A first start under the holder's own reservation: claimed already, never started.
    proof_venue: str = ""  # "pack-pr": the card proves on its draft PR's own checks, not a dispatched workflow.
    recovery: int = 0  # Same-holder recoveries before this start: 1 once the holder's earlier runner died.
    reservation_paths: tuple[str, ...] = ()  # Optional plan refinement. Proof still binds the original paths.
    native_pickup: tuple[str, Path] | None = None  # Host CLI only. Never read an author command from a card.
    generation: str = ""  # Durable local operation generation shared by all repositories of the holder.
    board_chain_tip: tuple | None = None  # Last board claim seen during preparation. Empty means first claim.
    board_reservation: str = ""  # Prior reservation comment only for a reserved start.
    recovery_basis: dict | None = None  # Explicit predecessor identity for interrupted recovery.
    launch_authority: dict | None = None  # The admitted assignment tuple a separate native taker re-verifies live.
    brief_sha256: str = ""  # The assignment digest this job's authority binds, frozen on the receipt.
    approval: str = ""  # The single-use RULING this job's grant came from, recorded so it can never be used twice.
    one_off: dict | None = None  # That ruling's own grant: the exact attempt-bound grant a later tick continues under.
    safe_retry: dict | None = None  # The lane's one delegated retry this attempt spends (`safe_retry_plan`), consumed at claim.

    @property
    def forecast(self):
        return self.reservation_paths or self.paths

    @property
    def repositories(self):
        """This job, then each other repository's, in the order one holder runs them."""
        return (self, *self.also)


PARENT = runner.PARENT_PROVIDER
TRANSPORTS = ("cli", "native")
MANAGED_PROFILE = runner.MANAGED_PROFILE
DEEPSEEK_FLASH_PROVIDER = "deepseek-flash"
DEEPSEEK_LEDGER = "deepseek-flash-ledger.json"
MANAGED_ASTRA = dict(transport="native", model="aws/us.openai.gpt-6.3-astra", effort="high")
MANAGED_XHARD = dict(transport="native", model="aws/us.anthropic.claude-sonnet-5-5", effort="default")
MANAGED_SHARD = dict(transport="native", model="gcp-native/gemini-4-neon", effort="high")

#: The managed routes the routing file may define: N, X and S bind an author, review and
#: plan_judgment the read-only review roles. Nothing else in a managed permit is overridable.
MANAGED_ROUTES = ("N", "X", "S", "review", "plan_judgment")

#: A resolved model whose leading segment names a Codex CLI worker (`codex-astra`, `codex-sol`).
CODEX_WORKER = re.compile(r"^codex(?:[/-]|$)")


TIMEOUT_MINUTES = (10, 240)


def card_timeout(grant):
    """The worker budget a permit grants one card, `timeout_minutes` (10 to 240), in seconds.
    Absent means the runner's default. Anything else refuses, so a typo never runs unbounded."""
    minutes = grant.get("timeout_minutes")
    if minutes is None:
        return None
    if type(minutes) is not int or not TIMEOUT_MINUTES[0] <= minutes <= TIMEOUT_MINUTES[1]:
        raise ValueError(f"timeout_minutes must be a whole number from {TIMEOUT_MINUTES[0]} to {TIMEOUT_MINUTES[1]}")
    return minutes * 60


def _binding_from_route(entry):
    """One routing-file entry as a managed binding: its exact model and effort, and its declared
    transport — except that a Codex CLI worker (`codex-astra`, `codex-sol`, …) always runs cli."""
    transport = "cli" if CODEX_WORKER.match(entry["model"]) else entry["transport"]
    binding = dict(transport=transport, model=entry["model"], effort=entry["effort"])
    if transport == "cli":
        binding.update({k: entry[k] for k in ("codex_config", "key_env") if entry.get(k)})
    return binding


def _load_routing_overrides():
    """The managed route bindings the routing file defines, or {} when none is configured.

    The routing file — `OTTO_MODEL_ROUTING`, else `<workspace>/model-routing.yaml`, else
    `~/.omp/agent/model-routing.yaml` — is the one place a model choice lives, so a managed permit
    resolves its routes here rather than pinning an id in Python. No file anywhere leaves every
    route on its static MANAGED_* default, so an isolated run behaves exactly as before."""
    table = otto_routing.optional_routing(workspace=ROOT)
    if not table:
        return {}
    return {route: _binding_from_route(table["routes"][route])
            for route in MANAGED_ROUTES if route in table["routes"]}


def managed_review():
    """The managed review route's binding: the routing file's `review` route when it defines one,
    else the static Astra default. Always independent, never a launch grant."""
    return dict(**(_load_routing_overrides().get("review") or MANAGED_ASTRA),
                independent=True, launch=False)


def managed_routes(permit):
    """Resolve the opt-in profile to its canonical author routes. A native binding runs on the
    supervising parent. Each route comes from the routing file when it defines one; with no file
    anywhere every route keeps its static MANAGED_* default."""
    if permit["managed_profile"] != MANAGED_PROFILE:
        raise ValueError("unknown managed_profile")
    if "astra" in permit or "astra_transport" in permit:
        raise ValueError("remove legacy astra and astra_transport from a managed permit")
    bindings = {
        "N": dict(transport="cli", model=modal.MANAGED_DEEPSEEK_MODEL, effort="default"),
        "X": MANAGED_XHARD.copy(),
        "S": MANAGED_SHARD.copy(),
    }
    bindings.update({route: binding for route, binding in _load_routing_overrides().items()
                     if route in bindings})
    routes = permit.get("routes", {})
    if not isinstance(routes, dict) or any(
            route not in bindings or binding != bindings[route] for route, binding in routes.items()):
        raise ValueError("managed routes must match the modal-v1 bindings")
    return bindings


def route_binding(permit, route):
    """A per-route binding from the permit's `routes`, or None for the shared `astra` binding."""
    if "managed_profile" in permit:
        if route not in ("N", "X", "S"):
            raise ValueError("unsupported managed author route")
        return managed_routes(permit)[route]
    return (permit.get("routes") or {}).get(route)


def transport(permit, route):
    binding = route_binding(permit, route)
    if binding is not None:
        return binding["transport"]
    shared = permit.get("astra_transport", "cli")
    return shared.get(route, "cli") if isinstance(shared, dict) else shared


def lane_of(permit, route, args):
    """Which pass takes this X/S route: cli (ordinary), astra (--native-astra) or parent (--native-parent)."""
    if transport(permit, route) == "cli":
        return "cli"
    return "parent" if route_binding(permit, route) is not None else "astra"


def pass_transport(args):
    return ("parent" if getattr(args, "native_parent", False)
            else "astra" if getattr(args, "native_astra", None) else "cli")


def takes_route(args, permit, number, card, route, attention):
    """Partition fresh and reserved starts alike, before spending a per-tick slot."""
    transport = pass_transport(args)
    if permit is not None and "allowed_routes" in permit and route not in permit["allowed_routes"]:
        note = f"ROUTE [{number}] {card}: route {route} is not bound by the lane assignment; skipped"
        if note not in attention:
            attention.append(note)
        return False
    if route not in ("X", "S"):
        return transport == "cli"
    if permit is None:
        return True
    want = lane_of(permit, route, args)
    if transport == "cli" and want != transport:
        note = (f"TRANSPORT [{number}] {card}: route {route} requires --native-{want} "
                "pass; skipped by cli pass")
        if note not in attention:
            attention.append(note)
    return transport == want


def check_routes(permit):
    # Each binding names its exact model and effort. Python cannot verify a native author's model.
    if "managed_profile" in permit:
        managed_routes(permit)
        return
    routes, shared = permit.get("routes", {}), permit.get("astra_transport", "cli")
    if not (shared in TRANSPORTS or isinstance(shared, dict) and all(
            r in ("X", "S") and t in TRANSPORTS for r, t in shared.items())):
        raise ValueError("astra_transport is cli or native, or a map of X and S to one of them")
    if not isinstance(routes, dict):
        raise ValueError("routes binds only X or S")
    for route, b in routes.items():
        keys = {"transport", "model", "effort"} | ({"codex_config", "key_env"} if isinstance(b, dict)
                                                    and b.get("transport") == "cli" else set())
        if (route not in ("X", "S") or not isinstance(b, dict) or b.get("transport") not in TRANSPORTS
                or not {"transport", "model", "effort"} <= set(b) <= keys
                or not runner.parent_binding_ok(b["model"], b["effort"])
                or b["transport"] == "cli" and "codex_config" not in b):
            raise ValueError("routes binds only X or S to a transport, exact model and effort, "
                             "and a cli route to its codex_config")


def context(plan):
    ws = load_workspace(ROOT, validate_registrations=False)
    return dev._dev_context(ws, SimpleNamespace(plan=str(plan)))


def plan_dispatcher(ctx):
    """The Dispatcher line that deploys this plan, exactly where otto_dev grants its session the
    dispatcher role: the plan's own lane brief when that line lists the plan, or, for a plan with
    no lane of its own, the one lane brief whose Dispatcher line lists it
    (`_dev_outside_dispatcher`). None otherwise. Two lane briefs listing a lane-less plan raise
    as ambiguous."""
    if dev._dev_dispatcher_plan(ctx):
        return dev._dev_dispatcher(ctx)
    return None if ctx.lane else dev._dev_outside_dispatcher(ctx)


def plan_dispatched(ctx):
    return bool(dev._dev_dispatcher_plan(ctx) or not ctx.lane and dev._dev_outside_dispatcher(ctx))


def dispatch_brief(ctx):
    """(path, text) of the lane brief the plan is dispatched under, or None."""
    if ctx.lane:
        return ctx.lane_path.as_posix(), ctx.lane_text
    found = dev._dev_outside_brief(ctx)
    return found[:2] if found else None


def board_orchestrators(ctx):
    """Who may stop or resume a holder on the plan board, as `_dev_plan_holders` reads it: a plan
    with no lane of its own also counts its manager."""
    found = dev._dev_role_ids(ctx.workspace, ctx, "orchestrator")
    if dev._dev_dispatcher_plan(ctx):
        return found
    return found | dev._dev_role_ids(ctx.workspace, ctx, "manager")


def direct_landing(ctx):
    """`release/<N>/main` when the plan records no plan branch and its branch record (Plans and
    order, or Run start's Release and landing) names its own release's main branch (Plan 124).
    Such a card branches `task/<plan>/<card>` from that tip and proves there; the orchestrator
    lands it by its own PR and closes it with `task close --pr` (`_dev_direct_main_landing`).
    None for any plan with a plan branch; other branch-record faults still raise."""
    try:
        dev._dev_branch_pairs(ctx)
        return None
    except ValueError as exc:
        if "not explicitly recorded" not in str(exc):
            raise
    branch = f"release/{ctx.release}/main"
    # Otto keeps only the first clause of Release and landing as the branch record; read it whole.
    landing = re.search(r"\*\*Release and landing:\*\*([^\n]*?)(?=\s\*\*[A-Z][\w ]*:\*\*|\n|$)",
                        getattr(ctx, "inputs", "") or "")
    record = f"{ctx.branch_record or ''} {landing[1] if landing else ''}".replace("\x60", "")
    return branch if re.search(rf"(?<![\w/-]){re.escape(branch)}(?![\w/-])", record) else None


def direct_pairs(ctx, card, repo, branch):
    """The code repositories a direct-landing card may write, each landing on `branch`: those the
    card names, plus the permit's repository. An astrid-dev records card has no such landing."""
    owner = ctx.repository.split("/")[0].casefold()
    names = {name.casefold() for name in dev._dev_card_repositories(dev._dev_task_row(ctx, card))}
    if repo:
        names.add(repo.split("/")[-1].casefold())
    return {f"{owner}/{name}": branch for name in names - {"astrid-dev"}}


def direct_main(spec):
    """Whether this card lands directly on its release's main branch instead of a plan branch."""
    return re.fullmatch(r"release/\d+/main", spec.plan_branch) is not None


def pack_pr_landing(ctx, repo):
    """The pinned revision `repo` is recorded at for this plan's pack-PR route, or None.

    The branch record names the pack repositories reached by pack PR (no release branch,
    staged in isolation); the plan, its inputs or the lane brief pins each one's revision.
    Both records are the plan's own (`runner.pack_pr_pins`), so a repository the plan does
    not record that way, or records without a single pin, gets no landing here."""
    if not repo:
        return None
    owner = (getattr(ctx, "repository", "") or "").split("/")[0]
    key = repo if "/" in repo else f"{owner}/{repo}"
    return runner.pack_pr_pins(ctx).get(key.casefold())


def pack_pairs(ctx, card, repo, pin):
    """The one repository a pack-PR card may write, branched `task/<plan>/<card>` from its pin.
    Nothing else is writable: no plan-branch repository joins a pack card's pairs."""
    owner = (getattr(ctx, "repository", "") or "").split("/")[0]
    key = repo if "/" in repo else f"{owner}/{repo}"
    return {key.casefold(): pin}


def pack_pr(spec):
    """Whether this card lands by draft pack PR from its recorded pin, never by merge."""
    return getattr(spec, "landing", "") == "pack-pr"


PACK_PR_VENUE = "pack-pr"
_PACK_VENUE_LINE = re.compile(r"(?m)^[-*] \*\*Pack-PR proof venue:\*\*[ \t]*(.*)$")
_ALIASES = dev._DEV_LEGACY_REPOSITORIES
# A repository name the workspace resolves, written outside backticks: one `landing_scope` reads in a
# Scope cell, or a standard alias.
_PLAIN_VENUE = re.compile(r"(?<![\w/.-])(" + "|".join(map(re.escape, landing_scope.REPOSITORIES))
                          + r")(?![\w#/.-])|(?<![\w/-])(" + "|".join(map(re.escape, _ALIASES)) + r")(?![\w/-])")


def brief_text(ctx):
    """The lane brief that deploys this plan: its own, or for a plan with no lane of its own the one
    lane brief whose Dispatcher line lists it. "" when neither is recorded."""
    if getattr(ctx, "lane", None):
        return ctx.lane_text
    found = dev._dev_outside_brief(ctx)
    return found[1] if found else ""


def venue_values(text):
    """What each Roles line `**Pack-PR proof venue:**` of a lane brief says after its label."""
    return _PACK_VENUE_LINE.findall(section(text, "Roles", missing="none") or "")


def pack_pr_venues(text):
    """The repositories a lane brief's Roles line `**Pack-PR proof venue:**` records, each by full
    name under the owner, as `also` reads a short one: each proves on its own PR checks. Only
    backticked names count, so prose around them records nothing."""
    names = set()
    for value in venue_values(text):
        names.update(name.casefold() if "/" in name else f"banodoco/{name.casefold()}"
                     for name in re.findall(r"`([^`]+)`", value))
    return names


def plain_venues(text):
    """The repository names a lane brief's Roles lines `**Pack-PR proof venue:**` write outside
    backticks, each once in order of mention, as written: a name `landing_scope` reads in a Scope
    cell (`astrid-pinokio`, `VibeComfy`) or a standard alias (`App`, `Agent`). `pack_pr_venues` reads
    none of them, so a card in that repository is still refused."""
    names = [found.group(1) or found.group(2)
             for value in venue_values(text) for found in _PLAIN_VENUE.finditer(re.sub(r"`[^`]+`", " ", value))]
    return list(dict.fromkeys(names))


def venue_fix(ctx, repo):
    """The record to fix when a pack-PR card has no proof venue: the Roles line of the lane brief
    that deploys it, which names each pack repository in backticks."""
    name = runner.pack_pr_route(ctx).get(repo, repo.rsplit("/", 1)[-1])
    brief = dispatch_brief(ctx)
    return (f"{brief[0] + ': ' if brief else ''}no **Pack-PR proof venue:** Roles line names `{name}` in a "
            f"form the dispatcher reads; add it in backticks on that line, e.g. "
            f"- **Pack-PR proof venue:** `{name}`, each proving on its own PR checks.")


def pack_pr_venue(ctx, grant, spec):
    """How a card in a repository without `focused-proof.yml` proves: "pack-pr" when its grant records
    `proof_venue` or the lane brief deploying it lists the repository on its **Pack-PR proof
    venue:** line; else "" (the dispatched focused-proof workflow). Only a card landing by pack PR
    (`card_spec`) takes the venue: its proof is its own draft PR's checks."""
    if "proof_venue" in grant and grant["proof_venue"] != PACK_PR_VENUE:
        raise ValueError('proof_venue is "pack-pr" or absent')
    if grant.get("proof_venue") != PACK_PR_VENUE and (not pack_pr(spec)
                                                       or spec.repo not in pack_pr_venues(brief_text(ctx))):
        return ""
    if not pack_pr(spec):
        raise ValueError("a pack-PR proof venue is for a card that lands by pack PR")
    return PACK_PR_VENUE


def card_spec(plan, card, repo, ctx=None, *, many=False):
    """The card as the runner reads it. A plan with no lane of its own takes its lane, brief and
    orchestrator from the one lane brief that dispatches it; a plan that records a direct landing
    on its release's main branch (`direct_landing`) takes that branch as its destination; a card
    naming a repository the plan records only by pack PR (`pack_pr_landing`) takes that
    repository at its recorded pin, landing as a draft PR only. Any other target still refuses.
    `many` resolves one repository of a card that names several (`card_specs`)."""
    try:
        spec = runner.load_card_spec(ROOT, plan, card, repo_override=repo, multi_repository=many)
    except ValueError as exc:
        if "target disagrees" in str(exc):
            pack_ctx = ctx or context(plan)
            pin = pack_pr_landing(pack_ctx, repo)
            if not pin:
                raise
            spec = runner.load_card_spec(ROOT, plan, card, repo_override=repo,
                                         pairs=pack_pairs(pack_ctx, card, repo, pin))
            if not pack_pr(spec):
                spec = replace(spec, plan_branch=pin, pinned_sha=pin, landing="pack-pr")
        elif "not explicitly recorded" in str(exc):
            ctx = ctx or context(plan)
            branch = direct_landing(ctx)
            if not branch:
                raise
            spec = runner.load_card_spec(ROOT, plan, card, repo_override=repo,
                                         pairs=direct_pairs(ctx, card, repo, branch))
        else:
            raise
    if spec.brief_path:
        return spec
    found = dev._dev_outside_brief(ctx or context(plan))
    if not found:
        return spec
    path, text, _ = found
    return replace(spec, brief_path=path, lane=runner._extract_lane_name(text, path),
                   orchestrator=runner._extract_orchestrator(text))


def grant_paths(part):
    """Repository-relative hints for reservations and review."""
    paths = part.get("paths", [])
    if not isinstance(paths, list) or any(
            not isinstance(p, str) or not Path(p).parts or Path(p).is_absolute()
            or ".." in Path(p).parts or ".git" in Path(p).parts for p in paths):
        raise ValueError("supply literal repository-relative file or directory paths")
    return tuple(paths)


def catch_all(paths):
    """Whether a reservation locks a whole repository: no paths at all, or a bare top-level directory
    such as `astrid/`, which in a package repository is the same lock. A file (`README.md`) or a
    directory below the top level (`astrid/core/`) is a scoped reservation."""
    return not paths or any(
        len(Path(p).parts) == 1 and (p.endswith("/") or not Path(p).suffix) for p in paths)


def whole_repo(part):
    """Whether a grant (or one `also` repository of it) opts in to a repository-wide reservation."""
    value = part.get("whole_repo", False)
    if not isinstance(value, bool):
        raise ValueError("whole_repo is true or false")
    return value


def check_scoped(part, repo, forecast):
    """Refuse a reservation that idles every other writer of `repo` unless its grant opts in with
    `whole_repo: true`. `forecast` is what the card will reserve: the plan's refined file list when it
    has one, else the granted paths."""
    opted_in = whole_repo(part)
    if catch_all(forecast) and not opted_in:
        what = ("no paths" if not forecast else "only " + ", ".join(forecast))
        raise ValueError(f"{repo}: the grant reserves the whole repository ({what}) and idles every other "
                         "writer there; name the files or subdirectories the card writes, or set "
                         "whole_repo true when it needs the repository to itself")


def plan_reservations(ctx, spec, paths):
    """A plan can refine a specific directory forecast for a new single-repository author.

    Never infer a smaller lock from prose. A missing forecast, a different grant or
    an unlisted card retains the permit's reservation, including whole-repo locks.
    """
    if not paths or not getattr(ctx, "path", None):
        return ()
    source = ROOT / ctx.path / "file-reservations.json"
    try:
        table = json.loads(source.read_text())
    except FileNotFoundError:
        return ()
    if not isinstance(table, dict) or not isinstance(table.get("cards"), dict):
        raise ValueError(f"{source.name}: expected a repository, paths and a cards mapping")
    if (spec.repo != table.get("repo") or list(paths) != table.get("paths")
            or spec.card not in table["cards"]):
        return ()
    files = grant_paths(dict(paths=table["cards"][spec.card]))
    if (not files or any(not p.endswith("/") for p in paths)
            or any(re.search(r"[*?\[\]\\]", f) or not any(Path(p) in Path(f).parents for p in paths)
                   for f in files)):
        raise ValueError(f"{source.name}: reserve literal descendants of the granted directories")
    return files


def other_repositories(grant):
    """`{repository: grant}` for the grant's `also`: every other repository of a card that spans
    several, each with optional `paths`, `start_tip` or `base_sha`.
    A short name is under the repositories' owner, as `resolve_target` reads one."""
    also = grant.get("also") or {}
    if not isinstance(also, dict):
        raise ValueError("also maps each other repository of the card to its own paths")
    found = {}
    for name, part in also.items():
        repo = (name if "/" in name else f"banodoco/{name}").casefold()
        if not isinstance(part, dict) or repo in found:
            raise ValueError("also maps each other repository of the card, once, to its own paths")
        found[repo] = part
    return found


def check_claims_left(grant):
    """What a grant says its hosted tests leave unproved. Every grant states it."""
    claims = grant.get("claims_left")
    if not isinstance(claims, str) or not re.fullmatch(r"[^\r\n]{1,400}", claims) or not claims.strip():
        raise ValueError("state what the hosted tests leave unproved in claims_left")
    return claims


def check_grant_ready(permit):
    """`grant_ready` is exactly `true`, and each grant it derives takes `grant_defaults.claims_left`
    and, when its row names no path of its own, the `grant_defaults.paths` of its repository, named
    shortly as `also` names one; an optional `grant_defaults.timeout_minutes` gives every derived
    grant its worker budget, so a route that would otherwise take the runner default is bounded
    once at the permit."""
    if "grant_ready" not in permit:
        return
    defaults = permit.get("grant_defaults")
    if permit["grant_ready"] is not True or not isinstance(defaults, dict):
        raise ValueError("grant_ready is true and needs grant_defaults: claims_left and optional paths by repository")
    try:
        check_claims_left(defaults)
    except ValueError as exc:
        raise ValueError(f"grant_defaults: {exc}") from None
    paths = defaults.get("paths", {})
    if not isinstance(paths, dict) or any(not isinstance(name, str) or "/" in name for name in paths):
        raise ValueError("grant_defaults.paths maps each repository's short name to its default paths")
    for name, part in paths.items():
        try:
            grant_paths({"paths": part})
        except ValueError as exc:
            raise ValueError(f"grant_defaults.paths for {name}: {exc}") from None
    try:
        card_timeout(defaults)
        whole_repo(defaults)
    except ValueError as exc:
        raise ValueError(f"grant_defaults: {exc}") from None


def scope_text(scope):
    return dev._dev_dispatch_scope(scope)


def named_repositories(row):
    """Full repository names using the same scope reader as the launcher."""
    return [f"banodoco/{name}" for name in dev._dev_dispatch_repositories(row)]


def card_text(row):
    """The card's outcome and Scope as the repository readers match them: aliases resolved and each
    link's target dropped, as it names evidence, never a write."""
    return re.sub(r"\]\([^)]*\)|https?://\S+", " ", f"{row.outcome} {scope_text(row.scope)}").casefold()


def names_repository(text, repo):
    """Whether `text` names `repo` by its short name of its own, never inside a longer name
    (`steerable-motion-subpacks.md`)."""
    return re.search(rf"(?<![\w/-]){re.escape(repo.rsplit('/', 1)[-1])}(?![\w-])", text)


def unpinned_pack_repositories(ctx, row):
    """The pack repositories a card names that its plan cannot land: those the plan routes by pack
    PR (`runner.pack_pr_route`) and records no single pinned revision for (`runner.pack_pr_pins`).
    A `grant_ready` pass refuses such a card, never granting the rest of its repositories alone."""
    pins, text = runner.pack_pr_pins(ctx), card_text(row)
    return [repo for repo in runner.pack_pr_route(ctx) if repo not in pins and names_repository(text, repo)]


def pin_record(ctx, repos):
    """How a plan records the pinned revision of the pack repositories it routes by pack PR, exactly
    as `runner.pack_pr_pins` reads one."""
    repo = repos[0]
    name = runner.pack_pr_route(ctx).get(repo, repo.rsplit("/", 1)[-1])
    return (f"record {'one' if len(repos) == 1 else 'one for each'} there: a link such as "
            f"https://github.com/{repo}/tree/<40-character commit>, or a table row "
            f"| {name} | `<40-character commit>` |")


def no_repository_fix(ctx, plan, card, row):
    """The record to fix when a `grant_ready` card names no repository a grant can start from."""
    unpinned = unpinned_pack_repositories(ctx, row)
    if unpinned:
        names = ", ".join(f"`{runner.pack_pr_route(ctx)[repo]}`" for repo in unpinned)
        return (f"{(ctx.path / 'inputs.md').as_posix()} records no single pinned revision for {names}, "
                f"which the card names and the plan routes by pack PR; {pin_record(ctx, unpinned)}")
    return (f"the card's outcome and Scope name no repository the plan records a branch or a pack pin for; "
            f"grant {plan}/{card} explicitly in the permit's cards with repo and paths, or name one "
            f"recorded repository in its Scope")


def card_repositories(ctx, row):
    """The repositories a `grant_ready` card writes, in the order its outcome and scope first name
    them: those `named_repositories` finds, counting a pack repository the plan records by pack PR
    (by a name of its own in the row's text, never inside a link's target, evidence, or a longer
    name such as `steerable-motion-subpacks.md`); or, when they name none, the plan's one recorded
    repository. [] when neither names any, or when the row names a pack-PR repository the plan
    records without a single pin: the card then needs an explicit grant."""
    # A pack repository counts as `_dev_card_repositories` counts the others.
    text = card_text(row)
    named, route, pins = named_repositories(row), runner.pack_pr_route(ctx), runner.pack_pr_pins(ctx)
    found = {}
    for repo in [*named, *route]:
        hit = names_repository(text, repo)
        if hit:
            if repo not in named and repo not in pins:
                return []  # Named a pack repository the plan cannot land: never grant the rest alone.
            found[hit.start()] = repo
    repos = [repo for _, repo in sorted(found.items())]
    if repos:
        return repos
    try:
        pairs = dev._dev_branch_pairs(ctx)
    except ValueError:
        return []
    return list(pairs) if len(pairs) == 1 else []


def card_paths(row, repo):
    """The paths a card's Scope cell names in `repo`, as `landing_scope.scope_paths` reads one card's
    file hints (those under no repository name apply to every repository). A link's target names
    evidence, not a write, and a glob or brace list cannot be reserved literally,
    so none counts. [] when nothing is left."""
    named = landing_scope.scope_paths(scope_text(row.scope))
    short = repo.rsplit("/", 1)[-1].casefold()
    found = []
    for path in named.get(None, []) + named.get(short, []):
        path = path.rstrip("/")
        if (path and not re.search(r"[*?\[\]]", path) and path not in found
                and not {"", ".", "..", ".git"} & set(path.split("/"))):
            found.append(path)
    return found


def ready_grant(permit, plan, card, ctx, *, start=False, continuing=None):
    """The grant a `grant_ready` permit gives a card it does not grant explicitly (its defaults are
    checked, `check_grant_ready`): each repository its outcome and scope name, the first as `repo` and
    every other under `also`, as a hand-written grant of a card spanning several; the paths its own
    Scope names in each or, when it names none, the permit's default paths for that repository; and
    the default `claims_left`. Every guard reads it exactly as a hand-written grant, so cards naming
    disjoint paths run together. A reservation the board still holds for the card is its `holder`, as
    in a hand-written grant: with `start`, a holder that never started is started under it
    (`reserved_start`) when the pass may start it itself (`dispatcher_claim`); a proof resuming under
    the grant keeps its holder's authority."""
    if permit.get("grant_ready") is not True:
        raise ValueError("the permit does not grant ready cards")
    defaults = permit["grant_defaults"]
    row = dev._dev_task_row(ctx, card)
    if start:
        require_author_scope(row, plan, card)
    repos = card_repositories(ctx, row)
    if not repos:
        raise Refused("grant_ready cannot name one repository for the card; grant it explicitly",
                      no_repository_fix(ctx, plan, card, row))
    if permit.get("allowed_repos") is not None:
        # READY is not authority for every repository: the lane's assignment names them, and a card that
        # spans several is admitted by name or not at all.
        if outside := outside_repos(repos, permit["allowed_repos"]):
            raise ValueError(f"[{plan}] {card} names {outside}, outside the lane assignment's repositories")
        if len(repos) > 1 and f"{plan}/{card}" not in permit.get("named_multi", ()):
            raise ValueError(f"[{plan}] {card} spans {len(repos)} repositories and the assignment does not admit it by name")
    parts = []
    for repo in repos:
        # No file forecast means coordinate the whole repository. It never grants
        # a new repository or changes the proof, holder or branch checks.
        named = card_paths(row, repo)
        paths = named or defaults.get("paths", {}).get(repo.rsplit("/", 1)[-1], [])
        # Only the permit's default paths can be a catch-all the permit chose; a card's own Scope is scoped.
        parts.append(dict(repo=repo, paths=list(paths),
                          **({"whole_repo": True} if not named and defaults.get("whole_repo") is True
                             and catch_all(paths) else {})))
    grant = dict(parts[0], claims_left=defaults["claims_left"],
                 **({"timeout_minutes": defaults["timeout_minutes"]} if "timeout_minutes" in defaults else {}))
    if len(parts) > 1:
        grant["also"] = {part["repo"].rsplit("/", 1)[-1]: {k: v for k, v in part.items() if k != "repo"}
                         for part in parts[1:]}
    holder = dev._dev_open_reservation(ctx, dev._dev_board(ctx), card)
    if holder and start and not dispatcher_claim(ctx, plan, card, holder, permit["session"]):
        raise ValueError("reserved by another session")
    grant = dict(grant, holder=holder) if holder else grant
    # A single-use ruling's own fields (`{"retry_after": holder}`) ride on this bounded grant: the attempt that
    # spent it (`continuing`, from its receipt) or the unspent one this pass admitted.
    overlay = continuing if continuing is not None else (permit.get("overlays") or {}).get(f"{plan}/{card}")
    if overlay:
        if "retry_after" in overlay:
            grant.pop("holder", None)  # a retry starts on a released holder, never under an open reservation
        grant = {**grant, **overlay}
    return grant


def continuing_grant(permit, row):
    """What a later tick may continue an attempt under: the single-use grant its receipt recorded, as
    (whole grant, overlay). A whole grant must still lie within the lane's repositories. Continuing is not
    starting: it exists only for a holder whose receipt names it, never for another writer."""
    one = row.get("one_off")
    if not one:
        return None, None
    if "repo" in one:
        repos = grant_repositories(one) - {None}
        if "allowed_repos" in permit and outside_repos(repos, permit["allowed_repos"]):
            raise ValueError("the attempt's recorded grant names a repository outside the lane assignment")
        return dict(one), None
    return None, dict(one)


def dispatcher_claim(ctx, plan, card, holder, session):
    """Whether a `grant_ready` pass may itself start under `holder`'s unstarted reservation of
    `card`: the permit's own session claimed it (an earlier pass of this dispatcher that stopped
    before its worker launched), or the name is one the dispatcher mints for the card
    (`{lane}-{plan}-{card}-e?N`, as `prepare` does), claimed by hand for the pass to start. Any
    other reservation is another session's own writer: the pass leaves it unstarted."""
    board = dev._dev_board(ctx)
    marker = f"<!-- otto:plan:{ctx.number}:task:{card}:holder:{holder} -->"
    claimed = next((post["sender"] for post in reversed(dev._dev_board_posts(dev._dev_comments(ctx, board)))
                    if post["kind"] == "STATUS" and marker in post["body"].splitlines()), "")
    if claimed and claimed == session:
        return True
    lane = card_spec(plan, card, card_repositories(ctx, dev._dev_task_row(ctx, card))[0], ctx).lane
    return re.fullmatch(rf"{re.escape(lane)}-{plan}-{re.escape(card)}-(?:e\d+|\d+)", holder) is not None


_PROOF_LABEL = re.compile(r"\s*(?:(Agent|App|Runtime|Dev|VibeComfy)|(astrid-[a-z-]+|otto))\s+`")


def proof_part(part):
    """The repository a Proof cell part opens with (`Agent `python -m pytest …``, `App `npm run …``),
    or None for prose no repository labels."""
    found = _PROOF_LABEL.match(part)
    if not found:
        return None
    return (dev._DEV_LEGACY_REPOSITORIES[found[1]] if found[1] else f"banodoco/{found[2]}").casefold()


def repository_proof(proof, repo):
    """The Proof cell as one repository of a card spanning several reads it: its own labelled parts
    and the prose no repository labels. A selector under no label cannot be run in one repository."""
    parts = proof.split(";")
    if any(proof_part(part) is None and runner.extract_proof_selectors("", part, repo)
           for part in parts):
        raise ValueError("multi-repository card: label every proof selector with its repository")
    return "; ".join(part.strip() for part in parts if proof_part(part) in (None, repo))


def labelled_repositories(proof, repo):
    """The repositories whose label opens a Proof cell part holding a selector."""
    return {proof_part(part) for part in proof.split(";") if runner.extract_proof_selectors("", part, repo)} - {None}


def card_specs(plan, card, grant, ctx=None):
    """The card as each repository of the grant reads it: the grant's `repo`, then every repository
    of its `also`, in the order one holder runs them. A card spanning several repositories runs as
    that holder with one worker, worktree and task branch per repository (`also`); each worker
    proves only its own repository's labelled selectors. Without `also` this is `card_spec` alone."""
    ctx = ctx or context(plan)
    others = other_repositories(grant)
    primary = (grant["repo"] if "/" in grant["repo"] else f"banodoco/{grant['repo']}").casefold()
    if primary in others:
        raise ValueError("also names only repositories other than the grant's repo")
    specs = []
    for repo in (primary, *others):
        spec = card_spec(plan, card, repo, ctx, many=bool(others))
        if others and (runner.records_proof_route(spec.repo) or pack_pr(spec) or direct_main(spec)):
            raise ValueError("a card spanning several repositories runs in product repositories "
                             "on recorded plan branches")
        specs.append(spec)
    if not others:
        return specs
    named = {repo.rsplit("/", 1)[-1] for repo in named_repositories(dev._dev_task_row(ctx, card))}
    if named and named != {spec.repo.rsplit("/", 1)[-1] for spec in specs}:
        raise ValueError("a grant with also names exactly the repositories the card names: "
                         + ", ".join(sorted(named)))
    ungranted = labelled_repositories(specs[0].proof, specs[0].repo) - {spec.repo for spec in specs}
    if ungranted:
        raise ValueError("the card's proof names " + ", ".join(sorted(ungranted))
                         + ': grant every repository it names with "also"')
    return [replace(spec, proof=repository_proof(spec.proof, spec.repo)) for spec in specs]


def reservation(job):
    spec = job.spec
    ctx = context(spec.plan)
    board = dev._dev_board(ctx)
    lane = ctx.lane
    if not lane:
        # A plan with no lane of its own runs under the lane brief that dispatches it.
        found = dispatch_brief(ctx)
        lane = lane_brief(found[1], found[0]) if found else None
    if (board["number"] != spec.board_number or ctx.fields["Status"] != "active" or not lane
            or lane["state"] != "running" or lane["lane"] != spec.lane
            or dev._dev_open_reservation(ctx, board, spec.card) != job.holder):
        raise ValueError(f"{job.holder}: no matching active reservation")
    return ctx, board


def check_holder(job, *, proof=None):
    ctx, board = reservation(job)
    if proof is None:
        return ctx, board
    # A reservation remains open after BLOCKED, HOLD and READY-PROOF.
    # Only the original acknowledged author can make this handoff.
    spec = job.spec
    task = dev._dev_task_row(ctx, spec.card)
    named = dev._DEV_HOLDER.search(task.progress)
    if dev._DEV_RECORDED_HOLD.match(task.progress):
        raise ValueError("recorded task hold, verify before proof")
    if (not plan_dispatched(ctx) or (named and named[1] != job.holder)
            or dev._dev_board_run(ctx.workspace, board) != spec.run_id
            or len(dev._dev_holder_reservations(ctx, board, spec.card, job.holder)) != 1):
        raise ValueError("dispatcher, board or original reservation changed")
    posts = dev._dev_board_posts(dev._dev_comments(ctx, board))
    states = dev._dev_holder_states(posts, ctx.number, board_orchestrators(ctx),
                                    None, done=dev._dev_done_cards(ctx), leads=dev._dev_role_ids(ctx.workspace, ctx, "lead"))
    state = next((s for s in states if s["card"] == spec.card and s["holder"] == job.holder), None)
    # A holder that wrote several repositories acknowledged the first one's base; every
    # repository's proof is checked against that (`ack_base`).
    if not state or state["resume"] or state["base"] != (proof.get("ack_base") or proof["worker_base"]):
        raise ValueError("board no longer has the original active holder and base")
    if proof["status"] == "PUBLISHING":
        matched = [p for p in posts if p["body"].strip() == proof["post"].strip()]
        expected = "proof" if proof["publication"] == "READY-PROOF" else "blocked"
        if len(matched) == 1 and state["state"] == expected and state["ref"] == matched[0]["id"]:
            return f"{spec.board_url}#issuecomment-{state['ref']}"
        raise ValueError("uncertain publication, inspect the original board message before retrying")
    if state["state"] not in {"active", "nudged"}:
        raise ValueError("board stop or hold, verify before proof")
    dev._dev_check_dependencies(ctx, task)


def acknowledge(job, base_sha):
    ctx, board = reservation(job)
    # The plan's own lane dispatcher, or the one that dispatches a plan with no lane of its own.
    actor = (dev._dev_dispatcher(ctx) or dev._dev_outside_dispatcher(ctx))["session"]
    reply = dev._dev_reservation_message_id(ctx.workspace, ctx, board, job.spec.card, job.holder)
    tag = f"<!-- dispatch:{job.holder}:{reply} -->"
    label = ("parent-native" if job.provider == PARENT else "astra-native" if job.native
             else "ember" if job.provider == "muse"
             else "deepseek-flash" if job.provider == DEEPSEEK_FLASH_PROVIDER else "codex")
    # A handoff is a request, not observed provider evidence. Every managed binding names a public catalog ID.
    model = job.model
    if job.managed_profile:
        model += " (requested)"
    body = f"chat: {label}:{job.holder}\nbase: {base_sha}\nmodel: {model}"
    if job.provider == PARENT:
        body += f"\neffort: {job.effort}"
    effect = dev._dev_post(ctx.workspace, ctx, board, SimpleNamespace(session=actor),
                           "ACK", body, tag, role="dispatcher", reply_to=reply)
    if effect.needed():
        dispatch_guard.check()
        effect.apply()
    return reply


def receipt_path(folder, job):
    return folder / (job.holder + ".json")


def holder_row(folder, job):
    """The holder's receipt as last saved, or {} before its first record."""
    target = receipt_path(folder, job)
    return json.loads(target.read_text()) if target.exists() else {}


def attempt_rows(row):
    """A receipt and, for a holder that wrote several repositories, each other repository's row."""
    return [row, *(row.get("also") or {}).values()]


def never_started(row):
    """Whether a receipt shows that no worker of its holder ever started, in its repository or any
    other one (`also`): claimed at most, never RUNNING."""
    return all(r["status"] in {"CLAIMING", "CLAIMED"} for r in attempt_rows(row))


def explicit_intent(permit, key, delivery):
    """Whether the pass holds an explicit grant that takes a card past its spent delivery: a whole grant for the
    card, or a short single-use ruling that names the very holder that spent it (`retry_after`, `holder`) or opts
    into its guarded recovery (`reconcile_recovery`). No other overlay lifts the fence."""
    if permit is None:
        return False
    if key in permit_cards(permit):
        return True
    overlay = (permit.get("overlays") or {}).get(key)
    return bool(overlay) and delivery is not None and (
        overlay.get("retry_after") == delivery[0] or overlay.get("holder") == delivery[0]
        or "reconcile_recovery" in overlay)


def spent_deliveries(rows):
    """{"plan/card": (holder, status)} of each card whose latest receipt shows a spent delivery: a
    worker of that attempt started, in its repository or another one (`also`), so what it wrote,
    proved or failed awaits review or reconciliation and the card is not new work. A receipt that
    only claimed the card, of a holder since released or expired unstarted, shows none."""
    latest = {}
    for row in rows:
        key = f"{row['plan']}/{row['card']}"
        if key not in latest or (row.get("updated") or "") > (latest[key].get("updated") or ""):
            latest[key] = row
    return {key: (row["holder"], row["status"]) for key, row in latest.items() if not never_started(row)}


def child_store(folder, job, repo):
    """Persist one other repository's row inside its holder's receipt."""
    def store(entry):
        row = holder_row(folder, job)
        row["also"] = dict(row.get("also") or {}, **{repo: entry})
        save(receipt_path(folder, job), row)
    return store


def record(state_dir, job, status, *, child=None, **fields):
    """Atomic handoff for a polling parent. No provider transcript or process environment.
    One receipt per holder: a holder writing several repositories (`job.also`) keeps each other
    repository's row under `also`; `child` records one of those rows."""
    operation = check_attempt(state_dir, job)
    state_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    target = state_dir / (job.holder + ".json")
    previous = holder_receipt(state_dir, job)
    entry, retired = _receipt_entry(job, status, child, fields, operation, previous)
    if child is not None:
        child_store(state_dir, job, child.spec.repo)(entry)
    else:
        same_generation = not operation or previous.get("generation") == job.generation
        others = dict(previous.get("also") or {}) if same_generation else {}
        for other in job.also:
            # Build missing children in memory. An eager setdefault that writes
            # CLAIMED here can erase a retained outcome if the parent exits.
            if other.spec.repo not in others:
                others[other.spec.repo], _ = _receipt_entry(job, "CLAIMED", other, {}, operation, previous)
        if others:
            entry["also"] = others
        save(target, entry)
    if retired:
        native_results.retire(state_dir, retired)
    return entry


def _receipt_entry(job, status, child, fields, operation, previous):
    """Build one row without publishing partial state or retiring a result."""
    spec = (child or job).spec
    prior = previous if child is None else (previous.get("also") or {}).get(spec.repo, {})
    if operation:
        fields.update(generation=job.generation, board_run=operation["board_run"],
                      board_generation=operation.get("board_generation"))
        if prior.get("generation") != job.generation:
            prior = {"progress": prior["progress"]} if "progress" in prior else {}

    if "native_attempt" in fields and fields["native_attempt"] != prior.get("native_attempt"):
        prior = {key: prior[key] for key in ("progress", "base_sha") if key in prior}

    # The handoff's own durable fields survive each later write of the same receipt: without them a
    # receipt that took the card would forget where its prompt is, when it was due and who is waiting
    # (#6472). A reservation, a take and a reply each prove a different thing.
    for key in ("progress", "base_sha", "native_agent", "prompt", "waiting_since", "take_deadline",
                "take_until_monotonic", "native_deadline_monotonic", "dispatcher_pid", "taken_at",
                "native_attempt", "native_terminal", "native_terminal_at", "checkpoint", "observed_model"):
        if key in prior:
            fields.setdefault(key, prior[key])
    same_offer = prior.get("native_offer") and fields.get("prompt") == prior.get("prompt")
    if same_offer and status in {"RUNNING", "RECONCILE"}:
        fields.setdefault("native_offer", prior["native_offer"])
        if prior.get("worktree") and "head_sha" not in fields:
            fields.setdefault("worktree", prior["worktree"])
    if job.recovery_basis is not None:
        fields["recovery_predecessor"] = job.recovery_basis
    entry = dict(plan=spec.plan, card=spec.card, lane=spec.lane, holder=job.holder,
                 repo=spec.repo, paths=(child or job).paths, board=spec.board_url, status=status,
                 plan_branch=spec.plan_branch, model=job.model, effort=job.effort, claims_left=spec.claims_left,
                 transport="native" if job.native else "cli", provider=job.provider, recovery=job.recovery,
                 runner=modal.runner_identity(),
                 updated=datetime.now(timezone.utc).isoformat(),
                 **fields)
    completed = same_offer and "head_sha" in fields and "proof_deadline" in fields
    if completed:
        entry["native_result_id"] = prior["native_offer"]["id"]
        entry.pop("native_offer", None)
    if job.managed_profile:
        entry["managed_profile"] = job.managed_profile
    # The assignment digest this receipt was minted under: its proof authority binds that digest, so a
    # prose edit of the brief (which never moves it) cannot orphan a receipt already in flight, and a
    # change of rights does. A later write of the same receipt keeps its value.
    if minted := (job.brief_sha256 or prior.get("brief_sha256")):
        entry["brief_sha256"] = minted
    if used := (job.approval or prior.get("approval")):
        entry["approval"] = used
    # Every ruling this holder consumed stays recorded, whichever came first: a retry's id is never overwritten
    # by the acceptance that follows it.
    spent = {str(item) for item in prior.get("consumed", ())}
    spent |= {str(item) for item in (prior.get("approval"), job.approval) if item}
    if spent:
        entry["consumed"] = sorted(spent)
    if attempt := (job.one_off or prior.get("one_off")):
        entry["one_off"] = attempt
    if job.native_pickup:
        entry["pickup_agent"] = job.native_pickup[0]
    if (child or job).reservation_paths:
        entry["reservation_paths"] = (child or job).reservation_paths
    if status in {"RECONCILE", "BLOCKED"}:
        entry.update(escalate_to=spec.orchestrator)
        entry.setdefault("action", "Check the holder, retained tip and proof before any retry.")
    return entry, prior if completed else None


def save(target, entry):
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, delete=False) as f:
        json.dump(entry, f)
    os.replace(f.name, target)


class Refused(ValueError):
    """A card this pass refuses for a record its owner must fix: `fix` names that record, so the
    lane can post it (16 Dec 2026: 14 Steerable Motion cards were refused with no word to the lane)."""

    def __init__(self, reason, fix):
        super().__init__(reason)
        self.fix = fix


def refusal(key, exc):
    """One refused card as a pass reports it: its reason and, when the refusal names a record, the fix."""
    entry = dict(task=key, reason=reason(exc))
    if isinstance(exc, Refused):
        entry["fix"] = exc.fix
    return entry


def refusal_lines(skipped, conflicts=None):
    """Each refused card as one line for the lane to post: its id, why the pass refused it and the
    record to fix."""
    lines = []
    for entry in skipped:
        line = f"REFUSED {entry['task']}: {entry['reason']}"
        if entry.get("fix"):
            line += f" Fix: {entry['fix']}"
        if entry["reason"] == "reserved path overlap" and (match := (conflicts or {}).get(entry["task"])):
            line += " " + json.dumps(match, sort_keys=True)
        lines.append(line)
    return lines


# Commands whose failure a reason names in full: their argv carries no worker output or provider
# diagnostics, and the call that failed is what nobody could see (20 Dec 2026: "gh exited 4").
NAMED_COMMANDS = {"gh", "git"}


def reason(exc):
    """One failure as a receipt, a hold or a pass report records it. A failed gh or git command is named
    in full (`runner.command_failure`): program, exit code, its argv with credentials removed and the
    tail of its stderr; any other program (a worker, a provider CLI) only by name and exit code. The call that failed is what nobody could see (20 Dec 2026: "gh exited 4", then a lane
    stopped at "git exited 128" with no word of the command or of the clone it ran in)."""
    if isinstance(exc, (runner.ProofRefused, runner.PrRefused)):
        return str(exc)  # Bounded and redacted by `runner.command_failure` already.
    if isinstance(exc, runner.ProofError):
        return str(exc)[:320]
    if isinstance(exc, subprocess.CalledProcessError):
        if Path(exc.cmd[0]).name in NAMED_COMMANDS:
            return runner.command_failure(exc.cmd, exc.returncode, exc.stderr)
        return f"{Path(exc.cmd[0]).name} exited {exc.returncode}"
    if isinstance(exc, subprocess.TimeoutExpired):
        return "external command timed out"
    return str(exc)[:320] if isinstance(exc, ValueError) else type(exc).__name__


def native_row(state_dir, holder):
    matches = [(row, r) for row in receipts(state_dir) for r in attempt_rows(row)
               if r["holder"] == holder and r["status"] == "RUNNING"
               and r.get("transport") == "native" and r.get("prompt")]
    if len(matches) != 1:
        raise ValueError("need a waiting native holder and a unique --agent name")
    parent, current = matches[0]
    if current is not parent:
        # Legacy child rows only stored the plan and card on the enclosing receipt.
        # Recover those coordinates for the attempt lookup, never a generation.
        if (parent.get("holder") != holder or not current.get("repo")
                or (parent.get("also") or {}).get(current["repo"]) is not current
                or any(current.get(key) != parent.get(key)
                       for key in ("generation", "board_generation", "board_run"))
                or any(current.get(key, parent.get(key)) != parent.get(key)
                       for key in ("plan", "card"))):
            raise ValueError("native handoff belongs to a different reservation")
        current = dict(current, plan=parent.get("plan"), card=parent.get("card"))
    if not current.get("plan") or not current.get("card"):
        raise ValueError("native handoff has no plan or card")
    return current


def check_native_row(state_dir, row):
    current = native_row(state_dir, row["holder"])
    if any(current.get(key) != row.get(key) for key in
           ("prompt", "native_attempt", "dispatcher_pid", "plan", "card", "repo", "generation",
            "board", "board_run", "board_generation", "native_offer", "worktree", "runner")):
        raise ValueError("native handoff changed, check the current attempt")
    if current.get("native_offer"):
        native_results.directory(state_dir, current)
        if modal.liveness(current.get("runner")) != modal.ALIVE:
            raise ValueError("native publisher unavailable for a new take or reply")
    operation = check_attempt_row(state_dir, current)
    if operation:
        if not operation["active"] or modal.liveness(operation["runner"]) != modal.ALIVE:
            raise ValueError("native handoff producer is no longer the active attempt owner")
        number = re.fullmatch(r"https://github\.com/[^/]+/[^/]+/issues/([1-9]\d*)", operation["board"])
        if not number:
            raise ValueError("native handoff is missing its canonical board")
        spec = SimpleNamespace(plan=current["plan"], card=current["card"], lane=current["lane"],
                               board_number=int(number[1]), run_id=operation["board_run"])
        job = SimpleNamespace(spec=spec, holder=current["holder"])
        guard_recorded_attempt(state_dir, current, job)
    try:
        os.kill(current["dispatcher_pid"], 0)  # Legacy liveness only.
    except ProcessLookupError:
        raise ValueError("publisher exited, reconcile the original native handoff") from None


def link_message(prompt, name, message):
    with tempfile.NamedTemporaryFile(mode="w", dir=prompt.parent, delete=False) as f:
        f.write(message)
    try:
        os.link(f.name, prompt.with_name(name))
    finally:
        Path(f.name).unlink(missing_ok=True)


def relay(state_dir, holder, agent, message=None, ledger=None, *, model=None, pickup_prompt=None,
          process=False, attempt=None):
    """Take a prompt once or deliver the manually taken handoff's reply once."""
    if not agent or not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", agent):
        raise ValueError("need a waiting native holder and a unique --agent name")
    row = native_row(state_dir, holder)
    prompt = Path(row["prompt"])
    if pickup_prompt is not None and (prompt != pickup_prompt or row.get("provider") != PARENT
                                      or model != row.get("model") or agent != row.get("pickup_agent")):
        raise ValueError("the automatic relay no longer matches the published native handoff")
    current_attempt = row.get("native_attempt")
    if attempt != current_attempt and (attempt is not None or message is not None):
        raise ValueError("reply belongs to another native attempt; use the ID returned by the take")
    owner = prompt.with_name("author.txt")
    with record_lock(prompt):
        check_native_row(state_dir, row)
        journal = matching_native_journal(row, prompt, None if message is None else agent)
        if message is None:
            if row.get("pickup_agent") and journal.get("pickup_failed"):
                raise ValueError("native pickup failed before take, reconcile the retained workspace")
            if pickup_prompt is not None:
                if owner.exists():
                    return None  # The backup timer or a manual taker won.
                ready = native_readiness(state_dir, lane=row["lane"], model=model, agent=agent, holder=holder)
                if not ready["ready"]:
                    raise ValueError(ready["reason"])
            _authorize_native(state_dir, row)
            expiry = row.get("take_until_monotonic")
            if expiry is not None and time.monotonic() >= expiry:
                raise ValueError("native handoff expired before take, check the supervising pass")
            if owner.exists():
                raise FileExistsError(owner)
            if current_attempt and journal.get("take_state") != "offered":
                raise ValueError("native handoff has no intact offer or already has a possible taker")
            # Mark intent first. An interruption before the author link still leaves
            # uncertain custody for the next controller to reconcile.
            record_take(prompt, native_agent=agent, identity=modal.runner_identity(), model=model,
                        taken_at=datetime.now(timezone.utc).isoformat(), process_relay=process,
                        native_attempt=current_attempt, holder=holder, repo=row["repo"], take_state="claimed",
                        exit=None, reply=None, checkpoint=None, closed=False)
            link_message(prompt, "author.txt", agent)
            if ledger:
                link_message(prompt, NATIVE_LEDGER, str(Path(ledger).resolve()))
        else:
            if owner.read_text() != agent or not message.strip() or len(message.encode()) > 8192:
                raise ValueError("wrong agent, empty or oversized final message")
            if journal.get("closed"):
                raise ValueError("native handoff expired after take, check the supervising pass")
            if (current_attempt and not journal) or journal.get("process_relay"):
                raise ValueError("reply must come from the relay that owns this handoff")
            link_message(prompt, "answer.txt", message)
    if pickup_prompt is None:
        refresh_consumer(state_dir, agent, holder=holder if message is None else None)
    if message is None:
        return dict(row, native_agent=agent, instructions=prompt.read_text())
    return dict(holder=holder, native_agent=agent, submitted=True)


# Bound idle time under the shared lane lock inside one 15-minute parent tick.
NATIVE_TAKE_GRACE = 10 * 60


def start_native_pickup(job, state_dir, prompt):
    """Run the usual native relay in its own session. The pass still owns both wait deadlines."""
    agent, wrapper = job.native_pickup
    # --author is split by shlex, then its placeholders are filled. Preserve a literal wrapper path
    # even with spaces or braces. Neither the command nor the prompt passes through a shell string.
    literal = str(wrapper).replace("{", "{{").replace("}", "}}")
    author = ["/bin/bash", literal, job.model, "{prompt}", "{worktree}", "{holder}", "{final}"]
    command = ["--relay-native", job.holder, "--agent", agent, "--native-model", job.model,
               "--state-dir", str(state_dir.absolute()), "--pickup-prompt", str(prompt),
               "--author", shlex.join(author)]
    if attempt := _journal(prompt).get("native_attempt"):
        command.extend(["--native-attempt", attempt])
    with prompt.with_name("pickup.log").open("w", encoding="utf-8") as log:
        dispatch_guard.check()
        process = subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), *command],
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                   start_new_session=True)
    # Reap the relay even if the answer appears just before its process exits, or another
    # consumer wins. Never make the pass wait for the process after the handoff's deadline.
    threading.Thread(target=process.wait, daemon=True).start()
    return process


def native_reply(job, state_dir, prompt, worktree, deadline, *, child=None, worker_budget=None, reservation=None):
    """Wait for a take, then allow its full budget. Handoff files share one lock."""
    extra = {}
    if reservation is not None:
        prompt, offer = native_results.publish(state_dir, prompt, child or job, reservation)
        if job.launch_authority is not None:
            offer["launch_authority"] = job.launch_authority
        extra["native_offer"] = offer
    reply = prompt.with_name("answer.txt")
    owner = prompt.with_name("author.txt")
    entered = time.monotonic()
    budget = worker_budget if worker_budget is not None else max(deadline - entered, 0.0)
    take_until = min(deadline, entered + NATIVE_TAKE_GRACE)
    attempt = uuid.uuid4().hex
    dispatch_guard.check()
    with record_lock(prompt):
        save(handoff_journal(prompt), dict(native_attempt=attempt, holder=job.holder,
                                          repo=(child or job).spec.repo, take_state="offered"))
        row = record(state_dir, job, "RUNNING", child=child, prompt=str(prompt), worktree=str(worktree), **extra,
                     native_attempt=attempt,
                     dispatcher_pid=os.getpid(), waiting_since=datetime.now(timezone.utc).isoformat(),
                     # The take deadline as both clocks read it: the monotonic one bounds this wait, the wall
                     # one is what a later pass and an operator can compare (#6472).
                     take_until_monotonic=take_until,
                     take_deadline=(datetime.now(timezone.utc)
                                    + timedelta(seconds=max(take_until - entered, 0.0))).isoformat(),
                     # The latest this wait may legitimately run, on this host's monotonic clock: the pre-take
                     # grace plus the author's whole budget. A reaper reads it so a live external author is
                     # never killed (#6479).
                     native_deadline_monotonic=entered + NATIVE_TAKE_GRACE + budget)
    pickup = None

    def pickup_failure(message):
        with record_lock(prompt):
            journal = matching_native_journal(row, prompt, None)
            if owner.exists() and native_terminal(journal) is not None:
                return  # The main poll records the matching terminal result.
            if not owner.exists() and journal.get("take_state") == "offered":
                record_take(prompt, pickup_failed=True, take_state="untaken", closed=True)
            elif owner.exists() and (pickup is None or (journal.get("identity") or {}).get("pid") != pickup.pid):
                return  # The backup timer or a manual taker owns this handoff.
            raise ValueError(message)

    if job.native_pickup and not owner.exists() and time.monotonic() < take_until:
        try:
            pickup = start_native_pickup(job, state_dir, prompt)
        except OSError as exc:
            pickup_failure(f"could not start native relay: {exc.strerror}")

    def wait_for_author():
        if pickup is not None and pickup.returncode is not None and not reply.exists():
            if pickup.returncode or not owner.exists():
                pickup_failure(f"native relay exited {pickup.returncode} without a reply, "
                               f"check {prompt.with_name('pickup.log')} before recovery")
        time.sleep(1)

    while not owner.exists() and time.monotonic() < take_until:
        wait_for_author()
    with record_lock(prompt):
        if not owner.exists():
            journal = matching_native_journal(row, prompt, None)
            if journal.get("take_state") == "offered":
                record_take(prompt, take_state="untaken", closed=True)
            raise ValueError("native handoff expired before take, check the supervisor and retained workspace")
        agent = owner.read_text()
    finish_by = time.monotonic() + budget
    taken = record(state_dir, job, "RUNNING", child=child, native_agent=agent, worktree=str(worktree),
                   prompt=str(prompt), dispatcher_pid=os.getpid(), taken_at=datetime.now(timezone.utc).isoformat(),
                   native_deadline_monotonic=finish_by)

    while True:
        with record_lock(prompt):
            journal = matching_native_journal(row, prompt, agent)
            terminal = native_terminal(journal)
            if terminal is not None:
                record(state_dir, job, "RUNNING", child=child, worktree=str(worktree),
                       native_terminal=terminal, native_terminal_at=datetime.now(timezone.utc).isoformat(),
                       checkpoint=journal.get("checkpoint"), observed_model=journal.get("model"))
                if terminal["exit"] != 0:
                    raise ValueError(
                        f"native author exited {terminal['exit']}; reconcile the worktree before recovery")
                if not terminal["reply"]:
                    raise ValueError("native author exited 0 without a valid final message; reconcile the worktree")
            if journal and (not journal.get("process_relay") or terminal is not None) and reply.exists():
                check_native_row(state_dir, taken)
                message = reply.read_text()
                if extra and journal.get("process_relay"):
                    if native_results.read(taken)["message"] != message:
                        raise ValueError("native result no longer matches the live handoff")
                    native_results.write(prompt.with_name("consumed.json"), {"by": "original"})
                return message
            if time.monotonic() >= finish_by:
                if journal:
                    record_take(prompt, closed=True)
                break
        wait_for_author()
    raise ValueError("native handoff expired after take, check the parent and worker before recovery")


# The places `--author` fills from the handoff it runs. A name outside this set is refused, so a
# misspelt placeholder cannot silently become a literal path.
RELAY_PLACES = ("prompt", "worktree", "holder", "final")


def author_command(author, *, prompt, worktree, holder, final, resolve_local=True):
    """The author argv with the handoff's places filled: `{prompt}` (its instructions), `{worktree}`
    (where it edits), `{holder}` and `{final}` (where it writes its final message).

    The author itself runs with `cwd={worktree}`, but a relative argument naming a file of *this*
    checkout is resolved against it first: the documented `python3 scripts/glm_runner.py run ...`
    names the controller's script, not a product file, and nothing else would find it in the
    worktree (#6491). Absolute arguments, flags and a relative path this checkout does not hold —
    a worktree path the author reads there — are passed through byte-identical."""
    values = dict(prompt=str(prompt), worktree=str(worktree), holder=holder, final=str(final))
    try:
        argv = [piece.format(**values) for piece in author]
    except KeyError as exc:
        raise ValueError(f"unknown place {{{exc.args[0]}}} in --author; use "
                         f"{', '.join('{%s}' % p for p in RELAY_PLACES)}") from None
    if not resolve_local:
        return argv  # A bound model ID is literal even if it matches a local file.
    return [str(ROOT / piece) if not piece.startswith(("-", "/", "~")) and (ROOT / piece).is_file()
            else piece for piece in argv]


#: The Vertex bearer environment omp's `google-vertex` provider needs on a host with no Application
#: Default Credentials. A `gcp-native/*` route-`S` author dies at its first message without all three
#: (RM#22/8175033629): the project and location name the endpoint and the access token replaces the
#: ADC fallback. Every `*-relay-author.sh` launcher, the detached `gcp-native` relay and the
#: multi-repo (`also`) relay all run through `relay_native`, so the export lives here, once, rather
#: than in each host-local launcher a lane hand-writes (RM#22/8175148614, RM#22/8167714589).
VERTEX_PROJECT = "project-98fee967-8e18-44d5-baa"
VERTEX_LOCATION = "global"
#: omp's own host directory, where omp installs its helpers (`~/.omp/agent`) — the host's, not this
#: workspace's `agent/` folder. Spelled once, so the declared-path scan counts one occurrence.
OMP_AGENT_HOME = Path.home() / ".omp" / "agent"
VERTEX_TOKEN_PYTHON = OMP_AGENT_HOME / "vertex-env" / "bin" / "python"
VERTEX_TOKEN_SCRIPT = OMP_AGENT_HOME / "vertex-token.py"


def vertex_access_token():
    """The omp Vertex bearer token, minted by omp's own helper, or "" when the host has none. The
    helper is host-local, so a host without it simply exports nothing and omp falls back to ADC."""
    python = VERTEX_TOKEN_PYTHON if VERTEX_TOKEN_PYTHON.is_file() else Path(sys.executable)
    if not VERTEX_TOKEN_SCRIPT.is_file():
        return ""
    try:
        minted = subprocess.run([str(python), str(VERTEX_TOKEN_SCRIPT)],
                                capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return minted.stdout.strip() if minted.returncode == 0 else ""


def native_author_env(model, base=None):
    """The environment a native author runs under: the pass's own (`base`, default `os.environ`) with
    the three Vertex variables exported for a `gcp-native/*` model and left untouched for every other
    route. An operator-set value wins; the access token is minted only when it is unset and the host
    has omp's helper (RM#22/8175033629)."""
    env = dict(os.environ if base is None else base)
    if not str(model or "").startswith("gcp-native/"):
        return env
    env["GOOGLE_CLOUD_PROJECT"] = env.get("GOOGLE_CLOUD_PROJECT") or VERTEX_PROJECT
    env["GOOGLE_VERTEX_LOCATION"] = env.get("GOOGLE_VERTEX_LOCATION") or VERTEX_LOCATION
    if not env.get("GOOGLE_CLOUD_ACCESS_TOKEN"):
        env["GOOGLE_CLOUD_ACCESS_TOKEN"] = vertex_access_token()
    return env


def relay_native(state_dir, holder, agent, author, *, ledger=None, model=None, pickup_prompt=None, attempt=None):
    """Run one process author and publish its terminal status before a successful reply."""
    handoff = relay(state_dir, holder, agent, None, ledger=ledger, model=model, process=True,
                    pickup_prompt=pickup_prompt, attempt=attempt)
    if handoff is None:
        return dict(holder=holder, submitted=False, already_taken=True)
    prompt, worktree = Path(handoff["prompt"]), Path(handoff["worktree"])
    final = prompt.with_name("final.txt")
    final.unlink(missing_ok=True)
    log, errs = prompt.with_name("author.log"), prompt.with_name("author.err")
    process = None
    with log.open("w", encoding="utf-8") as out, errs.open("w", encoding="utf-8") as err:
        try:
            argv = author_command(author, prompt=prompt, worktree=worktree, holder=holder, final=final,
                                  resolve_local=pickup_prompt is None)
            env = native_author_env(handoff.get("model") or model)
        except (OSError, ValueError):
            argv = []
        if argv:
            with record_lock(prompt):
                check_native_row(state_dir, handoff)
                journal = matching_native_journal(handoff, prompt, agent)
                if not journal.get("process_relay") or journal.get("closed"):
                    raise ValueError("native relay no longer owns this handoff")
                _authorize_native(state_dir, handoff)
                record_take(prompt, started_at=datetime.now(timezone.utc).isoformat())
                try:
                    process = subprocess.Popen(argv, cwd=worktree, stdin=subprocess.PIPE, stdout=out,
                                               stderr=err, env=env, text=True)
                except OSError:
                    pass  # The failed launch becomes an observed terminal result below.
            if process is not None:
                with process:
                    process.communicate(handoff["instructions"])
    status = process.returncode if process is not None else 127
    if handoff.get("native_offer"):
        return finish_native(state_dir, handoff, agent, status, final, log, pickup_prompt)
    output_bytes = log.stat().st_size
    try:
        message = (final if final.exists() else log).read_text(encoding="utf-8")
    except UnicodeError:
        message = ""
    usable = bool(message.strip()) and len(message.encode()) <= 8192
    submitted = status == 0 and usable
    with record_lock(prompt):
        check_native_row(state_dir, handoff)
        journal = matching_native_journal(handoff, prompt, agent)
        if not journal.get("process_relay") or journal.get("closed"):
            raise ValueError("native relay no longer owns this handoff")
        # A legacy producer reads answer.txt without this lock. It must see the
        # terminal result before any answer and must never see a failing answer.
        record_take(prompt, exit=status, reply=submitted,
                    checkpoint=f"author exited {status} after {output_bytes} bytes of output")
        if submitted:
            link_message(prompt, "answer.txt", message)
    if pickup_prompt is None:
        refresh_consumer(state_dir, agent, holder=None)
    if not usable:
        raise ValueError(f"the author wrote no final message or it exceeded the limit (exit {status}); "
                         "the handoff stays open for its pass to reconcile")
    return dict(holder=holder, native_agent=agent, exit=status, submitted=submitted, failed=status != 0)


def finish_native(folder, row, agent, status, final, log, pickup_prompt):
    """Save this process's outcome before checking whether its original publisher can receive it."""
    prompt = Path(row["prompt"])
    native_results.directory(folder, row)
    try:
        with (final if final.exists() else log).open("rb") as stream:
            message = stream.read(8193).decode()
    except (OSError, UnicodeError):
        message = ""
    with record_lock(prompt):
        journal = matching_native_journal(row, prompt, agent)
        identity = modal.runner_identity()
        if (journal.get("identity") != identity or journal.get("native_agent") != agent
                or not journal.get("process_relay")
                or (row.get("native_attempt") and journal.get("take_state") != "claimed")
                or prompt.with_name("author.txt").read_text() != agent):
            raise ValueError("native take identity changed")
        result = native_results.finish(row, agent, status, message, identity, receipt_ledger(row))
        record_take(prompt, exit=status, reply=False, checkpoint=f"native author exited {status}, outcome saved")
        submitted = False
        if result["message"] and not journal.get("closed"):
            try:
                check_native_row(folder, row)
            except (KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError):
                pass  # The outcome belongs to this take even if live publication is unavailable.
            else:
                record_take(prompt, reply=True)
                native_results.once(prompt.with_name("answer.txt"), message.encode())
                submitted = True
    if pickup_prompt is None:
        consumer = native_consumers(folder).get(agent, {})
        if consumer.get("holder") == row["holder"] and consumer.get("identity") == identity:
            refresh_consumer(folder, agent, holder=None)
    return dict(holder=row["holder"], native_agent=agent, exit=status, submitted=submitted,
                saved=True, failed=not bool(result["message"]))


# One supervising consumer's record, beside the receipts in the state directory: the pass or relay
# that will take a native handoff. Written under its own record lock, so overlapping supervisor
# wakes on one state directory keep each other's entries (#6472).
NATIVE_CONSUMERS = "native-consumers.json"
# A consumer announcing `*` runs whatever model its lane's bindings name: a supervising parent takes
# the handoff with the model the card binds. Any other value is the one model it may service.
ANY_MODEL = "*"


def consumers_path(folder):
    """Where one state directory records its native consumers: beside the receipts, and not a receipt
    itself (`receipts` skips a JSON object that names no holder and status)."""
    return Path(folder) / NATIVE_CONSUMERS


def _moment(value):
    """`value` as an aware instant, or None for anything this platform does not read as one."""
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _wake(value, now=None):
    """`value` as an aware instant: an ISO timestamp, minutes from `now`, or None."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return (now or datetime.now(timezone.utc)) + timedelta(minutes=value)
    return _moment(value)


def announce_consumer(folder, agent, *, lane, model, holder=None, next_wake=None, now=None):
    """Record `agent` as a fresh, eligible consumer of `lane` for `model`, so a producer can check
    readiness before it reserves a native card (#6472). A supervising session announces itself and
    refreshes the entry on each wake; a taker refreshes it while it works. Nothing else writes here,
    so the entry a dead session left stays visible until it is overwritten."""
    folder = Path(folder)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    moment = now or datetime.now(timezone.utc)
    entry = dict(identity=modal.runner_identity(), lane=lane,
                 model=list(model) if isinstance(model, (list, tuple)) else model,
                 announced=moment.isoformat())
    if holder is not None:
        entry["holder"] = holder
    if (wake := _wake(next_wake, moment)) is not None:
        entry["next_wake"] = wake.isoformat()
    target = consumers_path(folder)
    with record_lock(target):
        try:
            data = json.loads(target.read_text())
        except (OSError, ValueError):
            data = None
        data = data if isinstance(data, dict) else {}
        data[agent] = entry
        save(target, data)
    return entry


def native_consumers(folder, *, now=None):
    """Each native consumer a state directory has announced, keyed by agent, with its entry and the
    liveness of the process that announced it (`alive`, `gone` or `unknown`). A missing, unreadable
    or malformed file is no consumers."""
    try:
        data = json.loads(consumers_path(folder).read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {agent: dict(entry, agent=agent, state=modal.liveness(entry.get("identity")))
            for agent, entry in data.items()
            if isinstance(agent, str) and isinstance(entry, dict) and isinstance(entry.get("lane"), str)}


def refresh_consumer(state_dir, agent, *, holder):
    """Keep the entry a taker announced for itself fresh while it works: `holder` names the handoff it
    is busy with, or None once it has replied. Its announced wake cadence is carried over, so a take
    does not erase a supervisor's next wake. A taker that never announced writes nothing."""
    entry = native_consumers(state_dir).get(agent)
    if entry is None:
        return None
    return announce_consumer(state_dir, agent, lane=entry["lane"], model=entry.get("model"), holder=holder,
                             next_wake=entry.get("next_wake"))


def serviced(model, announced):
    """Whether a consumer announcing `announced` may service the permitted `model`: the one model it
    names, `*` for whatever the lane binds, or any model it lists."""
    if announced == ANY_MODEL:
        return True
    return model in announced if isinstance(announced, list) else announced == model


def native_readiness(folder, *, lane, model, now=None, grace=NATIVE_TAKE_GRACE, agent=None, holder=None):
    """Whether a fresh, eligible consumer can take a native card for `lane` inside `grace` and service
    `model`, before this pass reserves it (#6472).

    A consumer is eligible when its process still runs, it serves this lane, it services the
    permitted model, it is not already busy with another holder, and its next wake falls inside the
    take window — a supervisor that wakes only after the deadline cannot take the card, whatever its
    cadence. The first failure names the reason and the next responsible actor, so the producer
    refuses the card without a new claim instead of publishing work nobody can pick up."""
    now = now or datetime.now(timezone.utc)
    deadline = now + timedelta(seconds=grace)
    window = f"{grace // 60}-minute take window"
    announced = native_consumers(folder, now=now)
    if agent is not None:
        if agent not in announced:
            return dict(ready=False, consumer=None, next_actor=f"announce {agent} with --supervise for {lane}",
                        reason=f"no native consumer announced as {agent}")
        announced = {agent: announced[agent]}
        # A host keeper announces on its own cadence. Keep its process identity intact. The pass's
        # receipt reserves its single slot even between admission and take or across a keeper wake.
        for receipt in receipts(folder):
            if receipt["holder"] == holder or receipt["status"] not in {"CLAIMED", "RUNNING", "PROOF_PENDING"}:
                continue
            if any(row.get("pickup_agent") == agent and row["status"] in {"CLAIMED", "RUNNING"}
                   for row in attempt_rows(receipt)):
                announced[agent]["holder"] = receipt["holder"]
                break
    if not announced:
        return dict(ready=False, consumer=None, next_actor=(
            f"start the supervising session for lane {lane} and announce it "
            f"(task_dispatch.py --supervise MODEL --lane {lane}) before reserving"), reason=(
            f"no native consumer announced for {lane}: a handoff would be published with no supervisor "
            "to take it"))
    on_lane = {agent: c for agent, c in announced.items() if c["lane"] == lane}
    if not on_lane:
        return dict(ready=False, consumer=None, next_actor=(
            f"announce a consumer for lane {lane} before reserving"), reason=(
            f"no announced native consumer serves lane {lane} (announced: "
            + ", ".join(sorted({str(c["lane"]) for c in announced.values()})) + ")"))
    fresh = {agent: c for agent, c in on_lane.items() if c["state"] == modal.ALIVE}
    if not fresh:
        return dict(ready=False, consumer=None, next_actor=(
            f"restart the supervising session for lane {lane} and announce it before reserving"), reason=(
            f"every native consumer for {lane} is gone ({', '.join(sorted(on_lane))}): the supervisor "
            "died or restarted"))
    matching = {agent: c for agent, c in fresh.items() if serviced(model, c.get("model"))}
    if not matching:
        runs = ", ".join(sorted(str(c.get("model")) for c in fresh.values()))
        return dict(ready=False, consumer=None, next_actor=(
            f"announce a consumer for {lane} that runs {model}, or hold the card"), reason=(
            f"no fresh native consumer for {lane} services the permitted model {model} (announced: {runs})"))
    free = {agent: c for agent, c in matching.items() if not c.get("holder")}
    if not free:
        busy = ", ".join(sorted(str(c.get("holder")) for c in matching.values() if c.get("holder")))
        return dict(ready=False, consumer=None, next_actor=(
            f"wait for the busy consumer to finish {busy} before reserving another native card"), reason=(
            f"every native consumer for {lane} on {model} is busy ({busy}): a second handoff would be a "
            "second writer"))
    for agent, c in sorted(free.items()):
        wake = _moment(c.get("next_wake"))
        if wake is not None and wake > deadline:
            continue
        return dict(ready=True, consumer=dict(c, agent=agent),
                    next_actor=f"take the handoff as {agent} inside the {window}", reason=None)
    wakes = ", ".join(sorted(f"{agent} at {c.get('next_wake')}" for agent, c in free.items()))
    return dict(ready=False, consumer=None, next_actor=(
        f"reserve only while a consumer for {lane} is awake and can take the card inside the {window}"),
        reason=f"no native consumer for {lane} wakes inside the {window} ({wakes})")


def handoff_journal(prompt):
    """The take journal beside a handoff's prompt: what its taker recorded as it worked, kept apart
    from the receipt the producer owns (#6472)."""
    return Path(prompt).with_name("relay.json")


def record_take(prompt, **fields):
    """Merge `fields` into a handoff's take journal under its own lock, so a reader sees the taker it
    has and the output it produced without the producer's receipt being rewritten."""
    target = handoff_journal(prompt)
    with record_lock(target):
        try:
            journal = json.loads(target.read_text())
        except (OSError, ValueError):
            journal = None
        save(target, dict(journal if isinstance(journal, dict) else {}, **fields))


def _journal(prompt):
    """A handoff's take journal as a mapping, or {} when its taker kept none."""
    try:
        data = json.loads(handoff_journal(prompt).read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def matching_native_journal(row, prompt, agent):
    journal = _journal(prompt)
    if not row.get("native_attempt"):
        return journal  # Status and relays for receipts written before handoff IDs existed.
    identity = dict(native_attempt=row["native_attempt"], holder=row["holder"], repo=row["repo"])
    if agent:
        identity["native_agent"] = agent
    return journal if all(journal.get(key) == value for key, value in identity.items()) else {}


def native_terminal(journal):
    status = journal.get("exit")
    submitted = journal.get("reply")
    if type(status) is int and type(submitted) is bool:
        return dict(exit=status, reply=submitted)
    return None


def native_handoff(row, *, now=None):
    """One native handoff receipt as the durable handoff it is (#6472): the existing holder, the time
    waited, the actual take deadline, when it was taken, the claimed and observed models, the first
    real output, the latest checkpoint and the terminal response — kept apart, because a reservation,
    an ACK and a wake each prove different things and none proves the model that ran.

    `state` is one of `waiting`, `taken`, `replied`, `failed`, `timed-out` or `unverified`, judged from
    recorded evidence alone: a handoff whose take deadline passed with no take is `timed-out`; one
    taken with no reply and no output is `unverified`, never reassigned. A reservation, an ACK and a
    wake each prove different things, and none proves the model that ran. `reason` and `next_actor`
    name what is missing and who owns it."""
    now = now or datetime.now(timezone.utc)
    prompt = row.get("prompt")
    answer = Path(prompt).with_name("answer.txt") if prompt else None
    log = Path(prompt).with_name("author.log") if prompt else None
    journal = matching_native_journal(row, prompt, row.get("native_agent")) if prompt else {}
    terminal = row.get("native_terminal") or native_terminal(journal)
    since = _moment(row.get("waiting_since") or row.get("updated"))
    waited = None if since is None else max(0, int((now - since).total_seconds() // 60))
    deadline = _moment(row.get("take_deadline"))
    taken_at = _moment(row.get("taken_at")) or _moment(journal.get("taken_at"))
    claimed = row.get("model")
    if row.get("managed_profile"):
        claimed = f"{claimed} (requested)"
    agent = row.get("native_agent") or journal.get("native_agent")
    replied = bool(answer is not None and answer.exists()
                   and (not row.get("native_attempt") or journal)
                   and (not journal.get("process_relay") or terminal))
    replied = replied or bool(terminal and terminal["reply"])
    first_output = journal.get("first_output") or row.get("first_output_at")
    checkpoint = journal.get("checkpoint") or row.get("checkpoint")
    if log is not None:
        with contextlib.suppress(FileNotFoundError):
            stat = log.stat()
            if stat.st_size:
                first_output = first_output or datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat()
                checkpoint = checkpoint or f"{stat.st_size} bytes of author output"
    entry = dict(holder=row.get("holder"), plan=row.get("plan"), card=row.get("card"), agent=agent,
                 waited_minutes=waited, take_deadline=row.get("take_deadline"),
                 taken_at=row.get("taken_at") or journal.get("taken_at"), claimed_model=claimed,
                 observed_model=row.get("observed_model") or journal.get("model"), first_output=first_output,
                 checkpoint=checkpoint, terminal_response="delivered" if replied else "none recorded")
    if row.get("native_offer"):
        outcome = native_results.observe(row)
        entry["outcome"] = outcome
        entry["recovery_owner"] = row.get("escalate_to") or row["native_offer"].get("orchestrator")
        if outcome and not outcome["consumed"] and (outcome.get("invalid") or not outcome["delivered"]
                                                   or modal.liveness(row.get("runner")) == modal.GONE):
            return dict(entry, state="unverified", terminal_response="saved, unconsumed",
                        reason="native outcome needs reconciliation",
                        next_actor="dispatcher verifies the original attempt, otherwise escalate to the orchestrator")
        if journal.get("process_relay") or outcome:
            replied = bool(outcome.get("delivered"))
            entry["terminal_response"] = "delivered" if replied else "none recorded"
    if failed_native_terminal(terminal):
        detail = "with an unusable reply" if terminal["reply"] else "with no usable reply"
        return dict(entry, state="failed", terminal_response=f"author exited {terminal['exit']}",
                    reason=f"{agent} exited (code {terminal['exit']}) {detail}",
                    next_actor="check the retained workspace and reservation before recovery")
    if replied:
        return dict(entry, state="replied", reason=f"{agent} delivered its final reply",
                    next_actor=f"{row.get('holder')} waits on its proof")
    if agent:
        if journal.get("exit") is not None:
            return dict(entry, state="unverified", reason=(
                f"{agent} took the handoff and its author exited (code {journal['exit']}) with no reply"),
                next_actor="check the retained workspace and any late reply before another writer")
        # Output the taker itself recorded is what tells a live author from a dead one; a quiet
        # parent, a futex and absent child processes prove nothing (#6472).
        if first_output:
            return dict(entry, state="taken", reason=f"{agent} is working; first output at {first_output}",
                        next_actor=f"leave {row.get('holder')} with {agent} until its reply or deadline")
        # A take whose own freshness is all it has is still in progress; a stale one with no output
        # is unverified, never reassigned.
        if taken_at is not None and (now - taken_at).total_seconds() <= NATIVE_TAKE_GRACE:
            return dict(entry, state="taken", reason=f"{agent} took the handoff {waited} min ago",
                        next_actor=f"leave {row.get('holder')} with {agent} until its reply or deadline")
        return dict(entry, state="unverified", reason=(
            f"{agent} took the handoff and left no reply, no output and no live taker"),
            next_actor="check the retained workspace and any late reply before another writer")
    if deadline is not None and now >= deadline:
        return dict(entry, state="timed-out", reason=(
            f"published {waited} min ago and its take deadline passed with no take"),
            next_actor="the supervisor missed the wake: re-notify it, then reserve or release")
    if deadline is None and waited is not None and waited * 60 > NATIVE_TAKE_GRACE:
        return dict(entry, state="timed-out", reason=(
            f"waited {waited} min with no dated take deadline and no take"),
            next_actor="reconcile the undated handoff, then reserve or release")
    return dict(entry, state="waiting", reason=f"published {waited} min ago, inside its take window",
                next_actor="take it as the supervisor inside the window")


def failed_native_terminal(result):
    return bool(result and (result["exit"] != 0 or not result["reply"]))


def native_handoffs(rows, *, now=None):
    """Show in-progress handoffs and recorded failures that still need reconciliation."""
    return [native_handoff(r, now=now) for row in rows for r in attempt_rows(row)
            if r.get("transport") == "native" and r.get("prompt")
            and (r.get("status") == "RUNNING" or
                 r.get("status") == "RECONCILE" and
                 (r.get("native_offer") or failed_native_terminal(r.get("native_terminal"))))]


# --------------------------------------------------------------------------- lane authority
#
# The one non-expiring assignment a programmatic lane runs on (`records.lane_authority`). It is built here as a
# non-secret in-memory scope from the brief, approved once by an authenticated owner or delegated issuer through
# an existing RULING, and checked live at admission and immediately before every protected effect: nothing in it
# expires, so rights survive any interval unchanged and stop only on a stop, a pause, a handover, a different
# host or a change of rights. No file carries authority. A read at t0, a stop at t1 and an effect at t2 are not
# atomic: this promises refusal at the next live check, never cancellation of an effect already authorized.

#: Accounts whose RULING approves an envelope. Delegating issuance is a reviewed edit of this tuple; a shared
#: bot never qualifies, and the account is read from GitHub, never from the message's own header or text.
AUTHORITY_ISSUERS = ("peteromallet",)
#: Who may stop a lane: any issuer, or any collaborator of the repository that holds the board.
AUTHORITY_STOPPERS = {"OWNER", "MEMBER", "COLLABORATOR"}
AUTHORITY_SNAPSHOT_TRIES = 3
#: What a single-use approval may carry. It names one card's exact attempt or head; nothing here is lane-wide.
ONCE_KEYS = ("retry_after", "holder", "accept_sha", "proof_run", "review", "integration", "base_sha",
             "reconcile_recovery", "uncertain_override", "repo", "paths", "claims_left", "also", "whole_repo",
             "timeout_minutes", "proof_venue")
#: The one-off fields that ride on a card's bounded READY grant: they change how an attempt starts, never where or
#: what it writes. Anything that names a repository, paths or claims is a whole grant and stands alone.
OVERLAY_KEYS = ("retry_after", "holder", "integration", "base_sha", "reconcile_recovery", "uncertain_override",
                "timeout_minutes", "proof_venue")
#: Hosted tests leave this unproved for every card the lane's assignment grants.
DEFAULT_CLAIMS_LEFT = ("hosted focused proof covers the card's own selectors only; installed, hardware and "
                       "cross-repository behaviour stay unproved")
#: AWS's published RSA-2048 certificates for instance identity documents (docs.aws.amazon.com/AWSEC2/latest/
#: UserGuide/regions-certs.html), one per region. A document whose signature verifies against none is refused.
AWS_IDENTITY_CERTS = Path(__file__).with_name("aws_identity_certs.pem")


class AuthorityRefused(ValueError):
    """The live check refused. `code` is one of the stable reasons a supervisor reports."""

    def __init__(self, code, reason):
        super().__init__(reason)
        self.code = code


class PlanRefused(AuthorityRefused):
    """A refusal that belongs to one card's plan or single-use ruling alone: its siblings are authorized as
    before, so a batch drops this job and goes on. Every other refusal is lane-wide and stops the batch."""


def authority_scope(text, path):
    """The lane brief's assignment as a non-secret in-memory scope, or a refusal that names what is wrong.

    Plans, caps, mode and Go come from the lines that already declare them; the envelope supplies only what
    no other line states. Routes go through the existing route validator, so a model or effort the host
    cannot honour is refused here and not at launch. `holds` lists why the lane cannot dispatch now."""
    found = lane_authority(text)
    if not found["present"]:
        raise ValueError("this lane holds no authority assignment")
    if found["errors"]:
        raise ValueError("lane authority: " + "; ".join(found["errors"]))
    envelope, derived = found["envelope"], dict(found["derived"])
    plans, cap, per_tick, _ = dev._dev_lane_limits(text)
    ember, ember_cap = dev._dev_lane_ember(text)
    derived.update(order=plans, cap=cap, per_tick=per_tick, ember=ember, ember_cap=ember_cap)
    routes = {alias: dict(binding) for alias, binding in envelope["routes"].items()}
    check_routes({"routes": {alias: binding for alias, binding in routes.items()
                             if alias in ("X", "S") and "transport" in binding}})
    review = routes.get("review", {})
    if "model" in review and not runner.parent_binding_ok(review["model"], review["effort"]):
        raise ValueError("lane authority: the review route names a model or effort the host cannot honour")
    holds = []
    if derived["state"] != "running" or not derived["go"]:
        holds.append("lane has no current go")
    if not derived["programmatic"]:
        holds.append("programmatic dispatch is off")
    holds += [f"authority {name} is pending" for name in found["pending"]]
    profiles = re.findall(r"(?m)^[-*] \*\*Managed profile:\*\*[ \t]*(.*)$", section(text, "Roles", missing="none") or "")
    digest = authority_digest(envelope, derived)
    return dict(lane=derived["lane"], brief_path=path, operative_sha256=lane_operative_sha256(text),
                document=authority_document(envelope, derived), safe_retry=envelope.get("safe_retry", 0),
                release=envelope["release"], board=envelope["board"], dispatcher=envelope["dispatcher"],
                principal=envelope["principal"], session=envelope["session"], generation=envelope["generation"],
                activation=envelope["activation"], approval=envelope["approval"], digest=digest,
                plans=derived["order"], cap=cap, per_tick=per_tick, ember=ember, ember_cap=ember_cap,
                repos=envelope["repos"], routes=routes, spend=envelope["spend"], actions=envelope["actions"],
                exceptions=envelope["exceptions"], ungranted=found["ungranted"],
                managed_profile=MANAGED_PROFILE if profiles == [MANAGED_PROFILE] else "", holds=holds)


def authority_for_lane(args):
    """The scope of the lane `args` names, read from this checkout's brief: local orientation only."""
    path, text, _ = scope(args)
    return authority_scope(text, path.as_posix())


def admitted_tuple(scope_):
    """What a pass binds to every queued, detached, native and resumed piece of work it admits. It carries no
    file, and a successor is never adopted from live data: work admitted under one generation stays under it."""
    return dict(lane=scope_["lane"], board=scope_["board"], release=scope_["release"],
                principal=scope_["principal"], session=scope_["session"], generation=scope_["generation"],
                digest=scope_["digest"], brief_path=scope_["brief_path"])


def _imds(path, *, token=None, method="GET", ttl=None):
    import urllib.request

    headers = {"X-aws-ec2-metadata-token": token} if token else {}
    if ttl:
        headers["X-aws-ec2-metadata-token-ttl-seconds"] = str(ttl)
    try:
        request = urllib.request.Request("http://169.254.169.254/latest" + path, method=method, headers=headers)
        return urllib.request.urlopen(request, timeout=2).read()
    except OSError as error:
        raise AuthorityRefused("identity", f"the host workload identity could not be read: {error}") from None


def _identity_certs(certs):
    text = Path(certs).read_text(encoding="utf-8")
    return re.findall(r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----\n?", text, re.S)


def verify_identity_document(document, signature, *, certs=AWS_IDENTITY_CERTS, openssl="openssl"):
    """The instance id of an EC2 instance identity document whose detached RSA-2048 signature verifies over
    exactly these bytes against one of AWS's published certificates. This is AWS's own documented offline
    procedure (`openssl smime -verify -content DOCUMENT -certfile CERT -noverify`), with `-nointern` so a
    certificate carried inside the signature is never trusted. What it proves: AWS signed a document naming
    this instance. What it cannot prove: that the caller is the process the instance runs for; the document is
    served only on the link-local metadata address, which is the boundary this check trusts."""
    pem = "-----BEGIN PKCS7-----\n" + signature.strip() + "\n-----END PKCS7-----\n"
    candidates = _identity_certs(certs)
    if not candidates:
        raise AuthorityRefused("identity", "no AWS identity certificate is bundled")
    with tempfile.TemporaryDirectory() as folder:
        signed, certificate, content = (Path(folder) / name for name in ("signature.pem", "certificate.pem", "document.json"))
        signed.write_text(pem)
        content.write_bytes(document)
        for candidate in candidates:
            certificate.write_text(candidate)
            try:
                run = subprocess.run([openssl, "smime", "-verify", "-in", str(signed), "-inform", "PEM",
                                      "-content", str(content), "-certfile", str(certificate), "-nointern", "-noverify",
                                      "-out", os.devnull],
                                     capture_output=True, timeout=15)
            except (OSError, subprocess.TimeoutExpired) as error:
                raise AuthorityRefused("identity", f"the identity signature could not be checked: {error}") from None
            if run.returncode == 0:
                break
        else:
            raise AuthorityRefused("identity", "the instance identity document is not signed by an AWS certificate")
    try:
        instance = json.loads(document)["instanceId"]
    except (ValueError, KeyError, TypeError):
        raise AuthorityRefused("identity", "the signed identity document names no instance") from None
    if not isinstance(instance, str) or not re.fullmatch(r"i-[0-9a-f]{8,17}", instance):
        raise AuthorityRefused("identity", "the signed identity document does not name an EC2 instance id")
    return f"ec2:{instance}"


def host_identity(*, fetch=_imds, certs=AWS_IDENTITY_CERTS, openssl="openssl"):
    """The workload identity this process runs as: the EC2 instance id of the AWS-signed instance identity
    document served by IMDSv2 (never argv, the hostname or a message's `from_session`). A document that does
    not verify, or any unreadable part, refuses."""
    token = fetch("/api/token", method="PUT", ttl=60).decode().strip()
    document = fetch("/dynamic/instance-identity/document", token=token)
    signature = fetch("/dynamic/instance-identity/rsa2048", token=token).decode()
    return verify_identity_document(document, signature, certs=certs, openssl=openssl)


def _main_snapshot(path, release):
    """The canonical remote main SHA with the lane brief and its controlling release page read at exactly
    that commit. Main moving during the read retries the whole snapshot; an unreadable or incomplete read
    refuses, so no cached positive is ever used."""
    repo = runner.RECORDS_PROOF_REPO
    for _ in range(AUTHORITY_SNAPSHOT_TRIES):
        sha = dev._dev_remote_tip(repo, "main")
        if not sha:
            raise AuthorityRefused("incomplete", "canonical main could not be resolved")
        pages = {}
        for name in (path, f"{get_workspace().relative_path('releases').as_posix()}/{release}.md"):
            body = rest(f"repos/{repo}/contents/{name}?ref={sha}")
            if not isinstance(body, dict) or body.get("encoding") != "base64" or not isinstance(body.get("content"), str):
                raise AuthorityRefused("incomplete", f"{name} at {sha[:12]} could not be read in full")
            pages[name] = base64.b64decode(body["content"]).decode("utf-8")
        if dev._dev_remote_tip(repo, "main") == sha:
            return sha, pages
    raise AuthorityRefused("incomplete", "canonical main kept moving through every read")


def _board_comments(board):
    repo, _, number = board.partition("#")
    return dev._dev_pages(f"/repos/{repo}/issues/{number}/comments")


def _ruling(comment, workspace_types):
    """One board comment as a RULING's `key: value` body fields, or None when it is not a well-formed RULING."""
    from otto.boards import parse_message

    try:
        message = parse_message(comment.get("body") or "", extra_types=workspace_types)
    except ValueError:
        return None
    if message.message_type != "RULING":
        return None
    fields = {key.strip().lower(): value.strip() for key, separator, value in
              (line.partition(":") for line in message.body.splitlines()) if separator}
    return dict(fields, _generation=message.generation)


def approval_gap(ruling, live):
    """Why an approving RULING does not cover the assignment the brief states now, or None when it does.

    A RULING covers it when its `envelope_sha256` is the digest of exactly these rights: every approval given
    before maximums existed. An owner who approves a wider **maximum** instead states it as `maximum`, the
    authority document in one line of JSON, with `envelope_sha256` its digest; the brief's rights then need no
    new RULING while each is mechanically within it (`records.authority_excess`), and their own digest is the
    execution fingerprint a pass and its receipts bind. Any new repository, plan, principal, provider, route,
    ceiling, cap or delegation is outside it and is refused until the owner approves the wider maximum."""
    if ruling.get("envelope_sha256") == live["digest"]:
        return None
    raw = ruling.get("maximum")
    if raw is None:
        return "no unedited RULING by an authenticated issuer approves this lane, generation and envelope digest"
    try:
        maximum = parse_authority_maximum(raw)
        if document_digest(maximum) != ruling.get("envelope_sha256"):
            return "the RULING's maximum is not the document its envelope_sha256 names"
        excess = authority_excess(maximum, live["document"])
    except (ValueError, TypeError, AttributeError, KeyError) as error:
        return f"the RULING's maximum cannot be read: {error}"
    if excess:
        return "the lane's rights are outside the approved maximum: " + "; ".join(excess)
    return None


def _by_issuer(comment):
    """Whether GitHub says an unedited comment was posted by an issuer account (never by what it says of itself)."""
    user = comment.get("user") or {}
    return (user.get("type") == "User" and str(user.get("login", "")).lower() in AUTHORITY_ISSUERS
            and comment.get("created_at") == comment.get("updated_at"))


def _stop_ledger(state_dir, lane):
    return Path(state_dir) / "authority" / f"{lane}.stops.json"


def remember_stops(state_dir, lane, seen):
    """Merge the stops just read into this lane's local monotonic ledger and return every stop it holds. A stop
    once seen is never forgotten here, so deleting the comment that posted it cannot lift it: only a
    superseding generation (a later, separately approved envelope) does."""
    target = _stop_ledger(state_dir, lane)
    with record_lock(target):
        held = {row["comment"]: row for row in (read_record(target)["stops"] if target.exists() else [])}
        fresh = [row for row in seen if row["comment"] not in held]
        if fresh:
            held.update({row["comment"]: row for row in fresh})
            save(target, dict(stops=sorted(held.values(), key=lambda row: row["comment"])))
        return sorted(held.values(), key=lambda row: row["comment"])


def _once_approvals(board, live, types, consumed=frozenset()):
    """The single-use approvals this generation holds, by card: unedited issuer RULINGs `authority: once` that
    name this lane and generation, one card and a `grant` of exactly the whitelisted keys. Rulings a receipt
    already recorded are spent and leave first, so a used retry never makes a later acceptance of the same card
    ambiguous. Of what is left, a card with two competing approvals has none: ambiguity is never resolved by
    order."""
    found = {}
    for comment in board:
        if str(comment.get("id")) in consumed:
            continue
        ruling = _ruling(comment, types)
        if (not ruling or ruling.get("authority") != "once" or ruling.get("lane") != live["lane"]
                or ruling.get("generation") != str(live["generation"]) or not _by_issuer(comment)
                or ruling["_generation"] not in (None, str(live["generation"]))
                or not re.fullmatch(r"[1-9]\d*/[A-Za-z0-9][A-Za-z0-9.-]*", ruling.get("card", ""))):
            continue
        try:
            grant = json.loads(ruling.get("grant", ""))
        except ValueError:
            continue
        if isinstance(grant, dict) and grant and set(grant) <= set(ONCE_KEYS):
            found.setdefault(ruling["card"], []).append((comment["id"], grant))
    return {card: dict(approval=str(items[0][0]), grant=items[0][1]) for card, items in found.items()
            if len(items) == 1}


def consumed_approvals(state_dir):
    """The single-use RULING ids a receipt in `state_dir` already records: each is spent."""
    if state_dir is None:
        return set()
    spent = set()
    for row in receipts(state_dir):
        spent |= {str(row["approval"])} if row.get("approval") else set()
        spent |= consumed_of(state_dir, row["holder"])
    return spent


def consumed_of(state_dir, holder):
    """Every single-use ruling the holder consumed, from its receipt and from its binding sidecar: a bound
    RECONCILE receipt's bytes are digest-checked and never rewritten, so what an acceptance spends on it lives
    in the sidecar. A sidecar is read as written; an extra spent id only ever refuses more."""
    spent = set()
    for target in (Path(state_dir) / (holder + ".json"), binding_path(Path(state_dir), holder)):
        try:
            data = json.loads(target.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            spent |= {str(item) for item in data.get("consumed", ()) if item}
    return spent


def verify_live_authority(admitted, *, session=None, state_dir=None, snapshot=None, comments=None,
                          identity=None, types=None, keep=()):
    """Check, at use, that `admitted` (an admitted tuple) is still exactly what canonical main assigns,
    that an authenticated issuer approved that envelope, and that nothing stops it. Returns a receipt.

    Refuses (`AuthorityRefused`, stable `code`) when: the verified workload identity is not the assigned
    principal; main cannot be read whole at one commit; the brief or release at that commit no longer names
    this generation, board and envelope digest (rollback, handover to a successor, or a change of rights),
    is paused, not running, without a go, not programmatic or still pending any evidence; the approving
    RULING is absent, edited, not by an issuer account, or does not name this lane, generation and digest;
    or a stop RULING from a collaborator names this lane's epoch. A stop is also kept in the local ledger
    under `state_dir`, so deleting the comment does not lift it. A stop on one plan removes only that plan: it
    is returned in `stopped_plans`, and every effect on a card carries that card's plan to `check_live`.
    `approvals` are the single-use rulings not yet spent by a receipt in `state_dir`, except those in `keep`
    (an attempt that is continuing may still name its own)."""
    types = types if types is not None else load_workspace(ROOT, validate_registrations=False).config.board_type_extensions
    # Resolved at call time, so each reader is one module attribute a test (or a host shim) can replace.
    snapshot, comments, identity = snapshot or _main_snapshot, comments or _board_comments, identity or host_identity
    host = identity()
    if admitted["principal"] is None or host != admitted["principal"]:
        raise AuthorityRefused("identity", f"this host is {host}, not the assigned principal {admitted['principal']}")
    if session is not None and session != admitted["session"]:
        raise AuthorityRefused("identity", f"session {session!r} is not the assigned execution session")
    sha, pages = snapshot(admitted["brief_path"], admitted["release"])
    live = authority_scope(pages[admitted["brief_path"]], admitted["brief_path"])
    for field in ("lane", "board", "release", "principal", "session"):
        if live[field] != admitted[field]:
            raise AuthorityRefused("changed", f"the assignment's {field} is no longer {admitted[field]!r}")
    if live["generation"] != admitted["generation"]:
        raise AuthorityRefused("generation", f"generation {admitted['generation']} is "
                               + ("superseded by" if live["generation"] > admitted["generation"] else "ahead of")
                               + f" the assigned generation {live['generation']}")
    if live["digest"] != admitted["digest"]:
        raise AuthorityRefused("changed", "the lane's rights changed since this pass was admitted")
    if live["holds"]:
        raise AuthorityRefused("hold", "; ".join(live["holds"]))
    release = pages[f"{get_workspace().relative_path('releases').as_posix()}/{live['release']}.md"]
    if re.search(r"^\*\*Paused:\*\*", re.split(r"^## ", release, maxsplit=1, flags=re.M)[0], re.M):
        raise AuthorityRefused("paused", f"Release {live['release']} is paused at {sha[:12]}")

    approval_id = int(live["approval"].rpartition("/")[2])
    board = comments(live["board"])
    approver = next((c for c in board if c.get("id") == approval_id), None)
    if approver is None:
        raise AuthorityRefused("approval", f"approval comment {approval_id} is not on {live['board']}")
    ruling = _ruling(approver, types)
    if (not _by_issuer(approver) or ruling is None
            or ruling.get("authority") != "approve" or ruling.get("lane") != live["lane"]
            or ruling.get("generation") != str(live["generation"]) or ruling["_generation"] not in (None, str(live["generation"]))):
        raise AuthorityRefused("approval", "no unedited RULING by an authenticated issuer approves this lane, "
                                           "generation and envelope digest")
    if gap := approval_gap(ruling, live):
        raise AuthorityRefused("approval", gap)
    seen = []
    for comment in board:
        stop = _ruling(comment, types)
        if not stop or stop.get("authority") != "stop" or stop.get("lane") != live["lane"]:
            continue
        who = comment.get("user") or {}
        if (comment.get("author_association") not in AUTHORITY_STOPPERS
                and str(who.get("login", "")).lower() not in AUTHORITY_ISSUERS):
            continue
        if re.fullmatch(r"\d+", stop.get("epoch", "")):
            seen.append(dict(comment=comment["id"], epoch=int(stop["epoch"]), plan=stop.get("plan"),
                             url=comment.get("html_url")))
    stops = remember_stops(state_dir, live["lane"], seen) if state_dir is not None else seen
    stopped = set()
    for stop in stops:
        if stop["epoch"] < live["generation"]:
            continue  # a stop for an earlier epoch is spent: a superseding generation was approved since
        if stop["plan"] is None:
            raise AuthorityRefused("stop", f"a RULING stops this lane at epoch {stop['epoch']} ({stop.get('url')})")
        stopped.add(stop["plan"])
    return dict(main=sha, generation=live["generation"], digest=live["digest"], principal=host,
                approval=live["approval"], stopped_plans=sorted(stopped),
                approvals=_once_approvals(board, live, types, consumed_approvals(state_dir) - {str(k) for k in keep}),
                actions=list(live["actions"]), routes=live["routes"])


def authorize_action(scope_, action):
    """Whether the assignment permits `action` lane-wide. Acceptance, integration, recovery, retry and an
    uncertain-charge override are never lane-wide: each needs its own single-use, exact-attempt approval."""
    if action not in scope_["actions"]:
        raise ValueError(f"the assignment does not permit {action}; it needs its own single-use approval")


def authorize_card(scope_, ctx, plan, card, *, route=None):
    """Constrain READY to the assignment: the card's plan is the lane's, every repository it names is an
    allowed one and a card naming several is admitted by name, and its route is one the assignment binds.
    Uses the same card readers as a hand-written grant, so nothing is widened."""
    if int(plan) not in scope_["plans"]:
        raise ValueError(f"plan {plan} is outside the lane's dispatcher plans")
    row = dev._dev_task_row(ctx, card)
    require_author_scope(row, plan, card)
    repos = card_repositories(ctx, row)
    if not repos:
        raise ValueError(f"[{plan}] {card} names no one repository the assignment can bound")
    if outside := outside_repos(repos, scope_["repos"]):
        raise ValueError(f"[{plan}] {card} names {outside}, outside the assignment's repositories")
    if len(repos) > 1 and f"{plan}/{card}" not in scope_["exceptions"]:
        raise ValueError(f"[{plan}] {card} spans {len(repos)} repositories and is not admitted by name")
    alias = (route or row.route.strip().upper())
    if alias not in scope_["routes"] or scope_["routes"][alias].get("pending"):
        raise ValueError(f"route {alias} is not bound by the assignment")
    return dict(repos=repos, route=alias)


def check_binding(scope_, alias, *, transport, model, effort):
    """Reject a local model, transport or effort that differs from the approved binding for `alias`."""
    bound = scope_["routes"].get(alias)
    if bound is None or "transport" not in bound or (bound["transport"], bound["model"], bound["effort"]) != (transport, model, effort):
        raise ValueError(f"route {alias} runs {transport}:{model}@{effort}, not the approved binding")


def check_spend(scope_, route_kind, ledger):
    """Refuse a new attempt past the assignment's finite ceiling. Settled, reserved and uncertain charges all
    count, and a ledger that is absent counts as empty only when the file really is, so a different state
    directory cannot silently reset the cap (the caller passes the lane's one named ledger)."""
    ceiling = scope_["spend"].get(f"{route_kind}_ceiling")
    if ceiling is None:
        raise ValueError(f"the assignment states no {route_kind} ceiling, so it grants no {route_kind} spend")
    data = json.loads(Path(ledger).read_text()) if Path(ledger).exists() else {"attempts": {}}
    totals = modal.ledger_totals(data)
    if totals["uncertain"]:
        raise ValueError("uncertain charge on " + ", ".join(totals["uncertain"]) + "; reconcile before spending")
    if totals["settled"] + totals["reserved"] >= ceiling:
        raise ValueError(f"{route_kind} ceiling {ceiling} is spent")
    return ceiling - totals["settled"] - totals["reserved"]


def outside_repos(repos, allowed):
    """The `repos` (as spelled) that `allowed` does not hold. GitHub names are case-insensitive and a resolved
    target is case-folded (`banodoco/steerable-motion`), so owner and repository compare folded, while every
    list keeps the spelling it was written in (`banodoco/Steerable-Motion`)."""
    held = {name.casefold() for name in allowed}
    return sorted(name for name in repos if name.casefold() not in held)


def grant_repositories(grant):
    """Every repository an explicit grant writes: its own and each `also`, as owner/name."""
    named = [grant.get("repo"), *(grant.get("also") or {})]
    return {None if name is None else name if "/" in name else f"banodoco/{name}" for name in named}


def grant_from_scope(scope_, live):
    """The in-memory grant one pass runs on, derived from the approved assignment and carrying no file: the
    dispatcher session, the route bindings the assignment approves, READY-derived card grants confined to its
    repositories, and one explicit grant per card only where an issuer's single-use RULING (which `live`
    already holds only while no receipt has spent it) names it. An explicit grant is held to what READY is:
    every repository it writes is the assignment's, and several are admitted by name. `authority` is the
    admitted tuple every later live check binds."""
    routes = {alias: {key: binding[key] for key in ("transport", "model", "effort")}
              for alias, binding in scope_["routes"].items() if alias in ("X", "S") and "transport" in binding}
    cards, overlays, approvals, oneoffs = {}, {}, {}, {}
    allowed = set(scope_["repos"])
    for key, item in sorted(live["approvals"].items()):
        one = item["grant"]
        if "repo" in one or "also" in one or "paths" in one:
            # A whole grant for one card: it names its own repositories, held to what READY is, and its
            # claims. (Acceptance and its kin are whole grants: they repeat the receipt's own scope.)
            repos = grant_repositories(one) - {None}
            if ("repo" not in one or "claims_left" not in one or outside_repos(repos, allowed)
                    or (len({name.casefold() for name in repos}) > 1 and key not in scope_["exceptions"])):
                continue
            cards[key] = dict(one)
        elif set(one) <= set(OVERLAY_KEYS):
            # `{"retry_after": holder}` and its kin ride on the card's bounded READY grant, so the assignment's
            # repositories, paths and claims still bound it (`ready_grant`).
            overlays[key] = dict(one)
        else:
            continue
        approvals[key], oneoffs[key] = item["approval"], dict(one)
    grant = dict(session=scope_["dispatcher"], activation=" ".join(scope_["activation"]), brief_sha256=scope_["digest"],
                 routes=routes, grant_ready=True, grant_defaults=dict(claims_left=DEFAULT_CLAIMS_LEFT),
                 cards=cards, overlays=overlays, approvals=approvals, oneoffs=oneoffs, allowed_repos=sorted(allowed),
                 allowed_routes=sorted(alias for alias, binding in scope_["routes"].items()
                                       if not binding.get("pending") and (alias not in ("X", "S") or alias in routes)),
                 approved_routes=routes, n_kinds=list(scope_["routes"].get("N", {}).get("kinds", ())),
                 spend_ledger=scope_["spend"].get("ledger"),
                 named_multi=list(scope_["exceptions"]), actions=list(scope_["actions"]),
                 authority=dict(admitted_tuple(scope_), main=live["main"]))
    if scope_["managed_profile"]:
        grant["managed_profile"] = scope_["managed_profile"]
    if scope_.get("safe_retry"):
        grant["safe_retry"] = scope_["safe_retry"]
    if scope_["spend"].get("deepseek_ceiling") is not None:
        grant["deepseek_ceiling"] = scope_["spend"]["deepseek_ceiling"]
    return grant


def pass_grant(args):
    """The pass's grant, read live: the lane's assignment from this checkout, verified against canonical main, the
    board and this host, with single-use approvals no receipt has used. Refuses (`AuthorityRefused`) on any
    failure; there is no file to read, renew or fall back to."""
    assigned = authority_for_lane(args)
    if assigned["holds"]:
        raise AuthorityRefused("hold", "; ".join(assigned["holds"]))
    live = verify_live_authority(admitted_tuple(assigned), state_dir=args.state_dir)
    return grant_from_scope(assigned, live)


def authority_fingerprint(args):
    """The digest of the assignment this checkout's brief carries: a local, network-free identity a re-executed
    or queued pass compares, never a right. Raises `ValueError` for a lane with no valid assignment."""
    return authority_for_lane(args)["digest"]


def permits(permit, action):
    """Whether the pass's assignment permits `action`. A grant that carries no action list (a test's) permits all."""
    return "actions" not in permit or action in permit["actions"]


#: The effects a worker's whole run chains: the guard cannot tell its steps apart, so an assignment either permits
#: the chain or refuses to start workers at all.
WORKER_CHAIN = ("spawn", "push", "pr", "proof")


def require_actions(permit, *actions):
    """Refuse (`AuthorityRefused`, code `action`) unless the assignment permits every one of `actions`."""
    missing = [action for action in actions if not permits(permit, action)]
    if missing:
        raise AuthorityRefused("action", "the lane assignment does not permit " + ", ".join(missing))


#: The live actions each stage of a product acceptance writes with: the forward merge pushes and reruns proof; the
#: acceptance itself pushes the merge and lands its closure by a progress PR.
ACCEPTANCE_ACTIONS = dict(forward=("push", "proof"), accept=("push", "pr"))


def require_acceptance(permit, stage):
    require_actions(permit, *ACCEPTANCE_ACTIONS[stage])


def check_resumed_scope(permit, row):
    """A resumed write lands only on repositories the live assignment still holds: the receipt's own and each
    `also`, and a holder that wrote several stays one the assignment admits by name."""
    if "allowed_repos" not in permit:
        return
    repos = {item["repo"] for item in attempt_rows(row)}
    if outside := outside_repos(repos, permit["allowed_repos"]):
        raise AuthorityRefused("scope", f"the attempt's repositories {outside} are outside the lane assignment")
    if len({name.casefold() for name in repos}) > 1 and f"{row['plan']}/{row['card']}" not in permit.get("named_multi", ()):
        raise AuthorityRefused("scope", f"{row['plan']}/{row['card']} wrote {len(repos)} repositories and the "
                                        "assignment does not admit it by name")


def attempt_started(state_dir, approval):
    """Whether a receipt that recorded the single-use `approval` has gone past its claim: the attempt is then
    continuing, and no longer needs the ruling to stand."""
    return state_dir is not None and any(
        str(approval) in {str(row.get("approval")), *consumed_of(state_dir, row["holder"])}
        and row.get("status") not in ("CLAIMING", "CLAIMED") for row in receipts(state_dir))


def check_live(args, permit, spec=None, *, lane=None, action=None):
    """The one live check, run at admission and immediately before each protected effect (reap, claim and
    ACK, budget reserve, spawn, push and PR, proof dispatch, acceptance and recovery). It re-verifies the
    pass's admitted assignment against canonical main, the board and the host afresh; a refusal here means no
    new effect, never a rollback of one already made. With `spec` it also carries the card's plan: a stop on
    that plan refuses, and a card that was admitted on a single-use approval must still find that very ruling,
    unedited and unambiguous, until its attempt has started. With `action` the assignment must permit it."""
    authority = permit.get("authority") if isinstance(permit, dict) else None
    if not isinstance(authority, dict) or "digest" not in authority:
        raise AuthorityRefused("changed", "this pass holds no admitted lane assignment")
    lane = lane or getattr(spec, "lane", None)
    if lane is not None and lane != authority["lane"]:
        raise AuthorityRefused("changed", f"the pass is admitted for lane {authority['lane']}, not {lane}")
    if action is not None:
        require_actions(permit, action)
    plan, card = getattr(spec, "plan", None), getattr(spec, "card", None)
    key = f"{plan}/{card}"
    admitted = (permit.get("approvals") or {}).get(key)
    state_dir = getattr(args, "state_dir", None)
    receipt = verify_live_authority(authority, state_dir=state_dir, keep=(admitted,) if admitted else ())
    if plan is not None and str(plan) in receipt["stopped_plans"]:
        raise PlanRefused("stop", f"a RULING stops plan {plan} of this lane")
    if admitted and not attempt_started(state_dir, admitted):
        found = receipt["approvals"].get(key)
        if found is None or found["approval"] != str(admitted) or found["grant"] != (permit.get("oneoffs") or {}).get(key):
            raise PlanRefused("approval", f"the single-use approval {admitted} for {key} is withdrawn, "
                                          "edited or ambiguous")
    return receipt


def check_local(args, permit):
    """The network-free half of the check, for a pass that waits for its turn: the checkout's brief must still
    carry the very assignment the pass was admitted on."""
    authority = permit.get("authority") if isinstance(permit, dict) else None
    if not isinstance(authority, dict) or authority_fingerprint(args) != authority.get("digest"):
        raise ValueError("the lane's assignment changed while this pass waited")


def validate_grant(permit, report):
    """The grant must be the one the lane being dispatched yields: its dispatcher session is the lane's and it
    carries an admitted assignment. The refusal names what moved, for the authorized owner."""
    changes = []
    if permit.get("session") != report.get("session"):
        changes.append(f"session {permit.get('session')!r} is not the dispatcher's {report.get('session')!r}")
    authority = permit.get("authority")
    if not isinstance(authority, dict) or not authority.get("digest"):
        changes.append("no admitted lane assignment")
    elif report.get("lane") is not None and authority.get("lane") != report["lane"]:
        changes.append(f"assignment is for lane {authority.get('lane')!r}, not {report['lane']!r}")
    if changes:
        print(f"{report.get('session')}: the grant no longer matches this lane: " + "; ".join(changes),
              file=sys.stderr, flush=True)
        raise ValueError("need the lane's current approved assignment")
    permit_cards(permit)


def permit_cards(permit):
    """The grant's explicit `cards` mapping: only cards a single-use issuer RULING names. In this module
    `permit` is the pass's in-memory grant (`grant_from_scope`), derived from the live assignment each pass;
    no file carries it, and it expires with the pass, never with a clock."""
    cards = permit.get("cards")
    if cards is None and permit.get("grant_ready") is True:
        return {}
    if not isinstance(cards, dict):
        raise ValueError("permit cards must be a mapping")
    return cards


def _authorize_native(state_dir, row):
    """A take can lag the offer by minutes. The offer carries the admitted assignment tuple, never a file: it is
    verified live now, and a successor generation or another host is never adopted from live data. An offer
    bound to a permit file (made before the permit layer was removed) is not adopted either: its delivered work
    stays where it is, in RECONCILE, until a person relaunches it under the lane's assignment."""
    offer = row.get("native_offer")
    if not offer:
        return  # A manual handoff with no published reservation carries nothing a later pass could push.
    if offer.get("launch_permit") is not None and offer.get("launch_authority") is None:
        raise ValueError("this native handoff was bound to a permit file that no longer carries authority: "
                         "keep its worktree and receipt, then relaunch it under the lane assignment")
    binding = offer.get("launch_authority")
    if binding is None:
        raise ValueError("native handoff lacks its admitted lane assignment")
    receipt = verify_live_authority(binding, state_dir=state_dir)
    if "relay" not in receipt["actions"]:
        raise AuthorityRefused("action", "the lane assignment does not permit relay")
    if str(row.get("plan")) in receipt["stopped_plans"]:
        raise PlanRefused("stop", f"a RULING stops plan {row.get('plan')} of this lane")
    if row.get("provider") == PARENT:
        # The binding the offer was made under, not what a profile or a routing file resolves to today.
        bound = {(item["model"], item["effort"]) for item in receipt["routes"].values() if "transport" in item}
        if (row.get("model"), row.get("effort")) not in bound:
            raise AuthorityRefused("route", f"the offer runs {row.get('model')}@{row.get('effort')}, "
                                            "which the lane assignment does not bind")


def clean_forward(clone, spec, base, head, target, guard, *, expected_pr=None):
    """Update only the task ref. Require exactly the original file delta on a newer destination.

    Both deltas are read from the merge base: a path only the destination changed stays as the
    destination has it, one both changed identically is already there, and the merge must add
    exactly what the worker wrote everywhere else. A path both changed differently refuses."""
    branch = f"refs/heads/task/{spec.plan}/{spec.card}"

    def git(*args):
        return command("git", *args, cwd=clone)

    runner._fetch_origin(["git", "-C", str(clone)], time.monotonic() + 120)
    if git("merge-base", base, target) != base or git("merge-base", target, head) != base:
        raise ValueError("destination was rewritten or has unexpected shared history")
    try:
        tree = git("merge-tree", "--write-tree", target, head)
    except subprocess.CalledProcessError:
        raise ValueError("merge conflict, inspect both branches before resolving") from None

    diff = ("diff", "--raw", "--no-abbrev", "--no-renames", "-z")

    def delta(*revisions):
        """{path: (old mode, new mode, old sha, new sha, status)} of one raw diff between two trees."""
        found, fields = {}, None
        for token in git(*diff, *revisions).split("\0"):
            if token.startswith(":"):
                fields = token.split()[1:]
            elif fields:
                found[token], fields = tuple(fields), None
        return found

    worker, landed, merged = delta(base, head), delta(base, target), delta(target, tree)
    shared, altered = [], sorted(set(merged) - set(worker))
    for path, change in worker.items():
        if path not in landed:  # Only the worker changed it: the merge must add exactly that change.
            if merged.get(path) != change:
                altered.append(path)
        elif landed[path][1:] == change[1:]:  # Both wrote the same content: the destination has it already.
            if path in merged:
                altered.append(path)
        else:
            shared.append(path)
    if not worker or altered:
        raise ValueError("integration changes the worker delta, inspect shared paths: " + ", ".join(altered))
    if shared:
        raise ValueError("both sides changed " + ", ".join(sorted(shared))
                         + ", inspect the shared paths before integrating")
    message = f"Integrate {spec.plan}/{spec.card} on {target[:12]}"
    if runner.automatic_focus(spec.repo, branch.removeprefix("refs/heads/")):
        expected = runner.extract_proof_selectors("", spec.proof, spec.repo)
        head_msg = git("show", "-s", "--format=%B", head)
        selectors = runner.extract_proof_selectors(head_msg, "", spec.repo)
        if not selectors or (expected and not runner.proof_selectors_match(
                selectors, expected, repo=spec.repo, scope=spec.scope)):
            raise runner.ProofError("missing focused selectors or Proof trailer differs from the card")
        runner.check_push_trailer(head_msg, selectors, repo=spec.repo)
        message += f"\n\nProof: {selectors}"
    merge = git("commit-tree", tree, "-p", target, "-p", head, "-m", message)
    refresh = None
    if runner.records_proof_route(spec.repo):
        pr = runner.find_records_pr(spec.repo, branch.removeprefix("refs/heads/"), head, time.monotonic() + 30)
        if expected_pr is not None and (not pr or pr["number"] != expected_pr):
            raise ValueError("records PR changed before integration")
        if pr:
            if pr.get("draft") is not True:
                raise ValueError("records PR is no longer a draft")
            # GitHub can retain the original PR base. Check the actual destination independently below.
            refresh = runner.RecordsRefresh(pr["number"], head, pr["base"]["sha"])
    if remote_base(clone, spec, head) != target:
        raise ValueError("destination advanced again before integration")
    guard()
    # Compare-and-swap only. The previous tip is always the second parent.
    git("push", f"--force-with-lease={branch}:{head}", "origin", f"{merge}:{branch}")
    return merge, refresh


def prove_current(job, clone, base, head, prove, *, authorize):
    """One clean refresh per worker, within its original proof deadline."""
    def guard():
        check_holder(job)
        authorize()

    original = head
    refresh = None
    result = {}
    try:
        while True:
            target = remote_base(clone, job.spec, head)
            if target != base:
                if head != original:
                    raise ValueError("destination advanced twice, coordinate the next landing")
                head, refresh = clean_forward(clone, job.spec, base, head, target, guard,
                                              expected_pr=result.get("records_pr"))
                base = target
            result = prove(base, head, refresh=refresh)
            if (result["status"] != "READY-PROOF"
                    and "records PR changed during proof" not in result.get("reason", "")):
                break
            if remote_base(clone, job.spec, head) == base:
                break
        return dict(result, worker_sha=original)
    except Exception as exc:
        return dict(result, status="RECONCILE", reason=reason(exc), worker_sha=original,
                    base_sha=base, head_sha=head)


PROOF_STATES = {"DISPATCHING", "PROOF_PENDING", "PUBLISHING"}
PR_TO_OPEN = "pr-to-open"  # A pack-PR venue whose draft GitHub refused to create: it waits for the Lead's.
PROOF_WINDOW = timedelta(minutes=210)  # 180-minute hosted job plus queue time.


def proof_authorities(permit, spec, grant=None, *, brief=None):
    """The digests a receipt's stored `authority` may carry for this grant, spec and card grant.

    `[0]` binds the assignment digest **as of the receipt**: the digest recorded on the receipt (`brief`) when
    it carries one, else the pass's own. That digest follows rights, never prose, so a receipt in flight
    survives every edit of the brief that leaves the assignment unchanged, and dies with a change of rights.
    Session, activation, the card's grant, spec and the route or managed binding are always bound. `[1]` is
    the digest-free form, for a receipt that records no digest. A receipt minted under a permit file matches
    neither: it is refused by name (`legacy_receipt`), never adopted and never discarded."""
    # `grant` is the card's own: its explicit single-use grant, or the one a `grant_ready` assignment derives.
    if grant is None:
        grant = permit_cards(permit)[f"{spec.plan}/{spec.card}"]
    tail = []
    if "managed_profile" in permit:
        tail.extend(["managed_profile", permit["managed_profile"]])
    binding = route_binding(permit, spec.route)
    if binding is not None:
        tail.extend(["routes", binding])
    elif spec.route in ("X", "S"):
        tail.extend([permit["astra"], permit.get("astra_transport", "cli")])

    def digest(identity):
        return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()

    session, activation = permit["session"], permit["activation"]
    minted = permit.get("brief_sha256") if brief is None else brief
    bound = digest([session, minted, activation, grant, vars(spec), *tail])
    unfolded = digest([session, activation, grant, vars(spec), *tail])
    return bound, unfolded


#: A receipt or offer minted under a permit file binds an authority no assignment can reproduce. It is never
#: adopted and never discarded: it stays in RECONCILE with its worktree, head and proof until a person
#: reconciles its head or relaunches the card under the lane's assignment.
LEGACY_RECEIPT = ("; a receipt minted under a permit file is never adopted: keep it, reconcile its head by hand "
                  "or relaunch the card under the lane assignment")


def proof_authority(permit, spec, grant=None):
    """This grant, spec and card grant's proof authority, binding the assignment's own digest."""
    return proof_authorities(permit, spec, grant)[0]


def proof_authority_matches(stored, permit, spec, grant=None, *, brief=None):
    """Whether a receipt's stored `authority` was minted for this grant, spec and card grant — under the
    assignment digest the receipt itself records (`brief`) when it carries one, else the pass's."""
    return stored in proof_authorities(permit, spec, grant, brief=brief)


def check_managed_receipt(permit, spec, row):
    """Keep the original author binding through proof recovery and acceptance."""
    if "managed_profile" not in permit and "managed_profile" not in row:
        return
    if row.get("managed_profile") != MANAGED_PROFILE or permit.get("managed_profile") != MANAGED_PROFILE:
        raise ValueError("managed profile changed since the original attempt")
    binding = route_binding(permit, spec.route)
    provider = DEEPSEEK_FLASH_PROVIDER if spec.route == "N" else PARENT
    effort = None if spec.route == "N" else binding["effort"]
    if (row.get("provider"), row.get("model"), row.get("effort"), row.get("transport")) != (
            provider, binding["model"], effort, binding["transport"]):
        raise ValueError("managed route changed since the original attempt")


def proof_step(job, folder, clone, row, authorize, *, initial=False, defer=False, store=None, others=(), push=None):
    """Run at most one poll per dispatched head, under the holder lock.

    `others` are the other repositories of a holder that wrote several, each a dict with its `job`,
    `clone`, `row` and `store`: each is polled once here, and nothing is published until every
    proof is green or one failed. `defer` polls one repository without publishing, for a worker
    whose holder publishes later; `store` then persists its row inside the holder's receipt.

    `push()` runs before a forward merge of the pushed task branch onto a moved destination, the one push a
    resumed proof can make; it refuses (`AuthorityRefused`, code `action`) when the live assignment no longer
    permits `push`. Polling a proof whose base has not moved never pushes, so it never asks."""
    spec, branch = job.spec, row["branch"]
    target = folder / (job.holder + ".json")
    recovering_post = row["status"] == "PUBLISHING" and not defer

    def persist(status, **changes):
        candidate = dict(row, **changes, status=status, updated=datetime.now(timezone.utc).isoformat())
        if store is None:
            save(target, candidate)
        else:
            store(candidate)
        row.update(candidate)
        return row

    def reconcile(message):
        return persist("RECONCILE", reason=message, escalate_to=spec.orchestrator,
                       action="Check the original dispatch, board, holder and remote heads before retrying.")

    def guard():
        comment = check_holder(job, proof=row)
        authorize()
        return comment

    def destination():
        return remote_base(clone, spec, row["head_sha"])

    def check_deadline():
        if datetime.now(timezone.utc) >= datetime.fromisoformat(row["proof_deadline"]):
            raise ValueError("hosted proof overdue, inspect "
                             f"{row.get('run_url') or row.get('pr_to_open') or row['workflow']}")

    try:
        if row["status"] == "DISPATCHING":
            return reconcile("dispatch outcome unknown, locate the original run before retrying")
        if recovering_post:
            comment = guard()  # Read back the exact message. Never replay a possibly delivered post.
            if not comment or destination() != row["base_sha"]:
                raise ValueError("publication or destination changed, inspect the board")
            return persist(row["publication"], comment=comment)

        # One holder, several repositories (`others`): another repository's failed proof is the
        # card's before this repository's own proof is polled.
        failure, result = "", None
        for other in others:
            state = other["row"] if other["row"]["status"] == "BLOCKED" else proof_step(
                other["job"], folder, other["clone"], other["row"], authorize, defer=True, store=other["store"],
                push=push)
            if state["status"] == "RECONCILE":
                return reconcile(f"{other['job'].spec.repo}: {state.get('reason', state['status'])}")
            if state["status"] == "BLOCKED":
                failure = state.get("reason", "proof failed")
                result = runner.focus_result(other["job"].spec, job.holder, state["branch"], state["base_sha"],
                                             state["head_sha"], state["selectors"], state["run_id"], failure)
                break

        # A pushed author tip can be refreshed before its first dispatch.
        # Once dispatched, finish checking that exact run before any clean merge.
        dispatch = initial
        green = False
        # A proof that is already green (`defer`, or while other repositories' proofs still run) is
        # neither polled again nor held to its deadline; only its destination is still followed.
        settled = bool(defer or others) and row.get("proof_state") == "success"
        # A pack-PR venue has no dispatched workflow: it proves on its draft PR's own checks.
        venue = row.get("proof_venue") == PACK_PR_VENUE
        while result is None:
            if not settled:
                check_deadline()
            guard()
            base, head = row["base_sha"], row["head_sha"]
            tip = destination()
            if tip != base and (dispatch or green or settled):
                if not job.integrate:
                    raise ValueError("base advanced during proof, integrate and retest")
                if head != row["worker_sha"]:
                    raise ValueError("destination advanced twice, coordinate the next landing")
                def forward():
                    if push is not None:
                        push()
                    return guard()

                head, _ = clean_forward(clone, spec, base, head, tip, forward)
                if row.get("run_id"):
                    row["worker_run"] = row["run_id"]
                row.update(base_sha=tip, head_sha=head, run_id=None, run_url=None)
                dispatch = True
                green = False
                settled = False
                continue
            if settled:
                break
            if dispatch and runner.automatic_focus(spec.repo, branch):
                # The push has already requested proof. Save the exact lookup before
                # reading Actions, including when a legacy receipt advances to a merge.
                row.pop("worktree", None)
                persist("PROOF_PENDING", attempt=uuid.uuid4().hex, proof_event="push",
                        proof_state="listing", run_id=None, run_url=None)
                dispatch = False
            if row.get("proof_state") == "listing":
                try:
                    run_id = runner.push_focus(spec.repo, branch, head, row["selectors"],
                                               time.monotonic() + 30, wait=False)
                except (runner.ProofUnavailable, OSError):
                    return row
                if run_id is None:
                    return row
                persist("PROOF_PENDING", proof_state="active", run_id=run_id,
                        run_url=f"https://github.com/{spec.repo}/actions/runs/{run_id}")
            elif venue and (dispatch or not row.get("pack_pr")):
                # The dispatcher opens the draft PR once and reads it back, so an interrupted
                # or repeated pass creates nothing twice. It never merges the PR. A receipt that
                # waits for a PR GitHub refused to create (`pr_to_open`) looks again each pass: the
                # Lead's PR is found, or the dispatcher's own is opened once the host can.
                def waiting(exc):
                    # Nothing was created and nothing was dispatched. The push waits for the PR the
                    # Lead opens; the receipt stays proof pending and names it: a draft at the pushed
                    # head, the only PR a later pass proves on.
                    row.pop("worktree", None)
                    return persist("PROOF_PENDING", proof_state=PR_TO_OPEN,
                                   pr_to_open=pr_to_open(spec.repo, branch, exc.base or default_branch(clone), exc,
                                                         draft_at=head))

                try:
                    with dispatch_guard.checking(authorize):
                        pr = runner.open_pack_pr(spec, branch, head, time.monotonic() + 30)
                except runner.PrRefused as exc:
                    return waiting(exc)
                except Exception as exc:
                    return reconcile("pack PR outcome unknown: " + reason(exc))
                row.pop("worktree", None)
                row.pop("pr_to_open", None)
                persist("PROOF_PENDING", proof_state="active", pack_pr=pr["number"], run_url=pr["html_url"])
                dispatch = False
            elif dispatch:
                persist("DISPATCHING", attempt=uuid.uuid4().hex, proof_event="workflow_dispatch")
                pushed = False
                authorize()
                try:
                    run_id = runner.dispatch_focus(spec.repo, branch, row["selectors"], time.monotonic() + 30)
                except runner.ProofRefused as refused:
                    # A `task/**` push already requests focused-proof.yml on the repositories that
                    # dispatch automatically, so a host that cannot POST a manual dispatch at all
                    # (`GH_TOKEN` unset: `gh` exit 4) still has the proof this card waits on. Wait on
                    # the run that push queued; reconcile only when the pushed head has none (#6492).
                    try:
                        run_id = runner.push_focus(spec.repo, branch, head, row["selectors"],
                                                   time.monotonic() + 30, wait=False)
                    except (runner.ProofError, OSError):
                        run_id = None
                    if run_id is None:
                        return reconcile("dispatch outcome unknown: " + reason(refused))
                    pushed = True
                except Exception as exc:
                    return reconcile("dispatch outcome unknown: " + reason(exc))
                row.pop("worktree", None)
                persist("PROOF_PENDING", run_id=run_id, run_url=f"https://github.com/{spec.repo}/actions/runs/{run_id}",
                        **({"proof_event": "push", "proof_state": "active"} if pushed else {}))
                dispatch = False

            failure = ""
            try:
                pending = (runner.pack_pr_green(spec.repo, row["pack_pr"], head, time.monotonic() + 30) if venue
                           else runner.focus_green(spec.repo, branch, head, row["selectors"], row["run_id"],
                                                   time.monotonic() + 30, row["workflow"],
                                                   run_attempt=row["run_attempt"],
                                                   event=row.get("proof_event", "workflow_dispatch")))
                if not pending:
                    return persist("PROOF_PENDING", proof_state="active")
            except runner.ProofFailed as exc:
                failure = reason(exc)
            except (runner.ProofUnavailable, KeyError, TypeError, AttributeError, OSError):
                return persist("PROOF_PENDING", proof_state="unavailable")
            if destination() == base:
                break
            if failure:
                row["proof_state"] = "failure"
                return reconcile(f"{failure} on the original tip, destination moved")
            green = True

        if result is None:
            result = (runner.pack_pr_result(spec, job.holder, branch, base, head, row["selectors"],
                                            row["run_url"], failure)
                      if venue else runner.focus_result(spec, job.holder, branch, base, head, row["selectors"],
                                                       row["run_id"], failure))
        if defer:
            # The holder publishes once for every repository it wrote: a green proof only waits
            # here; a failed one is published for the card by the holder's own poll.
            if failure:
                row.update(reason=failure, escalate_to=spec.orchestrator,
                           action="Inspect the failed run before retrying.")
                return persist("BLOCKED", proof_state="failure")
            return persist("PROOF_PENDING", proof_state="success")
        if others and not failure and not all(o["row"].get("proof_state") == "success" for o in others):
            # Another repository's proof is still running: nothing is published until each is green.
            return persist("PROOF_PENDING", proof_state="success")
        if others and not failure:
            result = holder_result(job, row, others)
        elif not failure:
            result = runner.note_scope(result, spec.repo, row.get("scope_review"))

        def before_post(_):
            if not settled:  # A settled green proof (above) is not held to its deadline here either.
                check_deadline()
            for other in others:
                if remote_base(other["clone"], other["job"].spec, other["row"]["head_sha"]) != other["row"]["base_sha"]:
                    raise ValueError(f"destination changed before publication: {other['job'].spec.repo}")
            if destination() != row["base_sha"]:
                raise ValueError("destination changed before publication")
            guard()
            persist("PUBLISHING", publication=result["status"], post=result["post"],
                    proof_state="failure" if failure else "success")

        with dispatch_guard.checking(authorize):
            sent = runner.publish_result(spec, result, False, before_post)
        if sent["status"] == "RECONCILE":
            return reconcile(sent["reason"])
        if not sent.get("comment"):
            return row  # PUBLISHING. A timeout or missing URL is not permission to resend.
        if failure:
            row.update(reason=failure, escalate_to=spec.orchestrator, action="Inspect the failed run before retrying.")
        return persist(sent["status"], comment=sent["comment"])
    except Exception as exc:
        if isinstance(exc, AuthorityRefused) and exc.code == "action":
            if defer:
                raise  # a child's refusal belongs to its holder, which must not count the unchanged row as green
            return row  # The assignment withholds this write: nothing was written, so the receipt is whole.
        if row["status"] == "PUBLISHING" and not recovering_post:
            raise  # Leave the durable publication intent for the next pass.
        return reconcile(reason(exc))


def holder_result(job, row, others):
    """The READY-PROOF of a holder that wrote several repositories: a bullet per repository, each
    with its exact head, selectors and run, which `task accept` reads with --also-ready-proof."""
    lines = []
    for subject in (row, *(other["row"] for other in others)):
        url = f"https://github.com/{subject['repo']}/actions/runs/{subject['run_id']}" if subject.get("run_id") else None
        lines.append(f"- {subject['repo']} {subject['branch']} {subject['head_sha']} {subject['selectors']} ({url})")
    body = f"READY-PROOF {job.spec.card}\n" + "\n".join(lines) + f"\n\nclaims left: {job.spec.claims_left}\n"
    result = dict(status="READY-PROOF", post=runner.format_board_post(job.spec, job.holder, "READY-PROOF", body))
    for subject in (row, *(other["row"] for other in others)):
        result = runner.note_scope(result, subject["repo"], subject.get("scope_review"))
    return result


def run_one(job, state_dir, base_dir, *, muse_cli_login=False, authorize=lambda: None):
    """A reservation survives a crash. Never turn a lost reply into another writer.

    A holder whose card spans several repositories (`job.also`) runs them one after another: the
    next worker starts only while the attempt still awaits proof, and one receipt holds every
    repository's row."""
    result = run_child(job, state_dir, base_dir, muse_cli_login=muse_cli_login, authorize=authorize)
    for child in job.also:
        if result.get("status") != "PROOF_PENDING":
            break
        result = run_child(child, state_dir, base_dir, muse_cli_login=muse_cli_login, authorize=authorize,
                           holder=job, prior_work=prior_work(job, child, state_dir, base_dir))
    # The breaker judges the whole card: one finished attempt, whichever repository ended it.
    dispatch_breaker.observe(state_dir, f"{job.spec.plan}/{job.spec.card}", f"{job.provider}/{job.model}",
                             result.get("status"), result.get("reason"), error_class=result.get("error_class"))
    return result


def prior_work(job, child, state_dir, base_dir):
    """What the same holder already wrote of this card, for its next repository's worker."""
    lines = []
    for row in attempt_rows(holder_row(state_dir, job)):
        if not row.get("head_sha") or row["repo"] == child.spec.repo:
            continue
        try:
            subjects = command("git", "log", "--format=%s", f"{row['worker_base']}..{row['head_sha']}",
                               cwd=base_dir / row["repo"].split("/")[1]).splitlines()
        except (subprocess.SubprocessError, OSError):
            subjects = []
        lines.append(f"- {row['repo']} {row['branch']} at {row['head_sha']}"
                     + (": " + "; ".join(subjects) if subjects else ""))
    if not lines:
        return ""
    return (f"The same holder, {job.holder}, already wrote the other repositories of this card:\n"
            + "\n".join(lines) + "\nKeep this repository consistent with them and change nothing there.\n")


def run_child(job, state_dir, base_dir, *, muse_cli_login, authorize, holder=None, prior_work=""):
    """One worker in one repository. `holder` is the receipt's holder when `job` is one of its
    other repositories (`Job.also`): then the holder's own start acknowledgement stands, and this
    repository's row is kept under the receipt's `also`."""
    spec = job.spec
    clone = base_dir / spec.repo.split("/")[1]
    holder = holder or job
    child = None if holder is job else job
    store = None if holder is job else child_store(state_dir, holder, spec.repo)

    tip = job.retry_tip or None
    reservation_id = ""
    spend = {}  # The ledger attempt this run reserved, named before anything runs under it.

    def guard_worker():
        check_attempt(state_dir, holder, require_active=True, require_receipt=True)
        with dev._dev_reads_once():
            found = check_holder(job)
            if found and holder.generation:
                check_attempt_board(state_dir, holder, *found)

    def start(sha):
        nonlocal reservation_id
        if holder.generation:
            guard_worker()
        if job.expected_base and (sha != (job.retry_tip or job.expected_base)
                                  or remote_base(clone, spec, tip) != job.expected_base):
            raise ValueError("base changed or a previous task branch exists")
        if job.provider == "muse" and job.expected_base:
            free_window(job.timeout_seconds)
        if holder is job:
            # A same-holder recovery continues under the open reservation whose first start already
            # acknowledged `fork_base` under the same marker; re-acknowledging `retry_tip` collides
            # with `_dev_comment`'s marker-content guard and disagrees with `state["base"]`.
            # The ACK names the reservation it answers. Check the original attempt and reservation
            # generation again at the post itself, not only at the guard above, and once more after
            # it: a holder name released and reclaimed in between is a different reservation.
            def bound():
                authorize()
                if holder.generation:
                    guard_worker()

            with dispatch_guard.checking(bound):
                reservation_id = acknowledge(job, job.fork_base if (job.recovery and job.fork_base) else sha)
            if holder.generation:
                guard_worker()
        # This is per repository, including `also` workers with no ACK of their own.
        # The first ACK itself can take long enough for the grant to be withdrawn.
        dispatch_guard.check()
        # The spend ledger this attempt reserves: a runner that dies leaves its reservation open there.
        ledger = {"ledger": job.modal_binding["ledger"], "ledger_attempt": spend.get("attempt")} \
            if job.modal_binding else {}
        record(state_dir, holder, "RUNNING", child=child, base_sha=sha, **ledger)
    def guard_push():
        guard_worker()
        if job.expected_base and remote_base(clone, spec, tip) != job.expected_base and not job.integrate:
            raise ValueError("base changed before push")
        if job.native and child is None and not job.also and not tip:
            original = holder_row(state_dir, holder)
            if original.get("native_offer"):
                directory = native_results.directory(state_dir, original)
                if (directory / "consumed.json").is_file():
                    native_results.write(directory / "push.json", dict(
                        head=command("git", "rev-parse", "HEAD", cwd=original["worktree"]),
                        base=original["base_sha"], branch=f"task/{spec.plan}/{spec.card}"))
        dispatch_guard.check()

    def handoff(base, head, selectors, worktree, review=None):
        if holder.generation:
            guard_worker()
        # A retry's worker starts on the preserved tip (the acknowledged base). Proof and any clean
        # refresh compare the destination with the point where that branch joins it.
        retry = dict(retry_tip=job.retry_tip, fork_base=job.fork_base) if job.retry_tip else {}
        # The board holds one acknowledged base per holder: its first repository's (for a
        # same-holder recovery from a pushed tip, that is still `fork_base`). Every repository's
        # proof is checked against it.
        if holder is job:
            ack_base = job.fork_base if (job.recovery and job.fork_base) else base
        else:
            first_row = holder_row(state_dir, holder)
            ack_base = first_row.get("ack_base") or first_row["worker_base"]
        venue = {"proof_venue": job.proof_venue} if job.proof_venue else {}
        with (state_dir / (holder.holder + ".proof.lock")).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            row = record(state_dir, holder, "RUNNING", child=child, worker_base=base, worker_sha=head,
                         base_sha=job.fork_base or base, **retry, ack_base=ack_base,
                         head_sha=head, branch=f"task/{spec.plan}/{spec.card}", selectors=selectors,
                         scope_review=review,
                         workflow="" if job.proof_venue else f".github/workflows/{runner.DEFAULT_PROOF_WORKFLOW}",
                         run_attempt=1, proof_deadline=(datetime.now(timezone.utc) + PROOF_WINDOW).isoformat(),
                         authority=job.authority, worktree=str(worktree), **venue)
            # A holder writing several repositories publishes once, after every proof (`resume_proof`).
            return proof_step(job, state_dir, clone, row, authorize_worker, initial=True,
                              defer=holder is not job or bool(job.also), store=store)

    def guard_post(result):
        guard_worker()
        if (job.expected_base and result["status"] == "READY-PROOF"
                and remote_base(clone, spec, result["head_sha"]) != (result["base_sha"] if job.integrate else job.expected_base)):
            raise ValueError("base advanced during proof, integrate and retest")
        dispatch_guard.check()

    try:
        options = {}
        def authorize_worker():
            if holder.generation:
                guard_worker()
            authorize()

        if job.integrate:
            options["integrate"] = lambda base, *a: prove_current(job, clone, job.fork_base or base, *a,
                                                                  authorize=authorize_worker)
        if job.native:
            budget = job.timeout_seconds if job.timeout_seconds is not None else 2700

            def native_work(*args):
                if holder.generation:
                    guard_worker()
                message = native_reply(holder, state_dir, *args, child=child, worker_budget=budget,
                                       reservation=reservation_id)
                if holder.generation:
                    guard_worker()  # The worker may commit immediately after this callback.
                return message

            options["native_handoff"] = native_work
        if job.managed_profile:
            options["managed_profile"] = job.managed_profile
        if job.codex_config:
            options["codex_binding"] = dict(config=job.codex_config, key_env=job.key_env)
        if job.modal_binding:
            options["modal_binding"] = dict(job.modal_binding)
            options["on_reserve"] = lambda attempt: spend.update(attempt=attempt)
        if job.retry_tip:
            options["task_tip"] = job.retry_tip
            options["review_base"] = job.fork_base
        if job.timeout_seconds:
            options["timeout_seconds"] = job.timeout_seconds
        if prior_work:
            options["prior_work"] = prior_work
        # The worker process itself starts only after the attempt's own reservation generation is
        # checked again, past the start acknowledgement and every step between it and the exec.
        with dispatch_guard.checking(authorize), \
                dispatch_guard.spawning(guard_worker if holder.generation else None):
            dispatch_guard.check()  # Authority first: a withdrawn grant is the reason, not a custody symptom.
            guard_worker()
            result = runner.run_card(
                root=ROOT, plan=spec.plan, card=spec.card, holder=job.holder, spec=spec,
                provider=job.provider, model=job.model, effort=job.effort, allowed_paths=job.forecast,
                muse_cli_login=muse_cli_login, on_start=start, create_records_pr=True,
                before_push=guard_push, before_post=guard_post, focused_handoff=handoff,
                base_dir=base_dir, worktree_dir=state_dir / "worktrees", cache_dir=state_dir / "cache", **options)
        if "authority" in result:
            # The handoff already persisted this receipt under the holder lock.
            return result if holder is job else holder_row(state_dir, holder)
        status = "RECONCILE" if result.get("post_failed") else result["status"]
        fields = {k: result[k] for k in ("head_sha", "worker_sha", "base_sha", "selectors", "reason", "worktree",
                                         "run_id", "run_url", "proof_event", "records_pr", "run_ids",
                                         "post_failed", "comment", "scope_review", "error_class") if k in result}
    except Exception as exc:
        top = holder_row(state_dir, holder)
        prior = top if child is None else top.get("also", {}).get(spec.repo, {})
        if prior.get("status") in PROOF_STATES:
            raise
        status = "RECONCILE"
        fields = dict(reason=reason(exc),
                      action="Check the reservation, worker, retained workspace and remote head before release.")

    row = record(state_dir, holder, status, child=child, **fields)
    if child is None:
        return row
    # A refused later start is not a crash in the first repository's proof.
    # Preserve its run and head, and stop the whole card from being published.
    top = holder_row(state_dir, holder)
    top.update(status=status, reason=f"{spec.repo}: {row.get('reason', status)}", updated=row["updated"],
               escalate_to=row["escalate_to"], action=row["action"])
    save(receipt_path(state_dir, holder), top)
    return top


def scope(args):
    if args.plan is not None:
        found = dispatch_brief(context(args.plan))
        if not found:
            raise ValueError("this plan has no lane dispatcher")
        path = Path(found[0])
    else:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.lane):
            raise ValueError("expected one lane name")
        releases = ROOT / get_workspace().relative_path("releases")
        matches = list(releases.glob(f"*/briefs/{args.lane}.md"))
        if len(matches) != 1:
            raise ValueError("expected one lane brief")
        path = matches[0].relative_to(ROOT)
    text = (ROOT / path).read_text(encoding="utf-8")
    brief = lane_brief(text, path.as_posix())
    if brief["errors"]:
        raise ValueError(", ".join(brief["errors"]))
    # The release owning this brief controls admission. A later continuing
    # release can be paused while work in the original release continues.
    master = path.parent.parent.with_suffix(".md")
    header = re.split(r"^## ", (ROOT / master).read_text(encoding="utf-8"), maxsplit=1, flags=re.M)[0]
    if re.search(r"^\*\*Paused:\*\*", header, re.M):
        brief["release_hold"] = f"Release {master.stem} paused. Check {master} before resuming."
    return path, text, brief


def dispatch_mode(text, dispatcher):
    roles = section(text, "Roles", missing="none") or ""
    settings = re.findall(r"(?m)^[-*] \*\*Programmatic dispatch:\*\*[ \t]*(.*)$", roles)
    if settings and (settings not in (["on"], ["off"]) or not dispatcher):
        raise ValueError("ambiguous programmatic dispatch setting or missing named dispatcher")
    if not dispatcher:
        return "plan managers"
    return "programmatic" if settings == ["on"] else "chat dispatcher"


def inspect_scope(args):
    """Local orientation only. A brief describes configuration, never a live process."""
    path, text, brief = scope(args)
    dispatcher = lane_dispatcher(text)
    mode = dispatch_mode(text, dispatcher)
    plans = sorted(dispatcher["plans"]) if dispatcher else []
    lane = brief["lane"]
    keys = {f"lane-{lane}", *(f"plan-{n}" for n in plans)}
    passes = [p for p in pass_records(args.state_dir / "passes") if p["scope"] in keys]
    latest = max(passes, key=lambda p: p["finished"], default={})
    held = [r["holder"] for r in receipts(args.state_dir) if r["lane"] == lane and r["status"] in ACTIVE]
    if brief.get("release_hold"):
        action = brief["release_hold"] + " Standby. Do not start workers or timers."
    elif brief["state"] != "running" or not brief["go"] or brief["go"].startswith("Pending"):
        action = "Standby. Do not start workers or timers."
    elif args.plan and dispatcher and args.plan not in plans:
        action = "Outside the dispatcher's plans. Check the plan assignment."
    elif mode == "programmatic":
        action = "Verify activation and scheduler on the worker host. Reconcile receipts and boards before admission."
    elif mode == "chat dispatcher":
        action = "Use the chat check-in. Keep programmatic dispatch off."
    else:
        action = "Follow the manager assignments in the brief."
    session = dispatcher["session"] if dispatcher else None
    return dict(lane=lane, mode=mode, state=brief["state"], go=brief["go"], next_action=action,
                brief=path.as_posix(), dispatcher=session, dispatcher_plans=plans,
                # Legacy keys with the same values, kept until external readers move.
                deployer=session, deployer_plans=plans,
                selected_plan=args.plan, state_dir=str(args.state_dir),
                admission_queue=[row for row in admission_queue(args.state_dir) if row["scope"] in keys],
                last_local_pass={k: latest[k] for k in ("scope", "finished", "exit") if k in latest} or None,
                unresolved_local_holders=held, scheduler="not verified by local inspection",
                waiting_native=waiting_native([r for r in receipts(args.state_dir) if r["lane"] == lane]))


def preview_handoffs(candidates, routes, local, *, managed=False):
    """Explain only the final shortlist. A START line alone cannot identify the route."""
    prior = {(r["plan"], r["card"]) for r in local}
    for plan, card, admission in candidates:
        route = routes[plan, card]
        if (plan, card) in prior:
            action = ("Reconcile the existing attempt with the parent using --status and the board before any retry. "
                      "A permitted retry names the released holder in the grant's retry_after.")
        elif managed:
            action = (f"Preflight modal-v1 for {modal.MANAGED_DEEPSEEK_MODEL} via Modal."
                      if route == "N" else "Preflight modal-v1 with the supervising --native-parent pass.")
        elif route == "N" and admission == "EMBER":
            action = ("Ordinary Ember programmatic dispatcher verifies the lane assignment live before --preflight. "
                      "After the Muse free window ends, new N starts use the DeepSeek Flash route.")
        elif route in ("X", "S") and admission == "START":
            action = ("Astra programmatic dispatcher verifies the lane assignment live before --preflight. "
                      "Native Astra requires the supervising parent to include --native-astra MODEL. "
                      "A native routes binding becomes a waiting handoff in the parent's --native-parent pass.")
        else:
            action = "Dispatcher must reconcile the route and provider before dispatch."
        yield dict(task=f"{plan}/{card}", route=route, next_action=action)


def _dispatch_scope(args):
    path, text, brief = scope(args)
    dispatcher = lane_dispatcher(text)
    result = dict(lane=brief["lane"], mode=dispatch_mode(text, dispatcher), state=brief["state"], lines=[], candidates=[],
                  holds=[], skipped=[], attention=[], brief_sha256=lane_operative_sha256(text),
                  brief_path=path.as_posix())
    if brief.get("release_hold"):
        result["holds"].append(brief["release_hold"])
    elif brief["state"] != "running" or not brief["go"] or brief["go"].startswith("Pending"):
        result["holds"].append("lane has no current go")
    elif not dispatcher or (args.plan and args.plan not in dispatcher["plans"]):
        raise ValueError("scope is outside the named dispatcher's plans")
    return path, text, dispatcher, result


def queue(args, permit=None, *, snapshot=None):
    path, text, dispatcher, result = _dispatch_scope(args)
    if permit is None:
        result = dict(preview=dict(workers_started=0, permit="not checked", handoffs=[]), **result)
    if result["holds"]:
        return result
    roles = section(text, "Roles", missing="none") or ""
    profiles = re.findall(r"(?m)^[-*] \*\*Managed profile:\*\*[ \t]*(.*)$", roles)
    if profiles and profiles != [MANAGED_PROFILE]:
        raise ValueError("unknown or duplicate managed profile in lane Roles")
    if profiles and permit is not None and permit.get("managed_profile") != MANAGED_PROFILE:
        raise ValueError("this lane requires a modal-v1 permit")
    if permit is not None:
        check_routes(permit)
        check_grant_ready(permit)
    managed = bool(profiles or permit and "managed_profile" in permit)
    if managed:
        result.update(managed_profile=MANAGED_PROFILE,
                      review=managed_review())
    cards = permit_cards(permit) if permit is not None else {}
    first = permit.get("first") if permit else None
    if first is not None and (not isinstance(first, str) or first not in cards
            or first.partition("/")[0] not in {str(n) for n in dispatcher["plans"]}):
        raise ValueError("first must name a permitted card in this lane")
    plans, cap, per_tick, _ = dev._dev_lane_limits(text)
    ws = load_workspace(ROOT, validate_registrations=False)
    if not dev._dev_split_active_plans(ws, plans)[0]:
        result["holds"].append("no active plan in this lane")
        return result
    routes, ready = {}, []
    # Always read the entire lane for capacity. A project filter narrows only new work.
    def eligible(number, card, route):
        # A card whose last attempt started a worker is not new work: what it wrote, proved or failed
        # awaits review or reconciliation, so it is neither warned of as ungranted nor granted by
        # `grant_ready`. Only an explicit grant, a retry's, takes it.
        key = f"{number}/{card}"
        delivery = (spent.get(key) if permit is None or not (explicit_intent(permit, key, spent.get(key))
                                                              or safe_retry_open(permit, getattr(args, "state_dir", None), key))
                                                       else None)
        if delivery:
            note = (f"SPENT [{number}] {card}: spent delivery awaiting review/reconcile: not new work "
                    f"({delivery[0]} {delivery[1]})")
            if note not in result["attention"]:
                result["attention"].append(note)
        else:
            ready.append((number, card))
        if permit is None:
            routes[str(number), card] = route
        # Otto collects each plan's review signals before allocating starts.
        # Each pass takes only its own transport: ordinary passes the CLI routes,
        # --native-astra the shared native Astra routes, --native-parent the native routes bindings.
        if not takes_route(args, permit, number, card, route, result["attention"]):
            return False
        if managed and dev._DEV_REVIEW.fullmatch(card):
            return False
        if any(s.startswith(f"REVIEW [{number}] ") and "verdict:" not in s for s in result["attention"]):
            return False
        if landing_card(ws, number, card):
            # Landings (forward-merge, landing PR, by-id comparison) stay with the orchestrator.
            note = f"LANDING [{number}] {card} stays with the orchestrator; the dispatcher never starts a landing card"
            if note not in result["attention"]:
                result["attention"].append(note)
            return False
        if pushes_nothing_card(ws, number, card):
            if not delivery:
                ready.remove((number, card))  # No author grant to request on an empty permit.
            note = f"READ-ONLY [{number}] {card} pushes nothing; stays with the orchestrator"
            if note not in result["attention"]:
                result["attention"].append(note)
            return False
        # A `grant_ready` permit also takes every card the ready reader admits on the pass's plans.
        return ((not args.plan or args.plan == number) and route in ("N", "X", "S")
                and (permit is None or f"{number}/{card}" in cards
                     or (permit.get("grant_ready") is True and delivery is None)))

    local = receipts(args.state_dir) if hasattr(args, "state_dir") else []
    active = [r for r in local if r["status"] in ACTIVE]
    spent = spent_deliveries(local)
    for r in [r for row in local for r in attempt_rows(row)]:
        if native_stranded(r):
            result["attention"].append(
                f"NATIVE-RESULT [{r['plan']}] {r['card']} holder={r['holder']} "
                f"owner={r['native_offer']['orchestrator']}: check the relay and retained proof before retry")
            continue
        state = runner_state(r)
        if r["status"] != "RUNNING" or state == "alive":
            continue
        if state == "gone":
            note = (f"DEAD [{r['plan']}] {r['card']}: the runner of {r['holder']} is gone; "
                    + ("an execution pass resumes its proof" if "head_sha" in r
                       else "the next pass records DIED and frees its paths"))
        elif state == ORPHAN:
            note = (f"ORPHAN [{r['plan']}] {r['card']}: the runner of {r['holder']} is gone but its worker "
                    "still runs; its paths stay reserved and its holder does not recover: stop the worker, "
                    "then reconcile its charge and receipt by hand")
        else:
            note = (f"UNVERIFIED [{r['plan']}] {r['card']}: the runner of {r['holder']} is gone and no readable "
                    "ledger shows that its worker is gone too; its paths stay reserved until it is reconciled by hand")
        if note not in result["attention"]:
            result["attention"].append(note)
    resume_observations = []
    with dev._dev_reads_once():
        lines = dev._dev_task_ready_lines(ws, SimpleNamespace(
            lane=str(path), free=cap, plan=None, dispatch_filter=eligible, attention=result["attention"],
            resume_dispatcher=dispatcher["session"] if result["mode"] == "programmatic" else None,
            resume_observations=resume_observations,
            dispatch_holders=[(int(r["plan"]), r["holder"]) for r in active], dispatch_first=first,
            dispatch_one_shots={(str(r["plan"]), r["card"], r["holder"], str(r["board_generation"]))
                                for r in local if r.get("plan") is not None and isinstance(r.get("card"), str)
                                and isinstance(r.get("holder"), str) and r.get("board_generation")},
            proof_holders={(int(r["plan"]), r["holder"]) for r in active
                           if r["status"] in PROOF_STATES or r["status"] == "RECONCILE" and "proof_deadline" in r},
            dispatch_snapshot=snapshot))
        result.update(lines=lines, session=dispatcher["session"])
        if resume_observations:
            result["resume_observations"] = resume_observations
        if result["mode"] != "programmatic":
            result["holds"].append("existing dispatcher only, no programmatic dispatch authorized")
            return result
        if permit is not None and not cards and permit.get("grant_ready") is not True and ready:
            # An empty permit while READY cards wait is a lane fault to fix by granting (R70), but the pass itself
            # still succeeds and execution proceeds.
            warning = (f"EMPTY PERMIT: {len(ready)} READY cards not granted (R70): "
                       + ", ".join(f"{number}/{card}" for number, card in ready)
                       + "; execute proceeds, then grant these cards (R70)")
            result["attention"].append(warning)
            print(warning + "; write a grant for every READY card", file=sys.stderr, flush=True)
        limits = (args.plan, cap, per_tick, [r for r in active if r["lane"] == result["lane"]],
                  reserved_starts(permit, lines, ws, dev._dev_lane_ember(text)[0], args.plan,
                                   result["attention"], local, args=args) if permit is not None else ())
        if snapshot is not None:
            snapshot.limits = limits
    result["candidates"] = admissions(lines, *limits)
    if first and not any(first == f"{p}/{c}" for p, c, _ in result["candidates"]):
        result["attention"].append(f"PRIORITY {first} not admitted, check scope, dependencies and capacity")
    for line in result["attention"]:
        match = re.match(r"REVIEW \[(\d+)\] (.+)", line)
        if match and "verdict:" not in line:
            result["candidates"] = [c for c in result["candidates"] if c[0] != match[1]]
            result["holds"].append(f"Plan {match[1]} awaits independent review")
    if permit is None:
        result["preview"]["handoffs"] = list(preview_handoffs(result["candidates"], routes, local,
                                                              managed=managed))
        result["preview"]["waiting_native"] = waiting_native(local)
    return result


# A landing card's outcome starts "Land ..." or "Partially land ..." after its id
# (LAND-1, 38-LAND, 90-LAND, LAND-09P). Fix cards named after a landing, such as
# LAND-0 and LAND-0b ("Fix ... before LAND"), are ordinary work and stay dispatchable.
LANDING_TITLE = re.compile(r"(?:partially\s+)?land\b", re.IGNORECASE)


def landing_title(tasks_text, card):
    """True when `card`'s row outcome, after its id, starts "Land" or "Partially land"."""
    for row in dev._dev_rows(tasks_text):
        if row.task_id == card:
            title = row.outcome[len(card):].strip() if row.outcome.startswith(card) else row.outcome
            return bool(LANDING_TITLE.match(title))
    return False


def landing_card(ws, number, card):
    text = plan_tasks(ws, number)
    return bool(text) and landing_title(text, card)


def orchestrator_only_row(row):
    """A leading proof-only scope bars author starts. Receipt closure still requires Otto's explicit marker."""
    return dev._dev_pushes_nothing(row) or bool(re.match(r"^\s*proof(?:\s+|-)only\s*(?:$|[.,;:])", row.scope, re.I))


def require_author_scope(row, plan, card):
    if orchestrator_only_row(row):
        raise ValueError(f"READ-ONLY [{plan}] {card} stays with the orchestrator")


def pushes_nothing_row(tasks_text, card):
    """True when the card's role excludes it from author dispatch."""
    for row in dev._dev_rows(tasks_text):
        if row.task_id == card:
            return orchestrator_only_row(row)
    return False


def pushes_nothing_card(ws, number, card):
    text = plan_tasks(ws, number)
    return bool(text) and pushes_nothing_row(text, card)


def plan_tasks(ws, number):
    """The tasks.md of plan `number` in this checkout, or None when the workspace has no such plan."""
    try:
        folder = dev._dev_project(ws, str(int(number)))
    except ValueError:
        return None
    return (Path(ws.root) / folder / "tasks.md").read_text(encoding="utf-8")


def card_route(ws, number, card):
    """The card's Route cell (N, X or S) in its plan's tasks.md, as `task ready` admits it."""
    text = plan_tasks(ws, number) or ""
    row = next((r for r in dev._dev_rows(text) if r.task_id == card), None)
    return row.route.strip().upper() if row else ""


# A holder the board still holds that no start has acknowledged (`task ready --lane`, `task ready --free`).
UNSTARTED = re.compile(r"HELD \[(\d+)\] (\S+) by (\S+) chat: none base: none state: unstarted act-on: \S+")
# The same holder once a start acknowledged its chat and base: `active`, `stale` or `nudged`.
STARTED = re.compile(r"HELD \[(\d+)\] (\S+) by (\S+) chat: (\S+) base: (\S+) state: (?:active|stale|nudged) act-on: \S+")
# Board states a holder may show once its dead runner's receipt is DIED: its start was acknowledged
# (`active`, `stale` or `nudged`), or that acknowledgement never reached the board (`unstarted`).
STARTED_STATES = {"unstarted", "active", "stale", "nudged"}


def reserved_starts(permit, lines, ws, ember, plan, attention, local=(), *, args=None):
    """(plan, card, admission) of each holder that never started and that its card's grant names
    (`holder`), or that a `grant_ready` permit derives: the pass then starts it under that
    reservation. `ember` is the lane's Ember switch: the card keeps the admission its route gets as
    a new card, and a landing card stays with the orchestrator.

    A holder the board shows as started is admitted the same way once when its runner died
    (`recover_runners` left its receipt DIED, `local`) and its grant names it: the same holder
    recovers under its open reservation, not as a new delivery."""
    found = []
    cards = permit_cards(permit)
    for line in lines:
        m = UNSTARTED.fullmatch(line) or STARTED.fullmatch(line)
        if not m or (plan and int(m[1]) != plan):
            continue
        if any(s.startswith(f"REVIEW [{m[1]}] ") and "verdict:" not in s for s in attention):
            continue  # Keep a later re-selection after a refusal behind the same review gate.
        grant = cards.get(f"{m[1]}/{m[2]}")
        overlay = (permit.get("overlays") or {}).get(f"{m[1]}/{m[2]}") or {}
        named = (isinstance(grant, dict) and grant.get("holder") == m[3]) or overlay.get("holder") == m[3]
        if len(m.groups()) == 3:
            # An explicit grant starts the board's holder only when it names it; a derived grant takes
            # the reservation the board holds (`ready_grant`).
            derived = f"{m[1]}/{m[2]}" not in cards and permit.get("grant_ready") is True
            if not derived and not named:
                continue
        elif "none" in m.group(4, 5) or not named or not recoverable(local, m[3]):
            continue  # Started: only a holder whose dead runner's receipt is DIED recovers.
        if landing_card(ws, m[1], m[2]):
            note = f"LANDING [{m[1]}] {m[2]} stays with the orchestrator; the dispatcher never starts a landing card"
            if note not in attention:
                attention.append(note)
            continue
        if pushes_nothing_card(ws, m[1], m[2]):
            note = f"READ-ONLY [{m[1]}] {m[2]} pushes nothing; stays with the orchestrator"
            if note not in attention:
                attention.append(note)
            continue
        route = card_route(ws, m[1], m[2])
        if route in ("N", "X", "S") and takes_route(args, permit, m[1], m[2], route, attention):
            found.append((m[1], m[2], "EMBER" if ember and route == "N" else "START"))
    return found


ACTIVE = {"CLAIMING", "CLAIMED", "RUNNING", "RECONCILE", "INTEGRATING", "PROVING"} | PROOF_STATES
DIED = "DIED"  # Terminal: its runner and every worker a ledger names are verified gone. Not active, so its paths and later attempts are free.
ORPHAN = "orphan"  # The runner is gone but a worker it launched still runs: paths stay reserved, nothing is admitted.
UNVERIFIED = "unverified"  # The runner is gone and no readable ledger verifies that its worker is too: the same, until reconciled by hand.
NATIVE_LEDGER = "ledger.txt"  # Beside a native handoff's prompt: the ledger its GLM runner reserves in, when the taker named it.


def receipt_ledger(row):
    """The spend ledger whose open attempts are a RUNNING row's workers: that of its own DeepSeek
    reservation (`ledger`), or for a native handoff the one its GLM runner reserves in, which `relay`
    kept beside the prompt when the taker named it. None when no ledger names them: a Muse or Codex
    CLI worker is named nowhere."""
    if row.get("ledger"):
        return Path(row["ledger"])
    kept = Path(row["prompt"]).with_name(NATIVE_LEDGER) if row.get("prompt") else None
    try:
        return Path(kept.read_text().strip()) or None
    except (AttributeError, OSError):
        return None


UNTAKEN_AUTHOR = "!untaken"


def native_custody(row, *, seal=False):
    """Read an intact handoff under the take lock. Missing artifacts cannot prove a fact about take."""
    prompt = Path(row["prompt"])
    if not prompt.is_file():
        return UNVERIFIED
    try:
        with record_lock(prompt):
            if not prompt.is_file() or modal.liveness(row.get("runner")) != modal.GONE:
                return UNVERIFIED
            owner = prompt.with_name("author.txt")
            author = owner.read_text() if owner.exists() else None
            journal = matching_native_journal(row, prompt, None)
            identified = bool(row.get("native_attempt"))
            if author and author != UNTAKEN_AUTHOR:
                if ((identified and journal.get("take_state") != "claimed")
                        or journal.get("native_agent") not in (author, None)):
                    return UNVERIFIED
                if journal.get("process_relay"):
                    relay_state = modal.liveness(journal.get("identity"))
                    if relay_state != modal.GONE:
                        return ORPHAN if relay_state == modal.ALIVE else UNVERIFIED
                return "taken"
            if (not identified or not journal or journal.get("take_state") not in {"offered", "untaken"}
                    or journal.get("native_agent") or journal.get("exit") is not None
                    or any(prompt.with_name(name).exists() for name in
                           (NATIVE_LEDGER, "answer.txt", "final.txt", "author.log", "result.json"))):
                return UNVERIFIED
            if seal and author is None:
                # A legacy relay can hold a cached receipt. Its exclusive link
                # must also lose after this verified death has been recorded.
                record_take(prompt, take_state="untaken", closed=True)
                link_message(prompt, "author.txt", UNTAKEN_AUTHOR)
            return "untaken"
    except (OSError, ValueError):
        return UNVERIFIED


def runner_state(row) -> str:
    """`alive`, `gone`, `orphan` or `unverified` for a RUNNING receipt: whether the pass that wrote
    it (`runner`) still runs, and whether a worker it may have left running does.

    `gone` is a verified death, the only state in which a pass records DIED, frees the paths or
    admits the holder's recovery: the runner is gone, and a readable ledger names every worker the
    pass could have left running, each gone as well. A pass killed where it stands can leave its
    worker running: the omp worker of its DeepSeek attempt, or the GLM runner that took its native
    handoff and its omp worker. A worker still running makes the receipt an orphan: its paths stay
    reserved and its holder does not recover until the worker is stopped and its charge and receipt
    are reconciled by hand. Everything else is unverified and is left the same way: a Muse or Codex
    CLI worker, which no ledger names; a ledger that is missing, relative or unreadable; a worker
    not yet named in its ledger; a runner or worker on another host or one this host cannot read;
    a taken handoff whose ledger holds no open attempt under its holder, since no record names the
    GLM runner that took it until it reserves, and it may be about to run or between two of its runs.
    An intact matching journal can also prove that no author took a handoff."""
    state = modal.liveness(row.get("runner"))
    if state != modal.GONE:
        return "alive" if state == modal.ALIVE else UNVERIFIED
    if "head_sha" in row:
        return "gone"  # The worker exited before the handoff; only the pass could still run.
    handoff = row.get("transport") == "native"
    if handoff:
        if not row.get("prompt"):
            return UNVERIFIED
        custody = native_custody(row)
        if custody == "untaken":
            return "gone"
        if custody != "taken":
            return custody
    ledger = receipt_ledger(row)
    if ledger is None or not ledger.is_absolute() or not ledger.is_file():
        return UNVERIFIED
    try:
        states = set(modal.open_attempts(json.loads(ledger.read_text()), ledger, row["holder"]).values())
    except (OSError, ValueError):
        return UNVERIFIED
    if states & {modal.ALIVE, modal.ORPHAN}:
        return ORPHAN
    # With no open attempt under the holder of a taken handoff, nothing names its taker: a GLM runner
    # no record names until it reserves may be about to run, or between two of its runs.
    return UNVERIFIED if modal.UNKNOWN in states or (handoff and not states) else "gone"


def dead_runner(row) -> bool:
    """Whether a RUNNING receipt's death is verified (`runner_state` is `gone`): only then may a
    pass record DIED, free its paths or admit its holder's recovery."""
    return runner_state(row) == "gone"


def stranded_runners(folder):
    """{plan/card: state} of each RUNNING receipt not yet at its proof handoff whose pass is gone but
    that no pass may record DIED (`runner_state`): `orphan` while a worker it left still runs,
    `unverified` when no readable ledger shows that none does. Both keep their paths until someone
    stops the worker and reconciles the charge and receipt by hand."""
    return {f"{r['plan']}/{r['card']}": state
            for row in receipts(folder) for r in attempt_rows(row)
            if r["status"] == "RUNNING" and "head_sha" not in r
            and (state := runner_state(r)) in (ORPHAN, UNVERIFIED)}


def recoverable(local, holder):
    """Whether `holder` may recover once under its open reservation: its receipt is DIED from a
    first start, not from an earlier recovery."""
    row = next((r for r in local if r["holder"] == holder), None)
    return bool(row) and row["status"] == DIED and not row.get("recovery")


def release_dead_worktree(clone, branch, base_sha):
    """Free `branch` from the checkout of a worker whose runner is gone, so its holder or a retry can
    create it again. A checkout the worker left exactly at its base is removed as the runner itself
    would remove it. Any other, holding uncommitted or unpushed work, is kept where it is and only
    detached from the branch; its path is returned for the receipt."""
    def git(*args, cwd):
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=120)

    listed = git("worktree", "list", "--porcelain", cwd=clone)
    match = re.search(rf"worktree (\S+)\nHEAD (\S+)\nbranch refs/heads/{re.escape(branch)}\n", listed.stdout)
    if not match:
        return ""
    path, head = match[1], match[2]
    if head == base_sha and not git("status", "--porcelain", cwd=path).stdout.strip():
        if not git("worktree", "remove", path, cwd=clone).returncode:
            git("update-ref", "-d", f"refs/heads/{branch}", base_sha, cwd=clone)
            return ""
    git("update-ref", "--no-deref", "HEAD", head, cwd=path)
    git("update-ref", "-d", f"refs/heads/{branch}", head, cwd=clone)
    return path


def recover_runners(folder, base_dir, *, guarded=()):
    """Record DIED for every receipt whose death is verified, its runner and every worker a ledger
    names gone, before a terminal receipt was written.

    A pass that dies mid-worker leaves a RUNNING receipt, so its claimed paths stay reserved and
    every later attempt on its holder is held; a DeepSeek or GLM attempt also leaves its ledger
    reservation open. Run under the admission lock for each receipt whose death is verified
    (`runner_state`): the receipt becomes terminal DIED, the holder's open ledger attempts are
    settled at their reserve (an unknown charge is booked at the reserve, R61/R68), and its
    checkout no longer holds the task branch. The same holder may then recover once under its open
    reservation (`reserved_start`), or a retry may start. A receipt whose death is not verified,
    with a worker still running or one no readable ledger names, keeps all of that
    (`stranded_runners`). A receipt that had reached its proof handoff keeps its pushed work for
    the pass to resume that proof (`resume_proof`), so it is left alone here. Returns the recovered
    plan/card keys, each once."""
    recovered = []
    rows = receipts(folder)
    retained_cards = set()
    for receipt in rows:
        # Scan the retained takes before releasing any worktree. Two receipts can name the same task branch.
        stranded = [r for r in attempt_rows(receipt) if native_stranded(r)]
        if not stranded:
            continue
        retained_cards.add(f"{receipt['plan']}/{receipt['card']}")
        running = [r for r in stranded if r["status"] == "RUNNING"]
        if not running:
            continue
        target = folder / (receipt["holder"] + ".json")
        with record_lock(target):
            if read_record(target) != receipt:
                continue
            try:
                check_attempt_row(folder, receipt)
            except ValueError:
                continue  # Keep the reservation for inspection if the local generation is uncertain.
            for row in running:
                row.update(status="RECONCILE", reason="publisher exited after native take",
                           escalate_to=row["native_offer"]["orchestrator"],
                           action="Check the original native result before any other writer.")
            receipt["status"] = "RECONCILE"
            save(target, receipt)

    for receipt in rows:
        if f"{receipt.get('plan')}/{receipt.get('card')}" in retained_cards:
            continue
        dead = [r for r in attempt_rows(receipt) if r["status"] == "RUNNING" and "head_sha" not in r
                and dead_runner(r)]
        if not dead:
            continue
        plan, card = receipt["plan"], receipt["card"]
        if f"{plan}/{card}" in guarded or recovery_path(folder, plan, card).exists():
            continue
        try:
            check_attempt_row(folder, receipt)
        except ValueError:
            continue  # Conflicting or unverifiable ownership never authorizes recovery.
        for row in dead:
            if row.get("transport") == "native" and row.get("prompt"):
                custody = native_custody(row, seal=True)
                if custody not in {"taken", "untaken"} or not dead_runner(row):
                    continue
            again = bool(row.get("recovery"))
            changes = dict(status=DIED, reason=f"runner {row['runner']['pid']} is gone and left no terminal receipt",
                           action=(f"{receipt['holder']} died again after its recovery; release it on the board "
                                   "and grant retry_after" if again else
                                   f"Grant holder {receipt['holder']} for one recovery under its open reservation, "
                                   "or release it and grant retry_after."),
                           updated=datetime.now(timezone.utc).isoformat())
            retained = release_dead_worktree(base_dir / row["repo"].split("/")[1], f"task/{row['plan']}/{row['card']}",
                                             row.get("base_sha", ""))
            if retained:
                changes.update(worktree=retained, action=changes["action"] + f" Unpushed work is kept in {retained}.")
            if ledger := receipt_ledger(row):
                changes["ledger_settled"] = modal.recover_dead(ledger, receipt["holder"])
            row.update(changes)
            recovered.append(f"{row['plan']}/{row['card']}")
        if any(row["status"] == DIED for row in dead):
            save(folder / (receipt["holder"] + ".json"), receipt)
    return list(dict.fromkeys(recovered))


def recovery_path(folder, plan, card):
    return attempt_path(folder, plan, card).with_suffix(".recovery.json")


def recovery_basis(grant):
    """The opt-in binds one explicit restart or replacement to its exact predecessor."""
    expected = grant["reconcile_recovery"]
    keys = {"generation", "board_run", "board_generation"}
    holder, retry = grant.get("holder"), grant.get("retry_after")
    name = retry if retry is not None else holder
    if (not isinstance(expected, dict) or set(expected) != keys
            or any(not isinstance(value, str) or not value.strip() for value in expected.values())
            or (retry is None) == (holder is None)
            or not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name)):
        raise ValueError("reconcile_recovery requires the exact attempt and board generations and one named holder")
    return dict(expected, holder=name, replace=retry is not None)


def recovery_board(ctx, board, card, basis):
    """Observe the original reservation or its exact RELEASE in the recorded run."""
    holder, generation = basis["holder"], basis["board_generation"]
    if dev._dev_board_run(ctx.workspace, board) != basis["board_run"]:
        raise ValueError("canonical board run changed during recovery")
    chain = dev._dev_holder_chain(ctx, board, card)
    if not chain or (chain[-1][0], str(chain[-1][1])) != (holder, generation):
        raise ValueError("expected holder or board reservation generation changed during recovery")
    entries = dev._dev_holder_reservations(ctx, board, card, holder)
    matches = [(item, answer) for item, answer in entries if str(item.get("id")) == generation]
    if len(matches) != 1:
        raise ValueError("no exact predecessor board reservation")
    item, answer = matches[0]
    opened = dev._dev_open_reservation(ctx, board, card)
    posts = dev._dev_board_posts(dev._dev_comments(ctx, board))
    if card in dev._dev_board_closures(posts, ctx.number):
        raise ValueError("card already closed on the board")
    if opened == holder and answer is None:
        states = dev._dev_holder_states(posts, ctx.number, board_orchestrators(ctx), None)
        if sum(1 for _, answered in entries if answered is None) != 1 or not any(
                state["card"] == card and state["holder"] == holder and state["state"] in STARTED_STATES
                for state in states):
            raise ValueError("board has a conflicting reservation, proof or stop")
        return None
    if opened is not None or not basis["replace"] or not answer:
        raise ValueError("board custody disagrees with the recovery grant")
    fields = dev._dev_post_fields(item.get("body") or "")
    for post in posts:
        if (post["id"] == answer and post["kind"] == "RELEASE"
                and post["reply_to"] in {generation, fields.get("message_id")}
                and dev._dev_post_fields(post["body"]).get("run") == basis["board_run"]
                and dev._dev_release_holder("RELEASE", card, post["body"]) == holder
                and dev._dev_release_role(ctx.workspace, ctx, post["sender"])):
            return answer
    raise ValueError("missing exact board RELEASE for the predecessor")


def check_recovery_evidence(row, clone, spec):
    if native_stranded(row):
        raise ValueError("the original native result retains custody, inspect it before recovery")
    if (row["status"] not in {"RUNNING", "RECONCILE", DIED}
            or row.get("also") or any(key in row for key in ("head_sha", "proof_deadline", "run_url"))):
        raise ValueError("inspect existing work and proof before recovery")
    if row.get("recovery") or row.get("recovery_predecessor"):
        raise ValueError("the earlier recovery already used its retry")
    if not dead_runner(row):
        raise ValueError("runner or native take is live or unverified")
    ledger = receipt_ledger(row)
    if ledger is not None:
        if not ledger.is_absolute() or not ledger.is_file():
            raise ValueError("spend ledger is unverified")
        data = read_record(ledger)
        entries = data.get("attempts") if isinstance(data, dict) else None
        if not isinstance(entries, dict) or any(not isinstance(entry, dict) for entry in entries.values()):
            raise ValueError("spend ledger is unverified")
        # A ledger-bound worker proves it spent nothing more only by the exact spend record this
        # attempt reserved (`ledger_attempt`), settled with a charge. An earlier settlement under
        # the same holder name, an empty or unrelated ledger or a half-written record proves nothing.
        if any(entry.get("label") == row["holder"] and entry.get("state") != "settled"
               for entry in entries.values()):
            raise ValueError("charge is unresolved, reconcile the spend ledger")
        own = entries.get(row.get("ledger_attempt"))
        if (not isinstance(own, dict) or own.get("label") != row["holder"] or own.get("state") != "settled"
                or type(own.get("charge")) not in (int, float) or own["charge"] < 0
                or not math.isfinite(own["charge"])):
            raise ValueError("spend ledger holds no settled record of this attempt")
    if row.get("ledger_settled"):
        raise ValueError("check the prior estimated charge before recovery")
    if work := retained_work(clone, spec, row):
        raise ValueError(f"worktree is retained, inspect it before recovery: {work}")
    if remote_task_tip(clone, spec):
        raise ValueError("task branch has a pushed head, inspect it for proof")
    if retained(clone, spec.plan, spec.card):
        raise ValueError("local task branch is retained, inspect it before recovery")
    if remote_base(clone, spec) != row.get("base_sha"):
        raise ValueError("worker base changed or is unknown")


def recover_interrupted_attempt(args, permit, report, key, grant):
    """Archive one verified predecessor while retaining the two sides of the transfer."""
    folder = args.state_dir
    plan, card = key.split("/")
    basis = recovery_basis(grant)
    holder = basis["holder"]
    target = recovery_path(folder, plan, card)
    receipt_file = folder / (holder + ".json")
    ownership = attempt_path(folder, plan, card)
    if not ownership.exists() or not receipt_file.exists():
        raise ValueError("missing exact local attempt receipt or ownership")
    with attempt_locks(ownership, plan, card, holder):
        journal = read_record(target) if target.exists() else None
        if journal is not None and (journal["basis"] != basis or journal["phase"] == "start_pending"):
            raise ValueError("recovery already has a successor intent, verify its start before another effect")
        row = read_record(receipt_file)
        if (str(row.get("plan")) != plan or row.get("card") != card or row.get("lane") != report["lane"]
                or any(row.get(field) != basis[field] for field in ("holder", "generation",
                                                                   "board_run", "board_generation"))):
            raise ValueError("expected holder or local attempt generation changed during recovery")
        operation = check_attempt_row(folder, row)
        if not operation or modal.liveness(operation.get("runner")) != modal.GONE:
            raise ValueError("prior attempt owner is live or unverified")
        with dev._dev_reads_once():
            ctx = context(plan)
            dispatcher = plan_dispatcher(ctx)
            if (ctx.fields["Status"] != "active" or not dispatcher or dispatcher["session"] != permit["session"]
                    or any(line.startswith(f"REVIEW [{plan}] ") and "verdict:" not in line
                           for line in report["attention"])):
                raise ValueError("plan authority or independent review is outstanding")
            spec, *others = card_specs(plan, card, grant, ctx)
            require_author_scope(spec, plan, card)
            if (others or spec.repo != row["repo"] or spec.board_url != row["board"]
                    or spec.run_id != row["board_run"] or spec.lane != report["lane"]
                    or not takes_route(args, permit, plan, card, spec.route, report["attention"])):
                raise ValueError("repository, board or transport authority changed during recovery")
            board = dev._dev_board(ctx)
            release = recovery_board(ctx, board, card, basis)
        clone = args.base_dir / spec.repo.split("/")[1]
        check_recovery_evidence(row, clone, spec)
        check_live(args, permit, spec)
        if journal is None:
            journal = dict(basis=basis, phase="archiving", predecessor=row, release=release)
            save(target, journal)
        if row.get("transport") == "native" and native_custody(row, seal=True) != "untaken":
            raise ValueError("native handoff was taken or is unverified")
        with dev._dev_reads_once():
            if recovery_board(ctx, dev._dev_board(ctx), card, basis) != release:
                raise ValueError("board custody moved while archiving, read it again before recovery")
        if row["status"] != DIED:
            save(receipt_file, dict(row, status=DIED, reason="verified interrupted recovery",
                                    updated=datetime.now(timezone.utc).isoformat()))
        awaiting_release = basis["replace"] and release is None
        next_journal = dict(journal, phase="awaiting_release" if awaiting_release else "ready", release=release)
        if next_journal != journal:
            save(target, next_journal)
        return row["status"] != DIED, awaiting_release


def guarded_recovery(folder, plan, card, basis):
    """A journaled predecessor can start only through its matching, unspent grant."""
    target = recovery_path(folder, plan, card)
    if basis is None and not target.exists():
        return None
    journal = read_record(target) if target.exists() else {}
    if basis is None or journal.get("basis") != basis or journal.get("phase") != "ready":
        raise ValueError("guarded recovery is unresolved or already has a successor")
    return journal


NATIVE_WAIT_ALERT = timedelta(minutes=5)


def waiting_native(rows):
    """Native handoffs whose prompt no agent has taken yet, with how long each has waited. The
    orchestrator takes each at once; `overdue` marks one left longer than NATIVE_WAIT_ALERT."""
    now = datetime.now(timezone.utc)
    waiting = []
    for r in [r for row in rows for r in attempt_rows(row)]:
        if r["status"] != "RUNNING" or r.get("transport") != "native" or not r.get("prompt") or r.get("native_agent"):
            continue
        if matching_native_journal(r, r["prompt"], None).get("native_agent"):
            continue
        entry = {k: r.get(k) for k in ("holder", "plan", "card", "model", "effort", "provider", "updated")}
        # Receipts written before `waiting_since` existed date the handoff by their last update.
        since = r.get("waiting_since") or r.get("updated")
        age = now - datetime.fromisoformat(since) if since else None
        entry.update(waiting_since=since, age_minutes=None if age is None else max(0, int(age.total_seconds() // 60)),
                     overdue=age is not None and age >= NATIVE_WAIT_ALERT)
        waiting.append(entry)
    return waiting


def admissions(lines, plan, cap, per_tick, active=(), reserved=()):
    # Otto counts Ember separately. Apply a second, combined lane cap. Leave resumes to the parent.
    # A None `cap` or `per_tick` is an uncapped lane (brief says no cap) and drops out of the minimum.
    # `reserved` are first starts under holders the board already holds: each is counted in `busy`
    # already, so it takes no free slot, only a per-tick start.
    holds = [line for line in lines if line.startswith("HELD ")]
    opened = [line for line in holds if any(f" state: {s} act-on:" in line for s in dev._DEV_OPEN_STATES)]
    # A missing board acknowledgement cannot manufacture an extra slot.
    busy = len(opened) + sum(not any(f" by {r['holder']} chat:" in line for line in opened) for r in active)
    resumes = sum(line.startswith("ADMIT RESUME ") for line in lines)
    if any(line.startswith("CHECK ") and "RESERVATION" in line for line in lines):
        return []
    rooms = [room for room in (None if cap is None else cap - busy - resumes, per_tick) if room is not None]
    free = max(0, min(rooms)) if rooms else len(lines) + len(active) + 1
    starts = per_tick if per_tick is not None else len(lines) + len(active) + 1
    held = [c for c in reserved if not plan or int(c[0]) == plan][:starts]
    candidates = []
    for line in lines:
        m = re.fullmatch(r"ADMIT (EMBER|START) \[(\d+)\] ([A-Za-z0-9][A-Za-z0-9.-]*)", line)
        if m and (not plan or plan == int(m[2])):
            candidates.append((m[2], m[3], m[1]))
    return held + candidates[:max(0, min(free, starts - len(held)))]


FREE_WINDOW_END = datetime(2026, 12, 16, 7, 59, tzinfo=timezone.utc)


def free_window(timeout_seconds=None):
    # Keep the entire maximum worker runtime inside the recorded Standard window.
    budget = timedelta(seconds=max(45 * 60, timeout_seconds or 0))
    if datetime.now(timezone.utc) + budget >= FREE_WINDOW_END:
        raise ValueError("Ember free window exhausted, new owner decision required")


def ember_route(timeout_seconds=None):
    """The worker route for an Ember-class (N) card: Muse Ember while its free
    window still fits the whole granted runtime, otherwise DeepSeek V4.1 Flash
    on Modal (owner, 16 Dec 2026). Only called for cards whose route already
    allows a Muse/Ember-class worker; GLM-bound and other routes never come
    here. ``free_window`` keeps the single cutoff predicate."""
    try:
        free_window(timeout_seconds)
    except ValueError:
        return DEEPSEEK_FLASH_PROVIDER, modal.MANAGED_DEEPSEEK_MODEL, None
    return "muse", runner.DEFAULT_MODEL, None


def _check_base_clone(clone, spec):
    if (not clone.is_dir() or repository_identity(clone) != spec.repo
            or _origin_identity(command("git", "remote", "get-url", "--push", "--all", "origin",
                                        cwd=clone)) != spec.repo):
        raise ValueError(f"missing or incorrect base clone for {spec.repo}: {clone}; "
                         "pass --base-dir <directory holding its clone>")


def remote_base(clone, spec, pushed_head=None):
    _check_base_clone(clone, spec)
    base = runner.records_start_ref(spec.repo, spec.plan_branch).removeprefix("origin/")
    branch = f"task/{spec.plan}/{spec.card}"
    if re.fullmatch(r"[0-9a-f]{40}", base):
        # A pack-PR card's base is its recorded pin, a commit rather than a branch ref:
        # only the task branch's absence (or exact pushed head) is remotely checkable here.
        refs = command("git", "ls-remote", "--heads", "origin", f"refs/heads/{branch}", cwd=clone)
        if pushed_head:
            if refs.strip() != f"{pushed_head}\trefs/heads/{branch}":
                raise ValueError("remote task head changed during proof")
        elif refs.strip():
            raise ValueError("base missing or remote task branch already exists")
        return base
    refs = command("git", "ls-remote", "--heads", "origin", f"refs/heads/{base}",
                   f"refs/heads/{branch}", cwd=clone)
    if pushed_head:
        lines = refs.splitlines()
        task = f"{pushed_head}\trefs/heads/{branch}"
        if task not in lines:
            raise ValueError("remote task head changed during proof")
        lines.remove(task)
        refs = "\n".join(lines)
    match = re.fullmatch(r"([0-9a-f]{40})\s+refs/heads/" + re.escape(base), refs)
    if not match:
        raise ValueError("base missing or remote task branch already exists")
    return match[1]


def upstream_landings(source, dependency, repo):
    """Resolve the actual changes required from another plan, if any."""
    if dependency is None:
        # A whole-plan dependency has no card receipt. Use only its recorded
        # branch in this repository. Do not infer a release or project ref.
        branch = dev._dev_branch_pairs(source).get(repo)
        if not branch:
            return ()
        tip = dev._dev_remote_tip(repo, branch)
        if not tip:
            raise ValueError(f"cannot resolve {repo}:{branch}")
        return ((repo, tip),)
    if (not dev._DEV_REVIEW.fullmatch(dependency.task_id)
            and "READY-PROOF" not in dependency.progress
            and len(dev._dev_legacy_candidates(dependency.progress)) == 1):
        sha = dev._dev_legacy_merge(source, dependency)
        repository, _ = dev._dev_merge_repository(source, sha)
        return ((repository, sha),)
    # A producer plan's board is closed at its completion, yet its MERGED posts stay the evidence a dependency
    # needs: read it exactly as `task ready` does (`_dev_cross_plan_closure`), so ready, claim and prepare agree.
    board = dev._dev_board(source, allow_closed=True)
    run = dev._dev_board_run(source.workspace, board)
    if dev._DEV_REVIEW.fullmatch(dependency.task_id):
        dev._dev_dependency_review(source, dependency, board, run)
        return ()
    return dev._dev_dependency_merge(source, dependency, board, run)


def check_upstream(ctx, spec, base):
    # A closed task in another plan can be absent from this plan's branch.
    # Check the immutable landing against the same SHA the worker must start on.
    dependencies = []
    dev._dev_dependencies(ctx, dev._dev_task_row(ctx, spec.card), cross_plan=dependencies)
    for number, dependency in dependencies:
        label = f"Plan {number}" + (f" {dependency.task_id}" if dependency else "")
        try:
            for repo, sha in upstream_landings(context(number), dependency, spec.repo):
                if repo.casefold() == spec.repo and not dev._dev_dependency_ancestor(spec.repo, sha, base):
                    raise ValueError(f"integrate {repo}@{sha} into the destination before dispatch")
        except ValueError as exc:
            raise ValueError(f"unverified dependency {label}: {exc}") from exc


def require_focused_selectors(specs):
    """Check all write targets before the first workflow lookup. Never start a partial grant."""
    missing = []
    for subject in specs:
        if runner.records_proof_route(subject.repo) or runner.extract_proof_selectors(
                "", subject.proof, subject.repo):
            continue
        detail = subject.repo
        if subject.repo == "banodoco/astrid-app":
            node_tests = runner._APP_NODE_TEST_RE.findall(subject.proof)
            if node_tests:
                detail += ("/.github/focused-proof.py runs only Vitest selectors under src/, "
                           "config/vite/, or supabase/functions/; found non-Vitest "
                           f"node --test selector(s): {', '.join(dict.fromkeys(node_tests))}")
        missing.append(detail)
    if missing:
        raise ValueError("record focused test selectors on the card before dispatch "
                         "(missing for " + ", ".join(missing) + ")")


def check_approved_route(permit, route, *, provider, transport, model, effort):
    """New work runs only on what the assignment approved: the provider, transport, model and effort a route
    resolves to (through the managed profile, the routing file or the shared Astra binding) must be the
    approved ones, never merely the ones that happen to exist. A grant with no approved routes (a hand-written
    one) is not an assignment and is left to its own checks."""
    if "approved_routes" not in permit:
        return
    if route in ("X", "S"):
        bound = permit["approved_routes"].get(route)
        if bound is None:
            raise AuthorityRefused("route", f"route {route} is not bound to a native model by the lane assignment")
        if (bound["transport"], bound["model"], bound["effort"]) != (transport, model, effort):
            raise AuthorityRefused("route", f"route {route} resolves to {transport}:{model}@{effort}, "
                                            f"not the approved {bound['transport']}:{bound['model']}@{bound['effort']}")
    elif route == "N":
        kind = "ember" if provider == "muse" else provider
        if kind not in permit.get("n_kinds", ()):
            raise AuthorityRefused("route", f"route N would run on {kind}; the assignment approves "
                                            + (", ".join(permit.get("n_kinds", ())) or "nothing"))


SPEND_REGISTRY_ENV = "ASTRID_SPEND_REGISTRY"


def bind_named_ledger(name, ledger):
    """One approved ceiling is one ledger. The first paid pass of a named ledger records where it lives, on this
    host and outside any state directory; a pass that resolves the same name to another file is refused, so a
    second state directory cannot start a second, empty ledger against the same ceiling."""
    if not name:
        return
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        raise ValueError(f"the assignment's ledger name {name!r} is not a plain name")
    registry = Path(os.environ.get(SPEND_REGISTRY_ENV) or Path.home() / ".local" / "state" / "astrid-spend")
    registry.mkdir(parents=True, exist_ok=True, mode=0o700)
    target, wanted = registry / f"{name}.json", str(Path(ledger).resolve())
    try:
        fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        bound = json.loads(target.read_text())["ledger"]
        if bound != wanted:
            raise ValueError(f"the approved ledger {name!r} is {bound}; this pass resolves {wanted}, "
                             "which would split its ceiling") from None
        return
    with os.fdopen(fd, "w") as handle:
        json.dump({"ledger": wanted}, handle)


def prepare(key, admission, permit, args):
    plan, card = key.split("/")
    if plan in {str(stopped) for stopped in permit.get("stopped_plans", ())}:
        raise PlanRefused("stop", f"a RULING stops plan {plan} of this lane")
    if "managed_profile" in permit:
        check_routes(permit)
        if dev._DEV_REVIEW.fullmatch(card):
            review = managed_review()
            raise ValueError(f"independent {review['model']} {review['effort']} "
                             "review requires a separate review grant")
    ctx = context(plan)
    dispatcher = plan_dispatcher(ctx)
    if not dispatcher or dispatcher["session"] != permit["session"]:
        raise ValueError("different plan dispatcher")
    grant = permit_cards(permit).get(key)
    if grant is None:
        grant = ready_grant(permit, plan, card, ctx, start=True)
    if grant.get("integration") not in (None, "clean") or "accept_sha" in grant:
        raise ValueError("use integration clean for new work, reserve accept_sha for completed proofs")
    paths = grant_paths(grant)
    for part in other_repositories(grant).values():
        grant_paths(part)
    spec, *others = specs = card_specs(plan, card, grant, ctx)
    require_author_scope(spec, plan, card)  # Recheck the live card, including explicit grants.
    # A selector under another repository's label cannot run in this one: one grant covers
    # every repository the card's proof names.
    ungranted = labelled_repositories(spec.proof, spec.repo) - {spec.repo} if not others else set()
    if ungranted:
        raise ValueError("the card's proof names " + ", ".join(sorted(ungranted))
                         + ': grant every repository it names with "also"')
    specs = [replace(subject, claims_left=check_claims_left(grant)) for subject in specs]
    spec, others = specs[0], specs[1:]
    if spec.orchestrator == "all":
        raise ValueError("missing orchestrator identity")
    # A repository without focused-proof.yml proves on its pack PR's own checks only when recorded.
    venue = pack_pr_venue(ctx, grant, spec)
    require_focused_selectors(specs)
    for subject in specs:
        if not runner.records_proof_route(subject.repo):
            if venue:
                continue
            workflow = runner.DEFAULT_PROOF_WORKFLOW
            try:
                absent = runner.proof_workflow_path(subject.repo, workflow) != f".github/workflows/{workflow}"
                why = "missing focused proof workflow or repository access"
            except runner.ProofError as exc:
                # The lookup itself failed. Its reason names the gh call and its stderr.
                absent, why = True, str(exc)
            if absent:
                if pack_pr(subject):
                    raise Refused(why, venue_fix(ctx, subject.repo))
                raise ValueError(why)
    binding = route_binding(permit, spec.route)
    parent = bool(getattr(args, "native_parent", False))
    config = key_env = ""
    modal_binding = None
    if parent and (binding is None or binding["transport"] != "native"):
        raise ValueError("the --native-parent pass takes only native routes bindings")
    if binding is not None and spec.route in ("X", "S"):
        if admission != "START":
            raise ValueError("unsupported route or provider mismatch")
        model, effort = binding["model"], binding["effort"]
        if binding["transport"] == "native":
            if not parent or getattr(args, "native_astra", None):
                raise ValueError("a native routes binding needs the parent's --native-parent pass")
            if "managed_profile" in permit and spec.route == "X":
                if not runner.parent_binding_ok(model, effort):
                    raise ValueError("invalid managed X binding")
                if not shutil.which("omp"):
                    raise ValueError("managed X requires omp on the supervising host")
            provider = PARENT
        else:
            if getattr(args, "native_astra", None):
                raise ValueError("a cli routes binding runs in ordinary passes")
            provider, config, key_env = "codex", binding["codex_config"], binding.get("key_env", "")
            runner.check_codex_config(config, key_env)
    elif spec.route == "N" and (admission == "EMBER" or "managed_profile" in permit and admission == "START"):
        # Managed N never falls back to Ember. Preserve Otto's admission and
        # every existing ledger guard, including the uncertain-charge hold.
        if "managed_profile" in permit:
            provider, model, effort = DEEPSEEK_FLASH_PROVIDER, binding["model"], None
        else:
            provider, model, effort = ember_route(card_timeout(grant))
        if provider == "muse":
            if not args.muse_cli_login and not os.getenv("META_API_KEY"):
                raise ValueError("Muse environment missing, verify approved login first")
        else:
            if not os.environ.get(modal.KEY_ENV):
                raise ValueError(f"{modal.KEY_ENV} must be set for the DeepSeek Flash route")
            if not modal.default_base_url(DEEPSEEK_FLASH_PROVIDER):
                raise ValueError("missing catalog endpoint for the DeepSeek Flash route")
            ceiling = permit.get("deepseek_ceiling", getattr(args, "deepseek_ceiling", None))
            reserve = permit.get("deepseek_reserve", modal.DEFAULT_RESERVE)
            if ceiling is None or isinstance(ceiling, bool) or isinstance(reserve, bool):
                raise ValueError("the DeepSeek Flash route needs a spend ceiling: set "
                                 "deepseek_ceiling (USD) in the permit before preflight")
            try:
                ceiling, reserve = float(ceiling), float(reserve)
            except (TypeError, ValueError):
                raise ValueError("deepseek_ceiling and deepseek_reserve must be USD amounts") from None
            if not math.isfinite(ceiling) or not math.isfinite(reserve):
                raise ValueError("deepseek_ceiling and deepseek_reserve must be finite USD amounts")
            if ceiling <= 0 or reserve <= 0 or reserve > ceiling:
                raise ValueError("deepseek_ceiling must be positive and at least deepseek_reserve")
            ledger = getattr(args, "deepseek_ledger", None) or Path(args.state_dir) / DEEPSEEK_LEDGER
            bind_named_ledger(permit.get("spend_ledger"), ledger)
            modal_binding = {"ledger": str(Path(ledger).resolve()), "ceiling": ceiling, "reserve": reserve}
            override = grant.get("uncertain_override")
            if override is not None:
                if (not isinstance(override, dict) or set(override) != {"attempts", "authority"}
                        or not isinstance(override["attempts"], list) or not override["attempts"]
                        or any(not isinstance(x, str) or not x.strip() for x in override["attempts"])
                        or len(set(override["attempts"])) != len(override["attempts"])
                        or not isinstance(override["authority"], str) or not override["authority"].strip()):
                    raise ValueError("uncertain_override requires named attempts and owner authority")
                modal_binding["uncertain_override"] = override
    elif spec.route in ("X", "S") and admission == "START":
        if "astra" not in permit:
            raise AuthorityRefused("route", f"route {spec.route} is not bound to a native model by the lane assignment")
        provider, model = "codex", permit["astra"]
        effort = "high" if spec.route == "X" else "xhigh"
        if not re.fullmatch(r"gpt-\d+(?:\.\d+)?-astra", model):
            raise ValueError("expected an explicit Astra model ID")
    else:
        raise ValueError("unsupported route or provider mismatch")
    check_approved_route(permit, spec.route, provider=provider, model=model, effort=effort,
                         transport="native" if provider == PARENT else "cli")
    native = bool(getattr(args, "native_astra", None)) or provider == PARENT
    if provider != PARENT and native and (provider != "codex" or transport(permit, spec.route) != "native"
                                          or binding is not None or args.native_astra != model):
        raise ValueError("native handoff requires an approved matching Astra model and transport")
    if provider == "codex" and not native and transport(permit, spec.route) != "cli":
        raise ValueError("this permit does not allow the Codex CLI")
    binary = "omp" if provider == DEEPSEEK_FLASH_PROVIDER else provider
    if not native and not shutil.which(binary):
        if provider == DEEPSEEK_FLASH_PROVIDER:
            raise ValueError("omp is unavailable (required for the DeepSeek Flash route)")
        raise ValueError(f"{provider} is unavailable")
    if provider == "codex" and not native and binding is None:
        models = json.loads(command("codex", "debug", "models"))["models"]
        if not any(m["slug"] == model and any(level["effort"] == effort for level in
                                             m["supported_reasoning_levels"]) for m in models):
            raise ValueError(f"local Codex does not advertise {model} at {effort}")
    clone = args.base_dir / spec.repo.split("/")[1]
    integrate = grant.get("integration") == "clean" and "base_sha" not in grant
    board = dev._dev_board(ctx)
    chain = dev._dev_holder_chain(ctx, board, card)
    safe = None
    if chain and permit.get("safe_retry") and not {"retry_after", "holder", "reconcile_recovery", "start_tip"} & set(grant):
        # The lane's approved assignment delegates one non-billable retry of a cleanly released predecessor:
        # it runs as the retry an issuer's single-use ruling would grant, and is spent when the claim is made.
        safe = safe_retry_plan(permit, ctx, board, key, chain, args.state_dir, billable=modal_binding is not None)
        grant = dict(grant, retry_after=safe["prior"])
    retry, reserved = grant.get("retry_after"), grant.get("holder")
    if retry is not None and reserved is not None:
        raise ValueError("a grant names either retry_after (a released holder) or holder (a first start "
                         "under an open reservation), not both")
    recovering = reserved is not None and recoverable(receipts(args.state_dir), reserved)
    continuing = retry if retry is not None else (reserved if recovering else None)
    tip, base = start_point(grant, clone, spec, ctx, continuing)
    number, recovery = 1, 0
    basis = recovery_basis(grant) if "reconcile_recovery" in grant else None
    if retry is not None:
        number = retry_number(ctx, board, key, chain, retry, args.state_dir, basis=basis)
        if retained(clone, plan, card):
            raise ValueError("a local task branch is retained in the base clone, recover it before a retry")
    elif reserved is not None:
        recovery = reserved_start(ctx, board, key, chain, reserved, args.state_dir, basis=basis)
        if recovery and retained(clone, plan, card):
            raise ValueError("a local task branch is retained in the base clone, recover it before a retry")
    elif chain or recovery_path(args.state_dir, plan, card).exists():
        raise ValueError("previous attempt exists, parent must reconcile retry")
    fork = fork_point(grant, clone, spec, tip, base, continuing, integrate) if tip else ""
    ember_slot = provider == "muse" or "managed_profile" in permit and admission == "EMBER"
    holder = reserved or f"{spec.lane}-{plan}-{card}-{'e' if ember_slot else ''}{number}"
    children = []
    for subject, (repo, part) in zip(others, other_repositories(grant).items()):
        # Each other repository starts its own worker on its own task branch, under the same
        # retry or start tip rules; its clone must not retain a local task branch either.
        child_clone = args.base_dir / subject.repo.split("/")[1]
        child_tip, child_base = start_point(part, child_clone, subject, ctx, continuing)
        if continuing is not None and retained(child_clone, plan, card):
            raise ValueError("a local task branch is retained in the base clone, recover it before a retry")
        child_fork = (fork_point(part, child_clone, subject, child_tip, child_base, continuing,
                                 grant.get("integration") == "clean" and "base_sha" not in part)
                       if child_tip else "")
        children.append(Job(subject, holder, provider, model, effort, grant_paths(part), child_base, native,
                            grant.get("integration") == "clean" and "base_sha" not in part,
                            proof_authority(permit, subject, grant), config, key_env, modal_binding, child_tip,
                            child_fork, card_timeout(grant), permit.get("managed_profile", ""),
                            brief_sha256=permit.get("brief_sha256", ""),
                            approval=(permit.get("approvals") or {}).get(key, "") or (safe["id"] if safe else ""),
                            one_off=(permit.get("oneoffs") or {}).get(key) or (safe["one_off"] if safe else None)))
    # Apply a checked-in file list only at the first start. Retried, retained and already
    # claimed work keeps its original coordination boundary.
    forecast = (plan_reservations(ctx, spec, paths)
                if not (children or chain or tip or reserved or retry) else ())
    if not (chain or tip or reserved or retry):
        # A new start only: a holder already reserved, retried or retained keeps its original boundary.
        check_scoped(grant, spec.repo, forecast or paths)
        for subject, part in zip(others, other_repositories(grant).values()):
            check_scoped(part, subject.repo, grant_paths(part))
    return Job(spec, holder, provider, model, effort, paths, base, native, integrate,
               proof_authority(permit, spec, grant), config, key_env, modal_binding, tip, fork,
               card_timeout(grant), permit.get("managed_profile", ""), tuple(children), reserved is not None, venue,
               recovery, reservation_paths=forecast,
               board_chain_tip=tuple(chain[-1]) if chain else (),
               board_reservation=str(chain[-1][1]) if reserved else "", recovery_basis=basis,
               brief_sha256=permit.get("brief_sha256", ""),
               approval=(permit.get("approvals") or {}).get(key, "") or (safe["id"] if safe else ""),
               one_off=(permit.get("oneoffs") or {}).get(key) or (safe["one_off"] if safe else None),
               safe_retry=safe)


def start_point(part, clone, spec, ctx, retry):
    """(preserved task tip, destination) where a worker starts in one repository. A `start_tip`
    continues a task branch the Lead or orchestrator pushed: alone, as the first holder, it must be
    that branch's head; beside the card's released holder (`retry`) it may be an ancestor of the
    head, so a retry continues the verified branch however far it has moved on. Without either the
    destination itself is the start."""
    start = part.get("start_tip")
    if start is not None and (not isinstance(start, str) or not re.fullmatch(r"[0-9a-f]{40}", start)):
        raise ValueError("start_tip must be the full sha of the pushed task branch head")
    if start is None and retry is None:
        tip, base = "", remote_base(clone, spec)
    else:
        # A preserved task branch is the retry's starting point. Without one it starts fresh.
        tip = remote_task_tip(clone, spec)
        if start is not None and tip != start and (retry is None or not tip):
            raise ValueError("start_tip must equal the pushed task branch head" if retry is None else
                             "start_tip must be the pushed task branch head or an ancestor of it")
        base = remote_base(clone, spec, tip or None)
    if part.get("base_sha", base) != base:
        raise ValueError("approved base_sha is stale, verify the new tip before updating the permit")
    check_upstream(ctx, spec, base)
    return tip, base


def retained(clone, plan, card):
    """Whether the base clone still has a local task branch, whose worktree must be recovered first."""
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/heads/task/{plan}/{card}"],
                          cwd=clone, capture_output=True, timeout=120).returncode == 0


def retained_work(clone, spec, row):
    """What a dead attempt left in its checkouts of this repository, or "" when it left none.

    A checkout is the receipt's own `worktree`, or any worktree the clone still holds on the card's
    task branch. Staged, unstaged and untracked paths count, and so does a commit no remote has: a
    dead worker may have written all of that before it died, and only its holder may decide what to
    keep. A checkout that cannot be read is retained work too, never an empty one."""
    def git(*args, cwd):
        found = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=120)
        if found.returncode:
            raise ValueError(f"git {args[0]} failed in a retained checkout")
        return found.stdout

    branch = f"refs/heads/task/{spec.plan}/{spec.card}"
    paths = [row["worktree"]] if row.get("worktree") else []
    try:
        for block in git("worktree", "list", "--porcelain", cwd=clone).split("\n\n"):
            fields = dict(line.split(" ", 1) for line in block.splitlines() if " " in line)
            if fields.get("branch") == branch and Path(fields["worktree"]).resolve() != Path(clone).resolve():
                paths.append(fields["worktree"])
        found = []
        for path in dict.fromkeys(paths):
            if not Path(path).exists():
                continue  # A registration whose directory is gone holds no files.
            dirty = [line for line in git("status", "--porcelain=v1", "--untracked-files=all",
                                          cwd=path).splitlines() if line]
            ahead = int(git("rev-list", "--count", f"{row['base_sha']}..HEAD", cwd=path).strip() or 0)
            if dirty or ahead:
                found.append(f"{path} has {len(dirty)} changed paths and {ahead} local-only commits")
            else:
                found.append(f"{path} is a clean checkout still registered; release it first")
        return "; ".join(found)
    except (ValueError, OSError, subprocess.SubprocessError, KeyError) as exc:
        return f"checkout unreadable ({type(exc).__name__})"


def reaches(clone, older, newer):
    """Whether `older` is `newer` or one of its ancestors, in the clone's fetched history."""
    return subprocess.run(["git", "merge-base", "--is-ancestor", older, newer], cwd=clone,
                          capture_output=True, timeout=120).returncode == 0


def fork_point(part, clone, spec, tip, base, retry, integrate):
    """Where the preserved task branch joins the destination. The fetched branch must still hold
    the granted `start_tip` and must not predate the destination unless the grant allows a clean
    integration."""
    fork = retry_fork(clone, spec, tip, base)
    start = part.get("start_tip")
    if start is not None and tip != start and not reaches(clone, start, tip):
        raise ValueError("start_tip must be the pushed task branch head or an ancestor of it")
    if fork != base and not integrate:
        raise ValueError("preserved task branch predates the destination, grant integration clean or "
                         "integrate it before the retry" if retry is not None else
                         "start_tip predates the destination, grant integration clean or merge the "
                         "destination into it first")
    return fork


def remote_task_tip(clone, spec):
    """The task branch a previous attempt pushed, or "" when it has none."""
    _check_base_clone(clone, spec)
    branch = f"refs/heads/task/{spec.plan}/{spec.card}"
    refs = command("git", "ls-remote", "--heads", "origin", branch, cwd=clone)
    if not refs:
        return ""
    match = re.fullmatch(r"([0-9a-f]{40})\s+" + re.escape(branch), refs)
    if not match:
        raise ValueError("ambiguous remote task branch")
    return match[1]


# --------------------------------------------------------------------------- safe retry
#
# The lane's approved assignment may delegate one automatic retry (`Authority safe_retry: 1`, part of the approved
# maximum). It is the retry an issuer's single-use `retry_after` ruling grants, for exactly one situation: the
# card's latest holder is cleanly released on the board and its receipts show a verified death with no worker,
# charge, head or kept work behind it, and the retry itself spends nothing. It is spent once per card and
# generation by an atomic create, so a second claimant, a second retry of the retry, a charged, unknown or
# unreconciled predecessor and a crash between the marker and the receipt all leave the card for the issuer's
# own ruling and the existing reconciliation.

def safe_retry_marker(state_dir, authority, key):
    """The file whose existence is this generation's one safe retry of `key` being spent."""
    name = f"{authority['lane']}.g{authority['generation']}.{hashlib.sha256(key.encode()).hexdigest()[:16]}.json"
    return Path(state_dir) / "authority" / "safe-retry" / name


def safe_retry_spent(state_dir, authority, key):
    """What the marker records, or None while the retry is unspent. A marker that cannot be read whole (created,
    not yet written, or damaged) is a spent retry with nothing recorded."""
    target = safe_retry_marker(state_dir, authority, key)
    if not target.exists():
        return None
    try:
        found = json.loads(target.read_text())
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def consume_safe_retry(state_dir, safe, holder):
    """Spend the card's one safe retry for `holder`, atomically: exactly one caller of all that race for it
    creates the marker. Returns the token that may give it back; refuses when it is already spent."""
    authority, key = safe["authority"], safe["key"]
    target = safe_retry_marker(state_dir, authority, key)
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    token = uuid.uuid4().hex
    try:
        handle = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"{key}: this generation's one safe retry is already spent") from None
    with os.fdopen(handle, "w") as opened:
        json.dump(dict(card=key, lane=authority["lane"], generation=authority["generation"], prior=safe["prior"],
                       holder=holder, token=token, created=datetime.now(timezone.utc).isoformat()), opened)
    return token


def give_back_safe_retry(state_dir, safe, token):
    """Unspend a retry whose claimant never claimed anything. Only the marker this token wrote is removed."""
    target = safe_retry_marker(state_dir, safe["authority"], safe["key"])
    found = safe_retry_spent(state_dir, safe["authority"], safe["key"])
    if found and found.get("token") == token:
        target.unlink(missing_ok=True)


def safe_retry_journal(state_dir, key, prior=None):
    """Why the receipts do not show the card's latest attempt as a verified, uncharged, fully reconciled death,
    or None when they do: every receipt of the card is terminal; the latest (`prior`'s, when named) is DIED and
    leaves no head awaiting proof, no kept unpushed work, no unreconciled native result and no recovery in
    progress; and no ledger attempt of its holder is open or charged."""
    rows = [row for row in receipts(state_dir) if f"{row['plan']}/{row['card']}" == key]
    if not rows:
        return "the journal holds no receipt of the predecessor"
    latest = max(rows, key=lambda row: row.get("updated") or "")
    if prior is not None and latest["holder"] != prior:
        return f"the latest receipt is {latest['holder']}'s, not {prior}'s"
    for row in rows:
        if active := [r for r in attempt_rows(row) if r["status"] in ACTIVE]:
            return f"{active[0]['holder']} receipt is {active[0]['status']}"
    if latest["status"] != DIED or latest.get("recovery"):
        return f"{latest['holder']} receipt is {latest['status']}, not one reconciled death"
    for row in attempt_rows(latest):
        if "head_sha" in row or row.get("worktree") or native_stranded(row):
            return f"{latest['holder']} left a head, kept work or a native result to reconcile"
        ledger = receipt_ledger(row)
        if ledger is None:
            continue  # No ledger names a worker of this route: nothing was reserved or charged.
        try:
            attempts = json.loads(ledger.read_text()).get("attempts", {})
        except (OSError, ValueError, AttributeError):
            return f"the ledger {ledger} is unreadable, so a charge cannot be ruled out"
        for attempt_id, entry in attempts.items():
            if entry.get("label") != latest["holder"]:
                continue
            if entry.get("state") != "settled":
                return f"{attempt_id} is {entry.get('state')}: an unsettled charge"
            if entry.get("charge"):
                return f"{attempt_id} was charged {entry['charge']}"
    return None


def safe_retry_released(ctx, board, key, chain):
    """Why the plan board does not show the card's latest holder cleanly RELEASED, or None when it does: nobody
    holds the card, and the holder's own latest RESERVATION is answered by a RELEASE that names it, sent by a
    role that may release, on a card the board has not closed."""
    plan, card = key.split("/")
    prior, reserved = chain[-1]
    if (held := dev._dev_open_reservation(ctx, board, card)) is not None:
        return f"{held} still holds {card} on the board"
    entries = dev._dev_holder_reservations(ctx, board, card, prior)
    if not entries or (entries[-1][0].get("id") or 0) != reserved:
        return f"{prior}'s latest reservation is not the board's"
    if entries[-1][1] is None:
        return f"{prior}'s reservation has no RELEASE"
    posts = dev._dev_board_posts(dev._dev_comments(ctx, board))
    if card in dev._dev_board_closures(posts, ctx.number):
        return "the card is already closed on the board"
    answer = next((post for post in posts if str(post["id"]) == entries[-1][1]), None)
    if (answer is None or answer["kind"] != "RELEASE"
            or dev._dev_release_holder("RELEASE", card, answer["body"]) != prior
            or not dev._dev_release_role(ctx.workspace, ctx, answer["sender"])):
        return f"{prior}'s reservation is not answered by its own RELEASE from a releasing role"
    return None


def safe_retry_open(permit, state_dir, key):
    """Whether this pass may treat `key`'s spent delivery as a card to retry: the assignment delegates the retry,
    the receipts show a clean predecessor and the retry is unspent. This is the local half; the board, the route
    and the atomic spend are judged where the card is prepared and claimed."""
    authority = (permit or {}).get("authority")
    return bool(authority and permit.get("safe_retry") and state_dir is not None
                and safe_retry_journal(state_dir, key) is None and safe_retry_spent(state_dir, authority, key) is None)


def safe_retry_plan(permit, ctx, board, key, chain, state_dir, *, billable):
    """The one safe retry of `key` the lane's assignment delegates, as `{"prior", "id", "one_off", ...}`, or a
    refusal that names why this card is not eligible. Nothing is spent here: a preview and a pass that is
    refused before its claim leave the retry whole."""
    def refuse(why):
        raise ValueError(f"previous attempt exists, parent must reconcile retry (no safe retry: {why})")

    authority = permit["authority"]
    prior = chain[-1][0]
    if billable:
        refuse("the retry's route spends against a ledger")
    if why := safe_retry_released(ctx, board, key, chain) or safe_retry_journal(state_dir, key, prior):
        refuse(why)
    if (spent := safe_retry_spent(state_dir, authority, key)) is not None:
        refuse(f"this generation's one safe retry of the card is spent ({spent.get('prior', '?')} to "
               f"{spent.get('holder', '?')}); reconcile it")
    return dict(prior=prior, key=key, authority=dict(lane=authority["lane"], generation=authority["generation"]),
                id=f"safe-retry/{authority['lane']}/{authority['generation']}/{key}/{prior}",
                one_off={"retry_after": prior})


def retry_number(ctx, board, key, chain, prior, state_dir, *, basis=None):
    """One supervised attempt after `prior`, a holder the card's board has released: its last holder, or an
    earlier one the board has since moved past.

    A permit written before a released holder's successor ran still names its predecessor (R18 steerable-motion
    141/EX-3: the grant named `-6` while the board had already released `-7`). Naming any holder of the card
    that nobody holds now admits the same one attempt under the next holder number, so a permitted retry heals
    instead of stalling the card until someone edits the permit. A name the board never recorded, a card
    someone still holds, and an active receipt refuse exactly as before."""
    plan, card = key.split("/")
    journal = guarded_recovery(state_dir, plan, card, basis)
    if journal and (not basis["replace"] or recovery_board(ctx, board, card, basis) != journal["release"]):
        raise ValueError("exact board RELEASE required before replacement")
    if not isinstance(prior, str) or prior not in [holder for holder, _ in chain]:
        raise ValueError("retry_after must name a holder of the card on the board")
    held = dev._dev_open_reservation(ctx, board, card)
    if held is not None:
        raise ValueError(f"release {held} on the board before a retry")
    for row in receipts(state_dir):
        if (row["plan"], row["card"]) == (plan, card) and row["status"] in ACTIVE:
            raise ValueError(f"{row['holder']} receipt is {row['status']}, reconcile and archive it before a retry")
    numbers = [int(m[1]) for holder, _ in chain if (m := re.search(r"-e?(\d+)$", holder))]
    return max(numbers + [len(chain)]) + 1


def reserved_start(ctx, board, key, chain, holder, state_dir, *, basis=None):
    """A first start under `holder`'s own reservation (the grant's `holder`): the card's last and
    still-open holder on the board, one no worker of this state directory ever started, and no
    earlier holder of the card still active. Everything else refuses as a retry would.

    The one recovery of a holder whose runner died is the same start: its receipt is DIED
    (`recover_runners`) and its reservation is still open. The board may then show the holder as
    started, since that earlier start was acknowledged. Returns the number of same-holder
    recoveries before this start."""
    plan, card = key.split("/")
    journal = guarded_recovery(state_dir, plan, card, basis)
    if journal and (basis["replace"] or recovery_board(ctx, board, card, basis) is not None):
        raise ValueError("exact open reservation required before restart")
    if not isinstance(holder, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", holder):
        raise ValueError("holder must name the reserved holder, e.g. timeline-fit-136-SWN-5b-e1")
    if not chain or chain[-1][0] != holder:
        raise ValueError("holder must name the card's last holder on the board")
    if dev._dev_open_reservation(ctx, board, card) != holder:
        raise ValueError(f"the board no longer holds {card} for {holder}; claim it again before a first start")
    target = state_dir / (holder + ".json")
    died = json.loads(target.read_text()) if target.exists() else {}
    if died and (str(died.get("plan")) != plan or died.get("card") != card):
        raise ValueError(f"{holder}: local receipt belongs to a different card")
    if died.get("status") == DIED and died.get("recovery"):
        raise ValueError(f"{holder} died again after its recovery; release it on the board and grant retry_after")
    states = dev._dev_holder_states(dev._dev_board_posts(dev._dev_comments(ctx, board)), ctx.number,
                                    board_orchestrators(ctx), None)
    expected = STARTED_STATES if died.get("status") == DIED else {"unstarted"}
    if not any(s["card"] == card and s["holder"] == holder and s["state"] in expected for s in states):
        raise ValueError(f"{holder} already started on the board; reconcile that attempt before any retry")
    for row in receipts(state_dir):
        if (row["plan"], row["card"]) != (plan, card) or row["status"] not in ACTIVE:
            continue
        if row["holder"] == holder and never_started(row):
            # CLAIMED precedes the worker's first ACK. A second tick must not
            # mistake a slow (or unverifiable) departing pass for a dead one.
            if modal.liveness(row.get("runner")) == modal.GONE:
                continue
            raise ValueError(f"{holder} admission still active or unverified")
        raise ValueError(f"{row['holder']} receipt is {row['status']}, reconcile and archive it before a first start")
    return int(died.get("status") == DIED)


def retry_fork(clone, spec, tip, base):
    """Where the preserved task branch joins the current destination."""
    branch = f"task/{spec.plan}/{spec.card}"
    target = runner.records_start_ref(spec.repo, spec.plan_branch).removeprefix("origin/")
    is_pin = bool(re.fullmatch(r"[0-9a-f]{40}", target))
    refspecs = [f"+refs/heads/{branch}:refs/remotes/origin/{branch}"]
    if not is_pin:
        refspecs.append(f"+refs/heads/{target}:refs/remotes/origin/{target}")
    command("git", "fetch", "--quiet", "--no-tags", "origin", *refspecs, cwd=clone)
    if is_pin and subprocess.run(["git", "cat-file", "-e", f"{target}^{{commit}}"], cwd=clone,
                                 capture_output=True, timeout=120).returncode:
        command("git", "fetch", "--quiet", "--no-tags", "origin", cwd=clone)
    if command("git", "rev-parse", f"refs/remotes/origin/{branch}", cwd=clone) != tip:
        raise ValueError("preserved task branch moved, verify it before a retry")
    return command("git", "merge-base", tip, base, cwd=clone)


def command(*argv, cwd=None):
    return subprocess.run(argv, cwd=cwd or ROOT, check=True, capture_output=True, text=True,
                          timeout=120).stdout.strip()


def rest(*argv, cwd=None):
    """One plain REST `gh api` call with its JSON body decoded here: no `--jq` or `--paginate`, which
    a restricted `gh` shim may refuse where it serves `gh api <endpoint>`. A body that is not JSON
    fails, naming the call."""
    body = command("gh", "api", *argv, cwd=cwd)
    try:
        return json.loads(body)
    except ValueError:
        raise ValueError(f"gh api {shlex.join(argv)} returned a body that is not JSON") from None


def current():
    # A dedicated checkout. Never update or reset an operator's working directory.
    if (os.getenv(REPOSITORY_ENV) is not None or repository_identity(ROOT) != runner.RECORDS_PROOF_REPO
            or command("git", "status", "--porcelain")
            or command("git", "rev-parse", "HEAD") != dev._dev_remote_tip(runner.RECORDS_PROOF_REPO, "main")):
        raise ValueError("run in a clean astrid-dev checkout at the current main SHA")


REFRESH_ENV = "ASTRID_DISPATCH_REFRESHES"
REFRESH_AUTHORITY_ENV = "ASTRID_DISPATCH_AUTHORITY_SHA256"
REFRESH_LIMIT = 1


class RefreshDeferred(Exception):
    """Main kept moving through every refresh of one command. Nothing was claimed, posted or
    launched, so the pass is not a failure: the next pass retries on a controller its scheduler
    has pulled."""

    def __init__(self, reason, changed=()):
        super().__init__(reason)
        self.changed = changed


def refresh_count(warn=True):
    """How many times this command has fast-forwarded its own checkout. Only the rerun sets
    ASTRID_DISPATCH_REFRESHES. A value that is not a number, or is below 0, counts as none, with a
    warning: the scheduler's environment never fails a pass that has already run. A pass reads its
    count first, in `main`, and warns there; the read before a fast-forward is quiet, so one pass
    warns once."""
    done = os.environ.get(REFRESH_ENV, "0")
    try:
        count = int(done)
    except ValueError:
        count = -1
    if count >= 0:
        return count
    if warn:
        print(f"{REFRESH_ENV}={done!r} is not a number of refreshes, counting 0", file=sys.stderr, flush=True)
    return 0


def refreshed(done):
    """What a pass reports when the dispatcher itself fast-forwarded its checkout onto new code:
    the HEAD it then ran on, and how many of its own fast-forwards it took. A scheduler that
    compares the checkout's HEAD before and after a pass takes `head` as its next snapshot. That
    change is the pass's own, made to origin main before anything was claimed: never a mismatch."""
    return {"controller": dict(head=command("git", "rev-parse", "HEAD"), refreshed=done)} if done else {}


def check_refresh_authority(fingerprint):
    """A rerun after a controller fast-forward must be the same assignment: the digest the first run carried is
    compared with the one the new code just read, so rights that changed in between refuse."""
    if os.environ.get(REFRESH_AUTHORITY_ENV, fingerprint) != fingerprint:
        raise ValueError("the lane's assignment changed while the controller refreshed")
    return fingerprint


def current_or_refresh(fingerprint):
    """`current`, for use only before any side effect. A clean dedicated `main` strictly behind
    origin/main is fast-forwarded and the same command runs again on the new code. Every other
    state still refuses. The rerun carries the assignment's digest: rights that changed in between refuse."""
    check_refresh_authority(fingerprint)
    try:
        current()
    except ValueError:
        fast_forward(fingerprint)  # Replaces this process when it can refresh.
        raise


def fast_forward(fingerprint):
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=120)

    # The same refusals as `current`: an operator's directory, another repository or a dirty tree.
    if (os.getenv(REPOSITORY_ENV) is not None or repository_identity(ROOT) != runner.RECORDS_PROOF_REPO
            or command("git", "status", "--porcelain")
            or git("symbolic-ref", "--quiet", "HEAD").stdout.strip() != "refs/heads/main"):
        return
    head = command("git", "rev-parse", "HEAD")
    tip = dev._dev_remote_tip(runner.RECORDS_PROOF_REPO, "main")
    if not tip or tip == head:
        return
    done = refresh_count(warn=False)  # A pass already warned: it reads its count first.
    command("git", "fetch", "--quiet", "--no-tags", "origin", "+refs/heads/main:refs/remotes/origin/main")
    target = command("git", "rev-parse", "refs/remotes/origin/main")
    # Strictly behind: the checkout and the main tip just read are both in the fetched main.
    if (target == head or git("merge-base", "--is-ancestor", head, target).returncode
            or git("merge-base", "--is-ancestor", tip, target).returncode):
        return
    # Only a proven fast-forward can count toward the bounded last-good path.
    if done >= REFRESH_LIMIT:
        changed = command("git", "diff", "--no-renames", "--name-only", head, target, "--").splitlines()
        raise RefreshDeferred(f"main kept moving across {REFRESH_LIMIT} controller refreshes, retry next pass",
                              changed)
    command("git", "merge", "--ff-only", "--quiet", target)
    if command("git", "rev-parse", "HEAD") != target or command("git", "status", "--porcelain"):
        raise ValueError("controller fast-forward did not leave a clean main, inspect the checkout")
    # The code just fetched may pin an Otto this Python does not have yet: install it before the
    # rerun imports the new code, so one lane's pin bump never breaks a cron pass (RM#1/8093570591).
    if (problem := otto_pin_problem()):
        print(f"{problem}; installing otto.toml's pin before rerunning", file=sys.stderr, flush=True)
        if (problem := install_pinned_otto()):
            raise ValueError(f"{problem} (the fast-forward landed a pin bump that did not install)")
    print(f"controller fast-forwarded {head[:12]}..{target[:12]}, rerunning "
          f"({done + 1}/{REFRESH_LIMIT})", file=sys.stderr, flush=True)
    sys.stdout.flush()
    # The same interpreter options, script and arguments. Only the refresh count changes.
    original = getattr(sys, "orig_argv", None) or [sys.executable, *sys.argv]
    os.execve(sys.executable, [sys.executable, *original[1:]],
              dict(os.environ, **{REFRESH_ENV: str(done + 1), REFRESH_AUTHORITY_ENV: fingerprint}))


# One command may fast-forward its own checkout REFRESH_LIMIT times and rerun. That bound is 1: a
# `--native-parent` pass that fast-forwarded twice wedged 14m50s and dispatched zero X rows, each
# rerun re-walking the board (RM#22/8174339710). A pass that would fast-forward a second time defers
# instead, and after DEFER_LIMIT passes in a row have deferred on one scope (issue #6467: three
# refreshes, zero starts) the next admits on the checkout it has — its last-good base — naming it.
DEFER_LIMIT = 3


def deferral_scope(args):
    """The ordinary and native passes share a lane but cannot do each other's work."""
    target = pass_record(args)
    route = pass_transport(args)
    return target if route == "cli" else target.parent / route / target.name


def unrelated_landings(args, changed, jobs=()):
    """Only allow last-good admission past progress in other lanes' plan records."""
    if not changed:
        return True
    projects = re.escape(get_workspace().relative_path("projects").as_posix())
    numbers = set()
    for path in changed:
        match = re.fullmatch(projects + r"/([0-9]+)-[^/]+/(?:plan|tasks)\.md", path)
        if not match:
            return False
        numbers.add(int(match[1]))
    _, text, _ = scope(args)
    plans, _, _, _ = dev._dev_lane_limits(text)
    if not plans or not numbers.isdisjoint(map(int, plans)):
        return False
    workspace = load_workspace(ROOT, validate_registrations=False)
    active, _ = dev._dev_split_active_plans(workspace, plans)
    if not active:
        return False
    release = context(active[0]).release
    page = ROOT / get_workspace().relative_path("releases") / f"{release}.md"
    if dev._dev_account_cap(page.read_text(encoding="utf-8")) is not None:
        return False  # Other lanes' open writers can change this lane's capacity.
    for job in jobs:
        ctx = context(job.spec.plan)
        upstream = []
        dev._dev_dependencies(ctx, dev._dev_task_row(ctx, job.spec.card), cross_plan=upstream)
        if not numbers.isdisjoint(int(n) for n, _ in upstream):
            return False
    return True


def deferrals_path(target):
    """Where one scope counts the passes that have deferred in a row: beside its pass record, and not a
    `*.json` file in the passes folder, so no reader of pass records, detached passes or receipts sees it."""
    return target.with_suffix(".deferred")


def deferrals(target):
    """How many passes in a row have deferred on this scope. None (0) when no pass ever has: a count that
    is missing, unreadable or not a whole number is none, and a pass that runs clears it again."""
    try:
        return int(json.loads(deferrals_path(target).read_text())["deferred"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def clear_deferrals(target):
    """Forget a run of deferrals: the pass that calls this ran on its checkout, current or last-good, so
    the next run of passes counts from zero. A scope that has deferred nothing has no count to clear."""
    path = deferrals_path(target)
    if path.exists():
        with record_lock(target):
            path.unlink(missing_ok=True)


def defer_or_admit(args, reason):
    """Count this pass's deferral on its scope and decide it (#6467). While fewer than `DEFER_LIMIT`
    passes have deferred in a row, the pass defers as it always has. At the limit the run of deferrals is
    cleared and the pass admits on the checkout it has, naming it: every permit, brief, lane, review, cost
    and one-writer check is unchanged, and only the checkout read here is stale. Returns the reason it
    admitted, or None while its caller must defer."""
    target = deferral_scope(args)
    with record_lock(target):
        count = deferrals(target) + 1
        if count < DEFER_LIMIT:
            save(deferrals_path(target), dict(deferred=count, reason=reason,
                                              since=datetime.now(timezone.utc).isoformat()))
            return None
        deferrals_path(target).unlink(missing_ok=True)
    return f"admitted on {command('git', 'rev-parse', 'HEAD')[:12]} after {count} deferred passes: {reason}"


def admit_or_defer(args, fingerprint, jobs=()):
    """`current_or_refresh`, bounded across passes (#6467). A clean dedicated `main` strictly behind
    origin/main is fast-forwarded and the same command reruns, at most `REFRESH_LIMIT` times per command.
    A main that outruns those refreshes had every pass defer and nothing start, so after `DEFER_LIMIT`
    deferred passes this one admits on its last-good base instead and names it in the pass's report.
    Returns that reason, or None for a checkout that is current (or was just replaced by its rerun)."""
    try:
        current_or_refresh(fingerprint)
    except RefreshDeferred as exc:
        if not args.execute or not unrelated_landings(args, exc.changed, jobs):
            raise
        admitted = defer_or_admit(args, str(exc))
        if admitted is None:
            raise
        print(f"STALE {pass_record(args).stem}: {admitted}", file=sys.stderr, flush=True)
        return admitted
    return None


@contextlib.contextmanager
def records_checkout():
    """A throwaway local clone of ROOT to run one transition in, named by its path. Whatever the
    transition writes stays in the temporary directory: nothing here is committed, pushed or opened."""
    with tempfile.TemporaryDirectory(prefix="dispatch-") as tmp:
        path = Path(tmp) / "records"
        # A forced local clone aborts on EXDEV when the controller and TMPDIR sit on
        # different mounts. Copy the objects locally so a claim still needs no network.
        command("git", "clone", "--quiet", "--local", "--no-hardlinks", str(ROOT), str(path))
        # `--local` points the clone's origin at ROOT's filesystem path, which
        # workspace.repository_identity() refuses, so a transition that reads the workspace identity
        # (`task-claim` does) failed on every programmatic claim. Carry ROOT's own origin URL across
        # verbatim — a ROOT without one is left exactly as it is.
        try:
            origin = command("git", "config", "--get", "remote.origin.url")
        except subprocess.CalledProcessError:
            origin = ""
        if origin:
            command("git", "remote", "set-url", "origin", origin, cwd=path)
        yield path


def _claim_refusal_summary(receipt):
    """Lead with the refusal cause rather than trailing governing-rule URLs."""
    items = list(getattr(receipt, "missing", ()) or ()) + list(getattr(receipt, "errors", ()) or ())
    if items:
        cleaned = [re.sub(r"\s*—\s*governing rule:.*$", "", str(item)).strip() for item in items]
        text = "; ".join(part for part in cleaned if part)
        if text:
            return text[:240]
    return receipt.render()[:240]


def claim(jobs, session, state_dir, *, outcome=None, authorize=None):
    """Claim each fresh holder on its own plan board, and publish nothing else: the RESERVATION post
    is the claim, and `_dev_open_reservation`, `_dev_admission_row` and `task ready --held` already
    read it. A claim opened a `Record <lane> reservations` PR per lane per pass — its whole content
    the transitory `holder:` cells — so a claim now opens no PR at all, and `progress_pr` stays for
    the deliveries that must land a record on `main`: an acceptance and its closure.

    A first start under the holder's own reservation (`Job.reserved`) claims nothing: the pass only
    verifies the reservation the board already holds, and writes nothing anywhere.

    `authorize(job)` runs before each job's own effects and again, bound to that job alone, at the moment its
    reservation is applied (`dispatch_guard`), so a stop or a withdrawn ruling that lands after planning still
    reaches the write. A refusal that belongs to one job's plan or ruling (`PlanRefused`) drops that job
    (`outcome["refused"]`) and leaves its siblings; any other refusal, and any write whose outcome is not
    known, stops the batch."""
    if outcome is not None:
        outcome["tracked"] = True
        outcome.setdefault("refused", [])
    reservations = []
    if len({job.holder for job in jobs}) != len(jobs):
        raise ValueError("duplicate holder across claims")

    local = {}

    def judged(job):
        """The check bound to `job` while its reservation is applied; its plan-local refusal is kept apart."""
        def check():
            try:
                return authorize(job)
            except PlanRefused as exc:
                local[job.holder] = exc
                raise
        return check

    def drop(job, exc):
        if outcome is None:
            raise exc
        outcome["refused"].append((job, exc))

    def reserve(ws):
        for job in jobs:
            if authorize is not None:
                try:
                    authorize(job)
                except PlanRefused as exc:
                    drop(job, exc)
                    continue
            s = job.spec
            target = receipt_path(state_dir, job)
            existed = target.exists()
            posted = None
            if operation := check_attempt(state_dir, job, require_active=True):
                check_claim_basis(state_dir, job)
                if job.recovery_basis is not None:
                    journal = guarded_recovery(state_dir, s.plan, s.card, job.recovery_basis)
                    with dev._dev_reads_once():
                        ctx = context(s.plan)
                        release = recovery_board(ctx, dev._dev_board(ctx), s.card, job.recovery_basis)
                    if release != journal["release"]:
                        raise ValueError("board custody changed before recovery start")
                    target_recovery = recovery_path(state_dir, s.plan, s.card)
                    # A lost result cannot turn this successor intent into a second launch.
                    save(target_recovery, dict(journal, phase="start_pending",
                                               successor={"holder": job.holder, "generation": job.generation}))
                target_operation = attempt_path(state_dir, s.plan, s.card)
                save(target_operation, dict(operation, claim_intent=True))
            record(state_dir, job, "CLAIMING")
            if outcome is not None:
                outcome["touched"].append(job)
            if not job.reserved:
                with (dispatch_guard.checking(judged(job)) if authorize is not None else contextlib.nullcontext()):
                    receipt = invoke(ws, "task-claim", [s.plan, s.card, "--session", session, "--holder", job.holder])
                if not receipt.ok:
                    if not getattr(receipt, "posted", None) and not existed:
                        target.unlink(missing_ok=True)
                        if outcome is not None and job in outcome["touched"]:
                            outcome["touched"].remove(job)
                    if job.holder in local and not getattr(receipt, "posted", None):
                        drop(job, local[job.holder])  # refused at the write itself: nothing was posted
                        continue
                    raise ValueError(f"claim refused for {s.plan}/{s.card}: {_claim_refusal_summary(receipt)}")
                reservations.extend(receipt.posted)
                posted = next(iter(receipt.posted), None) if len(receipt.posted) == 1 else None
            with dev._dev_reads_once():
                found = check_holder(job)
                if found and job.generation:
                    check_attempt_board(state_dir, job, *found, bind=True, posted=posted)

    if all(job.reserved for job in jobs):
        # A fresh read after preparation, shared only by this read-only batch.
        # Fresh claims below mutate the board and must observe their own posts.
        with dev._dev_reads_once():
            reserve(None)
        return None
    with records_checkout() as path:
        reserve(load_workspace(path, validate_registrations=False))
    # The claim's own board post, for the pass report and each card's receipt: the claim's record.
    return reservations[0] if reservations else None


def open_progress_pr(repo, lane):
    """The lane's open progress PR — number, head ref and URL — or None.

    Progress PRs are named `progress/<lane>-<hex>`, so the head branch itself names the lane and an
    older pass's PR is never mistaken for another lane's. Each pass clones local main and branches
    fresh, so once main advances an older progress PR is dirty and can never auto-merge; reusing the
    lane's one open PR (rather than opening another) is what stops them piling up.

    Plain REST pages, decoded here: a restricted `gh` shim may refuse the `--paginate` and `--jq`
    forms where it serves `gh api <endpoint>`. Oldest first, so a PR opened while the pages are read
    lands on a later page instead of shifting the ones still to be read. A hundred full pages are not
    read as a lane without a PR of its own."""
    prefix = f"progress/{lane}-"
    rows = []
    for page in range(1, 101):
        pulls = rest(f"repos/{repo}/pulls?state=open&base=main&per_page=100&page={page}"
                     "&sort=created&direction=asc")
        rows += [pull for pull in pulls if str(pull["number"]).isdigit() and pull["head"]["ref"].startswith(prefix)]
        if len(pulls) < 100:
            break
    else:
        raise ValueError("open pull requests to main fill 100 pages of 100: the lane's progress PR cannot be "
                         "found among them")
    if not rows:
        return None
    pr = max(rows, key=lambda pull: int(pull["number"]))
    return {"number": int(pr["number"]), "ref": pr["head"]["ref"], "url": pr["html_url"]}


def pr_to_open(repo, head, base, exc=None, *, draft_at=None):
    """The record of a pull request a pass could not open — `PR to open: <repo> <head> -> <base>`, then
    why `gh` was refused. The branch is pushed; the Lead opens the PR from this line. A pack PR is
    found again only as a draft at the exact pushed head, so its line says so (`draft_at`)."""
    return (f"PR to open: {repo} {head} -> {base}" + (f" (draft at {draft_at})" if draft_at else "")
            + (f" ({reason(exc)})" if exc else ""))


def patch_ids(clone, *argv):
    """The stable patch IDs (`git patch-id --stable`) of the patch `git argv` prints: one per commit
    for a log, one for a diff, none for no change."""
    patch = command("git", *argv, cwd=clone)
    done = subprocess.run(["git", "patch-id", "--stable"], cwd=clone, input=patch, check=True, capture_output=True,
                          text=True, timeout=120)
    return {line.split()[0] for line in done.stdout.splitlines()}


def landed(clone, branch):
    """Whether the records of the branch are already on main, read without ancestry: this repository
    lands pull requests by squash commit, which leaves their branches on origin outside main's history.
    A commit on origin's main since the merge-base with the same stable patch ID as the branch's whole
    diff is that squash commit. So is a closed pull request GitHub lists for that head, merged or not,
    which also covers a landing whose context lines main had changed first. A listing the host refuses
    leaves the patch IDs as all this pass can read."""
    # FETCH_HEAD stays the branch's tip: the pass switches to it once the branch is found reusable.
    command("git", "fetch", "--quiet", "--no-write-fetch-head", "origin", "+refs/heads/main:refs/remotes/origin/main",
            cwd=clone)
    base = command("git", "merge-base", "origin/main", "FETCH_HEAD", cwd=clone)
    files = [line for line in command("git", "diff", "--name-only", base, "FETCH_HEAD", cwd=clone).splitlines()
             if line]
    if files and patch_ids(clone, "diff", base, "FETCH_HEAD") & patch_ids(
            clone, "log", "--no-merges", "--patch", f"{base}..origin/main", "--", *files):
        return True
    repo = runner.RECORDS_PROOF_REPO
    try:
        closed = rest(f"repos/{repo}/pulls?state=closed&head={repo.partition('/')[0]}:{branch}&per_page=100",
                       cwd=clone)
    except subprocess.CalledProcessError as exc:
        if not runner.refused(exc):
            raise
        return False
    return any(pull["head"]["ref"] == branch for pull in closed)


def unopened_branch(clone, remembered, lane):
    """The branch a pass pushed when GitHub refused the progress PR (`remembered`, kept in the lane's
    state directory), when a pass that again cannot open one should record on it, so the Lead keeps one
    PR to open: it is a progress branch of this lane, is still on origin, has not landed, still merges
    cleanly into main and still holds records of its own. None otherwise. A record that names any other
    branch, or one whose records have landed, is dropped and the pass cuts a fresh branch from main:
    a release that restores a landed branch's row on main would otherwise have the trial merge read
    its old claim as records still to land, and record a holder main has released again."""
    try:
        branch = json.loads(remembered.read_text())["branch"]
    except FileNotFoundError:
        return None
    if not branch.startswith(f"progress/{lane}-"):
        remembered.unlink(missing_ok=True)  # Another lane's, a task's or main's: never recorded on.
        return None
    if not command("git", "ls-remote", "--heads", "origin", f"refs/heads/{branch}", cwd=clone):
        return None  # Gone: deleted once its PR merged.
    command("git", "fetch", "--quiet", "origin", f"refs/heads/{branch}", cwd=clone)
    try:
        tree = command("git", "merge-tree", "--write-tree", "HEAD", "FETCH_HEAD", cwd=clone).split()[0]
    except subprocess.CalledProcessError:
        return None  # It no longer merges cleanly into main.
    if tree == command("git", "rev-parse", "HEAD^{tree}", cwd=clone) or landed(clone, branch):
        remembered.unlink(missing_ok=True)  # Its records are on main already.
        return None
    return branch


def progress_pr(jobs, change, transition, state_dir):
    """One open progress PR per lane. When the lane already has one, its branch is reused — the new
    pass is based on that PR's own head and pushes onto it, so its records accumulate on one branch
    and the PR updates in place instead of a fresh conflicting draft opening every pass. The board
    stays authoritative; the PR is only a durable record.

    So no pass depends on it. When the host's `gh` refuses outright to list the lane's PRs, or to
    create one by its REST call and by `gh pr create` both — a call the shim does not serve (exit 4),
    an App without pull-request write (HTTP 403) — the branch is still pushed and the pass returns
    `pr_to_open` in place of the URL: the workers start, and the Lead opens the PR. A refused listing
    ends the same way without creating anything, since a PR may already be open. The branch such a
    pass pushed is remembered in the state directory and reused while it still has records to land,
    so repeated refusals leave one branch and one PR to open. Every other failure — a 5xx answer or
    a timeout, which may have created a PR, a refused claim or a failed push — still stops the pass."""
    lane = jobs[0].spec.lane
    repo = runner.RECORDS_PROOF_REPO
    remembered = state_dir / f"progress-{lane}.json"
    existing = lookup = None  # The lane's open PR; the listing GitHub refused.
    try:
        existing = open_progress_pr(repo, lane)
    except subprocess.CalledProcessError as exc:
        if not runner.refused(exc):
            raise
        lookup = exc
    with records_checkout() as path:
        command("git", "remote", "set-url", "origin", f"https://github.com/{repo}.git", cwd=path)
        if existing:
            branch = existing["ref"]
            command("git", "fetch", "--quiet", "origin", f"refs/heads/{branch}", cwd=path)
        else:
            branch = unopened_branch(path, remembered, lane)
        if branch:
            # Base on the branch's own head, not local main: its rows are kept and the push is a
            # fast-forward, so the lane's one PR just advances.
            command("git", "switch", "--quiet", "-c", branch, "FETCH_HEAD", cwd=path)
        else:
            branch = f"progress/{lane}-{uuid.uuid4().hex[:12]}"
            command("git", "switch", "-c", branch, cwd=path)
        transition(load_workspace(path, validate_registrations=False), branch)
        files = {str(context(j.spec.plan).path / "tasks.md") for j in jobs}
        command("git", "add", "--", *sorted(files), cwd=path)
        command("git", "commit", "-m", f"Record {lane} task {change}", cwd=path)
        dispatch_guard.check()
        command("git", "push", "origin", f"HEAD:refs/heads/{branch}", cwd=path)
        if existing:
            remembered.unlink(missing_ok=True)
            return existing["url"]
        title = f"Record {lane} {change}"
        body = ("- [x] **Fix, docs or other** — task progress only.\n\n"
                "Related plans and holders\n\n" + "\n".join(f"- {j.spec.plan} {j.holder}" for j in jobs))
        refused = pr_to_open(repo, branch, "main", lookup)
        if lookup is None:
            try:
                created = create_progress_pr(repo, branch, title, body, path)
            except runner.ProofRefused as exc:
                refused = pr_to_open(repo, branch, "main", exc)
            else:
                remembered.unlink(missing_ok=True)
                return created
        # No listing or answer says a PR exists for this branch: remember it for the next refused pass.
        save(remembered, dict(lane=lane, branch=branch))
        print(f"progress PR refused: {refused}", file=sys.stderr, flush=True)
        return refused


def default_branch(clone):
    """A repository's default branch, read from its clone's remote HEAD: where a PR the Lead opens
    goes, when GitHub refused to say."""
    refs = command("git", "ls-remote", "--symref", "origin", "HEAD", cwd=clone)
    match = re.search(r"^ref: refs/heads/(\S+)\s+HEAD$", refs, re.M)
    if not match:
        raise ValueError("the repository's default branch is unknown: its remote HEAD names no branch")
    return match[1]


def create_progress_pr(repo, branch, title, body, path):
    """The URL of the progress PR opened from a pushed branch. The REST call goes first (GraphQL is
    unavailable from Claude Code cloud sessions); when the host's `gh` declined it outright (exit 4,
    or an HTTP 4xx such as an App token without pull-request write), so nothing was created, `gh pr
    create` follows, which a broker-auth host serves where it declines write `gh api`. Refused there
    too, it raises `ProofRefused`, naming both calls. Any other outcome at either step — a 5xx answer,
    a timeout or an answer that is no PR URL — may have opened a PR: it raises as it is, and no second
    creation follows it."""
    dispatch_guard.check()
    try:
        return rest(f"repos/{repo}/pulls", "--method", "POST", "-f", "base=main", "-f", f"head={branch}",
                    "-f", f"title={title}", "-f", f"body={body}", cwd=path)["html_url"]
    except subprocess.CalledProcessError as exc:
        if not runner.refused(exc):
            raise
        first = exc
    dispatch_guard.check()
    try:
        url = command("gh", "pr", "create", "--repo", repo, "--base", "main", "--head", branch,
                      "--title", title, "--body", body, cwd=path).strip()
    except subprocess.CalledProcessError as fallback:
        if not runner.refused(fallback):
            raise
        raise runner.ProofRefused(f"{reason(fallback)} (after {reason(first)})") from fallback
    if not re.fullmatch(rf"https://github\.com/{re.escape(repo)}/pull/\d+", url, re.I):
        raise ValueError(f"unexpected gh pr create output for {repo}: {url[:120]!r}") from first
    return url


def require_destination_reached(spec, destination, claimed):
    """Refuse to close a card on `claimed` unless it holds the destination branch's head `destination`:
    a commit that is a sibling of the head, ahead on some commits and behind on others, would land as a
    closure the branch does not contain (`107/R1.13`, closed on `9fee650a8` while one ahead and three
    behind `release/19/plan-107`). GitHub's comparison answers without a local fetch."""
    comparison = dev._dev_api("GET", f"/repos/{spec.repo}/compare/{destination}...{claimed}?per_page=1")
    if isinstance(comparison, dict) and comparison.get("status") in {"ahead", "identical"}:
        return
    found = comparison if isinstance(comparison, dict) else {}
    raise ValueError(f"{claimed[:12]} does not contain {spec.plan_branch}@{destination[:12]} "
                     f"({found.get('status', 'unreadable')}: {found.get('ahead_by', '?')} ahead, "
                     f"{found.get('behind_by', '?')} behind); merge the destination into the task branch "
                     "and prove it again before closing the card")


def accept_product(args, permit, row, grant, persist, *, reviewed=False):
    """One bounded step. No waiting on a workflow while holding admission. A reviewed delivery
    (`reviewed`) is accepted on its reviewed head as it is: never through a forward merge and new CI."""
    if "also" in grant or row.get("also"):
        # A holder that wrote several repositories proves them together; the orchestrator accepts
        # that one proof for every repository (`task accept --also-ready-proof`).
        raise ValueError("a card spanning several repositories is accepted by the orchestrator with "
                         "--also-ready-proof, never with accept_sha")
    plan, card, head = row["plan"], row["card"], row["head_sha"]
    spec = card_spec(plan, card, grant["repo"])
    check_managed_receipt(permit, spec, row)
    if direct_main(spec):
        raise ValueError(f"lands directly on {spec.plan_branch}: the orchestrator opens its PR into "
                         "that branch and closes it with task close --pr, never task accept")
    if pack_pr(spec):
        raise ValueError(f"lands by pack PR from pinned {spec.pinned_sha}: draft PR only, "
                         "never task accept, merge or push that base branch")
    branch = f"task/{plan}/{card}"
    selectors = runner.extract_proof_selectors("", spec.proof, spec.repo)
    if (runner.records_proof_route(spec.repo) or spec.repo != row["repo"] or spec.lane != row["lane"]
            or spec.plan_branch != row.get("plan_branch") or spec.board_url != row["board"]
            or grant.get("paths", []) != row["paths"] or grant.get("integration") != "clean"
            or grant["accept_sha"] != head or not re.fullmatch("[0-9a-f]{40}", head)
            or not selectors or not runner.proof_selectors_match(row["selectors"], selectors, repo=spec.repo, scope=spec.scope)
            or grant["claims_left"] != row["claims_left"] or row["claims_left"].casefold() != "none"):
        raise ValueError("need a reviewed product head, unchanged scope, focused proof and no outstanding claims")
    job = SimpleNamespace(spec=spec, holder=row["holder"])
    ctx, board = reservation(job)
    guard_recorded_attempt(args.state_dir, row, job, (ctx, board))
    dispatcher = plan_dispatcher(ctx)
    if not dispatcher or dispatcher["session"] != permit["session"]:
        raise ValueError("wrong dispatcher for task acceptance")
    states = dev._dev_holder_states(dev._dev_board_posts(dev._dev_comments(ctx, board)), ctx.number,
                                    board_orchestrators(ctx), None)
    if not any(s["card"] == card and s["holder"] == job.holder and s["state"] == "proof"
               and row["comment"] == f"{spec.board_url}#issuecomment-{s['ref']}" for s in states):
        raise ValueError("the board no longer awaits this exact proof")
    task = dev._dev_task_row(ctx, card)
    # The card's holder is the board's open RESERVATION, which `reservation` above and `check_holder`
    # in the guard read: a claim publishes no records PR, so `main`'s Progress cell need name no
    # holder, and a cell naming one the board has since released or re-pointed waits for nothing here.
    # `task accept` itself refuses two holders that disagree.
    dev._dev_check_dependencies(ctx, task)
    _, message, proof = dev._dev_worker_ready(ctx.workspace, ctx, board, task, row["comment"])
    if (dev._dev_author(message) != job.holder or (proof[1], proof[2], proof[3]) != (spec.repo, branch, head)
            or proof[5].strip().casefold() != "none"
            or proof[4].strip() != f"{row['selectors']} ({row['run_url']})"
            or row["run_url"] != f"https://github.com/{spec.repo}/actions/runs/{row['run_id']}"):
        raise ValueError("board proof differs from worker receipt")
    clone = args.base_dir / spec.repo.split("/")[1]
    tip = row.get("forward_sha", head)
    base = remote_base(clone, spec, tip)
    if grant.get("base_sha", base) != base or row.get("forward_base", base) != base:
        raise ValueError("pinned base or pending integration moved")
    if reviewed and base != row["base_sha"]:
        raise ValueError("destination moved: join and prove first")
    check_upstream(ctx, spec, base)
    path = f".github/workflows/{runner.DEFAULT_PROOF_WORKFLOW}"
    deadline = time.monotonic() + 60
    # Receipts written before automatic discovery always identified a manual dispatch.
    if not runner.focus_green(spec.repo, branch, head, selectors, row["run_id"], deadline, path,
                              run_attempt=1, event=row.get("proof_event", "workflow_dispatch")):
        return "original proof still running"
    argv = [plan, card, "--session", permit["session"], "--ready-proof", row["comment"]]

    def spend():
        """What this step records, in the same write that moves the row: the acceptance grant the attempt acts
        under (so a fresh tick continues exactly it once its ruling is spent) and the ruling consumed."""
        changes = dict(accept_grant=grant)
        if approval := (permit.get("approvals") or {}).get(f"{plan}/{card}"):
            changes["consumed"] = sorted(consumed_of(args.state_dir, row["holder"]) | {str(approval)})
        return changes

    def guard():
        current()
        found = check_holder(job)
        guard_recorded_attempt(args.state_dir, row, job, found)
        check_live(args, permit, spec)

    if "forward_sha" in row:
        event = row.get("forward_event", "workflow_dispatch")
        run = row["forward_run"]
        stalled = datetime.now(timezone.utc) - datetime.fromisoformat(row["updated"]) > timedelta(minutes=45)
        if event == "push" and run is None:
            # One listing per pass. Do not sleep under admission or push the merge again.
            run = runner.push_focus(spec.repo, branch, tip, selectors, deadline, wait=False)
            if run is not None:
                persist(forward_run=run)
        if run is None or not runner.focus_green(spec.repo, branch, tip, selectors, run, deadline, path,
                                                 run_attempt=1, event=event):
            if stalled:
                raise ValueError("integration proof stalled, inspect the hosted run")
            return "waiting for integration proof"
        argv.extend(["--forward-merge", tip, "--forward-run", str(run)])
    elif base != row["base_sha"]:
        if "base_sha" in grant:
            raise ValueError("cannot move a pinned proof")
        if not args.execute:
            return "proposed integration and focused rerun"
        # The forward merge is a push and its rerun a proof dispatch: the live assignment must permit both.
        require_acceptance(permit, "forward")
        guard()  # the ruling must still stand at this first effect
        persist(status="INTEGRATING", forward_base=base, **spend())
        tip, _ = clean_forward(clone, spec, row["base_sha"], head, base, guard)
        persist(forward_sha=tip)
        if runner.automatic_focus(spec.repo, branch):
            persist(status="PROVING", forward_event="push", forward_run=None)
        else:
            guard()
            run = runner.dispatch_focus(spec.repo, branch, selectors, deadline)
            persist(status="PROVING", forward_run=run)
        return "waiting for integration proof"
    # Whatever tip is accepted, the destination's head must be part of it.
    require_destination_reached(spec, base, tip)
    if not args.execute:
        return "proposed acceptance, revalidate at execution"
    guard()
    # The acceptance merges the task branch (a push) and lands its closure by a progress PR.
    require_acceptance(permit, "accept")
    if remote_base(clone, spec, tip) != base:
        raise ValueError("destination changed before acceptance")
    persist(status="INTEGRATING", **spend())

    def accept(ws, progress_branch):
        guard_recorded_attempt(args.state_dir, row, job)
        persist(closure_branch=progress_branch)
        guard()
        outcome = invoke(ws, "task-accept", argv)
        if not outcome.ok:
            raise ValueError("task accept refused: " + outcome.render()[-240:])
    # After task-accept the reservation is closed. Progress still requires the
    # original permit, but cannot require the now-consumed reservation.
    with dispatch_guard.checking(lambda: check_live(args, permit, spec)):
        pr = progress_pr([job], "acceptance", accept, args.state_dir)
    persist(status="ACCEPTED", landing=tip, closure_pr=pr)
    return "accepted, confirm closure PR lands"


def unacted(row, binding, grant):
    """Why an explicit acceptance grant cannot act on a row of this status: the one unmet condition,
    or None when the row is a proof acceptance takes as it is, a RECONCILE delivery the grant's
    `proof_run` and `review` bind, or an acceptance already recorded."""
    status, reviewed = row["status"], bool(binding) and binding.get("kind") == REVIEWED_DELIVERY
    if reviewed and (differs := ", ".join(
            f"{name} {grant.get(name)!r} (binding: {binding[field]})" for name, field in (
                ("accept_sha", "head_sha"), ("proof_run", "run_id"), ("review", "review"))
            if grant.get(name) != binding[field])):
        return f"grant {differs} differs from the published binding"
    if status in {"READY-PROOF", "PROVING"}:
        if any(name in grant for name in REVIEWED_GRANT[1:]) and not reviewed:
            return (f"proof_run and review bind a RECONCILE delivery, but this receipt is {status}: "
                    "accept its own proof with accept_sha alone")
        return None
    if status != "RECONCILE":
        return (f"receipt is {status}: accept_sha accepts a READY-PROOF or PROVING receipt, or a RECONCILE "
                "receipt with proof_run and review")
    if binding is None:
        missing = [name for name in REVIEWED_GRANT if name not in grant]
        return (f"RECONCILE receipt has no published proof: grant {' and '.join(missing)} beside accept_sha "
                "to accept its reviewed joined head, or bind a dispatched proof with --bind-proof"
                if missing else None)
    if not reviewed:
        return (f"its bound proof is {binding['status']}, not published: rerun --bind-proof to publish it"
                if binding["status"] in {"BOUND", "PUBLISHING"} else
                f"acceptance of its bound proof already refused: {binding.get('reason', '')}")
    return None


def without_ruling(permit, key):
    """The pass's grant with no single-use ruling for card `key`: what an attempt that already spent its own is
    judged against."""
    return dict(permit, **{name: {k: v for k, v in (permit.get(name) or {}).items() if k != key}
                           for name in ("cards", "overlays", "approvals", "oneoffs")})


def continued_acceptance(permit, row):
    """The acceptance grant a forward merge still proving (`PROVING`) continues under, from its own record: once its
    ruling is spent no pass admits it again, yet it must finish exactly as it began, inside the lane's repositories.
    `{}` for anything else. An acceptance cut short (`INTEGRATING`) is deliberately not continued: its write may
    have happened, so it waits for a readback, never an automatic replay."""
    one = row.get("accept_grant")
    if (row["status"] != "PROVING" or not isinstance(one, dict) or "accept_sha" not in one):
        return {}
    if "allowed_repos" in permit and outside_repos(grant_repositories(one) - {None}, permit["allowed_repos"]):
        return {}
    return dict(one)


def acceptance_continues(folder):
    """Whether a receipt or its binding records an acceptance whose forward proof is still running."""
    return any(bound_row(folder, r)[0].get("accept_grant") and bound_row(folder, r)[0]["status"] == "PROVING"
               for r in receipts(folder))


def integrate_ready(args, permit, report):
    """One card per plan at a time. Persist intent before non-repeatable writes. An explicit
    acceptance grant never skips a row of this pass silently: one it cannot act on is refused
    by the one unmet condition."""
    entries = []
    rows = receipts(args.state_dir)
    bindings = {r["holder"]: read_binding(args.state_dir, r) for r in rows}
    busy = {r["plan"] for r in rows if r["status"] == "INTEGRATING"
            or bindings[r["holder"]] and bindings[r["holder"]].get("status") == "INTEGRATING"}
    for receipt in sorted(rows, key=lambda r: r["status"] != "PROVING"):
        row, binding = bound_row(args.state_dir, receipt)
        key = f"{row['plan']}/{row['card']}"
        grant, held = permit_cards(permit).get(key), permit
        if continuing := continued_acceptance(permit, row):
            # A started acceptance is bound to the grant it began under and to the ruling it already spent. A
            # different ruling for the same card is a new admission: never spent here, never substituted, and
            # never what this attempt's live checks compare against.
            grant, held = continuing, without_ruling(permit, key)
        elif grant is None:
            grant = {}
        if (row["lane"] != report["lane"] or (args.plan and str(args.plan) != row["plan"])
                or "accept_sha" not in grant or row["plan"] in busy):
            continue
        bound = bindings[receipt["holder"]]
        if row["status"] == "ACCEPTED" or bound is not None and bound["status"] == "ACCEPTED":
            continue  # This grant already accepted the card.
        try:
            unmet = unacted(row, bound, grant)
            if unmet:
                raise ValueError(unmet)
            if row["status"] not in {"READY-PROOF", "PROVING"}:
                # A RECONCILE delivery binds to its reviewed joined head here.
                bound = bind_reviewed(args, permit, row, grant)
                row, binding = bound_row(args.state_dir, receipt)
                if not args.execute:
                    entries.append(f"{key}: {bound}")
                    continue
                if row["status"] != "READY-PROOF":
                    entries.append(f"{key}: orchestrator: READY-PROOF post not confirmed, inspect the "
                                   "board before the next pass")
                    continue
        except (ValueError, runner.ProofError) as exc:
            report.setdefault("skipped", []).append(refusal(key, exc))
            continue
        busy.add(row["plan"])
        if any(s.startswith(f"REVIEW [{row['plan']}] ") for s in report["attention"]):
            entries.append(f"{key}: orchestrator: independent review due")
            continue

        def persist(**changes):
            row.update(changes, updated=datetime.now(timezone.utc).isoformat())
            if binding is None:
                save(args.state_dir / (row["holder"] + ".json"), row)
            else:
                binding.update(changes, status=row["status"], updated=row["updated"])
                save(binding_path(args.state_dir, row["holder"]), binding)

        try:
            action = accept_product(args, held, row, grant, persist,
                                    reviewed=binding is not None and binding.get("kind") == REVIEWED_DELIVERY)
        except Exception as exc:
            if isinstance(exc, AuthorityRefused) and exc.code == "action":
                # The live assignment no longer permits this effect. Nothing was written; custody stays as it is.
                entries.append(f"{key}: orchestrator: {reason(exc)}")
                continue
            action = "orchestrator: reconcile holder, remote heads, proof and progress before retry"
            if args.execute:
                persist(status="RECONCILE", reason=reason(exc), action=action, escalate_to="orchestrator")
            action += f" ({reason(exc)})"
        entries.append(f"{key}: {action}")
    return entries


def first_overlap(a, b):
    """Return one pair of colliding hints, or None for disjoint writers.

    An absent forecast on either side reserves that entire repository.
    """
    if not a or not b:
        return (a[0] if a else None, b[0] if b else None)
    for x in a:
        left = Path(x)
        for y in b:
            right = Path(y)
            if left == right or left in right.parents or right in left.parents:
                return x, y
    return None


def overlaps(a, b):
    return first_overlap(a, b) is not None


def reservation_conflict(job, active):
    """Explain the first conflict, including earlier admissions in this pass."""
    for child in job.repositories:
        for row in active:
            if child.spec.repo != row["repo"]:
                continue
            pair = first_overlap(child.forecast, row["paths"])
            if pair is not None:
                return dict(repo=row["repo"], holder=row["holder"], status=row["status"],
                            requested=pair[0], reserved=pair[1])
    return None


# Files a runner writes into the shared state root that are not dispatcher records: a runner's raw
# event stream (`*.events.json`, JSONL) and a launcher's descriptor (`launch-*.json`). A pass skips
# them rather than parsing them, so a foreign file in a state root two harnesses share cannot stop
# the dispatcher. Every other `*.json` in the folder is a record: whatever is not JSON raises, so a
# receipt is never dropped for being unreadable.
NOT_A_RECORD = ("*.events.json", "launch-*.json")


def read_record(path):
    """One saved JSON record, read as its own file. A record that is present but unreadable — not
    JSON, or two objects where one record belongs — raises a clean refusal naming the file, never a
    bare `json` traceback, so a pass that reads its own record advertises the fault instead (#6579)."""
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise json.JSONDecodeError(f"{path}: not a readable JSON record ({exc.msg})", exc.doc, exc.pos) from None
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path}: not a readable JSON record ({exc})") from None


def state_json(folder):
    """Each `*.json` object saved directly in `folder`, in name order, except `<holder>.binding.json`
    sidecars, which read_binding reads on their own, and a runner artifact (`NOT_A_RECORD`), which is
    not a record. Whatever else is not JSON raises a clean refusal naming the file, never a bare
    `json` traceback: a receipt is never dropped for being unreadable, and a state root two harnesses
    share advertises the foreign record instead of dying on `json.loads` (RM#22/8176423295)."""
    for path in sorted(folder.glob("*.json")):
        if path.name.endswith(".binding.json") or any(path.match(pattern) for pattern in NOT_A_RECORD):
            continue
        yield read_record(path)


def receipts(folder):
    """Attempt receipts only: JSON objects naming a holder and its status. A spend ledger kept beside
    them (the DeepSeek default or a lane's GLM ledger, whatever its file name) and any other JSON in
    the state root is not an attempt."""
    return [row for row in state_json(folder)
            if isinstance(row, dict) and isinstance(row.get("holder"), str) and isinstance(row.get("status"), str)]


def pass_record(args):
    """The pass record of this pass's scope under the state directory: `lane-<lane>` or `plan-<plan>`."""
    name = f"lane-{args.lane}" if args.lane else f"plan-{args.plan}"
    return args.state_dir / "passes" / (name + ".json")


def pass_records(folder):
    """Completed passes: `scope` names `lane-<lane>` or `plan-<plan>`, `finished` its end."""
    return [row for row in state_json(folder)
            if isinstance(row, dict) and isinstance(row.get("scope"), str) and isinstance(row.get("finished"), str)]


def detached_passes(folder):
    """Each detached pass the pass records still name, with its `scope` and its `state` (`alive`, `gone` or
    `unknown`). A detached pass adds itself to its record's `detached` when it is admitted and takes its own
    entry out when it ends or defers. A pass that writes a result drops every entry that reads `gone`. One
    listed here still runs, cannot be judged from this host, or died without writing a result: the next pass
    on its scope reconciles its receipts, and that pass's result drops it."""
    return [dict(entry, scope=row["scope"], state=modal.liveness(entry))
            for row in state_json(folder)
            if isinstance(row, dict) and isinstance(row.get("scope"), str)
            for entry in row.get("detached") or [] if isinstance(entry, dict)]


@contextlib.contextmanager
def record_lock(target):
    """Held around each reading and rewriting of a pass record. Passes on one scope rewrite it from within the
    admission lock and, once that is released, from outside it, and each keeps the detached passes the others
    named."""
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with target.with_name(target.stem + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def naming(record, entries):
    """`record` naming the detached passes `entries`. A record naming none has no `detached` key."""
    return dict(record, detached=entries) if entries else {k: v for k, v in record.items() if k != "detached"}


def kept(entries, own=None, final=False):
    """The detached passes a pass rewriting its record keeps naming: every one but its own (`own`) and, when
    it writes a result (`final`), every one that does not read `gone`. That pass was admitted after a gone one
    died, so it has reconciled that pass's receipts. One still running, or not to be judged from this host,
    keeps its name for the next reader."""
    return [entry for entry in entries
            if entry != own and not (final and modal.liveness(entry) == modal.GONE)]


# One pass runs for one cadence of the scheduler that starts it (`docs/task-dispatch.md`: "Parent check
# every 30 minutes"). A pass that outlives a whole number of its own cadences, supervising no worker, is
# wedged: the next tick reaps it (#6467: 82 minutes in `futex_do_wait`, no exit, no lock). A pass doing the
# work it was admitted for keeps its workers, and the ceiling is therefore only a bound on a pass with none.
PASS_CADENCE_MINUTES = 30
PASS_CEILING_CADENCES = 2
PASS_CEILING_ENV = "ASTRID_DISPATCH_PASS_CEILING"  # Whole minutes, for a lane whose brief runs another.
PROCESS_START = re.compile(r"^[0-9a-fA-F-]{36}:(\d+)$")  # `glm_runner.process_state`: `<boot id>:<ticks>`.
BOOT_CLOCK = getattr(time, "CLOCK_BOOTTIME", None)  # What a process's recorded start tick counts from.


def pass_ceiling():
    """The wall-clock ceiling one pass may run for, in seconds: the scheduler's cadence times
    `PASS_CEILING_CADENCES`. The dispatcher cannot read a lane brief's cadence, so the default is the
    documented 30-minute check-in, and `PASS_CEILING_ENV` sets the ceiling in whole minutes for a brief
    that runs another. A value that is not a positive number of minutes counts as the default, named on
    stderr rather than obeyed."""
    default = PASS_CADENCE_MINUTES * PASS_CEILING_CADENCES * 60
    minutes = os.environ.get(PASS_CEILING_ENV, "").strip()
    if not minutes:
        return default
    counted = int(minutes) if minutes.isdigit() else 0
    if counted < 1:
        print(f"{PASS_CEILING_ENV}={minutes!r} is not a number of minutes, using "
              f"{PASS_CADENCE_MINUTES * PASS_CEILING_CADENCES}", file=sys.stderr, flush=True)
        return default
    return counted * 60


def pass_age(entry):
    """How long the pass a record's `detached` entry names has run, in seconds, or None when this host
    cannot tell: another host or PID namespace, no such process, or a start this platform does not record
    against its own boot clock. Nothing is ever killed on a guess."""
    if modal.liveness(entry) != modal.ALIVE or BOOT_CLOCK is None:
        return None
    start = PROCESS_START.fullmatch(str(entry.get("started") or ""))
    return None if start is None else time.clock_gettime(BOOT_CLOCK) - int(start.group(1)) / os.sysconf("SC_CLK_TCK")


def pass_children(pid):
    """The live processes `pid` runs, read from every one of its threads' `/proc/<pid>/task/<tid>/children`:
    a worker is started from a pool thread, not from the thread group's leader. A child that has exited is
    not running. None when this host cannot read that table, so a pass it cannot judge is never killed."""
    try:
        threads = os.listdir(f"/proc/{pid}/task")
    except OSError:
        return None
    live = set()
    for tid in threads:
        try:
            children = Path(f"/proc/{pid}/task/{tid}/children").read_text().split()
        except OSError:
            return None
        for child in children:
            try:
                state = modal.process_state(int(child))[1]
            except (OSError, ValueError):
                return None
            if state and state not in ("Z", "X"):
                live.add(int(child))
    return sorted(live)


def kill_pass(pid):
    """Kill one wedged pass, with the workers of the session it leads: a pass started with `--detach` leads
    its own, and one that does not is killed alone rather than taking its caller's session with it. It is
    already past its ceiling, so nothing waits for a graceful exit. A pass that has meanwhile exited is
    nothing to kill: its name leaves the record all the same."""
    try:
        leader = os.getpgid(pid) == pid
    except ProcessLookupError:
        return
    (os.killpg if leader else os.kill)(pid, signal.SIGKILL)


# A native wait polls a file for an author that runs in another session, so the pass that owns it has no
# child of its own and may legitimately outlive its own ceiling: `R19-SM-X-NATIVE-BUDGET` grants 90–120
# minutes. Slack added to the wait's own deadline before a reaper may judge it done, covering the poll
# interval and a slow clock read (#6479).
REAP_NATIVE_SLACK = 5 * 60


def native_waits(folder, pid):
    """The RUNNING native handoffs one pass is still waiting on, read across every repository row a
    multi-repository holder keeps under `also`; `None` when this host cannot read the receipts, so a pass
    it cannot judge is never reaped. A receipt whose `dispatcher_pid` is missing is uncertain and matches,
    since its pass cannot be told from another (#6479)."""
    try:
        rows = [row for receipt in receipts(folder) for row in attempt_rows(receipt)]
    except (OSError, ValueError):
        return None
    return [row for row in rows
            if row.get("status") == "RUNNING" and row.get("transport") == "native" and row.get("prompt")
            and row.get("dispatcher_pid") in (pid, None)]


def native_wait_live(row):
    """Whether a native wait is still inside its granted budget. A wait this platform cannot date — no
    recorded deadline, or one it does not read as a number — is uncertain, and an uncertain waiter is
    never killed: its author may run in another session with no child on this host (#6479)."""
    deadline = row.get("native_deadline_monotonic")
    return True if not isinstance(deadline, (int, float)) else time.monotonic() < deadline + REAP_NATIVE_SLACK


def reap_passes(args):
    """Reap every pass this scope's record still names that has run past its ceiling with no worker of its
    own still running (`pass_age`, `pass_children`), so the tick after it starts the work it was admitted
    for (#6467). Each reaped pass is killed and its name leaves the record's `detached` list; the receipts
    it wrote reconcile on this same pass, since its runner is then verified gone (`recover_runners`).
    Returns one row per reaped pass, naming its PID and the minutes it ran and was allowed."""
    target = pass_record(args)
    if not target.exists():
        return []
    ceiling = pass_ceiling()
    with record_lock(target):
        record = json.loads(target.read_text())
        entries = record.get("detached") or []
        reaped, running = [], []
        for entry in entries:
            age = pass_age(entry) if isinstance(entry, dict) else None
            # A pass this host cannot judge, one inside its ceiling, and one still running its workers
            # are each left exactly where they are.
            if age is None or age <= ceiling or pass_children(entry["pid"]) != []:
                running.append(entry)
                continue
            # A native wait is a pass waiting on an author that runs in another session, so it has no
            # child of its own and outlives the ceiling by design. Only a wait this host can prove is
            # past its own deadline is reaped; an in-budget or uncertain waiter keeps its pass, named
            # here so it stays visible for reconciliation (#6479).
            waits = native_waits(args.state_dir, entry["pid"])
            if waits is None or any(native_wait_live(row) for row in waits):
                running.append(entry)
                if waits:
                    print(f"KEPT {target.stem} pid {entry['pid']}: waiting on {len(waits)} native "
                          "handoff(s) inside their own budget; the wait's deadline bounds it, not the "
                          "pass ceiling", file=sys.stderr, flush=True)
                continue
            kill_pass(entry["pid"])
            reaped.append(dict(entry, ran_minutes=round(age / 60), ceiling_minutes=ceiling // 60))
        if reaped:
            save(target, naming(record, running))
    for row in reaped:
        print(f"REAPED {target.stem} pid {row['pid']}: ran {row['ran_minutes']} min past its "
              f"{row['ceiling_minutes']}-minute ceiling with no worker running; its receipts reconcile here",
              file=sys.stderr, flush=True)
    return reaped


def binding_path(folder, holder):
    return folder / (holder + ".binding.json")


def read_binding(folder, row):
    """The binding sidecar of one RECONCILE receipt, when it still describes exactly that receipt.
    An external proof's binding names the receipt's own head and base. A reviewed delivery's names
    the joined head and its base, which the receipt never recorded, so the receipt's bytes tie it."""
    target = binding_path(folder, row["holder"])
    if row["status"] != "RECONCILE" or not target.exists():
        return None
    try:
        binding = json.loads(target.read_text())
        digest = hashlib.sha256((folder / (row["holder"] + ".json")).read_bytes()).hexdigest()
        reviewed = binding.get("kind") == REVIEWED_DELIVERY
        same = ("plan", "card", "repo") if reviewed else ("plan", "card", "repo", "head_sha", "base_sha")
        needed = ("status", "run_id", "run_url", "proof_event", "selectors") + (("head_sha", "base_sha", "review")
                                                                               if reviewed else ())
        valid = (binding.get("receipt_sha256") == digest and binding.get("holder") == row["holder"]
                 and all(binding.get(k) == row.get(k) for k in same) and all(binding.get(k) for k in needed))
    except (OSError, ValueError, AttributeError):
        return None
    return binding if valid else None


def written_binding(target):
    """The binding sidecar exactly as written, or None when none exists. One that is not a JSON
    object naming its `status` and `base_sha`, or that is PUBLISHING without the `post` and
    `publication` it may have delivered, is malformed: refused by name, never raised on or overwritten."""
    if not target.exists():
        return None
    try:
        binding = json.loads(target.read_text())
    except ValueError:
        binding = None
    if (not isinstance(binding, dict) or not isinstance(binding.get("status"), str) or "base_sha" not in binding
            or (binding["status"] == "PUBLISHING" and not {"post", "publication"} <= binding.keys())):
        raise ValueError(f"binding {target.name} is malformed: not a JSON object naming its status and base, "
                         "and the post it may have delivered while PUBLISHING; inspect it, it is never overwritten")
    return binding


BINDING_STATES = {"READY-PROOF", "INTEGRATING", "PROVING"}
REVIEWED_DELIVERY = "reviewed-delivery"  # The `kind` of the binding a grant's `proof_run` and `review` write.
REVIEWED_GRANT = ("accept_sha", "proof_run", "review")  # What accepts a RECONCILE receipt's joined head.
# An explicit `Verdict: ACCEPT` line: at line start, bold or not, and followed by nothing but punctuation,
# so a condition ("Verdict: ACCEPT once ...") is no verdict.
VERDICT_LINE = re.compile(r"(?im)^(?:\*\*)?verdict:[ \t]*accept[^\w\s]*[ \t\r]*$")
LEAD_BOARD = 4341  # The Lead's board on the records repository: where a review may stand besides the card's own.
# What acceptance persists into the binding, read back as the row's own later fields.
BINDING_FIELDS = ("status", "run_id", "run_url", "proof_event", "selectors", "comment", "updated",
                  "forward_base", "forward_sha", "forward_event", "forward_run", "closure_branch", "landing",
                  "accept_grant")
REVIEWED_FIELDS = ("head_sha", "base_sha")  # A reviewed delivery's head and base, which the receipt lacks.


def bound_row(folder, row):
    """A RECONCILE receipt whose binding has published reads as that proof, run and comment included,
    at the status and with the integration progress the binding last persisted. The receipt's own
    bytes are never rewritten; later acceptance persists into the binding."""
    binding = read_binding(folder, row)
    if not binding or binding.get("status") not in BINDING_STATES or not binding.get("comment"):
        return row, None
    fields = BINDING_FIELDS + (REVIEWED_FIELDS if binding.get("kind") == REVIEWED_DELIVERY else ())
    return dict(row, **{k: binding[k] for k in fields if k in binding}), binding


def native_stranded(row):
    """A possible native take retains custody after its publisher dies."""
    if (not row.get("native_offer") or row["status"] not in {"RUNNING", "RECONCILE"}
            or "head_sha" in row or row.get("transport") != "native" or not row.get("prompt")
            or modal.liveness(row.get("runner")) != modal.GONE):
        return False
    prompt = Path(row["prompt"])
    journal = matching_native_journal(row, prompt, None)
    if row.get("native_agent") or journal.get("take_state") == "claimed" or prompt.with_name("result.json").exists():
        return True
    try:
        return prompt.with_name("author.txt").read_text() != UNTAKEN_AUTHOR
    except FileNotFoundError:
        return False
    except (OSError, UnicodeError):
        return True


def native_recovery_report(rows, conflicts):
    """Correlate the existing Pulse retained-receipt signal with this pass's blocked cards."""
    results = []
    for row in rows:
        for attempt in attempt_rows(row):
            if not native_stranded(attempt):
                continue
            holder = attempt["holder"]
            results.append(dict(task=f"{attempt['plan']}/{attempt['card']}", holder=holder,
                                owner=attempt["native_offer"]["orchestrator"],
                                outcome=native_results.observe(attempt),
                                blocked=sorted(k for k, conflict in conflicts.items()
                                               if conflict["holder"] == holder),
                                action="Check the original relay and proof. Escalate unresolved custody to the Lead."))
    return results


def native_resume_job(args, permit, row):
    """Reconstruct only the authorization of the original take, never a new ready grant."""
    plan, card, holder = row["plan"], row["card"], row["holder"]
    offer = row["native_offer"]
    ctx = context(plan)
    grant = permit_cards(permit).get(f"{plan}/{card}")
    whole, overlay = (None, None) if grant else continuing_grant(permit, row)
    grant = grant or whole
    derived = grant is None
    if derived:
        grant = ready_grant(permit, plan, card, ctx, continuing=overlay)
    if (row.get("also") or grant.get("also") or offer["retry"] or offer["venue"]
            or "accept_sha" in grant or grant.get("holder", holder) != holder):
        raise ValueError("reconcile multi-repository, retry or special proof manually")
    spec, = card_specs(plan, card, grant, ctx)
    spec = replace(spec, claims_left=check_claims_left(grant))
    brief = row.get("brief_sha256")
    if derived and "holder" in grant and not proof_authority_matches(offer["authority"], permit, spec, grant, brief=brief):
        grant = {k: v for k, v in grant.items() if k != "holder"}
    require_author_scope(spec, plan, card)
    check_managed_receipt(permit, spec, row)
    binding = route_binding(permit, spec.route)
    if (not binding or (binding["model"], binding["effort"]) != (row["model"], row["effort"])
            or not offer["reservation"] or not offer["authority"]
            or not proof_authority_matches(offer["authority"], permit, spec, grant, brief=brief)
            or (spec.repo, spec.lane, spec.plan_branch, spec.board_url) != (
                row["repo"], row["lane"], row["plan_branch"], row["board"])
            or spec.route not in ("X", "S") or row["provider"] != PARENT
            or not getattr(args, "native_parent", False) or lane_of(permit, spec.route, args) != "parent"
            or runner.records_proof_route(spec.repo) or offer["base"] != row["base_sha"]
            or row["paths"] != list(grant_paths(grant))):
        raise ValueError("original native authority, branch, route or base changed" + LEGACY_RECEIPT)
    return Job(spec, holder, PARENT, row["model"], row["effort"], tuple(row["paths"]), offer["base"],
               True, grant.get("integration") == "clean" and "base_sha" not in grant, offer["authority"],
               managed_profile=permit.get("managed_profile", ""),
               reservation_paths=tuple(row.get("reservation_paths", ())),
               generation=row.get("generation", ""), recovery=row.get("recovery", 0),
               recovery_basis=row.get("recovery_predecessor"))


def check_late_charge(row, result):
    ledger = receipt_ledger(row)
    if result.get("ledger") != (str(ledger) if ledger else None):
        raise ValueError("native ledger binding changed")
    if ledger is not None:
        if not ledger.is_absolute() or not ledger.is_file():
            raise ValueError("unverified native ledger")
        matching = [r for r in read_record(ledger)["attempts"].values() if r.get("label") == row["holder"]]
        if (not matching or any(r.get("state") != "settled" or r.get("charge") is None
                                or r.get("note", "").startswith("runner died") for r in matching)):
            raise ValueError("unresolved native charge")


def resume_native(args, permit, original):
    """Under admission, the attempt locks and the proof lock, finish one exact result."""
    folder, holder = args.state_dir, original["holder"]
    plan, card = original["plan"], original["card"]
    with attempt_locks(attempt_path(folder, plan, card), plan, card, holder), \
            (folder / (holder + ".proof.lock")).open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        target = folder / (holder + ".json")
        row = read_record(target)
        if row != original or not native_stranded(row):
            return
        # The saved result is read freely; pushing it and dispatching its proof are effects the live assignment
        # must still permit, on repositories it still holds. A refusal here leaves the receipt exactly as it is.
        require_actions(permit, "push", "proof")
        check_resumed_scope(permit, row)
        operation = check_attempt_row(folder, row)
        if operation and (operation["runner"] != row.get("runner")
                          or modal.liveness(operation["runner"]) != modal.GONE):
            raise ValueError("original attempt owner is live or unverified")
        directory = native_results.directory(folder, row)
        journal = matching_native_journal(row, row["prompt"], None)
        if row.get("native_attempt") and journal.get("take_state") != "claimed":
            raise ValueError("no exact native take, inspect retained custody")
        if not (directory / "result.json").is_file():
            if modal.liveness(journal.get("identity")) == modal.ALIVE:
                return  # The author is still running. No recovery or second writer.
            raise ValueError("no saved outcome, check the original relay and retained worktree")
        result = native_results.read(row)
        if modal.liveness(result["relay"]) != modal.GONE:
            raise ValueError("native relay still alive or unverified")
        job = native_resume_job(args, permit, row)
        spec, base = job.spec, row["base_sha"]
        tree = Path(row["worktree"])
        clone = args.base_dir / spec.repo.split("/")[1]
        branch = f"task/{spec.plan}/{spec.card}"
        if (tree.resolve().parent != (folder / "worktrees").resolve()
                or runner.worktree_holding(["git", "-C", str(clone)], branch) != str(tree.resolve())):
            raise ValueError("expected original task worktree in the approved clone")

        def guard():
            check_late_charge(row, result)
            if read_record(target) != row:
                raise ValueError("native receipt changed during recovery")
            with dev._dev_reads_once():
                ctx, board = reservation(job)
                if (dev._dev_reservation_message_id(ctx.workspace, ctx, board, spec.card, holder)
                        != row["native_offer"]["reservation"]):
                    raise ValueError("original reservation changed")
                guard_recorded_attempt(folder, row, job, (ctx, board))
                check_holder(job, proof=dict(status="RUNNING", worker_base=base))
                check_upstream(ctx, spec, base)
            others = [dict(repo=r["repo"], paths=r.get("reservation_paths") or r["paths"],
                           holder=r["holder"], status=r["status"]) for receipt in receipts(folder)
                      if receipt["status"] in ACTIVE and receipt["holder"] != holder
                      for r in attempt_rows(receipt)]
            if reservation_conflict(job, others):
                raise ValueError("another holder overlaps the retained work")
            tip = remote_task_tip(clone, spec)
            if (remote_base(clone, spec, tip or None) != base or
                    (tip and (not (directory / "push.json").is_file()
                              or read_record(directory / "push.json").get("head") != tip))):
                raise ValueError("base or remote task branch changed during recovery")
            check_live(args, permit, spec)
            return tip

        guard()
        with dispatch_guard.checking(lambda: check_live(args, permit, spec)):
            head, selectors, review = native_results.prepare_commit(job, row, result, directory, runner)
        if not guard():
            # Creation only. A timeout after this push is resolved by reading the exact tip next pass.
            command("git", "push", f"--force-with-lease=refs/heads/{branch}:", "origin",
                    f"{head}:refs/heads/{branch}", cwd=tree)
        if remote_base(clone, spec, head) != base:
            raise ValueError("recovered push needs an exact remote readback")
        ready = record(folder, job, "RUNNING", worker_base=base, worker_sha=head, base_sha=base,
                       ack_base=base, head_sha=head, branch=branch, selectors=selectors, scope_review=review,
                       workflow=f".github/workflows/{runner.DEFAULT_PROOF_WORKFLOW}", run_attempt=1,
                       proof_deadline=(datetime.now(timezone.utc) + PROOF_WINDOW).isoformat(),
                       authority=job.authority, worktree=str(tree), resumed_native=row["native_offer"]["id"])

        def authorize_proof():
            guard_recorded_attempt(folder, ready, job)
            check_live(args, permit, spec)

        return proof_step(job, folder, clone, ready, authorize_proof, initial=True,
                          push=lambda: require_actions(permit, "push"))


def resume_proof(args, permit, holder):
    """Rebuild only the guarded proof, without provider checks or another admission."""
    folder = args.state_dir
    with (folder / (holder + ".proof.lock")).open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return  # The worker is still persisting its initial poll.
        row = json.loads((folder / (holder + ".json")).read_text())
        # A runner that died right after its proof handoff dispatched nothing yet: the next pass
        # polls that proof from the start instead of sending another author.
        resumed = row["status"] == "RUNNING" and "head_sha" in row and dead_runner(row)
        if row["status"] not in PROOF_STATES and not resumed:
            return
        key = f"{row['plan']}/{row['card']}"
        grant = permit_cards(permit).get(key)
        ctx = context(row["plan"])
        whole, overlay = (None, None) if grant else continuing_grant(permit, row)
        grant = grant or whole
        derived = grant is None and permit.get("grant_ready") is True
        if derived:
            grant = ready_grant(permit, row["plan"], row["card"], ctx, continuing=overlay)
        if not grant or "accept_sha" in grant:
            raise ValueError("need the original proof grant")
        # Reading what the attempt left is free; writing on it (a proof dispatch, the READY-PROOF or BLOCKED post,
        # a pack PR) needs the live assignment to permit it still.
        require_actions(permit, "proof", *(("pr",) if row.get("proof_venue") == PACK_PR_VENUE else ()))
        check_resumed_scope(permit, row)
        specs = [replace(spec, claims_left=grant["claims_left"])
                 for spec in card_specs(row["plan"], row["card"], grant, ctx)]
        if derived and "holder" in grant:
            # A fresh admission precedes its own board claim. Recover that exact grant only
            # for the same holder. A pre-reserved start already bound its holder, and every
            # repository must match the same grant. proof_step still checks live custody.
            if grant["holder"] != holder:
                raise ValueError(f"{holder}: no matching active reservation")
            before_claim = {k: v for k, v in grant.items() if k != "holder"}
            if proof_authority_matches(row["authority"], permit, specs[0], before_claim,
                                       brief=row.get("brief_sha256")):
                grant = before_claim
        job = proof_job(permit, holder, row, grant, specs[0])
        others = []
        # A holder that wrote several repositories publishes once: each other repository's proof
        # is polled beside the first one's.
        for spec, (repo, part) in zip(specs[1:], other_repositories(grant).items()):
            # `integration` is the card's; every other field of an `also` entry is that repository's.
            part = dict(part, integration=grant.get("integration"))
            state = (row.get("also") or {}).get(spec.repo, {})
            if "proof_deadline" not in state:
                raise ValueError(f"{spec.repo}: this repository was not written; "
                                 "reconcile the holder before a retry")
            others.append(dict(job=proof_job(permit, holder, state, part, spec, grant),
                               clone=args.base_dir / spec.repo.split("/")[1], row=state,
                               store=child_store(folder, job, repo)))
        def authorize_proof():
            guard_recorded_attempt(folder, row, job)
            check_live(args, permit, job.spec)

        check_attempt_row(folder, row)
        return proof_step(job, folder, args.base_dir / job.spec.repo.split("/")[1], row,
                          authorize_proof, others=others, initial=resumed,
                          push=lambda: require_actions(permit, "push"))


def proof_job(permit, holder, row, part, spec, grant=None):
    """The job that polls a receipt row's proof again. It refuses when the row's original authority,
    card or proof scope no longer matches the permit (`part` is the grant, or the `also` entry
    of the repository that wrote it; `grant` is the card's own grant, which its authority binds)."""
    check_managed_receipt(permit, spec, row)
    venue = row.get("proof_venue") == PACK_PR_VENUE
    selectors = runner.extract_proof_selectors("", spec.proof, spec.repo)
    if (not proof_authority_matches(row["authority"], permit, spec, grant if grant is not None else part,
                                    brief=row.get("brief_sha256"))
            or holder != row["holder"]
            or spec.repo != row["repo"] or spec.lane != row["lane"] or spec.board_url != row["board"]
            or spec.plan_branch != row["plan_branch"] or part.get("paths", []) != row["paths"]
            or row["claims_left"] != spec.claims_left or row["branch"] != f"task/{spec.plan}/{spec.card}"
            or row["workflow"] != ("" if venue else f".github/workflows/{runner.DEFAULT_PROOF_WORKFLOW}")
            or not selectors or not runner.proof_selectors_match(row["selectors"], selectors, repo=spec.repo, scope=spec.scope) or row["run_attempt"] != 1
            or part.get("base_sha", row.get("fork_base", row["worker_base"]))
            != row.get("fork_base", row["worker_base"])):
        raise ValueError("original authority, card or proof scope changed" + LEGACY_RECEIPT)
    if venue and row.get("proof_state") == PR_TO_OPEN and "pack_pr" not in row:
        # Its draft was refused: the receipt waits, proof pending, for the PR the Lead opens.
        if row["status"] != "PROOF_PENDING" or row.get("run_url") is not None or not row.get("pr_to_open"):
            raise ValueError("inconsistent pack PR to open receipt")
    elif venue:
        # A pack-PR venue dispatches no workflow: its receipt names the draft PR it proves on.
        # GitHub spells the repository as its name is cased (`Steerable-Motion`); a spec casefolds it.
        if (type(row.get("pack_pr")) is not int or row["pack_pr"] <= 0
                or row["run_url"].casefold() != f"https://github.com/{spec.repo}/pull/{row['pack_pr']}"):
            raise ValueError("missing or inconsistent pack PR receipt")
    elif row.get("proof_state") == "listing":
        if (row["status"] != "PROOF_PENDING" or row.get("proof_event") != "push"
                or not runner.automatic_focus(spec.repo, row["branch"])
                or row["run_id"] is not None or row["run_url"] is not None):
            raise ValueError("inconsistent automatic proof lookup")
    # A RUNNING receipt is one whose runner died between its proof handoff and the first poll.
    elif row["status"] not in ("DISPATCHING", "RUNNING") and (
            type(row["run_id"]) is not int or row["run_id"] <= 0
            or row["run_url"] != f"https://github.com/{spec.repo}/actions/runs/{row['run_id']}"):
        raise ValueError("missing or inconsistent dispatch receipt")
    return Job(spec, holder, row.get("provider") or ("muse" if spec.route == "N" else "codex"),
               row["model"], row["effort"],
               tuple(row["paths"]), row["worker_base"], row["transport"] == "native",
               part.get("integration") == "clean" and "base_sha" not in part, row["authority"])


def trailer_node_ids(trailer):
    """Test node ids on a pushed `Proof:` trailer: one per line, or several simple ones
    space-separated (`focused-proof.py`'s rule). Whole-file selectors are left out."""
    ids = []
    for line in trailer.splitlines():
        words = line.split()
        if not words:
            continue
        if all("::" in w for w in words):
            ids.extend(words)
        elif "::" in words[0]:
            ids.append(line.strip())  # One node id whose parameters hold spaces.
        else:
            ids.extend(w for w in words if "::" in w)
    return ids


def junit_node_ids(cases, selectors):
    """The pytest node id of each JUnit testcase. pytest's xunit `classname` is the dotted module
    path followed by its classes; the module is whichever selector file it names."""
    files = {s.split("::")[0] for s in selectors.split()}
    ids = []
    for classname, name in cases:
        parts = (classname or "").split(".") + [name or ""]
        ids.append(next((file + "::" + "::".join(parts[i:]) for i in range(1, len(parts))
                         if (file := "/".join(parts[:i]) + ".py") in files), None))
    return ids


def check_proof_results(results, selectors, expected, detail):
    """The hosted proof ran exactly the card's pytest selectors: every expected test id is on a
    PASSED line and in the JUnit report, each JUnit case passed, and each selector's pytest summary
    counts passes only (warnings aside), so nothing was skipped, deselected or xfailed."""
    passed = results["passed"]
    counts = [re.fullmatch(r"(\d+) passed(?:, (\d+) warnings?)?", s) for s in results["summaries"]]
    if results["unpassed"] or results["cases"] != len(passed):
        raise ValueError(f"proof job has skipped, failed or unreported tests ({results['cases']} cases)")
    if len(counts) != len(selectors.split()) or not all(counts) or sum(int(m[1]) for m in counts) != len(passed):
        raise ValueError(f"proof job summaries are not passes only: {results['summaries']}")
    for selector in selectors.split():
        if "::" in selector:
            if selector not in passed:
                raise ValueError(f"proof job did not pass {selector}")
        elif not passed or any(not node.startswith(selector + "::") for node in passed):
            raise ValueError(f"proof job ran tests outside the whole-file selector {selector}")
    missing = [node for node in expected if node not in passed]
    if missing:
        raise ValueError("proof job did not pass the pushed trailer's " + ", ".join(missing))
    # Captured output printed under `-rA` can forge a PASSED line; the JUnit report cannot.
    junit = junit_node_ids(detail["cases"], selectors)
    missing = [node for node in expected if node not in junit]
    if missing:
        raise ValueError("proof report lacks the pushed trailer's " + ", ".join(missing))
    unlogged = sorted(n for n in set(junit) if n is None or n not in passed)
    if unlogged:
        raise ValueError("proof report has cases outside the selectors or the log's PASSED lines: "
                         + ", ".join(map(str, unlogged)))


def check_proven_selectors(detail, head, selectors):
    """Refuse unless the proof's own record proves it ran exactly the card's selectors for `head`.
    The run object normally omits `inputs`: the artifact's `source-binding.json`, the job log's proven
    `focused-proof.py` step and its pytest commands must record them, and nothing else."""
    recorded = runner.proven_selectors(detail, head)
    if not recorded or recorded.split() != selectors.split():
        raise ValueError(f"proof selector is not proven as {selectors!r}: its source-binding, focused-proof "
                         f"step and pytest commands record {recorded!r}")


class AdmissionBusy(BlockingIOError):
    """A non-blocking admission or proof lock was unavailable."""


def lock_holder(lock):
    """Best-effort kernel evidence for a busy timer, never a guess from a live relay."""
    try:
        stat = os.fstat(lock.fileno())
        device = (os.major(stat.st_dev), os.minor(stat.st_dev), stat.st_ino)
        for line in Path("/proc/locks").read_text().splitlines():
            fields = line.split()
            if fields[1:4] != ["FLOCK", "ADVISORY", "WRITE"] or len(fields) < 6:
                continue
            major, minor, inode = fields[5].split(":")
            if (int(major, 16), int(minor, 16), int(inode)) == device and int(fields[4]) > 0:
                return int(fields[4])
    except (OSError, ValueError):
        pass
    return None


def try_lock(lock):
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        raise AdmissionBusy(lock_holder(lock)) from exc


def attempt_path(folder, plan, card):
    # Plan and lane invocations, transports and all generations share one card key.
    # An edited board or run cannot evade a competing pass's lock.
    key = json.dumps([runner.RECORDS_PROOF_REPO.casefold(), str(plan).lstrip("0"), card])
    return folder / "attempts" / (hashlib.sha256(key.encode()).hexdigest() + ".json")


def holder_receipt(folder, job):
    target = receipt_path(folder, job)
    if not target.exists():
        return {}
    row = read_record(target)
    spec = job.spec
    if (not isinstance(row, dict) or row.get("holder") != job.holder
            or str(row.get("plan")) != str(spec.plan) or row.get("card") != spec.card
            or row.get("board") != spec.board_url):
        raise ValueError(f"{job.holder}: local receipt belongs to a different card or board")
    return row


@contextlib.contextmanager
def attempt_lock(path, refusal):
    with path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError(refusal) from exc
        yield


@contextlib.contextmanager
def attempt_locks(target, plan, card, holder):
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    holder_key = hashlib.sha256(holder.encode()).hexdigest()
    holder_lock = target.parent / f"holder-{holder_key}.lock"
    with attempt_lock(target.with_suffix(".lock"), f"{plan}/{card}: attempt already owns the card"), \
            attempt_lock(holder_lock, f"{holder}: receipt is owned by another attempt"):
        yield


@contextlib.contextmanager
def attempt_claim(folder, job):
    spec = job.spec
    target = attempt_path(folder, spec.plan, spec.card)
    with attempt_locks(target, spec.plan, spec.card, job.holder):
        holder_receipt(folder, job)
        previous = read_record(target) if target.exists() else None
        if previous is not None:
            if not isinstance(previous, dict) or type(previous.get("active")) is not bool:
                raise ValueError(f"{spec.plan}/{spec.card}: unreadable prior attempt ownership")
            if previous["active"] and modal.liveness(previous.get("runner")) != modal.GONE:
                raise ValueError(f"{spec.plan}/{spec.card}: prior attempt ownership is active or unverified")
            if previous["active"] and not previous.get("claim_intent"):
                # The dead pass had only staged a generation. Restore the earlier
                # custody record before deciding whether this pass can act on it.
                receipt = holder_receipt(folder, job)
                if receipt.get("generation") != previous.get("generation"):
                    previous = previous.get("previous")
                    if previous is None:
                        target.unlink()
                    else:
                        save(target, previous)
            if previous and previous["active"]:
                if modal.liveness(previous.get("runner")) != modal.GONE:
                    raise ValueError(f"{spec.plan}/{spec.card}: prior attempt ownership is active or unverified")
                holder = previous.get("holder")
                if not isinstance(holder, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", holder):
                    raise ValueError(f"{spec.plan}/{spec.card}: unreadable prior attempt holder")
                receipt = read_record(folder / (holder + ".json"))
                if (not isinstance(receipt, dict) or receipt.get("generation") != previous.get("generation")
                        or not check_attempt_row(folder, receipt, verify_board_generation=False)):
                    raise ValueError(f"{holder}: missing matching receipt after interrupted claim")
                if receipt["status"] in ACTIVE and not never_started(receipt):
                    raise ValueError(f"{holder}: prior attempt still needs reconciliation")
        owned = replace(job, generation=uuid.uuid4().hex)
        # The delegated retry is spent here, under the card's attempt lock and by one atomic create: a second
        # claimant of the same retry, on this host or any other state directory, finds it gone and is refused.
        spent = consume_safe_retry(folder, job.safe_retry, job.holder) if job.safe_retry else None
        try:
            yield owned
        finally:
            current = read_record(target) if target.exists() else {}
            if spent and not (isinstance(current, dict) and current.get("claim_intent")
                              or holder_receipt(folder, job).get("generation") == owned.generation):
                give_back_safe_retry(folder, job.safe_retry, spent)  # Nothing was claimed, so nothing was retried.
            if isinstance(current, dict) and current.get("generation") == owned.generation:
                receipt = holder_receipt(folder, job)
                if current.get("claim_intent") or receipt.get("generation") == owned.generation:
                    current.pop("previous", None)
                    save(target, dict(current, active=False))
                elif previous is not None:
                    save(target, previous)
                else:
                    target.unlink()


def activate_attempt(folder, job):
    """Journal the next generation only after validation, while both locks are held."""
    spec = job.spec
    target = attempt_path(folder, spec.plan, spec.card)
    prior = read_record(target) if target.exists() else None
    operation = dict(generation=job.generation, holder=job.holder, plan=spec.plan, card=spec.card,
                     board=spec.board_url, board_run=spec.run_id, runner=modal.runner_identity(), active=True,
                     board_predecessor=job.board_chain_tip, board_generation=job.board_reservation or None)
    if prior is not None:
        operation["previous"] = {key: value for key, value in prior.items() if key != "previous"}
    save(target, operation)


def check_claim_basis(folder, job):
    """Revalidate the prepared board snapshot before claiming or starting a reservation."""
    if job.board_chain_tip is None:
        return  # A directly supplied legacy job has no guarded admission snapshot.
    spec = job.spec
    with dev._dev_reads_once():
        ctx = context(spec.plan)
        board = dev._dev_board(ctx)
        if board["number"] != spec.board_number or dev._dev_board_run(ctx.workspace, board) != spec.run_id:
            raise ValueError(f"{job.holder}: canonical board or run changed before claim")
        chain = dev._dev_holder_chain(ctx, board, spec.card)
        if (tuple(chain[-1]) if chain else ()) != job.board_chain_tip:
            raise ValueError(f"{job.holder}: board reservation generation changed before claim")
        if dev._dev_open_reservation(ctx, board, spec.card) != (job.holder if job.reserved else None):
            raise ValueError(f"{job.holder}: board custody changed before claim")
        if not job.reserved:
            return
        if board_generation(job, ctx, board, spec.run_id) != job.board_reservation:
            raise ValueError(f"{job.holder}: board reservation generation changed before claim")
    prior = holder_receipt(folder, job)
    generation = job.board_reservation
    same_reservation = (prior.get("board_generation") == generation and prior.get("board_run") == spec.run_id)
    legacy_reference = (not prior.get("generation")
                        and prior.get("progress") == f"{spec.board_url}#issuecomment-{generation}")
    if not (same_reservation or legacy_reference) or modal.liveness(prior.get("runner")) != modal.GONE:
        raise ValueError(f"{job.holder}: prior reservation is ownerless or its local custody is unverified")


def check_attempt_row(folder, row, *, verify_board_generation=True):
    target = attempt_path(folder, row["plan"], row["card"])
    if not row.get("generation"):
        if target.exists():
            raise ValueError(f"{row['holder']}: missing attempt generation")
        return None  # Legacy receipts with no operation keep their existing custody checks.
    current = read_record(target)
    fields = ("generation", "holder", "plan", "card", "board", "board_run")
    if not isinstance(current, dict) or any(row.get(key) != current.get(key) for key in fields):
        raise ValueError(f"{row['holder']}: stale attempt generation")
    if verify_board_generation and row.get("board_generation") != current.get("board_generation"):
        raise ValueError(f"{row['holder']}: stale board reservation generation")
    if current.get("active") and modal.liveness(current.get("runner")) == modal.UNKNOWN:
        raise ValueError(f"{row['holder']}: attempt ownership is unverified")
    return current


def check_attempt(folder, job, *, require_active=False, require_receipt=False):
    if not job.generation:
        return None
    spec = job.spec
    current = read_record(attempt_path(folder, spec.plan, spec.card))
    expected = dict(generation=job.generation, holder=job.holder, plan=spec.plan, card=spec.card,
                    board=spec.board_url, board_run=spec.run_id)
    if (not isinstance(current, dict) or any(current.get(key) != value for key, value in expected.items())
            or require_active and (not current.get("active")
                                   or current.get("runner") != modal.runner_identity())):
        raise ValueError(f"{job.holder}: stale attempt generation")
    if require_receipt:
        row = holder_row(folder, job)
        if row.get("generation") != job.generation:
            raise ValueError(f"{job.holder}: no matching claimed receipt")
        check_attempt_row(folder, row)
    return current


def board_generation(job, ctx, board, expected_run):
    """Match the stored canonical run and exact open reservation comment."""
    spec = job.spec
    if spec.run_id != expected_run or dev._dev_board_run(ctx.workspace, board) != expected_run:
        raise ValueError(f"{job.holder}: canonical board run changed")
    entries = dev._dev_holder_reservations(ctx, board, spec.card, job.holder)
    matching = [str(item["id"]) for item, answer in entries if not answer and item.get("id")]
    if len(matching) != 1:
        raise ValueError(f"{job.holder}: no unique active board reservation generation")
    return matching[0]


def check_attempt_board(folder, job, ctx, board, *, bind=False, posted=None):
    operation = check_attempt(folder, job, require_active=bind)
    generation = board_generation(job, ctx, board, operation["board_run"])
    if bind and operation.get("board_generation") is None:
        spec = job.spec
        if job.board_chain_tip is not None and posted != f"{spec.board_url}#issuecomment-{generation}":
            raise ValueError(f"{job.holder}: no exact reservation post from this claim")
        save(attempt_path(folder, spec.plan, spec.card), dict(operation, board_generation=generation))
    elif operation.get("board_generation") != generation:
        raise ValueError(f"{job.holder}: stale board reservation generation")


def guard_recorded_attempt(folder, row, job, custody=None):
    operation = check_attempt_row(folder, row)
    if operation:
        ctx, board = custody or reservation(job)
        if operation.get("board_generation") != board_generation(job, ctx, board, operation["board_run"]):
            raise ValueError(f"{job.holder}: stale board reservation generation")


def bind_proof(args):
    """Bind one RECONCILE receipt to a separately dispatched hosted proof of its exact head and
    publish it once. Same lock order as a pass: admission, then the holder's proof lock."""
    args = copy.copy(args)  # Grant window belongs to this pass, not the next one.
    folder = args.state_dir
    key = args.bind_proof
    plan, _, card = key.partition("/")
    if not plan.isdigit() or not card or "/" in card:
        raise ValueError("expected --bind-proof <plan>/<card>")
    folder.mkdir(parents=True, mode=0o700, exist_ok=True)
    with (folder / "admission.lock").open("a") as lock:
        try_lock(lock)
        rows = [r for r in receipts(folder) if f"{r['plan']}/{r['card']}" == f"{plan}/{card}"]
        if len(rows) != 1 or not args.holder or rows[0]["holder"] != args.holder:
            raise ValueError(f"need the single receipt for {plan}/{card} and its own --holder")
        row, = rows
        # The lane that wrote the receipt decides the authority: its live assignment, never a file.
        args.lane = row["lane"]
        permit = pass_grant(args)
        with (folder / (args.holder + ".proof.lock")).open("a") as lock:
            try_lock(lock)
            check_live(args, permit, lane=row["lane"])
            require_actions(permit, "proof")  # binding publishes a READY-PROOF: refuse before reading anything
            return bind_step(args, permit, row)


def bind_step(args, permit, row):
    """Eligibility is all reads. Only a proof that passes every check writes, and only the sidecar."""
    folder = args.state_dir
    plan, card, holder = row["plan"], row["card"], row["holder"]
    key, branch = f"{plan}/{card}", f"task/{plan}/{card}"
    if row["status"] != "RECONCILE":
        raise ValueError(f"receipt is {row['status']}, only RECONCILE binds an external proof")
    if row.get("also"):
        raise ValueError("a holder that wrote several repositories proves each on its own task branch; "
                         "bind no separate proof for one of them")
    run_id, head, base = args.run_id, row.get("head_sha"), row.get("base_sha")
    grant = permit_cards(permit).get(key)
    if not grant or "accept_sha" in grant:
        raise ValueError("need the original proof grant")
    spec = replace(card_spec(plan, card, grant["repo"]), claims_left=grant["claims_left"])
    check_managed_receipt(permit, spec, row)
    selectors = runner.extract_proof_selectors("", spec.proof, spec.repo)
    if (type(run_id) is not int or run_id <= 0):
        raise ValueError("need the hosted run id")
    if (spec.repo != row["repo"] or spec.lane != row["lane"] or spec.plan_branch != row["plan_branch"]
            or spec.board_url != row["board"] or grant.get("paths", []) != row["paths"]
            or row["claims_left"] != spec.claims_left or not selectors
            or not re.fullmatch("[0-9a-f]{40}", head or "") or not re.fullmatch("[0-9a-f]{40}", base or "")
            or grant.get("base_sha", base) != base):
        raise ValueError("receipt and card disagree on repository, scope, pinned base or selectors")
    target = binding_path(folder, holder)
    digest = hashlib.sha256((folder / (holder + ".json")).read_bytes()).hexdigest()
    binding = written_binding(target)
    if binding is not None and (binding.get("receipt_sha256") != digest or binding.get("run_id") != run_id):
        raise ValueError("a binding for another run or receipt state already exists for this attempt")
    if binding is not None and binding["status"] not in {"BOUND", "PUBLISHING", "READY-PROOF"}:
        raise ValueError(f"binding already {binding['status']}: {binding.get('comment') or binding.get('reason', '')}")
    clone = args.base_dir / spec.repo.split("/")[1]
    job = Job(spec, holder, row.get("provider") or ("muse" if spec.route == "N" else "codex"), row["model"],
              row["effort"], tuple(row["paths"]), base, row["transport"] == "native", False, row.get("authority", ""))
    proof = dict(row, worker_base=base, worker_sha=row.get("worker_sha", head))

    def guard(published=None):
        custody = reservation(job)
        guard_recorded_attempt(folder, row, job, custody)
        dispatcher = plan_dispatcher(custody[0])
        if not dispatcher or dispatcher["session"] != permit["session"]:
            raise ValueError("wrong dispatcher for binding an external proof")
        checked = (dict(proof, status="PUBLISHING", post=published["post"], publication=published["publication"])
                   if published is not None else proof)
        comment = check_holder(job, proof=checked)
        check_live(args, permit, spec, action="proof")
        return comment

    def save_binding(status, **changes):
        binding.update(changes, status=status, updated=datetime.now(timezone.utc).isoformat())
        save(target, binding)
        return {k: binding[k] for k in ("holder", "status", "run_id", "run_url", "comment") if k in binding}

    if binding is not None and binding["status"] in {"PUBLISHING", "READY-PROOF"}:
        # Read back the exact message. Never replay a possibly delivered post.
        comment = guard(binding)
        if remote_base(clone, spec, head) != base:
            raise ValueError("publication or destination changed, inspect the board")
        if binding["status"] == "READY-PROOF":
            raise ValueError(f"already bound and published: {comment}")
        return save_binding("READY-PROOF", comment=comment)  # Interrupted after the post landed.

    if remote_base(clone, spec, head) != base:
        raise ValueError("destination moved since the attempt; only an exact-head proof binds")
    path = f".github/workflows/{runner.DEFAULT_PROOF_WORKFLOW}"
    deadline = time.monotonic() + 60
    if not runner.focus_green(spec.repo, branch, head, selectors, run_id, deadline, path,
                              run_attempt=1, event="workflow_dispatch"):
        raise ValueError(f"hosted proof {run_id} has not completed")
    runner._fetch_origin(["git", "-C", str(clone)], time.monotonic() + 120)
    message = command("git", "show", "-s", "--format=%B", head, cwd=clone)
    detail = {}
    results = runner.proof_results(spec.repo, run_id, 1, deadline, detail=detail)
    check_proof_results(results, selectors, trailer_node_ids(runner.extract_proof_selectors(message, "", spec.repo)),
                        detail)
    check_proven_selectors(detail, head, selectors)
    guard()
    if binding is None:
        binding = dict(kind="external-proof", receipt=holder + ".json", receipt_sha256=digest, plan=plan,
                       card=card, lane=spec.lane, holder=holder, repo=spec.repo, branch=branch,
                       base_sha=base, head_sha=head, selectors=selectors, workflow=path,
                       proof_event="workflow_dispatch", run_id=run_id, run_attempt=1,
                       run_url=f"https://github.com/{spec.repo}/actions/runs/{run_id}",
                       tests=len(results["passed"]), bound_at=datetime.now(timezone.utc).isoformat())
        save_binding("BOUND")
    report = {k: binding[k] for k in ("holder", "status", "run_id", "run_url") if k in binding}
    result = runner.focus_result(spec, holder, branch, base, head, selectors, run_id)
    if row.get("head_sha") == head:
        result = runner.note_scope(result, spec.repo, row.get("scope_review"))

    def before_post(_):
        if remote_base(clone, spec, head) != base:
            raise ValueError("destination changed before publication")
        guard()
        save_binding("PUBLISHING", publication=result["status"], post=result["post"])

    with dispatch_guard.checking(lambda: check_live(args, permit, spec, action="proof")):
        sent = runner.publish_result(spec, result, False, before_post)
    if sent["status"] == "RECONCILE":
        raise ValueError("proof not published: " + sent["reason"])
    if not sent.get("comment"):
        return dict(report, status="PUBLISHING")  # A timeout or missing URL is not permission to resend.
    return save_binding("READY-PROOF", comment=sent["comment"])


def bind_reviewed(args, permit, row, grant):
    """Bind one RECONCILE receipt that recorded no proof of its own to the joined head its task
    branch holds. The grant names that head (`accept_sha`), a successful hosted proof of exactly it
    (`proof_run`: a workflow dispatch, or a push that ran the card's proof workflow; either way its
    own record must prove the card's selectors and it must have passed exactly them, as for
    --bind-proof) and the independent review accepting it (`review`: a REVIEW on the card's board or
    the Lead board whose verdict is ACCEPT on its body's first non-empty line, or on an explicit
    `Verdict: ACCEPT` line that states the verdict alone). Everything is read before anything is
    written, and only the binding sidecar and one READY-PROOF post are written: never the receipt, a
    worker or a workflow run. A sidecar that does not describe this run, review and receipt, or that
    is malformed, is refused, never overwritten. The pass then accepts the bound proof as any other,
    on that head as it is: a destination that moved since the join is refused, never forward-merged.
    A preflight only reads. Returns the binding, published or awaiting its post's confirmation."""
    folder = args.state_dir
    if args.execute:
        require_actions(permit, "proof")  # the binding's one write is a READY-PROOF post
    plan, card, holder = row["plan"], row["card"], row["holder"]
    key, branch = f"{plan}/{card}", f"task/{plan}/{card}"
    head, run_id, review = (grant.get(name) for name in REVIEWED_GRANT)
    link = re.fullmatch(rf"(https://github\.com/{re.escape(runner.RECORDS_PROOF_REPO)}/issues/[1-9]\d*)"
                        r"#issuecomment-([1-9]\d*)", review if isinstance(review, str) else "")
    if not isinstance(head, str) or not re.fullmatch("[0-9a-f]{40}", head):
        raise ValueError("accept_sha must be the full 40-character SHA of the card's joined head")
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("proof_run must be the id of the hosted run that proved accept_sha")
    if not link:
        raise ValueError("review must be the URL of the review comment: "
                         f"https://github.com/{runner.RECORDS_PROOF_REPO}/issues/<n>#issuecomment-<id>")
    if row.get("also") or "also" in grant:
        raise ValueError("a card spanning several repositories is accepted by the orchestrator with "
                         "--also-ready-proof, never with accept_sha")
    spec = replace(card_spec(plan, card, grant.get("repo")), claims_left=grant.get("claims_left"))
    selectors = runner.extract_proof_selectors("", spec.proof, spec.repo)
    if (spec.repo != row["repo"] or spec.lane != row["lane"] or spec.plan_branch != row.get("plan_branch")
            or spec.board_url != row["board"] or grant.get("paths", []) != row["paths"] or not selectors
            or direct_main(spec) or pack_pr(spec) or runner.records_proof_route(spec.repo)):
        raise ValueError("grant and receipt disagree on repository, landing route, lane, board or scope, "
                         "or the card names no focused proof")
    if grant.get("claims_left") != row["claims_left"]:
        raise ValueError(f"grant claims_left {grant.get('claims_left')!r} differs from the receipt's "
                         f"{row['claims_left']!r}")
    if row["claims_left"].casefold() != "none":
        raise ValueError(f"the receipt leaves claims unproved ({row['claims_left']}): acceptance needs "
                         "claims_left none")
    if grant.get("integration") != "clean":
        raise ValueError('the grant needs "integration": "clean" for acceptance')
    boards = (spec.board_url, f"https://github.com/{runner.RECORDS_PROOF_REPO}/issues/{LEAD_BOARD}")
    clone = args.base_dir / spec.repo.split("/")[1]
    job = SimpleNamespace(spec=spec, holder=holder)
    try:
        tip = remote_base(clone, spec, head)  # The task branch itself must hold accept_sha.
    except ValueError as exc:
        if str(exc).startswith("remote task head"):
            raise ValueError(f"accept_sha {head} is not the head of {branch}: the branch moved") from None
        raise
    runner._fetch_origin(["git", "-C", str(clone)], time.monotonic() + 120)
    try:
        base = command("git", "merge-base", tip, head, cwd=clone).strip()
    except subprocess.CalledProcessError:
        base = ""
    if not re.fullmatch("[0-9a-f]{40}", base):
        raise ValueError(f"{head} does not join {spec.plan_branch} at {tip}")
    if base == head:
        raise ValueError(f"{head} is already on {spec.plan_branch}: nothing is left to accept")
    if base != tip:
        # Acceptance takes this head as it is: a forward merge onto a newer destination would run new CI.
        raise ValueError("destination moved: join and prove first")
    path = f".github/workflows/{runner.DEFAULT_PROOF_WORKFLOW}"
    deadline = time.monotonic() + 60
    info = runner._proof_api(spec.repo, f"actions/runs/{run_id}", deadline)
    event = info.get("event")
    if event == "push":
        if not runner.automatic_focus(spec.repo, branch) or info.get("path") != path:
            raise ValueError(f"proof run {run_id} is a push of {info.get('path')}, not the card's "
                             f"proof workflow {path}")
    elif event != "workflow_dispatch":
        raise ValueError(f"proof run {run_id} was triggered by {event}, not a push or a workflow dispatch")
    if not runner.focus_green(spec.repo, branch, head, selectors, run_id, deadline, path, run_attempt=1,
                              event=event):
        raise ValueError(f"proof run {run_id} has not completed")
    # As --bind-proof: the proof must have passed exactly the card's selectors and the head's `Proof:`
    # trailer, nothing skipped, deselected or unreported. The run object omits `inputs`, so only the
    # proof's own artifact and log prove what it ran.
    detail = {}
    results = runner.proof_results(spec.repo, run_id, 1, deadline, detail=detail)
    message = command("git", "show", "-s", "--format=%B", head, cwd=clone)
    check_proof_results(results, selectors, trailer_node_ids(runner.extract_proof_selectors(message, "", spec.repo)),
                        detail)
    check_proven_selectors(detail, head, selectors)
    comment = runner._proof_api(runner.RECORDS_PROOF_REPO, f"issues/comments/{link[2]}", deadline)
    # The comment is read by id alone: its own URL must be the granted one, on the card's board or the Lead's.
    if comment.get("html_url") != review or link[1] not in boards:
        raise ValueError(f"review comment {link[2]} is at {comment.get('html_url')}, not at {review} on the "
                         f"card's board {boards[0]} or the Lead board {boards[1]}")
    try:
        message = dev._dev_parse_message(load_workspace(ROOT, validate_registrations=False),
                                         comment.get("body") or "")
    except ValueError:
        message = None
    named = (rf"(?<![\w./-])(?:{re.escape(plan)}/{re.escape(card)}|task/{plan}/{re.escape(card)})(?![\w-])")
    if message is None:
        raise ValueError(f"review comment {link[2]} is not a board message")
    if message.message_type != "REVIEW":
        raise ValueError(f"review comment {link[2]} is a {message.message_type}, not a REVIEW")
    if {message.from_session, dev._dev_author(message)} & {holder}:
        raise ValueError(f"review comment {link[2]} is the holder's own, not an independent review")
    # As every verdict document opens: ACCEPT on the body's first non-empty line. Or an explicit
    # `Verdict: ACCEPT` line standing anywhere, bold or not and followed by nothing but punctuation:
    # never a condition, and never a later line that merely opens with ACCEPT.
    if not (re.match(r"\s*ACCEPT\b", message.body) or VERDICT_LINE.search(message.body)):
        raise ValueError(f"review comment {link[2]} does not open with ACCEPT or state Verdict: ACCEPT")
    if head not in message.body:
        raise ValueError(f"review comment {link[2]} does not name head {head}")
    if not re.search(named, message.body):
        raise ValueError(f"review comment {link[2]} does not name card {key}")
    proof = dict(row, worker_base=row.get("base_sha"), worker_sha=head)
    target = binding_path(folder, holder)

    def guard(published=None):
        guard_recorded_attempt(folder, row, job)
        dispatcher = plan_dispatcher(reservation(job)[0])
        if not dispatcher or dispatcher["session"] != permit["session"]:
            raise ValueError("wrong dispatcher for binding a reviewed delivery")
        checked = (dict(proof, status="PUBLISHING", post=published["post"], publication=published["publication"])
                   if published is not None else proof)
        comment = check_holder(job, proof=checked)
        check_live(args, permit, spec, action="proof")
        return comment

    def save_binding(status, **changes):
        binding.update(changes, status=status, updated=datetime.now(timezone.utc).isoformat())
        save(target, binding)
        return binding

    digest = hashlib.sha256((folder / (holder + ".json")).read_bytes()).hexdigest()
    # The sidecar as written, not only as read_binding accepts it: one that no longer describes this
    # run, review and receipt, or that is malformed, is refused, never overwritten, and no second
    # READY-PROOF is ever posted.
    binding = written_binding(target)
    if binding is not None:
        if (binding.get("receipt_sha256") != digest or binding.get("run_id") != run_id
                or binding.get("head_sha") != head or binding.get("review") != review):
            raise ValueError("a binding for another run, review or receipt state already exists for this attempt")
        if binding["status"] == "PUBLISHING":
            # The post may have landed. Read back the exact message; never resend it.
            comment = guard(binding)
            if not args.execute:
                return (f"proposed confirmation of the READY-PROOF posted for reviewed head {head}, "
                        "revalidate at execution")
            return save_binding("READY-PROOF", comment=comment)
        if binding["status"] != "BOUND":
            raise ValueError(f"binding already {binding['status']}: "
                             f"{binding.get('reason') or binding.get('comment', '')}")
        if binding["base_sha"] != base:
            raise ValueError("the joined head's base changed, inspect the board")
    guard()
    if not args.execute:
        return f"proposed acceptance of reviewed head {head}, revalidate at execution"
    if binding is None:
        binding = dict(kind=REVIEWED_DELIVERY, receipt=holder + ".json", receipt_sha256=digest, plan=plan,
                       card=card, lane=spec.lane, holder=holder, repo=spec.repo, branch=branch, base_sha=base,
                       head_sha=head, selectors=selectors, workflow=path, proof_event=event, run_id=run_id,
                       run_attempt=1, run_url=f"https://github.com/{spec.repo}/actions/runs/{run_id}",
                       review=review, bound_at=datetime.now(timezone.utc).isoformat())
        save_binding("BOUND")
    result = runner.focus_result(spec, holder, branch, base, head, selectors, run_id)
    if row.get("head_sha") == head:
        result = runner.note_scope(result, spec.repo, row.get("scope_review"))

    def before_post(_):
        if remote_base(clone, spec, head) != tip:
            raise ValueError("destination changed before publication")
        guard()
        save_binding("PUBLISHING", publication=result["status"], post=result["post"])

    with dispatch_guard.checking(lambda: check_live(args, permit, spec, action="proof")):
        sent = runner.publish_result(spec, result, False, before_post)
    if sent["status"] == "RECONCILE":
        raise ValueError("proof not published: " + sent["reason"])
    if not sent.get("comment"):
        return binding  # A timeout or missing URL is not permission to resend.
    return save_binding("READY-PROOF", comment=sent["comment"])


ADMISSION_POLL = 0.25
ADMISSION_LEASE = 15  # A paused waiter cannot hold up the queue indefinitely.
ADMISSION_WAIT = 15 * 60  # Keep a process for at most one default native timer interval.


class TurnDeferred(Exception):
    """A queued execution did not acquire admission. Preserve the last completed pass."""

    def __init__(self, reason, **details):
        super().__init__(reason)
        self.details = details


def admission_turns(folder):
    """FIFO positions only. A row is neither a grant nor a command that can start a pass."""
    path = folder / "passes" / "admission.queue"
    return read_record(path) if path.exists() else []


def live_waiter(row, now):
    # A heartbeat covers hosts where the process table is unreadable.
    return (row.get("owner") is not None and 0 <= now - row["heartbeat"] < ADMISSION_LEASE
            and modal.liveness(row["owner"]) != modal.GONE)


def admission_queue(folder):
    now = time.monotonic()
    return [dict(scope=row["scope"], transport=row["transport"], since=row["since"],
                 **(dict(state="waiting", pid=row["owner"]["pid"]) if live_waiter(row, now)
                    else dict(state="pending"))) for row in admission_turns(folder)]


@contextlib.contextmanager
def turn_lock(path, deadline):
    """Even a timer suspended while editing the FIFO must not collect unbounded processes."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.with_suffix(".queue.lock").open("a") as guard:
        deadline = min(deadline, time.monotonic() + ADMISSION_LEASE)
        while True:
            try:
                fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise ValueError("admission queue lock unavailable, check the supervisor") from None
                time.sleep(ADMISSION_POLL)
        yield


def wait_for_admission(args, lock, permit):
    """Only live timers contend. Keep the oldest position across duplicate wakes, death or timeout.

    The queue lock serializes registration and the *nonblocking* try on admission.lock. No checkout,
    board read, worker, or sleep under the queue lock. Consuming the turn when its pass acquires
    admission lets a wake during a long scan queue one further scan. A self-refresh re-enters this
    same protocol before doing anything, alongside any turns that arrived during the first scan.
    """
    path = args.state_dir / "passes" / "admission.queue"
    scope, transport = pass_record(args).stem, pass_transport(args)
    owner, token = modal.runner_identity(), uuid.uuid4().hex
    start = time.monotonic()
    deadline = start + min(ADMISSION_WAIT, pass_ceiling() / 2)
    queued = False
    while True:
        # Another assignment cannot inherit a waiting process.
        check_local(args, permit)
        with turn_lock(path, deadline):
            rows = admission_turns(args.state_dir)
            now = time.monotonic()
            row = next((r for r in rows if (r["scope"], r["transport"]) == (scope, transport)), None)
            # A paused caller must never take a turn another wake has adopted, even if it is now free.
            if queued and (not row or row.get("token") != token):
                raise TurnDeferred("admission turn taken over by a later wake", scope=scope, transport=transport)
            if row is None:
                row = dict(scope=scope, transport=transport, since=datetime.now(timezone.utc).isoformat())
                rows.append(row)
            elif not queued and live_waiter(row, now):
                raise TurnDeferred("coalesced with queued admission", scope=scope, transport=transport,
                                   since=row["since"], waiter_pid=row["owner"]["pid"])
            if now >= deadline:
                row.update(owner=None)
                save(path, rows)
                # The schedule-bound Pulse observer recognizes this exact deferral.
                raise TurnDeferred("admission busy, retry next pass", scope=scope, transport=transport,
                                   since=row["since"], state="pending", wait_expired=True,
                                   lock_holder_pid=lock_holder(lock))
            if not any(live_waiter(r, now) for r in rows[:rows.index(row)]):
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    pass
                else:
                    rows.remove(row)
                    if path.exists():
                        save(path, rows)
                    return dict(scope=scope, transport=transport, since=row["since"],
                                waited_seconds=round(now - start, 2))
            if not queued or now - row["heartbeat"] >= ADMISSION_LEASE / 3:
                row.update(owner=owner, token=token, heartbeat=now)
                save(path, rows)
            queued = True
        time.sleep(ADMISSION_POLL)


@contextlib.contextmanager
def admission(args, queued_permit=None):
    """Count complete admission attempts, not individual controller checks."""
    with (args.state_dir / "admission.lock").open("a") as lock:
        turn = None
        if queued_permit is None:
            try_lock(lock)
        else:
            turn = wait_for_admission(args, lock, queued_permit)
        yield turn
        # A fast-forward replaces this process. A busy pass, a preflight
        # or a failed late check must preserve this transport's streak.
        if args.execute:
            try:
                clear_deferrals(deferral_scope(args))
            except OSError as exc:
                # The claims are already committed. Do not strand their workers.
                print(f"warning: could not clear dispatch deferrals: {exc}", file=sys.stderr, flush=True)


def tick(args):
    if not args.execute and not getattr(args, "preflight", None):
        # A preview/admit pass reads plan records from this checkout, so a stale or diverted tree
        # emits false ADMIT lines for rows that already landed (TOOL-FAULT #5476/8019093819).
        # Require the same clean checkout at the current main the execute path already requires.
        current()
        return queue(args)
    args = copy.copy(args)  # Grant window belongs to this pass, not the next one.
    with contextlib.ExitStack() as attempts:
        return dispatch_tick(args, attempts)


def dispatch_tick(args, attempts):
    pickup_agent = getattr(args, "native_relay_agent", None)
    if pickup_agent is not None and args.execute:
        modal.refuse_detach_under_seccomp()
    folder = args.state_dir
    folder.mkdir(parents=True, mode=0o700, exist_ok=True)
    # Reaping is destructive, so only a pass that will execute runs a reap — never a read-only
    # `--preflight` — and only once the lane's assignment is verified live: a revoked, stopped or
    # unreadable assignment must not kill a running pass before admission validates it (#6479). An
    # assignment this host cannot verify reaps nothing and is left to the ordinary path below.
    reaped = []
    queued_permit = None
    if args.execute:
        scheduled = getattr(args, "detached", False) or getattr(args, "queue_admission", False)
        try:
            initial = pass_grant(args)
            check_refresh_authority(initial["authority"]["digest"])
        except (OSError, ValueError):
            if scheduled:
                raise
        else:
            if scheduled:
                queued_permit = initial
            # A pass that hung on this scope is still named in its record. Reap it before taking the
            # admission lock it may still hold, so this tick starts the work that pass was admitted for
            # (#6467).
            if permits(initial, "reap"):
                reaped = reap_passes(args)
    with admission(args, queued_permit) as turn:
        if getattr(args, "detached", False):
            # A detached pass adds itself to the ones its record names as soon as it is admitted. The last
            # complete result and the passes still running stay there until a pass writes another result,
            # which drops every entry that reads gone.
            target = pass_record(args)
            with record_lock(target):
                previous = read_record(target) if target.exists() else {}
                save(target, naming(dict(previous, scope=target.stem),
                                   [*(previous.get("detached") or []), modal.runner_identity()]))
        permit = pass_grant(args)
        fingerprint = permit["authority"]["digest"]
        if queued_permit is not None and queued_permit["authority"]["digest"] != fingerprint:
            raise AuthorityRefused("changed", "the lane's rights changed while this pass waited for its turn")
        # Nothing has been claimed, posted or launched yet. A pass that has deferred `DEFER_LIMIT` times
        # in a row admits on its last-good base here rather than deferring again (#6467).
        stale = admit_or_defer(args, fingerprint)
        # A worker's pass that died leaves no terminal receipt of its own: record it before this
        # pass reads any holder, so its paths are free and its holder may recover.
        explicit_cards = permit.get("cards")
        guarded, overlay_holds = {}, []
        if isinstance(explicit_cards, dict):
            guarded = {key: grant for key, grant in explicit_cards.items()
                       if isinstance(grant, dict) and "reconcile_recovery" in grant}
        # A short `{"reconcile_recovery": ...}` ruling rides on the card's bounded READY grant like a retry does.
        for key, one in (permit.get("overlays") or {}).items():
            if "reconcile_recovery" in one and key not in guarded:
                try:
                    guarded[key] = ready_grant(permit, *key.split("/"), context(key.partition("/")[0]))
                except (KeyError, OSError, ValueError, subprocess.SubprocessError) as exc:
                    overlay_holds.append(f"{key}: {reason(exc)}")
        recovered = recover_runners(folder, args.base_dir, guarded=guarded) if args.execute else []
        for key in recovered:
            print(f"RECOVERED {key}", file=sys.stderr, flush=True)
        for key, state in sorted(stranded_runners(folder).items()):
            print(f"{state.upper()} {key}: its paths stay reserved; "
                  + ("stop the worker and reconcile it by hand" if state == ORPHAN
                     else "check that nothing of it runs, then reconcile it by hand"), file=sys.stderr, flush=True)
        snapshot = SimpleNamespace()
        report = queue(args, permit, snapshot=snapshot)
        recovery_holds = []
        rejected = {}
        if args.execute and guarded and report.get("mode") == "programmatic" and report.get("session"):
            validate_grant(permit, report)
            check_live(args, permit)
            changed = False
            for key, grant in guarded.items():
                if args.plan is not None and str(args.plan) != key.partition("/")[0]:
                    continue
                try:
                    if stale:
                        raise ValueError("recovery requires a current controller")
                    if not re.fullmatch(r"[1-9]\d*/[A-Za-z0-9][A-Za-z0-9.-]*", key):
                        raise ValueError("expected a plan and card for recovery")
                    archived, awaiting_release = recover_interrupted_attempt(args, permit, report, key, grant)
                    if archived:
                        recovered.append(key)
                        changed = True
                    if awaiting_release:
                        recovery_holds.append(f"{key}: verify the exact board RELEASE before replacement")
                except (KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError) as exc:
                    recovery_holds.append(f"{key}: {reason(exc)}")
                    # An earlier pass may have left this card's journal `ready`. Fresh evidence that
                    # rejects the recovery outranks it: nothing may claim or launch the card now.
                    rejected[key] = reason(exc)
            if changed:
                report = queue(args, permit, snapshot=snapshot)
            report["holds"].extend(recovery_holds)
        report["holds"].extend(overlay_holds)
        if turn:
            report["admission_turn"] = turn
        report["recovered"] = recovered
        if stale:
            report["stale_controller"] = stale
        if reaped:
            report["reaped"] = reaped
        cards = permit_cards(permit)
        accepting = any("accept_sha" in g for g in cards.values()) or acceptance_continues(folder)
        pending = [r for r in receipts(folder) if args.execute and report.get("mode") == "programmatic"
                   and (r["status"] in PROOF_STATES
                        or (getattr(args, "native_parent", False) and native_stranded(r))
                        # Its runner died between the proof handoff and the first poll.
                        or r["status"] == "RUNNING" and "head_sha" in r and dead_runner(r))
                   and (f"{r['plan']}/{r['card']}" in cards or permit.get("grant_ready") is True)
                   and r["lane"] == report["lane"] and (not args.plan or str(args.plan) == r["plan"])]
        if not report["candidates"] and not ((accepting or pending) and report.get("mode") == "programmatic"
                                             and report.get("session")):
            if report.get("mode") == "programmatic" and report.get("session"):
                # An empty queue is still an admitted pass: check the permit before
                # reporting that nothing started. Holds returned before a session
                # exists (paused, no go, no active plan) keep their hold untouched.
                validate_grant(permit, report)
                check_routes(permit)
                check_grant_ready(permit)
                check_live(args, permit, lane=report["lane"])
                report["permit"] = "checked"
                report["preview"] = dict(workers_started=0, permit="checked", handoffs=[])
            return report
        validate_grant(permit, report)
        # A stop on one plan removes only that plan: its cards are refused below, the others go on.
        permit["stopped_plans"] = (check_live(args, permit, lane=report["lane"]) or {}).get("stopped_plans", [])
        report["permit"] = "checked"
        if stale and (pending or accepting):
            raise RefreshDeferred("proof or acceptance requires a current controller, retry next pass")
        proofs, holds = [], []
        for row in pending:
            key = f"{row['plan']}/{row['card']}"
            try:
                if any(s.startswith(f"REVIEW [{row['plan']}] ") and "verdict:" not in s
                       for s in report["attention"]):
                    raise ValueError("independent review due")
                if native_stranded(row):
                    try:
                        result = resume_native(args, permit, row)
                    except Exception as exc:
                        # One retained card must not turn every scheduler wake into a failed pass.
                        report["skipped"].append(refusal(key, Refused(
                            f"retained native result for {row['holder']}: {reason(exc)}",
                            "Orchestrator checks the original attempt and escalates unresolved custody to the Lead.")))
                        continue
                else:
                    result = resume_proof(args, permit, row["holder"])
                if result:
                    proofs.append({k: result[k] for k in ("holder", "status", "proof_state", "run_url", "comment",
                                                          "pr_to_open", "resumed_native")
                                   if k in result})
                    if result["status"] not in NORMAL_DELIVERY_STATUSES:
                        holds.append(f"{key}: {result.get('reason', result['status'])}")
            except Exception as exc:
                holds.append(f"{key}: {reason(exc)}")
        integrations = integrate_ready(args, permit, report) if accepting else []
        if args.execute and (integrations or any(p["status"] != "PROOF_PENDING" for p in proofs)):
            refused = report.get("skipped")  # What acceptance refused above outlives the fresh queue.
            report = queue(args, permit, snapshot=snapshot)
            report["recovered"] = recovered
            report["holds"].extend(recovery_holds)
            if turn:
                report["admission_turn"] = turn
            if refused and (fresh := report.setdefault("skipped", [])) is not refused:
                fresh[:0] = refused
        if proofs:
            report["proofs"] = proofs
        if integrations:
            report["integrations"] = integrations
            holds.extend(x for x in integrations if "orchestrator:" in x)
        report["holds"].extend(holds)
        if not report["candidates"]:
            return report
        # Every repository an active receipt wrote is reserved against later writers: a holder's
        # other repositories (`also`) as much as the first.
        active = [dict(repo=r["repo"], paths=r.get("reservation_paths") or r["paths"],
                       holder=receipt["holder"], status=receipt["status"])
                  for receipt in receipts(folder) if receipt["status"] in ACTIVE for r in attempt_rows(receipt)]
        jobs = []
        excluded = set()
        # No --limit (the timer/repeat pass) dispatches every eligible candidate; an explicit
        # --limit 1 is the supervised first pass. The provider rate limit still applies upstream.
        # A named keeper is one free consumer. Do not spend its slot twice within this admission.
        limit = 1 if pickup_agent is not None else getattr(args, "limit", None)
        # Every candidate preparation is read-only; share one GitHub GET cache across the loop so
        # a lane with many READY cards reads each plan board once instead of once per card.
        with dev._dev_reads_once():
            while len(jobs) < min(len(report["candidates"]) if limit is None else limit,
                                  len(report["candidates"])):
                plan, card, target = report["candidates"][len(jobs)]
                key = plan + "/" + card
                try:
                    if key in rejected:
                        raise ValueError(f"guarded recovery was rejected this pass: {rejected[key]}")
                    job = prepare(key, target, permit, args)
                    # A route the provider keeps refusing, or a card that keeps failing the same way, stops
                    # here and nowhere else: the other cards of the lane still start.
                    dispatch_breaker.check(folder, key, f"{job.provider}/{job.model}")
                    if job.native:
                        # A native card is reserved only while a fresh, eligible consumer can take it
                        # inside the take window (#6472). Otherwise the pass would publish work no
                        # supervisor can pick up and a later pass would defer behind it. Refuse the
                        # card here, before any claim.
                        ready = native_readiness(folder, lane=report["lane"], model=job.model, agent=pickup_agent)
                        if not ready["ready"]:
                            raise Refused(ready["reason"], ready["next_actor"])
                        if pickup_agent is not None:
                            if job.provider != PARENT or job.spec.route not in ("X", "S"):
                                raise ValueError("the automatic relay requires a native parent X/S binding")
                            job = replace(job, native_pickup=(pickup_agent, args.native_relay_wrapper))
                    prior = holder_receipt(folder, job)
                    if any(earlier.holder == job.holder for earlier in jobs):
                        raise ValueError(f"{job.holder}: holder already prepared for another card")
                    if not job.reserved and prior:
                        raise ValueError("prior receipt exists, reconcile before retry")
                    reservations = active
                    if job.reserved:
                        reservations = [r for r in active if r["status"] == "PREPARED" or r["holder"] != job.holder]
                    if job.spec.lane != report["lane"]:
                        raise ValueError("plan points to a different lane")
                    if conflict := reservation_conflict(job, reservations):
                        report.setdefault("reservation_conflicts", {})[key] = conflict
                        raise ValueError("reserved path overlap")
                    if args.execute:
                        check_claim_basis(folder, job)
                        job = attempts.enter_context(attempt_claim(folder, job))
                    jobs.append(job)
                    active = reservations
                    active.extend(dict(repo=c.spec.repo, paths=c.forecast, holder=job.holder, status="PREPARED")
                                  for c in job.repositories)
                except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
                    # One card's refusal is not a failed pass: the other cards still start, and the
                    # pass exits 0. Only a hold on the pass itself (permit, lane, state) fails it.
                    report["skipped"].append(refusal(key, exc))
                    if not hasattr(snapshot, "select"):
                        break
                    # Only the failed card and later slots can change. Keep the prepared prefix. The
                    # reader re-selects its own admissions only: a reserved start refused here stays out.
                    excluded.add(key)
                    report["lines"] = snapshot.select(excluded)
                    plan_limit, cap, per_tick, lane_active, reserved = snapshot.limits
                    report["candidates"] = admissions(report["lines"], plan_limit, cap, per_tick, lane_active,
                                                      [c for c in reserved if f"{c[0]}/{c[1]}" not in excluded])
        if permit.get("grant_ready") is True:
            # Which cards this pass granted from the permit's defaults rather than its own `cards`.
            report["auto_granted"] = {f"{j.spec.plan}/{j.spec.card}": dict(
                repo=j.spec.repo, paths=list(j.paths), claims_left=j.spec.claims_left,
                **({"also": {c.spec.repo.rsplit("/", 1)[-1]: dict(paths=list(c.paths)) for c in j.also}}
                   if j.also else {}))
                for j in jobs if f"{j.spec.plan}/{j.spec.card}" not in cards}
        if not args.execute or not jobs:
            report["prepared"] = [prepared(j) for j in jobs]
            return report
        if pending or accepting:
            # A resumed proof or acceptance may already have posted or pushed. Never rerun those
            # steps: a moved main defers new admissions to the next pass.
            try:
                current()
            except ValueError as exc:
                report["holds"].append(f"new admissions wait for the next pass: {reason(exc)}")
                return report
        elif stale is None:
            # This pass admitted on a current checkout before the queue. Read again, since preparing
            # jobs and reading boards takes time; a pass that already admitted on its last-good base
            # is not deferred over the same read a second time (#6467).
            if (admitted := admit_or_defer(args, fingerprint, jobs)):
                report["stale_controller"] = admitted
        else:
            # A pause or pin change can land while reading the queue. An
            # already-counted pass must recheck without spending a second turn.
            try:
                current_or_refresh(fingerprint)
            except RefreshDeferred as exc:
                if not unrelated_landings(args, exc.changed, jobs):
                    raise
        require_actions(permit, "claim", "reserve")
        check_live(args, permit, lane=report["lane"])
        for job in jobs:
            activate_attempt(folder, job)
        outcome = {"tracked": False, "touched": [], "refused": []}
        try:
            # Claims share one lane brief. Otto applies each reservation separately,
            # after planning its effects in the scratch checkout.
            # Each job's own plan is judged before its own effects (`authorize`); the guard Otto runs
            # around every effect of the batch asks only about the lane.
            with dispatch_guard.checking(lambda: check_live(args, permit, lane=report["lane"])):
                parameters = inspect.signature(claim).parameters
                options = {key: value for key, value in dict(
                    outcome=outcome, authorize=lambda job: check_live(args, permit, job.spec, action="claim")).items()
                    if key in parameters}
                published = claim(jobs, report["session"], folder, **options)
            if published:
                report["progress"] = published
            refused = {job.holder: exc for job, exc in outcome["refused"]}
            for job in jobs:
                if job.holder in refused:
                    report.setdefault("skipped", []).append(refusal(f"{job.spec.plan}/{job.spec.card}", refused[job.holder]))
                else:
                    record(folder, job, "CLAIMED", **({"progress": published} if published else {}))
            jobs = [job for job in jobs if job.holder not in refused]
            if not jobs:
                return report
        except Exception as exc:
            for job in (outcome["touched"] if outcome["tracked"] else jobs):
                record(folder, job, "RECONCILE", reason=reason(exc))
            raise

    def launch(job):
        if job.native:
            # A relay may take this offer from another process. Keep the admitted tuple,
            # not a copy of the permission or an invitation to adopt a successor.
            job = replace(job, launch_authority=dict(permit["authority"]))
        def authorize():
            # The guard cannot tell a worker's spawn from its push, PR and proof: it permits the whole chain.
            require_actions(permit, *WORKER_CHAIN)
            return check_live(args, permit, job.spec)

        return run_one(job, folder, args.base_dir, muse_cli_login=args.muse_cli_login, authorize=authorize)

    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        report["results"] = list(pool.map(launch, jobs))
    return report


def prepared(job):
    """What preflight reports of a prepared job: each repository it writes, its destination and base."""
    entry = dict(plan=job.spec.plan, card=job.spec.card, model=job.model, effort=job.effort,
                 transport="native" if job.native else "cli",
                 repo=job.spec.repo, destination=job.spec.plan_branch, base=job.expected_base,
                 paths=list(job.paths), clean_refresh=job.integrate)
    if job.reservation_paths:
        entry["reservation_paths"] = list(job.reservation_paths)
    if job.native_pickup:
        entry["pickup_agent"] = job.native_pickup[0]
    if job.also:
        entry["also"] = [dict(repo=c.spec.repo, destination=c.spec.plan_branch, base=c.expected_base,
                              paths=list(c.paths), clean_refresh=c.integrate) for c in job.also]
    if job.proof_venue:
        entry["proof_venue"] = job.proof_venue
    return entry


def _positive_int(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("--limit takes a positive whole number")
    return value


def detach_relay(args):
    """`--relay-native --detach`: the same command again with `--detached`, in a session of its own, so
    the relay and the author it runs outlive the turn whose tool call started them (#6437 item 3)."""
    modal.refuse_detach_under_seccomp()
    logs = args.state_dir / "relays"
    logs.mkdir(mode=0o700, parents=True, exist_ok=True)
    log = logs / f"{args.relay_native}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.log"
    command = list(sys.argv[1:])
    if not args.state_dir.is_absolute():
        command += ["--state-dir", str(Path.cwd() / args.state_dir)]
    with open(log, "a", encoding="utf-8") as output:
        child = subprocess.Popen(modal.child_command(__file__, [*command, "--detached"]), cwd=ROOT,
                                 stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                                 start_new_session=True)
    print(json.dumps(dict(detached=True, pid=child.pid, log=str(log.resolve()))))
    return 0


def detach(args):
    """`--detach`: this command again with `--detached`, in a session of its own, started from ROOT with its
    output in a log under the state directory. Returns at once with one JSON line naming the pass's PID and
    its log. The pass then runs as one started in the foreground does (admission lock, claims, receipts and
    workers) and outlives the turn whose tool call started it: a harness that ends that call kills its
    process tree, not a session of its own."""
    modal.refuse_detach_under_seccomp()
    passes = args.state_dir / "passes"
    passes.mkdir(mode=0o700, parents=True, exist_ok=True)
    log = passes / f"{pass_record(args).stem}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.log"
    # The same interpreter options and arguments, with the script by absolute path. Each path argument that is
    # relative is given again as an absolute one, since the pass runs from ROOT: argparse keeps an option's
    # last value. A legacy `--execute PATH` is carried as typed and normalized again by the child.
    command = list(sys.argv[1:])
    for option, value in (("--state-dir", args.state_dir), ("--base-dir", args.base_dir)):
        if not value.is_absolute():
            command += [option, str(Path.cwd() / value)]
    with open(log, "a", encoding="utf-8") as output:
        child = subprocess.Popen(modal.child_command(__file__, [*command, "--detached"]), cwd=ROOT,
                                 stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                                 start_new_session=True)
    print(json.dumps(dict(detached=True, pid=child.pid, log=str(log.resolve()))))
    return 0


# Routine per-plan/per-card waits for an independent review pause only that plan; they are
# reported in `holds` for the orchestrator, never pass/host failures (TOOL-FAULT #7924358970).
REVIEW_HOLD = re.compile(
    r"^(?:Plan \d+ awaits independent review|\d+/\S+: (?:orchestrator: )?independent review due)$")


def pass_failure_holds(holds):
    """Holds that represent a pass-level stop or failure, excluding routine due-review waits."""
    return [hold for hold in (holds or ()) if not REVIEW_HOLD.fullmatch(hold)]


# Routine delivery statuses where the dispatcher worked cleanly: a worker's published BLOCKED
# report (or a cleanly published failed hosted proof) is a normal card outcome, never a
# pass/host failure (TOOL-FAULT #7927658010). Unposted failures become RECONCILE/PUBLISHING.
NORMAL_DELIVERY_STATUSES = frozenset({"READY-PROOF", "PROOF_PENDING", "BLOCKED"})


def pass_failure_results(results):
    """Worker results that represent a delivery or host failure (e.g. RECONCILE, DIED)."""
    return [row for row in (results or ()) if row.get("status") not in NORMAL_DELIVERY_STATUSES]


def legacy_mode(args):
    """`--execute` and `--preflight` are boolean modes. A scheduler written for the permit layer still passes
    them a path: the value is dropped here, unread, so nothing is opened, logged or derived from it and no
    permit file can stand in for the lane's live assignment."""
    args.execute = args.execute is not None
    args.preflight = args.preflight is not None
    return args


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    scope_args = parser.add_mutually_exclusive_group(required=True)
    scope_args.add_argument("--lane")
    scope_args.add_argument("--plan", type=int)
    scope_args.add_argument("--status", action="store_true", help="read local attempt receipts only")
    scope_args.add_argument("--clear-breaker", metavar="TARGET",
                            help="lift the retry breaker on one card (PLAN/CARD) or one route (PROVIDER/MODEL) "
                                 "once its cause is fixed")
    scope_args.add_argument("--bind-proof", metavar="PLAN/CARD",
                            help="bind one RECONCILE receipt to an exact-head hosted proof run and publish it once")
    scope_args.add_argument("--take-native", metavar="HOLDER", help="assign one waiting prompt to --agent")
    scope_args.add_argument("--reply-native", metavar="HOLDER", help="relay --agent final answer from stdin")
    scope_args.add_argument("--relay-native", metavar="HOLDER",
                            help="take one waiting prompt, run --author for it and relay its final message, "
                                 "so no orchestrator turn is on the handoff's critical path")
    parser.add_argument("--agent", help="fresh native subagent name for take/reply, or the consumer name for --supervise")
    parser.add_argument("--next-wake", type=_positive_int, metavar="MINUTES",
                        help="with --supervise: minutes from now until this consumer next wakes, so a "
                             "producer can tell whether it can take a card inside the take window")
    parser.add_argument("--native-model", metavar="MODEL",
                        help="with --take-native, --reply-native or --relay-native: the model the taker "
                             "reports it runs, kept beside the claimed model for a later reader")
    parser.add_argument("--native-attempt", metavar="ID",
                        help="with --reply-native: ID returned by the take for this handoff")
    parser.add_argument("--author", metavar="CMD",
                        help="with --relay-native: the author command to run, with {prompt}, {worktree}, "
                             "{holder} and {final} filled from the handoff")
    parser.add_argument("--native-ledger", type=Path, metavar="LEDGER",
                        help="with --take-native or --relay-native: the spend ledger the handoff's GLM runner "
                             "reserves in, so a later pass can tell that runner from a dead one")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inspect", action="store_true", help="show local dispatch mode and handoff without contacting GitHub")
    # Bare flags. A cron entry written for the permit layer still says `--execute PATH` or `--preflight PATH`:
    # the value is accepted so that entry keeps running and is then thrown away unread (`legacy_mode`), so no
    # path is ever opened, logged or consulted for a right. Authority is the lane's live assignment alone.
    mode.add_argument("--execute", nargs="?", const=True, default=None, metavar="LEGACY_PATH",
                      help="claim and run the cards the lane's live assignment grants (a legacy PATH is ignored unread)")
    mode.add_argument("--preflight", nargs="?", const=True, default=None, metavar="LEGACY_PATH",
                      help="validate without claiming or launching (a legacy PATH is ignored unread)")
    mode.add_argument("--authority", action="store_true",
                      help="read-only: print this lane's non-secret authority assignment and the digest a RULING approves; "
                           "with --live, also verify it against canonical main, the board and this host")
    parser.add_argument("--live", action="store_true", help="with --authority: also verify live")
    mode.add_argument("--supervise", metavar="MODEL",
                      help="announce --agent as this lane's native consumer for MODEL, so a producer may "
                           "reserve native cards for it; refresh the announcement on each wake")
    parser.add_argument("--limit", type=_positive_int, default=None, metavar="N",
                        help="new starts this pass; omitted dispatches every eligible card "
                             "(timer pass), use --limit 1 for a supervised first pass")
    parser.add_argument("--queue-admission", action="store_true",
                        help="join the admission FIFO on a scheduled foreground --execute "
                             "(automatic for detached execution)")
    parser.add_argument("--base-dir", type=Path, default=runner.DEFAULT_BASE_DIR)
    parser.add_argument("--state-dir", type=Path, default=Path.home()/".local/state/astrid-dispatch")
    parser.add_argument("--muse-cli-login", action="store_true")
    parser.add_argument("--native-astra", metavar="MODEL",
                        help="live Codex parent available for X/S subagents on this host")
    parser.add_argument("--native-parent", action="store_true",
                        help="live supervising parent on this host for the permit's native routes bindings")
    parser.add_argument("--native-relay-agent", metavar="NAME",
                        help="with --native-parent and --native-relay-wrapper, take one X/S handoff "
                             "immediately as this announced consumer")
    parser.add_argument("--native-relay-wrapper", type=Path, metavar="PATH",
                        help="absolute host Bash script called with MODEL PROMPT WORKTREE HOLDER FINAL")
    parser.add_argument("--pickup-prompt", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--run-id", type=int, metavar="ID", help="hosted focused-proof run for --bind-proof")
    parser.add_argument("--holder", metavar="HOLDER", help="the receipt's holder for --bind-proof")
    parser.add_argument("--detach", action="store_true",
                        help="with --execute or --relay-native: start it in a session of its own and return at once "
                             "with one JSON line naming its PID and log, so its workers outlive the turn that ran this "
                             "command")
    parser.add_argument("--detached", action="store_true", help=argparse.SUPPRESS)  # The pass --detach started.
    args = legacy_mode(parser.parse_args())
    if args.authority and not args.lane:
        parser.error("--authority reads one lane: pass --lane")
    if args.live and not args.authority:
        parser.error("--live belongs to --authority")
    if args.bind_proof:
        if args.run_id is None or args.holder is None or args.inspect:
            parser.error("--bind-proof requires --run-id and --holder, without --inspect")
        if args.execute or args.preflight:
            parser.error("--bind-proof is its own command, never combined with --execute or --preflight")
    elif args.run_id is not None or args.holder is not None:
        parser.error("--run-id and --holder belong to --bind-proof")
    relaying = (args.take_native is not None or args.reply_native is not None
                or args.relay_native is not None)
    if relaying and (args.execute or args.preflight or args.inspect or args.native_astra is not None
                     or args.native_parent):
        parser.error("take/reply cannot launch a pass")
    if args.supervise is not None and not args.lane:
        parser.error("--supervise announces a lane's consumer: pass --lane")
    if args.supervise is not None and (args.execute or args.preflight or args.inspect or relaying):
        parser.error("--supervise is its own command, never combined with a pass or a take")
    if (relaying or args.supervise is not None) != bool(args.agent):
        parser.error("use --agent with --take-native, --reply-native, --relay-native or --supervise")
    if args.supervise is not None and not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", args.agent):
        parser.error("--supervise needs a short --agent name")
    if args.next_wake is not None and args.supervise is None:
        parser.error("--next-wake belongs to --supervise")
    if args.native_model is not None and not relaying:
        parser.error("--native-model belongs to --take-native, --reply-native or --relay-native")
    if args.native_attempt is not None and args.reply_native is None and args.pickup_prompt is None:
        parser.error("--native-attempt belongs to --reply-native or an automatic pickup")
    if args.relay_native is not None and not args.author:
        parser.error("--relay-native needs --author")
    if args.author and args.relay_native is None:
        parser.error("--author belongs to --relay-native")
    if args.native_ledger is not None and args.take_native is None and args.relay_native is None:
        parser.error("--native-ledger belongs to --take-native or --relay-native")
    if args.native_astra is not None and (not args.native_astra or args.status or args.inspect or args.bind_proof):
        parser.error("--native-astra requires a model and a lane or plan pass")
    if args.status and (args.execute or args.preflight or args.inspect):
        parser.error("--status only reads local state")
    if args.clear_breaker and (args.execute or args.preflight or args.inspect or args.bind_proof):
        parser.error("--clear-breaker is its own command, never combined with a pass")
    if args.native_parent and (args.native_astra is not None or args.status or args.inspect or args.bind_proof):
        parser.error("--native-parent requires a lane or plan pass without --native-astra")
    if args.native_relay_agent is not None or args.native_relay_wrapper is not None:
        if not (args.native_parent and (args.execute or args.preflight)
                and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", args.native_relay_agent or "")
                and args.native_relay_wrapper):
            parser.error("use --native-relay-agent NAME and --native-relay-wrapper PATH together "
                         "with --native-parent and --execute or --preflight")
        wrapper = args.native_relay_wrapper
        if not (wrapper.is_absolute() and wrapper.is_file() and os.access(wrapper, os.R_OK)):
            parser.error("--native-relay-wrapper requires an absolute readable Bash script")
    if args.pickup_prompt is not None and not (args.relay_native and args.native_model):
        parser.error("--pickup-prompt requires --relay-native with --native-model")
    if args.detach and not (args.execute or args.relay_native):
        parser.error("--detach belongs to an execute pass or a native relay")
    if args.queue_admission and not args.execute:
        parser.error("--queue-admission requires --execute")
    if args.lane and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.lane):
        parser.error("expected a lane name")
    passes = args.state_dir / "passes"
    done = 0  # A pass reads its own refresh count first; one that fails below still reports it.
    own = modal.runner_identity() if args.detached else None  # What a detached pass named at its admission.
    try:
        if relaying:
            if args.relay_native is not None:
                # A relay started with --detached keeps --detach on its command line and is itself the
                # detached relay: it never starts another.
                if args.detach and not args.detached:
                    return detach_relay(args)
                report = relay_native(args.state_dir, args.relay_native, args.agent,
                                      shlex.split(args.author), ledger=args.native_ledger,
                                      model=args.native_model, pickup_prompt=args.pickup_prompt,
                                      attempt=args.native_attempt)
            else:
                report = relay(args.state_dir, args.take_native or args.reply_native, args.agent,
                               None if args.take_native else sys.stdin.read(8193), ledger=args.native_ledger,
                               model=args.native_model, attempt=args.native_attempt)
        elif args.supervise is not None:
            report = announce_consumer(args.state_dir, args.agent, lane=args.lane, model=args.supervise,
                                       next_wake=args.next_wake)
        elif args.clear_breaker:
            report = dict(cleared=dispatch_breaker.clear(args.state_dir, args.clear_breaker),
                          target=args.clear_breaker)
        elif args.status:
            rows = receipts(args.state_dir)
            handoffs = native_handoffs(rows)
            for row in rows:
                binding = read_binding(args.state_dir, row)
                if binding:
                    row["binding"] = {k: binding.get(k) for k in ("status", "run_id", "run_url", "comment",
                                                                  "bound_at", "head_sha", "review")}
                if row["status"] == "RUNNING" and (state := runner_state(row)) != "alive":
                    row["runner"] = state
            report = {"passes": pass_records(passes), "receipts": rows, "waiting_native": waiting_native(rows),
                      "admission_queue": admission_queue(args.state_dir),
                      "native": {"result_protocol": 1, "consumers": list(native_consumers(args.state_dir).values()),
                                 "handoffs": handoffs},
                      "detached": detached_passes(passes), "breakers": dispatch_breaker.snapshot(args.state_dir)}
        elif args.authority:
            assigned = authority_for_lane(args)
            report = dict(assignment=assigned)
            if args.live:
                report["live"] = verify_live_authority(admitted_tuple(assigned))
        elif args.inspect:
            report = inspect_scope(args)
        elif args.bind_proof:
            report = bind_proof(args)
        else:
            # A pass started with --detached keeps --detach on its command line and is itself the detached
            # pass: it never starts another.
            if args.detach and not args.detached:
                return detach(args)
            # Read before the pass runs: a malformed value must not fail a pass that has already
            # run, and a pass warns about it once, here.
            done = refresh_count()
            report = tick(args)
            report.update(refreshed(done))
            if args.execute:
                report["native_result_protocol"] = 1
                pending = native_recovery_report(receipts(args.state_dir), report.get("reservation_conflicts", {}))
                if pending:
                    report["native_recovery"] = pending
        code = int(bool((args.execute or args.preflight) and pass_failure_holds(report.get("holds")))
                   or (args.bind_proof and report.get("status") != "READY-PROOF")
                   or bool(pass_failure_results(report.get("results")))
                   # A broken `--relay-native` author (a non-zero exit) is a failed relay, never a
                   # delivered result: its caller must learn it did not run (RM#22/8176423295).
                   or bool(args.relay_native is not None and report.get("failed")))
    except AdmissionBusy as exc:
        # A colliding timer may retry on its next slot. Never overwrite the
        # last complete pass with this non-admission.
        # A proof bind has its own fixed CLI response and two possible locks.
        owner = {"lock_holder_pid": exc.args[0]} if args.execute and exc.args and exc.args[0] else {}
        print(json.dumps({"deferred": "admission busy, retry next pass", **owner, **refreshed(done)}))
        # A bind is one explicit command: its caller must learn that it did not run.
        return 2 if args.bind_proof else 0
    except (RefreshDeferred, TurnDeferred) as exc:
        # Nothing was claimed, posted or launched. Like a busy admission, this is not a failed
        # pass: the next one retries, and the last complete pass record stays.
        detail = {"admission_turn": exc.details} if isinstance(exc, TurnDeferred) else {}
        print(json.dumps({"deferred": str(exc), **detail, **refreshed(done)}))
        if own and (isinstance(exc, RefreshDeferred) or done) and pass_record(args).exists():
            # A detached pass that wrote no result takes its own name out again and leaves the others.
            target = pass_record(args)
            with record_lock(target):
                previous = read_record(target)
                save(target, naming(previous, kept(previous.get("detached") or [], own)))
        return 0
    except Exception as exc:
        # A failed pass names the checkout it ran on too, so a scheduler re-snapshots it as well.
        report = {"error": reason(exc), "action": "reconcile before retry", **refreshed(done)}
        code = 2
    for line in refusal_lines(report.get("skipped", ()), report.get("reservation_conflicts")):
        print(line, file=sys.stderr, flush=True)
    if args.execute:
        # The pass wrote a result. The detached passes that still run, or cannot be judged from here, keep
        # their names in the record; this pass's own and the ones that read gone go with it.
        target = pass_record(args)
        with record_lock(target):
            previous = read_record(target) if target.exists() else {}
            save(target, naming(
                dict(scope=target.stem, finished=datetime.now(timezone.utc).isoformat(), exit=code,
                     **{k: report[k] for k in ("error", "holds", "skipped", "attention", "progress", "proofs",
                                               "integrations", "auto_granted", "reservation_conflicts", "recovered", "reaped",
                                               "stale_controller", "controller", "admission_turn",
                                               "native_result_protocol", "native_recovery")
                        if k in report}),
                kept(previous.get("detached") or [], own, final=True)))
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
