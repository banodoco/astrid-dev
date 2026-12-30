"""Dev's structural settings, loaded once per resolved checkout through Otto.

Use get_workspace() for this checkout's immutable declaration. Readers of a
partial source tree can join its root with relative_path(name); that tree need
not contain another otto.toml. Explicit roots select a separate declaration.

Repository identity is deliberately separate and uncached: an explicit
override, then ASTRID_DEV_REPOSITORY, then this checkout's GitHub origin.
An unbound source copy or checkout without origin has no repository identity.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import re
import subprocess
from typing import Callable, Mapping
from urllib.parse import urlsplit

# The composition root: entering it wires the engine seams Otto's workspace reader
# calls (``otto.core.engine_seams``). A library caller that never runs the CLI must
# enter here first; it is an empty package on pins that predate the root.
import otto.bootstrap  # noqa: F401
from otto.config import DeclarationSourceMap, WorkspaceConfig, _read_validator
from otto.ids import IdPolicy, _COMPONENT_PATTERNS, _IDENTITY_PATTERNS
from otto.skills import SkillConfig


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ENV = "ASTRID_DEV_REPOSITORY"


def pin_notice(root: Path, role: str | None = None, session: str | None = None) -> str:
    """Return local guidance for a mailbox holder or a fresh worker, including during rollout."""
    if not (root / ".otto/pin-instructions.json").is_file():
        return ""
    try:
        from otto.bootstrap import pin_instructions
    except ImportError:
        return "Otto pin instructions pending. Ask the supervisor to verify the installed Otto pin."
    if role:
        return pin_instructions.reminder(root, role, session)
    try:
        record = pin_instructions.read(root)
    except (OSError, ValueError):
        return "Otto pin instructions unavailable. Ask the supervisor to verify the local notice."
    return pin_instructions.render(record) if record else ""


@dataclass(frozen=True)
class WorkspaceSettings:
    """Otto's validated declaration; no adapter execution or record inventory."""

    root: Path
    config: WorkspaceConfig
    source_map: DeclarationSourceMap

    @property
    def paths(self) -> Mapping[str, Path]:
        """Otto's resolved absolute paths, indexed by declaration key."""
        return self.config.paths

    def relative_path(self, name: str) -> Path:
        """A configured path for readers operating on a partial source tree."""
        return self.paths[name].relative_to(self.root)

    @property
    def ids(self) -> Mapping[str, IdPolicy]:
        return self.config.ids

    def id_pattern(self, kind: str, *, component: bool = False) -> str:
        """Otto's identity regex, or its filename/folder regex when requested.

        For NN-slug, the identity is the number and the component includes the
        slug. Use fullmatch for validation; patterns are not implicitly anchored.
        """
        policy = self.ids[kind]
        if policy.policy == "regex":
            assert policy.pattern is not None  # Validated by Otto.
            return policy.pattern
        patterns = _COMPONENT_PATTERNS if component else _IDENTITY_PATTERNS
        return patterns[policy.policy]

    @property
    def marker_prefix(self) -> str | None:
        """The authored marker; None retains Otto's default, an empty string does not."""
        return self.config.views.marker_prefix if self.config.views else None

    @property
    def skill_config(self) -> SkillConfig:
        assert self.config.skills is not None  # Resolved by Otto's declaration loader.
        return self.config.skills


class CheckedPattern:
    """Match Dev record syntax, then validate isolated ID fields.

    Declaration regexes are whole-token predicates, not regex fragments.
    Keep real Match objects (including spans and capture numbering) for the
    existing readers; declaration captures and anchors never enter the
    surrounding expression. Optional groups belong to alternate syntax.
    """

    def __init__(self, syntax: str, fields: Mapping[int | str, str] | None = None,
                 flags: int = 0, *, check: Callable[[re.Match[str]], bool] | None = None):
        self._syntax = re.compile(syntax, flags)
        self._fields = {group: re.compile(pattern, flags)
                        for group, pattern in (fields or {}).items()}
        self._check = check

    def _valid(self, match: re.Match[str]) -> bool:
        return (all(match[group] is None or pattern.fullmatch(match[group])
                    for group, pattern in self._fields.items())
                and (self._check is None or self._check(match)))

    def fullmatch(self, text: str) -> re.Match[str] | None:
        match = self._syntax.fullmatch(text)
        return match if match and self._valid(match) else None

    def finditer(self, text: str):
        return (match for match in self._syntax.finditer(text) if self._valid(match))

    def search(self, text: str) -> re.Match[str] | None:
        return next(self.finditer(text), None)

    def findall(self, text: str) -> list:
        # Match re.Pattern.findall's result shape, without exposing captures
        # inside the separately compiled declaration regex.
        groups = self._syntax.groups
        return [match.group(0) if groups == 0 else
                (match.group(1) or "") if groups == 1 else match.groups("")
                for match in self.finditer(text)]


