"""Dev's non-authoritative consumer of Otto's committed impact declaration.

CI-1's measured group AND module-family union is represented in the group
inputs; workspace-wide modules and newly encountered modules are conservative.
This is a candidate inventory, not the executed unittest-ID census. CI-2's
ordinary required jobs and aggregate remain the only execution contract.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import tomllib
from urllib.parse import quote, unquote

import otto
from otto import impact
from otto.cli import _workspace_registry
from workspace import get_workspace

DECLARATION = "scripts/ci_selection_groups.json"
REQUIRED_JOBS = ("workspace-validation", "documentation-tests", "vision-consumer-contract")
_SHA = re.compile(r"[0-9a-f]{40}")


def _git(root, *args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(root), *args],
        stderr=subprocess.PIPE, text=True).strip()


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"invalid JSON number: {value}")

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def _canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def _digest(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _event(root, event, base, candidate):
    """Bind the event to the actual candidate, not just its advertised head."""
    if event is None:
        return base, None, "event identity unavailable (explicit pair is diagnostic only)"
    raw = Path(event).read_bytes()
    obj = _json(raw)
    if not isinstance(obj, dict):
        raise ValueError("event must be a JSON object")
    if "pull_request" not in obj:
        # Keep main and other non-PR runs as full controls.
        before = obj.get("before")
        return base or before, hashlib.sha256(raw).hexdigest(), "non-PR full control"
    pr = obj["pull_request"]
    event_base, event_head = pr["base"]["sha"], pr["head"]["sha"]
    parents = _git(root, "rev-list", "--parents", "-n", "1", candidate).split()
    if (not _SHA.fullmatch(event_base) or not _SHA.fullmatch(event_head)
            or parents != [candidate, event_base, event_head]
            or base not in (None, event_base)):
        raise ValueError("PR base/head do not identify the checked merge candidate")
    return event_base, hashlib.sha256(raw).hexdigest(), None


def _inventory(root, snapshot):
    policy = impact._policy(snapshot.blob(DECLARATION, ""))
    groups = policy[0]
    settings = get_workspace(root)
    # These are declaration keys, not filesystem path spellings. Keep the
    # required inventory even if a particular workspace omits a root.
    roots = {
        "agent": settings.relative_path("agent").as_posix(),
        "pipelines": settings.relative_path("pipelines").as_posix(),
        "templates": settings.relative_path("templates").as_posix(),
        "pack_templates": settings.relative_path("pack_templates").as_posix(),
        "projects": settings.relative_path("projects").as_posix(),
        "vision": settings.relative_path("vision").as_posix(),
        "gaps": settings.relative_path("gaps").as_posix(),
        "releases": settings.relative_path("releases").as_posix(),
    }
    # The committed patterns bind to the actual configured source roots. A
    # relocated root without an updated mapping is not an implicit exemption.
    patterns = [pattern for group in groups.values() if not group.get("always", False)
                for pattern in group["inputs"]]
    for key, path in roots.items():
        if not any(pattern.endswith("/**") and
                   (path == pattern[:-3] or path.startswith(pattern[:-3] + "/"))
                   for pattern in patterns):
            raise ValueError(f"configured {key} root has no declared group mapping: {path}")

    # Each measured module appears in its family AND in every measured group
    # it contained. New modules explicitly registered as workspace-wide are
    # conservative, not an assertion that their individual tests were measured.
    modules = {}
    for path in sorted(snapshot.entries):
        file = PurePosixPath(path)
        if path.startswith("scripts/") and file.match("test_*.py"):
            modules[path] = sorted(name for name, group in groups.items()
                                   if path in group["inputs"])
    if not modules:
        raise ValueError("no tracked unittest modules in the candidate")
    return roots, modules


def unmapped_modules(modules):
    """Tracked scripts/test_*.py modules with no declared group membership."""
    return [path for path, groups in modules.items() if not groups]


def require_complete_inventory(root, revision):
    """Return the declaration-backed module inventory, refusing any gap.

    Check the same inventory as the shadow report during workspace validation
    so missing registrations surface while the test jobs are running.
    """
    root = Path(root).resolve()
    _, modules = _inventory(root, impact.Snapshot.read(root, revision))
    unknown = unmapped_modules(modules)
    if unknown:
        raise ValueError("unmapped unittest modules: " + ", ".join(unknown))
    return modules


def _origin(root, expected):
    url = _git(root, "remote", "get-url", "origin")
    if url.removesuffix(".git") != f"https://github.com/{expected}":
        raise ValueError(f"unverified {expected} checkout origin")


def _installed_pin(snapshot):
    pin = tomllib.loads(snapshot.blob("otto.toml", "").decode("utf-8"))["otto"]
    dist = importlib.metadata.distribution("banodoco-otto")
    direct = _json(dist.read_text("direct_url.json") or "{}")
    if (not _SHA.fullmatch(pin["commit"]) or
            dist.version != pin["tag"].removeprefix("v") or otto.__version__ != dist.version
            or direct.get("url", "").removesuffix(".git") != "https://github.com/banodoco/otto"
            or direct.get("vcs_info", {}).get("vcs") != "git"
            or direct.get("vcs_info", {}).get("commit_id") != pin["commit"]
            or Path(dist.locate_file("otto/impact.py")).resolve() != Path(impact.__file__).resolve()):
        raise ValueError("installed Otto identity is not the committed VCS pin")
    return {"commit": pin["commit"], "tag": pin["tag"], "version": dist.version,
            "python": sys.version.split()[0], "module": str(Path(impact.__file__).resolve())}


# Normalize ONLY the fields in the current exporter that deliberately contain
# revision-bound URLs. Unknown fields, ordinary prose and array order remain
# exact. The consumer job must still exercise the actual exported payload.
# These are public-feed wire keys, independent of the workspace's directory
# names. Represent the recognized field paths as a keyed schema rather than
# treating those names as filesystem literals.
_SUBJECT_FIELDS = {
    "explanationMarkdown": "markdown",
    "bodyMarkdown": "markdown",
    "characteristics": {"*": {"detailsMarkdown": "markdown"}},
}
_FEED_FIELDS = {
    "vision": {"introMarkdown": "markdown", "contributeMarkdown": "markdown"},
    "pillars": {"*": _SUBJECT_FIELDS},
    "principles": {"*": _SUBJECT_FIELDS},
    "gaps": {"*": {
        "githubUrl": "url",
        "desiredMarkdown": "markdown",
        "currentMarkdown": "markdown",
        "missingMarkdown": "markdown",
        "closureEvidenceMarkdown": "markdown",
    }},
    "projects": {"*": {"githubUrl": "url"}},
    "roadmap": {"*": {
        "githubUrl": "url",
        "aimMarkdown": "markdown",
        "proofMarkdown": "markdown",
        "releases": {"*": {"githubUrl": "url", "highlightMarkdown": "markdown"}},
    }},
}
_REQUIRED_FEED_CONTAINERS = {
    "vision": dict,
    "pillars": list,
    "principles": list,
    "gaps": list,
    "projects": list,
}


def _field_kind(path):
    entry = _FEED_FIELDS
    for component in path:
        if not isinstance(entry, dict):
            return None
        entry = entry.get(component)
    return entry if isinstance(entry, str) else None


def _target(snapshot, kind, encoded_path):
    path = unquote(encoded_path, errors="strict")
    if (not path or any(part in ("", ".", "..") for part in path.split("/"))
            or "\\" in path or quote(path, safe="/") != encoded_path):
        raise ValueError(f"noncanonical source URL path: {encoded_path}")
    if kind == "blob":
        entry = snapshot.entries.get(path)
        if not entry or entry[0] not in ("100644", "100755") or entry[1] != "blob":
            raise ValueError(f"unresolved source blob: {path}")
        return entry
    children = {name: entry for name, entry in snapshot.entries.items()
                if name.startswith(path + "/")}
    if not children or any(entry[0] not in ("100644", "100755") or entry[1] != "blob"
                           for entry in children.values()):
        raise ValueError(f"unresolved source tree: {path}")
    return _digest(children)


def _normalized(payload, snapshot, repository):
    if (not isinstance(payload, dict) or type(payload.get("schemaVersion")) is not int
            or payload["schemaVersion"] != 1
            or not isinstance(payload.get("source"), dict)
            or payload["source"].get("repository") != repository
            or payload["source"].get("revision") != snapshot.commit
            or any(not isinstance(payload.get(key), expected)
                   for key, expected in _REQUIRED_FEED_CONTAINERS.items())
            or ("roadmap" in payload and not isinstance(payload["roadmap"], list))):
        raise ValueError("invalid or wrong-revision public vision payload")

    prefix = f"https://github.com/{repository}/"
    url = re.compile(re.escape(prefix) + r"(blob|tree)/" +
                     re.escape(snapshot.commit) + r"/([^#?\s)]+)(#[^?\s)]*)?")
    # Preserve the surrounding Markdown literally; only the destination of a
    # recognized link at the exact source revision can be normalized.
    link = re.compile(r"(?<!!)\[[^\]\n]+\]\((" + url.pattern + r")\)")

    def normalized_url(value):
        match = url.fullmatch(value)
        if not match:
            raise ValueError("unverified revision-bound source URL")
        kind, encoded, fragment = match.groups()
        return [kind, encoded, fragment, _target(snapshot, kind, encoded)]

    def visit(value, path):
        if path == ("source", "revision"):
            return {"verified-source-revision": True}
        field_kind = _field_kind(path)
        if field_kind == "url":
            if not isinstance(value, str):
                raise ValueError("source URL is not text")
            return normalized_url(value)
        if field_kind == "markdown":
            if not isinstance(value, str):
                raise ValueError("source Markdown is not text")
            # A structured token list avoids accidental placeholder collisions.
            parts, offset = [], 0
            for match in link.finditer(value):
                start, end = match.span(1)
                parts.extend([value[offset:start], normalized_url(match[1])])
                offset = end
            return [*parts, value[offset:]]
        if isinstance(value, dict):
            return {key: visit(item, (*path, key)) for key, item in value.items()}
        if isinstance(value, list):
            return [visit(item, (*path, "*")) for item in value]
        return value

    return visit(payload, ())


def compare_payloads(base_payload, candidate_payload, base, candidate, repository):
    """Compare every field and linked target at its verified exact revision."""
    left = _normalized(base_payload, base, repository)
    right = _normalized(candidate_payload, candidate, repository)
    left_digest, right_digest = _digest(left), _digest(right)
    return {"status": "equivalent" if _canonical(left) == _canonical(right) else "different",
            "base_payload_sha256": _digest(base_payload),
            "candidate_payload_sha256": _digest(candidate_payload),
            "base_normalized_sha256": left_digest,
            "candidate_normalized_sha256": right_digest}


def _export(root, snapshot, output):
    impact._clean(root, snapshot.commit)
    subprocess.run([sys.executable, "-B", str(root / "scripts/export_public_vision.py"),
                    "--revision", snapshot.commit, "--output", str(output)],
                   cwd=root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    impact._clean(root, snapshot.commit)
    return _json(output.read_bytes())


def _consumer(root, base, candidate, app_root, consumer_feed):
    if app_root is None:
        raise ValueError("actual App consumer checkout unavailable")
    if consumer_feed is None:
        raise ValueError("actual candidate feed unavailable")
    actual_feed = _json(Path(consumer_feed).read_bytes())
    _origin(root, "banodoco/astrid-dev")
    app_root = Path(app_root).resolve()
    _origin(app_root, "banodoco/astrid-app")
    if _git(app_root, "rev-parse", "--show-toplevel") != str(app_root):
        raise ValueError("App consumer must be its checkout root")
    app = impact.Snapshot.read(app_root, _git(app_root, "rev-parse", "HEAD"))
    impact._clean(app_root, app.commit)
    lock = app.blob("package-lock.json", "")
    package = app.blob("package.json", "")
    node = subprocess.check_output(["node", "--version"], text=True).strip()
    if node != "v20.19.0":
        raise ValueError(f"consumer Node identity differs from CI-2: {node}")
    pin = _installed_pin(candidate)
    # Otto has already refused implementation/config/pin/policy changes for
    # an affected report. Export the two exact trees using that same install.
    # This isolated worktree is not a second authored or active task checkout.
    with tempfile.TemporaryDirectory(prefix="dev-impact-") as directory:
        scratch = Path(directory)
        old_root = scratch / "base"
        _git(root, "worktree", "add", "--detach", "--quiet", str(old_root), base.commit)
        try:
            left = _export(old_root, base, scratch / "base.json")
            right = _export(root, candidate, scratch / "candidate.json")
        finally:
            _git(root, "worktree", "remove", "--force", str(old_root))
    impact._clean(app_root, app.commit)
    if _canonical(right) != _canonical(actual_feed):
        raise ValueError("candidate re-export differs from the actual consumer input")
    return {**compare_payloads(left, right, base, candidate, "banodoco/astrid-dev"),
            "actual_consumer_payload_sha256": _digest(actual_feed),
            "app_commit": app.commit, "app_tree": app.tree,
            "package_sha256": hashlib.sha256(package).hexdigest(),
            "lock_sha256": hashlib.sha256(lock).hexdigest(), "node": node,
            "otto": pin, "proof": "not-run"}


def report(root, base=None, candidate=None, *, event=None, app_root=None,
           consumer_feed=None, full=False):
    """Retain the exact Otto receipt and separately describe Dev applicability."""
    root = Path(root).resolve()
    reasons = []
    event_sha = None
    try:
        actual = _git(root, "rev-parse", "HEAD")
        if candidate is not None and candidate != actual:
            raise ValueError("requested candidate does not match HEAD")
        base, event_sha, event_reason = _event(root, event, base, actual)
        if event_reason:
            reasons.append(event_reason)
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as exc:
        reasons.append(f"event identity unavailable: {exc}")

    raw = impact.plan(root, base, candidate, DECLARATION,
                      registry_factory=_workspace_registry, force_full=full)
    reasons.extend(raw["fallback_reasons"])
    roots, modules = {}, {}
    consumer = {"status": "not-compared", "proof": "not-run"}
    head = old = None
    try:
        if raw["workspace_prefix"] != "" or not raw["candidate"]:
            raise ValueError("Dev checkout root or candidate unavailable")
        head = impact.Snapshot.read(root, raw["candidate"])
        roots, modules = _inventory(root, head)
        unknown = unmapped_modules(modules)
        if unknown:
            reasons.append("unmapped unittest modules: " + ", ".join(unknown))
    except (OSError, ValueError, RuntimeError, TypeError, KeyError,
            subprocess.CalledProcessError) as exc:
        reasons.append(f"Dev group inventory unavailable: {exc}")

    # Unknown Otto selection means full, regardless of consumer equivalence.
    if raw["mode"] == "affected" and not reasons:
        try:
            old = impact.Snapshot.read(root, base)
            consumer = _consumer(root, old, head, app_root, consumer_feed)
            if consumer["status"] != "equivalent":
                reasons.append("App consumer payload differs")
        except (OSError, ValueError, RuntimeError, TypeError, KeyError,
                subprocess.CalledProcessError, importlib.metadata.PackageNotFoundError) as exc:
            consumer = {"status": "invalid", "reason": str(exc), "proof": "not-run"}
            reasons.append("App consumer equivalence unavailable or invalid")
    mode = "full" if reasons or raw["mode"] != "affected" else "affected"
    # Ask the SAME selector for its full inventory instead of maintaining a
    # second selection implementation. Preserve the raw receipt for parity.
    applicable = raw
    if mode == "full" and raw["mode"] != "full":
        applicable = impact.plan(root, base, candidate, DECLARATION,
                                 registry_factory=_workspace_registry, force_full=True)
    ids = {group["id"] for group in applicable["groups"]}
    return {"authoritative": False, "proof": "not-run", "full_check_required": True,
            "mode": mode, "required_jobs": list(REQUIRED_JOBS), "required_jobs_skipped": [],
            "consumer_proof_required": True, "event_sha256": event_sha,
            "otto": raw, "applicable_otto": applicable, "consumer": consumer,
            "fallback_reasons": sorted(set(reasons)), "configured_roots": roots,
            "module_group_family_union": modules,
            "module_inventory_is_executed_census": False,
            "selected_modules": [path for path, groups in modules.items()
                                 if mode == "full" or ids.intersection(groups)]}


def run(root, args):
    print(json.dumps(report(root, args.base, args.candidate, event=args.event,
                            app_root=args.app_root, consumer_feed=args.consumer_feed,
                            full=args.full),
                     indent=2, sort_keys=True))
    # Receipt production only, never a proof verdict.
    return 0
