#!/usr/bin/env bash
# Run from the candidate astrid-dev checkout root, with its Python environment active.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
# An automatic controller refresh must use its own interpreter for all pin reads
# and installs, even when the wake has activated a different checkout's venv.
python=python3
if (( $# == 2 )) && [[ $1 == --python && $2 == /* ]]; then
    python=$2
    shift 2
fi
# Joint local development only. No arguments always selects the committed pin.
if (( $# )); then
    if [[ $# != 2 || $1 != --editable || ! -d $2 ]]; then
        echo 'Usage: bash env/otto-setup.sh [--editable PATH_TO_OTTO | --python ABSOLUTE_PYTHON]' >&2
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
commit="$("$python" - <<'PY'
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
    "$python" - <<'PY'
import json
from importlib.metadata import PackageNotFoundError, distribution

try:
    direct = json.loads(distribution("banodoco-otto").read_text("direct_url.json") or "{}")
except PackageNotFoundError:
    direct = {}
print((direct.get("vcs_info") or {}).get("commit_id", ""))
PY
}
"$python" -m pip install "banodoco-otto @ git+https://github.com/banodoco/otto@${commit}"
# pip can keep an installed or cached build of the same version from another commit; verify the pin and,
# if it did, reinstall from source (seen on cloud containers, 13 Dec 2026).
if [[ "$(installed_commit)" != "$commit" ]]; then
    "$python" -m pip install --force-reinstall --no-cache-dir --no-deps \
        "banodoco-otto @ git+https://github.com/banodoco/otto@${commit}"
fi
if [[ "$(installed_commit)" != "$commit" ]]; then
    echo "Otto is still not at the pinned commit ${commit}" >&2
    exit 1
fi
echo "Otto installed at the pinned commit ${commit}"