def _settings(root: Path) -> WorkspaceSettings:
    # Otto v0.1.0's public load_workspace executes adapters even with
    # validate_registrations=False, which would recurse when adapters import
    # Dev readers. Keep this pinned, declaration-only seam and Otto's preset
    # patterns here; neither their validation nor their grammar is copied.
    validator = _read_validator(root)
    config, _, _ = validator.declaration()
    return WorkspaceSettings(validator.root, config, validator.source)


#: One snapshot per resolved root: aliases and repeated reads share it. A root
#: is read strictly on first use unless an adapter already bound the workspace
#: Otto validated for it.
_SNAPSHOTS: dict[Path, WorkspaceSettings] = {}

#: The declaration Otto already validated for this process, recorded by an
#: adapter entrypoint through :func:`bind_workspace`. ``None`` keeps the lazy,
#: strict, per-root read that standalone callers (``otto check``, a direct
#: script invocation) still perform on first use.
_BOUND: WorkspaceSettings | None = None


def bind_workspace(workspace: "Workspace | WorkspaceSettings") -> WorkspaceSettings | None:
    """Adopt the workspace Otto resolved, so readers reuse it instead of re-reading.

    Otto resolves a workspace once and hands the result to the adapter
    entrypoints. Recording it here keeps every Dev reader on that one validated
    declaration (its paths, ids, kinds and relations) instead of re-reading
    ``otto.toml``, which would refuse a read-only catalogue skew Otto already
    verified. It tolerates nothing: an unbound caller still resolves its own
    checkout strictly on first read, and a bound workspace is only reused for
    its own resolved root. A snapshot already read for that root is kept, so a
    checkout read twice in one process keeps one identity.

    Only a resolved declaration is adopted. A caller that hands the entrypoint a
    partial stand-in instead leaves readers on their own lazy, strict read.
    """
    global _BOUND
    if isinstance(workspace, WorkspaceSettings):
        settings = workspace
    elif all(hasattr(workspace, name) for name in ("root", "config", "source_map")):
        settings = WorkspaceSettings(Path(workspace.root).resolve(),
                                     workspace.config, workspace.source_map)
    else:
        return None
    _BOUND = settings
    _SNAPSHOTS.setdefault(settings.root, settings)
    return settings


def get_workspace(root: Path | str = ROOT) -> WorkspaceSettings:
    """Read each checkout once per process; aliases share the same snapshot."""
    resolved = Path(root).resolve()
    snapshot = _SNAPSHOTS.get(resolved)
    if snapshot is not None:
        return snapshot
    if _BOUND is not None and resolved == _BOUND.root:
        _SNAPSHOTS[resolved] = _BOUND
        return _BOUND
    snapshot = _settings(resolved)
    _SNAPSHOTS[resolved] = snapshot
    return snapshot


def _repository_slug(value: str, label: str) -> str:
    if (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", value)
            or any(part in {".", ".."} for part in value.split("/"))):
        raise ValueError(f"{label} must be owner/repository")
    return value.casefold()


def _origin_identity(origin: str) -> str:
    if re.search(r"\s", origin):
        raise ValueError("unsupported origin")
    if "://" in origin:
        parsed = urlsplit(origin)
        if (parsed.scheme not in {"https", "http", "ssh", "git"}
                or parsed.hostname not in {"github.com", "ssh.github.com"}
                or parsed.query or parsed.fragment):
            raise ValueError("unsupported origin")
        path = parsed.path.removeprefix("/")
    else:
        match = re.fullmatch(r"(?:[^@/\s]+@)?github\.com:([^?#\s]+)", origin, re.I)
        if not match:
            raise ValueError("unsupported origin")
        path = match[1]
    return _repository_slug(path.rstrip("/").removesuffix(".git"), "git origin")


def repository_identity(root: Path | str = ROOT, *, override: str | None = None) -> str | None:
    """Return a normalized owner/repository, or None when this root has no origin.

    Overrides must be owner/repository, not URLs. They work without Git or a
    declaration, for forks and tests. Unrecognized origins require an override;
    their values are never included in diagnostics because URLs can contain tokens.
    """
    selected = override if override is not None else os.environ.get(REPOSITORY_ENV)
    if selected is not None:
        return _repository_slug(selected, f"repository override ({REPOSITORY_ENV})")
    root = Path(root).resolve()
    try:
        def git(*args):
            return subprocess.run(["git", *args], cwd=root, text=True,
                                  capture_output=True, timeout=10, check=False)

        checkout = git("rev-parse", "--show-toplevel")
        # A source copy inside some other checkout must not inherit its identity.
        if checkout.returncode or Path(checkout.stdout.strip()).resolve() != root:
            return None
        origin = git("remote", "get-url", "origin")
        if origin.returncode == 2:  # Git's no-such-remote result.
            return None
        if origin.returncode:
            raise ValueError("cannot read origin")
        return _origin_identity(origin.stdout.strip())
    except (OSError, subprocess.TimeoutExpired, ValueError):
        raise ValueError(f"cannot determine repository identity from git origin; "
                         f"set {REPOSITORY_ENV}=owner/repository") from None
