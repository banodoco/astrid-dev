"""Offline, dry-run inspection of explicitly identified retired-attempt artifacts.

This module never removes or changes files and is not connected to the dispatcher.
Evidence is supplied by a caller and is not independently authenticated here. A
positive inspection is not authority to delete: any future mutator must establish
authoritative ownership, acquire the appropriate ownership lock, and revalidate
all evidence and filesystem state under that lock immediately before deletion.
"""
from dataclasses import dataclass
import math
import os
from pathlib import Path
import stat
import time

MIN_AGE_SECONDS = 7 * 24 * 60 * 60
MAX_BYTES = 1024 * 1024 * 1024
MAX_ENTRIES = 10000
MAX_DEPTH = 32
EXCLUDED_NAMES = frozenset({
    ".git", ".ssh", ".aws", ".gnupg", ".env", ".env.local",
    ".netrc", "id_rsa", "id_ed25519",
})


@dataclass(frozen=True)
class Evidence:
    # All fields are explicit caller assertions, not a local authority check.
    attempt: str
    owner: str
    artifact: str
    reference: str
    state: str
    retained: bool
    shared: bool
    ownership_verified: bool


@dataclass(frozen=True)
class Inspection:
    eligible: bool
    reason: str
    bytes: int = 0
    entries: int = 0


def _safe_components(path):
    """Refuse symlinks in every existing component, including root ancestors."""
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("absolute lexical path required")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        if part.casefold() in EXCLUDED_NAMES:
            raise ValueError("excluded ancestor")
        current = current / part
        info = current.lstat()
        if stat.S_ISLNK(info.st_mode):
            raise ValueError("symlink")
    return path


def inspect_prune(root, name, kind, evidence, *, attempt, owner, uid,
                  now=None, min_age_seconds=MIN_AGE_SECONDS,
                  max_bytes=MAX_BYTES, max_entries=MAX_ENTRIES):
    """Inspect one direct child only. Never traverse links or perform mutations.

    root must be the exact caller-selected temporary, cache, or worktrees
    directory. Names are only shape checks; the caller must establish each exact
    artifact's ownership and retirement independently. A returned eligible
    result is a snapshot for review, not a deletion grant.
    """
    def refuse(reason):
        return Inspection(False, reason)

    if not isinstance(evidence, Evidence):
        return refuse("missing evidence")
    if (not all(isinstance(v, str) and v.strip() for v in
                (attempt, owner, evidence.attempt, evidence.owner,
                 evidence.artifact, evidence.reference))
            or evidence.attempt != attempt or evidence.owner != owner
            or evidence.artifact != name
            or evidence.state != "retired" or evidence.retained is not False
            or evidence.shared is not False or evidence.ownership_verified is not True):
        return refuse("unverified, live, retained, shared or mismatched attempt")
    if (not isinstance(name, str) or name in {"", ".", ".."}
            or "/" in name or "\\" in name or "\x00" in name):
        return refuse("invalid name")
    if kind == "prompt":
        valid_name = name.startswith("worker-prompt-") and len(name) > len("worker-prompt-")
    elif kind == "home":
        valid_name = name.startswith("worker-home-") and len(name) > len("worker-home-")
    elif kind == "env":
        valid_name = name.endswith(".env") and name != ".env"
    else:
        return refuse("unknown artifact kind")
    if not valid_name or name.casefold() in EXCLUDED_NAMES:
        return refuse("unsupported artifact")
    if (type(uid) is not int or uid < 0 or type(max_bytes) is not int
            or not 0 < max_bytes <= MAX_BYTES or type(max_entries) is not int
            or not 0 < max_entries <= MAX_ENTRIES
            or isinstance(min_age_seconds, bool) or not isinstance(min_age_seconds, (int, float))
            or not math.isfinite(min_age_seconds) or min_age_seconds < MIN_AGE_SECONDS):
        return refuse("invalid bounds")
    if now is None:
        now = time.time()
    if isinstance(now, bool) or not isinstance(now, (int, float)) or not math.isfinite(now):
        return refuse("invalid clock")

    try:
        root = _safe_components(Path(root))
        root_stat = root.lstat()
        if not stat.S_ISDIR(root_stat.st_mode):
            return refuse("invalid root")
        target = root / name
        info = target.lstat()
        if stat.S_ISLNK(info.st_mode):
            return refuse("symlink")
        if kind == "env":
            if not stat.S_ISREG(info.st_mode):
                return refuse("unexpected type")
        elif not stat.S_ISDIR(info.st_mode):
            return refuse("unexpected type")

        total = count = 0
        stack = [(target, info, 0)]
        while stack:
            path, info, depth = stack.pop()
            count += 1
            if count > max_entries or depth > MAX_DEPTH:
                return refuse("entry or depth bound")
            if info.st_dev != root_stat.st_dev or info.st_uid != uid:
                return refuse("device or owner mismatch")
            if path.name.casefold() in EXCLUDED_NAMES:
                return refuse("excluded path")
            if stat.S_ISLNK(info.st_mode):
                return refuse("symlink")
            if now - info.st_mtime < min_age_seconds or now - info.st_ctime < min_age_seconds:
                return refuse("recent or future entry")
            if stat.S_ISREG(info.st_mode):
                if info.st_nlink != 1:
                    return refuse("shared file")
                total += info.st_size
                if total > max_bytes:
                    return refuse("byte bound")
            elif stat.S_ISDIR(info.st_mode):
                with os.scandir(path) as entries:
                    for entry in entries:
                        # lstat: never follow a child symlink.
                        stack.append((Path(entry.path), entry.stat(follow_symlinks=False), depth + 1))
                        if count + len(stack) > max_entries:
                            return refuse("entry or depth bound")
            else:
                return refuse("unsupported file type")
        return Inspection(True, "snapshot only; no deletion authority", total, count)
    except (OSError, ValueError, TypeError):
        return refuse("inaccessible or unsafe path")
