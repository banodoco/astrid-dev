"""The one check that the installed Otto is the commit `otto.toml` pins.

Imports nothing from Otto, so a caller can run it *before* importing Otto: a stale git install then
fails with the exact one-line fix instead of a misleading `ImportError`. `astrid_dev.py` guards its
own import with it, and `task_dispatch.py` both guards its import and re-installs the pin a
fast-forward just landed (`RM#1/8093570591`).
"""
from __future__ import annotations

import sys
from pathlib import Path

SETUP = "bash env/otto-setup.sh"


def otto_pin_problem(root=Path(__file__).resolve().parent.parent):
    """A one-line fix when the installed Otto is a git install of another commit than `otto.toml`
    pins, else None.

    An older Otto fails on newer `otto.toml` keys with a misleading "unknown key" error, and
    sessions then route around it with a private venv whose command spelling matches no permission
    allow rule (#2696, 13 Dec 2026). Editable and non-git installs are left alone: they are
    deliberate."""
    import json
    import tomllib
    from importlib.metadata import PackageNotFoundError, distribution

    try:
        pinned = tomllib.loads((root / "otto.toml").read_text())["otto"]["commit"]
        direct = json.loads(distribution("banodoco-otto").read_text("direct_url.json") or "{}")
    except (OSError, KeyError, ValueError, PackageNotFoundError):
        return None
    installed = (direct.get("vcs_info") or {}).get("commit_id")
    if not installed or (direct.get("dir_info") or {}).get("editable") or installed == pinned:
        return None
    return (f"Otto {installed[:12]} is installed for {sys.executable}, but otto.toml pins "
            f"{pinned[:12]}; from the astrid-dev checkout root run: {SETUP}")
