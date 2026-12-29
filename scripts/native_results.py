"""Private, per-take evidence. A result can outlive the dispatcher that offered the work."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import uuid


def publish(folder, source, job, reservation):
    """The runner removes its prompt directory on timeout, even if an author is still writing."""
    key = uuid.uuid4().hex
    directory = folder.resolve() / "native-results" / key
    directory.mkdir(mode=0o700, parents=True)
    prompt = directory / "start.txt"
    prompt.write_bytes(source.read_bytes())
    return prompt, dict(id=key, reservation=reservation, authority=job.authority,
                        orchestrator=job.spec.orchestrator,
                        base=job.expected_base, retry=job.retry_tip, venue=job.proof_venue)


def once(path, data):
    """Publish a complete file exclusively. A reader never sees the unlinked temporary file."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        name = Path(temp.name)
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
            os.link(name, path)
        finally:
            name.unlink(missing_ok=True)
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write(path, data):
    once(path, json.dumps(data, sort_keys=True).encode())


def binding(row, agent):
    return dict(agent=agent, forecast=list(row.get("reservation_paths") or row["paths"]),
                **{k: row.get(k) for k in (
        "native_offer", "holder", "repo", "plan", "card", "lane", "worktree", "prompt",
        "model", "provider", "board", "base_sha", "generation", "board_generation", "native_attempt")})


def snapshot(worktree, base):
    """Fingerprint tracked edits including deletes, plus untracked names, modes and contents."""
    def names(*args):
        return subprocess.check_output(["git", *args], cwd=worktree, timeout=30,
                                       stderr=subprocess.DEVNULL).split(b"\0")
    paths = set(names("diff", "--no-renames", "--name-only", "-z", base, "--"))
    paths.update(names("ls-files", "-z", "--others", "--exclude-standard"))
    digest = hashlib.sha256()
    for name in sorted(paths - {b""}):
        path = worktree / os.fsdecode(name)
        digest.update(name + b"\0")
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            digest.update(b"deleted\0")
            continue
        if not stat.S_ISREG(mode):
            raise ValueError("nonregular file needs review")
        with path.open("rb") as stream:
            digest.update(str(mode).encode() + b"\0" + hashlib.file_digest(stream, "sha256").digest())
    return digest.hexdigest()


def finish(row, agent, status, message, relay, ledger):
    """No liveness/authority check here. This only records the original take's outcome."""
    valid = status == 0 and bool(message.strip()) and len(message.encode()) <= 8192
    tree = None
    if valid and row.get("base_sha"):
        try:
            tree = snapshot(Path(row["worktree"]), row["base_sha"])
        except (OSError, ValueError, subprocess.SubprocessError):
            pass  # Still preserve the exit and answer. No automatic recovery without a fingerprint.
    result = dict(binding=binding(row, agent), relay=relay, exit=status, ledger=str(ledger) if ledger else None,
                  message=message if valid else None, snapshot=tree)
    write(Path(row["prompt"]).with_name("result.json"), result)
    return result


def read(row):
    """Never look up a late result by holder alone."""
    prompt = Path(row["prompt"])
    result = json.loads(prompt.with_name("result.json").read_bytes())
    owner = prompt.with_name("author.txt").read_text()
    journal = json.loads(prompt.with_name("relay.json").read_bytes())
    if (not owner or journal.get("native_agent") != owner or not journal.get("process_relay")
            or row.get("native_agent", owner) != owner or not result.get("relay")
            or journal.get("identity") != result["relay"] or result["binding"] != binding(row, owner)):
        raise ValueError("saved result does not match the original take")
    message = result.get("message")
    if (type(result["exit"]) is not int or result["exit"] != 0 or not isinstance(message, str)
            or not message.strip() or len(message.encode()) > 8192):
        raise ValueError("failed author or invalid answer, inspect retained work")
    return result


