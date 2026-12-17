"""Private, local-only CPU staging. No remote writes or canonical transitions here."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

import ember_runner as runner
import glm_runner as modal

LANE = "steerable-motion"
LIMIT = 4
# A local attempt is never a hosted-proof candidate. Even a crash after a
# commit needs reconciliation, not automatic replay or hosted proof resumption.
STATES = {"LOCAL_RESERVING", "LOCAL_RESERVED", "LOCAL_RUNNING", "LOCAL_VALIDATING", "LOCAL_TESTED", "LOCAL_HELD"}
SHA = re.compile("[a-f0-9]{40}")
HOLDER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
SELECTOR = re.compile(r"(?:[\w.-]+/)*test_[\w.-]+\.py(?:::[\w.\[\]-]+)*")


def mode(args, permit):
    enabled = getattr(args, "local_stage", False)
    supervised = getattr(args, "supervise_local", False)
    if (supervised or "supervise_local" in permit) and (
            not enabled or not supervised or permit.get("supervise_local") is not True):
        raise ValueError("local refill requires --local-stage, --supervise-local and supervise_local: true")
    if not enabled:
        if "local_stage" in permit or "local_controller" in permit or any(
                isinstance(g, dict) and {"local_cwd", "local_tests", "stage_input", "reserve_on_board", "provisional_dependency"} & g.keys()
                for g in permit.get("cards", {}).values()):
            raise ValueError("local staging grants require --local-stage")
        return False
    if (permit.get("local_stage") is not True or not permit.get("cards") or "grant_ready" in permit
            or getattr(args, "native_parent", False) or getattr(args, "native_astra", None)):
        raise ValueError("--local-stage requires local_stage: true and explicit first-start CPU grants")
    holders = set()
    for key, grant in permit["cards"].items():
        if not isinstance(grant, dict):
            raise ValueError(f"{key}: need an explicit local grant")
        if "provisional_dependency" in grant and (
                not isinstance(grant.get("stage_input"), dict)
                or not isinstance(grant["provisional_dependency"], str)
                or not HOLDER.fullmatch(grant["provisional_dependency"])):
            raise ValueError(f"{key}: a provisional dependency requires an explicit card and pinned stage_input")
        if "reserve_on_board" in grant:
            if (grant["reserve_on_board"] is not True or not getattr(args, "reserve_on_board", False)
                    or "holder" in grant):
                raise ValueError(f"{key}: use --reserve-on-board and reserve_on_board: true without a holder")
        elif not isinstance(grant.get("holder"), str) or not HOLDER.fullmatch(grant["holder"]):
            raise ValueError(f"{key}: name an existing holder or explicitly request a board reservation")
        if (not SHA.fullmatch(str(grant.get("base_sha", "")))
                or not isinstance(grant.get("local_tests"), list) or not grant["local_tests"]
                or {"retry_after", "accept_sha", "integration", "also", "start_tip"}
                & grant.keys() or grant.get("holder") in holders):
            raise ValueError(f"{key}: need unique holder, base_sha and local_tests, no retry or integration")
        if "holder" in grant:
            holders.add(grant["holder"])
    return True


class FocusedFailure(ValueError):
    """Pytest completed and reported a failed or skipped case in a clean tree."""


def isolated_failure(row, attempts):
    attempt = attempts.get(row.get("ledger_attempt"), {})
    return (row.get("status") == "LOCAL_HELD" and row.get("hold_scope") == "focused_check"
            and attempt.get("label") == row["holder"] and attempt.get("state") == "settled"
            and "charge" in attempt and "finished" in attempt)


def stopped_reconcile(row, attempts, ledger):
    """Free a compute seat, never its paths, only for a proven ended delivery."""
    try:
        attempt_id = row.get("ledger_attempt")
        if attempt_id is None:
            matches = [key for key, value in attempts.items() if value.get("label") == row.get("holder")]
            if len(matches) != 1:
                return False
            attempt_id = matches[0]
        attempt = attempts[attempt_id]
        if (row["status"] != "RECONCILE" or attempt["label"] != row["holder"]
                or attempt["state"] != "settled" or "charge" not in attempt
                or row.get("runner") != attempt.get("runner")
                or not SHA.fullmatch(str(row.get("head_sha", "")))
                or any(modal.liveness(attempt.get(k)) != modal.GONE for k in ("runner", "worker"))):
            return False
        exit_data = json.loads(modal.exit_record(ledger, attempt_id).read_text())
        return (exit_data.get("attempt") == attempt_id and exit_data.get("exit") == 0
                and exit_data.get("timed_out") is False
                and git(Path(row["worktree"]), "rev-parse", "HEAD") == row["head_sha"])
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError):
        return False


def capacity(lines, receipts, ledger):
    """Count live writers once. An unstarted reservation protects its own
    seat against fresh claims, but can start in that seat. A finished local
    author retains its scope, not a compute slot, even without a board ACK."""
    attempts = json.loads(ledger.read_text())["attempts"] if ledger.exists() else {}
    finished = {r["holder"] for r in receipts if r["status"] == "LOCAL_TESTED"
                or isolated_failure(r, attempts) or stopped_reconcile(r, attempts, ledger)}
    busy = {r["holder"] for r in receipts if r["holder"] not in finished and r["status"] in {
        "CLAIMING", "CLAIMED", "RUNNING", "RECONCILE", "LOCAL_RESERVING", "LOCAL_RESERVED",
        "LOCAL_RUNNING", "LOCAL_VALIDATING", "LOCAL_HELD"}}
    waiting = set()
    for line in lines:
        unstarted = re.match(r"HELD \[\d+\] \S+ by (\S+) chat: none base: none state: unstarted act-on:", line)
        if unstarted:
            waiting.add(unstarted[1])
        match = re.match(r"HELD \[\d+\] \S+ by (\S+) chat: .* state: (active|stale|nudged|resume admitted) act-on:", line)
        if match and match[1] not in finished:
            busy.add(match[1])
    busy.update(r["label"] for r in attempts.values() if r["state"] == "reserved")
    resumes = sum(line.startswith("ADMIT RESUME ") for line in lines)
    waiting -= busy | finished
    free = max(0, LIMIT - len(busy) - resumes)
    return free, max(0, free - len(waiting))


def focused(job, grant):
    tests = runner.extract_proof_selectors("", job.spec.proof, job.spec.repo).split()
    cwd = grant.get("local_cwd", ".")
    if (tests != grant["local_tests"] or not tests
            or any(not SELECTOR.fullmatch(s) or ".." in Path(s).parts for s in tests)
            or not isinstance(cwd, str) or not re.fullmatch(r"[\w./-]+", cwd)
            or Path(cwd).is_absolute() or {".git", ".."}.intersection(Path(cwd).parts)):
        raise ValueError("local_tests must match the card's literal CPU pytest selectors and local_cwd must be relative")
    return cwd, tests


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, text=True,
                          capture_output=True, timeout=120).stdout.strip()


def lineage(folder, clone, job, source):
    """Pin each provisional input by receipt bytes and Git identity, back to
    this plan's unchanged canonical base. A receipt never closes a task."""
    head = None
    seen = {job.holder}
    while source is not None:
        if (not isinstance(source, dict) or set(source) != {"holder", "head_sha", "receipt_sha256"}
                or not HOLDER.fullmatch(str(source["holder"])) or source["holder"] in seen
                or not SHA.fullmatch(str(source["head_sha"]))):
            raise ValueError("invalid or cyclic stage_input pin")
        seen.add(source["holder"])
        raw = (folder / (source["holder"] + ".json")).read_bytes()
        row = json.loads(raw)
        sha = source["head_sha"]
        if (hashlib.sha256(raw).hexdigest() != source["receipt_sha256"]
                or row.get("status") != "LOCAL_TESTED" or row["holder"] != source["holder"]
                or row["repo"] != job.spec.repo or row["plan"] != job.spec.plan
                or row["lane"] != job.spec.lane or row["card"] == job.spec.card
                or row["base_sha"] != job.expected_base or row["head_sha"] != sha
                or git(clone, "rev-parse", sha + "^{tree}") != row["tree"]
                or git(clone, "rev-parse", f"refs/heads/task/{row['plan']}/{row['card']}") != sha):
            raise ValueError("stale or foreign stage_input receipt, tree or branch")
        head = head or sha
        source = row.get("stage_input")
        parent = source["head_sha"] if source is not None else job.expected_base
        if not SHA.fullmatch(parent) or row["worker_base"] != parent or parent == sha:
            raise ValueError("stage_input does not preserve producer lineage")
        git(clone, "merge-base", "--is-ancestor", parent, sha)
    return head or job.expected_base


