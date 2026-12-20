#!/usr/bin/env bash
# Create a Python virtual environment from an interpreter on this host.
#
# `python3 -m venv` runs `ensurepip`, which Ubuntu and Debian ship in a separate
# package (`python3-venv`). A fresh Ubuntu 24.04 image does not install it, so
# the command exits 1 with "ensurepip is not available" and aborts the whole
# setup before any environment exists. `uv` is already a documented prerequisite
# and builds an equivalent environment from the same interpreter without
# ensurepip, so prefer uv and keep the distribution path only as a fallback.
# seed_pip <directory>
# `uv venv` and a `python3 -m venv --without-pip` environment hold no pip, but
# `otto-setup.sh` and `install-skills.sh` run `python3 -m pip`. Seed pip into an
# environment that lacks it so the skills stage stops aborting with "No module
# named pip" on a fresh Ubuntu 24.04 host. Idempotent: an environment that
# already imports pip is left untouched. Best effort: a host that can seed
# nothing is reported by the caller, not here.
seed_pip() {
  local dir="$1" python=""
  for python in "$dir/bin/python3" "$dir/bin/python"; do
    [[ -x "$python" ]] && break
  done
  [[ -x "$python" ]] || return 1
  "$python" -c 'import pip' >/dev/null 2>&1 && return 0
  if command -v uv >/dev/null 2>&1 && uv pip install --python "$python" pip >/dev/null 2>&1; then
    return 0
  fi
  "$python" -m ensurepip --default-pip >/dev/null 2>&1
}

# ensure_python_venv <directory> [interpreter]
# Idempotent: an environment that already holds an interpreter is left as is,
# but its pip is seeded so downstream `python3 -m pip` steps keep working.
# The interpreter defaults to the host `python3`, so the result matches what
# `python3 -m venv` would have produced.
ensure_python_venv() {
  local dir="$1" interpreter="${2-}"
  if [[ -x "$dir/bin/python3" || -x "$dir/bin/python" ]]; then
    seed_pip "$dir" || true
    return 0
  fi
  if [[ -z "$interpreter" ]]; then
    interpreter="$(command -v python3 || true)"
  fi
  # UV_VENV_SEED=1 installs pip into the environment uv builds, so the
  # downstream `python3 -m pip` steps work on a host without python3-venv.
  if [[ -n "$interpreter" ]] && command -v uv >/dev/null 2>&1 &&
     UV_VENV_SEED=1 uv venv --python "$interpreter" "$dir"; then
    seed_pip "$dir" || true
    return 0
  fi
  if python3 -m venv "$dir"; then
    seed_pip "$dir" || true
    return 0
  fi
  printf 'Cannot create a Python virtual environment in %s.\n' "$dir" >&2
  printf "Install uv (recommended) or the distribution's python3-venv package.\n" >&2
  return 1
}
