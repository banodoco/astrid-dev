"""Bind Dev's Markdown-first document reader and skill configuration to Otto."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from otto.skills import SkillConfig
from otto.skills import documents
from otto.skills.documents import AgentDocument, SKILL_NAME_MAX_LENGTH, routing_table_headers

from workspace import get_workspace


# Read the declaration of this checkout, not the temporary source trees used
# by callers. Skill configuration needs no registered checks or adapters.
SKILL_CONFIG = get_workspace().skill_config

AGENT_SOURCE_ROOT = SKILL_CONFIG.source_root.as_posix()
SKILL_PREFIX = SKILL_CONFIG.namespace


def parse_document(root: Path, path: Path) -> AgentDocument:
    return documents.parse_document(root, path, SKILL_CONFIG)


def skill_config_for_root(root: Path) -> SkillConfig:
    # Partial source trees contain only the local documents under test. Apply
    # replacement edges whose targets exist there; `otto check` still validates
    # every declared edge against the complete workspace.
    source = Path(root).resolve() / SKILL_CONFIG.source_root
    replacements = tuple((inherited, target) for inherited, target in SKILL_CONFIG.replacements
                         if (source / f"{target.split(':', 2)[-1]}.md").is_file())
    return (SKILL_CONFIG if len(replacements) == len(SKILL_CONFIG.replacements)
            else replace(SKILL_CONFIG, replacements=replacements))


def discover_documents(root: Path) -> tuple[AgentDocument, ...]:
    return documents.discover_documents(root, skill_config_for_root(root))


def validate_documents(root: Path) -> list[str]:
    return documents.validate_documents(root, skill_config_for_root(root))