def pytest_version():
    # Ignore user site-packages and a repository-local pytest.py when resolving pytest.
    proc = subprocess.run([sys.executable, "-I", "-c", "import pytest; print(pytest.__version__)"],
                          capture_output=True, text=True, timeout=30)
    if proc.returncode:
        raise ValueError("local staging requires pytest in the controller interpreter")
    return proc.stdout.strip()


def dependency(folder, plan, grant):
    """Read the exact direct producer for a provisional admission. The
    consumer's repository and complete Git lineage are checked at prepare."""
    if "provisional_dependency" not in grant:
        return None
    pin = grant["stage_input"]
    if not isinstance(pin.get("holder"), str) or not HOLDER.fullmatch(pin["holder"]):
        raise ValueError("invalid provisional input holder")
    raw = (folder / (pin["holder"] + ".json")).read_bytes()
    producer = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != pin.get("receipt_sha256")
            or producer.get("status") != "LOCAL_TESTED" or producer.get("lane") != LANE
            or producer.get("plan") != plan or producer.get("card") != grant["provisional_dependency"]
            or producer.get("holder") != pin["holder"] or producer.get("head_sha") != pin.get("head_sha")
            or producer.get("base_sha") != grant["base_sha"] or producer.get("stage_input")
            or not producer.get("local_results") or not producer.get("reservation_id")):
        raise ValueError("need a direct tested input from the explicitly named local dependency")
    return dict(card=producer["card"], holder=producer["holder"], reservation_id=producer["reservation_id"])