def directory(folder, row):
    key = row["native_offer"]["id"]
    if not re.fullmatch("[0-9a-f]{32}", key):
        raise ValueError("invalid native result key")
    path = folder.resolve() / "native-results" / key
    if path.resolve() != path or path / "start.txt" != Path(row["prompt"]):
        raise ValueError("native result moved")
    return path


def retire(folder, row):
    """The durable proof receipt supersedes the private author files after successful transfer."""
    try:
        path = directory(folder, row)
    except (OSError, ValueError, KeyError):
        return
    shutil.rmtree(path, ignore_errors=True)


def observe(row):
    """No author text in status, logs or Pulse output."""
    path = Path(row["prompt"]).parent
    if not (path / "result.json").exists():
        return {}
    try:
        result = read(row)
        delivered = (path / "answer.txt").is_file() and (path / "answer.txt").read_text() == result["message"]
        return dict(saved=True, delivered=delivered, consumed=(path / "consumed.json").is_file())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return dict(saved=True, delivered=False, consumed=False, invalid=True)


def prepare_commit(job, row, result, path, runner):
    """Continue a completed take in its original tree. Never start, fetch or check out another worker."""
    spec = job.spec
    tree, base = Path(row["worktree"]), row["base_sha"]
    branch = f"task/{spec.plan}/{spec.card}"

    def git(*args):
        return runner._run(["git", *args], cwd=tree).stdout.strip()

    def unchanged():
        if (git("branch", "--show-current") != branch or not result.get("snapshot")
                or snapshot(tree, base) != result["snapshot"]):
            raise ValueError("retained work changed since author exit")

    unchanged()
    expected = runner.extract_proof_selectors("", spec.proof, spec.repo)
    message = result["message"]
    selectors = runner.extract_proof_selectors(message, spec.proof, spec.repo)
    if (not expected or not selectors or not re.search(r"^COMMIT \S", message, re.M)
            or len(runner._PROOF_TRAILER_RE.findall(message)) != 1
            or not runner.proof_selectors_match(selectors, expected, repo=spec.repo,
                                                scope=spec.scope, worktree=tree)):
        raise ValueError("late result needs explicit file and proof instructions matching the card")
    intent = path / "push.json"
    if not intent.exists():
        if git("rev-parse", "HEAD") != base or git("diff", "--cached", "--name-only"):
            raise ValueError("native worktree has intervening history or staged edits")
        consumed = path / "consumed.json"
        if consumed.exists():
            if json.loads(consumed.read_bytes()) != {"by": "original"}:
                raise ValueError("recovery already claimed the answer, check for partial effects")
            # The live reader died just after acknowledging receipt. The tree and index
            # are still pristine relative to the author's snapshot. Continue it once.
            write(path / "continued.json", dict(attempt=row["native_offer"]["id"]))
        else:
            write(consumed, dict(by="recovery", attempt=row["native_offer"]["id"]))
        # Never infer a commit from arbitrary dirty files. The normal controller checks
        # requested paths. A missing or ambiguous instruction stays for the orchestrator.
        with tempfile.NamedTemporaryFile(mode="w", dir=path) as response:
            response.write(message)
            response.flush()
            runner._commit_requested_files(tree, Path(response.name), spec, job.forecast)
    head = git("rev-parse", "HEAD")
    if (git("rev-list", "--parents", "-1", head) != f"{head} {base}"
            or git("status", "--porcelain") or (intent.exists() and json.loads(
                intent.read_bytes()) != dict(head=head, base=base, branch=branch))):
        raise ValueError("expected one exact recovered commit and a clean retained tree")
    unchanged()
    files = git("diff", "--no-renames", "--name-only", "-z", base, head).rstrip("\0").split("\0")
    runner._check_worker_paths(files)
    review = runner._scope_review(files, job.forecast)
    runner.check_push_trailer(git("log", "-1", "--format=%B", head), selectors, repo=spec.repo)
    if not intent.exists():
        write(intent, dict(head=head, base=base, branch=branch))
    return head, selectors, review
