#!/usr/bin/env bash
# Run from the candidate astrid-dev checkout root, with its Python environment active.
set -euo pipefail

# The active environment may hold no `pip`: `uv venv` (without seeding) and
# `python3 -m venv --without-pip` both produce one, and a fresh pinned host then aborts on the
# first `python3 -m pip` with "No module named pip" before any Otto pin is installed (#4076).
# Seed pip from `uv` (a venv) or `ensurepip` (a stdlib venv) first; if neither can, name the exact
# remedy and stop rather than fail later with a misleading error.
ensure_pip() {
    python3 -c 'import pip' >/dev/null 2>&1 && return 0
    if command -v uv >/dev/null 2>&1; then
        uv pip install --python "$(command -v python3)" pip >/dev/null 2>&1 || true
        python3 -c 'import pip' >/dev/null 2>&1 && return 0
    fi
    python3 -m ensurepip --default-pip >/dev/null 2>&1 || true
    python3 -c 'import pip' >/dev/null 2>&1
}
if ! ensure_pip; then
    echo "No pip for $(command -v python3 || echo python3); install uv (recommended) or the" \
         "distribution's python3-venv package, then re-run: bash env/otto-setup.sh" >&2
    exit 1
fi

# Joint local development only. No arguments always selects the committed pin.
if (( $# )); then
    if [[ $# != 2 || $1 != --editable || ! -d $2 ]]; then
        echo 'Usage: bash env/otto-setup.sh [--editable PATH_TO_OTTO]' >&2
        exit 2
    fi
    source_root="$(cd -- "$2" && pwd -P)"
    python3 - "$source_root" <<'PYCODE'
from pathlib import Path
import sys
import tomllib

root = Path(sys.argv[1])
if sys.prefix == sys.base_prefix:
    raise SystemExit("activate a dedicated development venv first")
if (not (root / "otto" / "__init__.py").is_file()
        or not (root / "pyproject.toml").is_file()
        or tomllib.loads((root / "pyproject.toml").read_text())["project"]["name"] != "banodoco-otto"):
    raise SystemExit("expected an Otto source checkout")
PYCODE
    python3 -m pip install --editable "$source_root"
    python3 - "$source_root" <<'PYCODE'
from importlib.metadata import distribution
import json
from pathlib import Path
import sys
import otto

source = Path(sys.argv[1]) / "otto" / "__init__.py"
direct = json.loads(distribution("banodoco-otto").read_text("direct_url.json") or "{}")
if (direct.get("dir_info", {}).get("editable") is not True
        or Path(otto.__file__).resolve() != source):
    raise SystemExit("Python did not import Otto from the requested editable checkout")
print(f"Editable Otto for local development: {source}")
PYCODE
    exit 0
fi
commit="$(python3 - <<'PY'
import re
import tomllib

with open("otto.toml", "rb") as config:
    commit = tomllib.load(config)["otto"]["commit"]
if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
    raise SystemExit("otto.commit must be 40 lowercase hex characters")
print(commit)
PY
)"
installed_commit() {
    python3 - <<'PY'
import json
from importlib.metadata import PackageNotFoundError, distribution

try:
    direct = json.loads(distribution("banodoco-otto").read_text("direct_url.json") or "{}")
except PackageNotFoundError:
    direct = {}
print((direct.get("vcs_info") or {}).get("commit_id", ""))
PY
}
python3 -m pip install "banodoco-otto @ git+https://github.com/banodoco/otto@${commit}"
# pip can keep an installed or cached build of the same version from another commit; verify the pin and,
# if it did, reinstall from source (seen on cloud containers, 13 Dec 2026).
if [[ "$(installed_commit)" != "$commit" ]]; then
    python3 -m pip install --force-reinstall --no-cache-dir --no-deps \
        "banodoco-otto @ git+https://github.com/banodoco/otto@${commit}"
fi
if [[ "$(installed_commit)" != "$commit" ]]; then
    echo "Otto is still not at the pinned commit ${commit}" >&2
    exit 1
fi
echo "Otto installed at the pinned commit ${commit}"