def prepare(job, grant, folder, clone):
    if (job.reserved == bool(grant.get("reserve_on_board")) or job.recovery or job.also or job.native or job.spec.route != "N"
            or job.provider != "deepseek-flash" or job.spec.lane != LANE
            or runner.records_proof_route(job.spec.repo) or not job.modal_binding
            or job.spec.claims_left.strip().lower() == "none"):
        raise ValueError("local staging takes only first reserved Steerable Motion N product cards with claims left")
    if (folder / (job.holder + ".json")).exists():
        raise ValueError("local holder already has a receipt, reconcile without replay")
    if not job.reserved:
        for path in folder.glob("*.json"):
            old = json.loads(path.read_text())
            if (isinstance(old, dict) and (old.get("plan"), old.get("card")) == (job.spec.plan, job.spec.card)
                    and old.get("holder")):
                raise ValueError("previous local delivery, reconcile before claiming")
    ledger = Path(job.modal_binding["ledger"])
    data = json.loads(ledger.read_text()) if ledger.exists() else {"attempts": {}}
    override = job.modal_binding.get("uncertain_override", {})
    try:
        modal.check_reservation(data, ledger, job.modal_binding["ceiling"], job.modal_binding["reserve"],
                                job.holder, override.get("attempts", ()), override.get("authority", ""), True,
                                override.get("stopped_evidence"))
    except modal.LedgerRefused as exc:
        raise ValueError(str(exc)) from exc
    cwd, tests = focused(job, grant)
    source = grant.get("stage_input")
    base = lineage(folder, clone, job, source)
    return dict(local_cwd=cwd, local_tests=tests, stage_input=source, worker_base=base,
                provisional_dependency=dependency(folder, job.spec.plan, grant), pytest=pytest_version())


def validate(clone, head, stage, timeout=600):
    """Run each literal selector in a clean checkout of the committed tree.
    No inherited HOME, provider token, GitHub token, pytest args or remote."""
    if not SHA.fullmatch(head):
        raise ValueError("expected an immutable local commit")
    tree = git(clone, "rev-parse", head + "^{tree}")
    results = []
    with tempfile.TemporaryDirectory(prefix="stage-proof-") as tmp:
        root = Path(tmp) / "source"
        git(tmp, "clone", "--shared", "--no-checkout", str(clone.resolve()), str(root))
        git(root, "remote", "remove", "origin")
        git(root, "checkout", "--detach", head)
        cwd = root / stage["local_cwd"]
        if not cwd.resolve().is_relative_to(root):
            raise ValueError("local_cwd escapes the checkout")
        env = dict(HOME=tmp, PATH=os.environ["PATH"], PYTHONDONTWRITEBYTECODE="1",
                   CUDA_VISIBLE_DEVICES="", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        for i, selector in enumerate(stage["local_tests"]):
            target = cwd / selector.split("::")[0]
            if not target.is_file() or not target.resolve().is_relative_to(root):
                raise ValueError("missing or external local test file")
            report = Path(tmp) / f"{i}.xml"
            cmd = [sys.executable, "-I", "-B", "-c",
                   "import pytest,sys; sys.path.insert(0, '.'); sys.exit(pytest.main())",
                   "-q", "-o", "addopts=", "-p", "no:cacheprovider",
                   "--junitxml", str(report), selector]
            proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=timeout)
            if proc.returncode not in (0, 1) or not report.is_file():
                raise ValueError(f"focused local proof failed for {selector} (exit {proc.returncode})")
            raw = report.read_bytes()
            cases = ElementTree.fromstring(raw).findall(".//testcase")
            if git(root, "rev-parse", "HEAD") != head or git(root, "status", "--porcelain"):
                raise ValueError("local test changed the checkout")
            if not cases or any(c.find("error") is not None for c in cases):
                raise ValueError(f"empty or errored local proof for {selector}")
            if any(c.find(tag) is not None for c in cases for tag in ("failure", "skipped")):
                raise FocusedFailure(f"skipped or failing local proof for {selector}")
            if proc.returncode:
                raise ValueError(f"focused local proof failed for {selector} (exit {proc.returncode})")
            results.append(dict(selector=selector, passed=len(cases), junit_sha256=hashlib.sha256(raw).hexdigest(),
                                cases=[[c.get("classname"), c.get("name")] for c in cases]))
    return dict(tree=tree, local_results=results, python=sys.version, platform=platform.platform())
