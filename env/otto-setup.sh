#!/usr/bin/env bash
# Run from the candidate astrid-dev checkout root, with its Python environment active.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
# An automatic controller refresh must use its own interpreter for all pin reads
# and installs, even when the wake has activated a different checkout's venv.
allow_repin=false
args=()
for arg in "$@"; do
    if [[ $arg == --allow-repin ]]; then
        allow_repin=true
    else
        args+=("$arg")
    fi
done
set -- ${args[@]+"${args[@]}"}
python=python3
if (( $# == 2 )) && [[ $1 == --python && $2 == /* ]]; then
    python=$2
    shift 2
fi
# Joint local development only. No arguments always selects the committed pin.
if (( $# )); then
    if [[ $# != 2 || $1 != --editable || ! -d $2 ]]; then
        echo 'Usage: bash env/otto-setup.sh [--editable PATH_TO_OTTO | --python ABSOLUTE_PYTHON] [--allow-repin]' >&2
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
# The venv is shared ($workspace/astrid-dev.env/otto-pinned, created by env/install.sh) while this pin
# comes from the calling checkout, so any checkout could move the interpreter the workspace converged
# (issue #6823). The venv's own metadata names the commit it holds: only the checkout that owns the
# venv, or an explicit --allow-repin, may change it, and a reinstall of that same commit still passes.
# A venv inside the calling checkout is that checkout's own environment and stays its caller's to move.
venv="$("$python" -c 'import sys; print(sys.prefix)')"
record="$venv/.otto-pin-source"
if [[ -w $venv ]]; then
    # Serialize the record read with the install, so two checkouts starting from an empty venv
    # cannot both take themselves for the first writer.
    exec 9>"$venv/.otto-pin.lock"
    if command -v flock >/dev/null; then flock 9; fi
fi
current="$(installed_commit)"
recorded_checkout=""
recorded_commit=""
if [[ -f $record ]]; then
    while IFS='=' read -r key value; do
        case $key in
            checkout) recorded_checkout=$value ;;
            commit) recorded_commit=$value ;;
        esac
    done < "$record"
fi
checkout="$(git rev-parse --show-toplevel 2>/dev/null || pwd -P)"
# The workspace checkout that owns <checkout>.env/otto-pinned, else the checkout a record attributes
# the commit this venv holds to.
owner="${venv%/*}"
if [[ ${owner##*/} == *.env ]]; then
    owner="${owner%.env}"
    owner="${owner%/}"
elif [[ -n $recorded_checkout && $recorded_commit == "$current" ]]; then
    owner="$recorded_checkout"
else
    owner=""
fi
# A venv inside the calling checkout is that checkout's own environment, not the shared one.
own_env=false
if [[ $venv == "$checkout" || $venv == "$checkout"/* ]]; then
    own_env=true
fi
if [[ -n $current && $current != "$commit" && $checkout != "$owner" && $own_env == false ]] \
        && ! $allow_repin; then
    cat >&2 <<MESSAGE
env/otto-setup.sh: refusing to re-pin the shared Otto venv ${venv}
  holds:    ${current}
  caller:   ${checkout}
  requests: ${commit}
Reinstalling that same commit still passes. To move this venv to another commit deliberately,
re-run with --allow-repin (issue #6823).
MESSAGE
    exit 1
fi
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
if [[ -w $venv ]]; then
    printf 'checkout=%s\ncommit=%s\n' "$checkout" "$commit" > "$record"
fi
echo "Otto installed at the pinned commit ${commit}"
