#!/usr/bin/env bash
# Create a Python virtual environment from an interpreter on this host.
#
# `python3 -m venv` runs `ensurepip`, which Ubuntu and Debian ship in a separate
# package (`python3-venv`). A fresh Ubuntu 24.04 image does not install it, so
# the command exits 1 with "ensurepip is not available" and aborts the whole
# setup before any environment exists. `uv` is already a documented prerequisite
# and builds an equivalent environment from the same interpreter without
# ensurepip, so prefer uv and keep the distribution path only as a fallback.

# ensure_python_venv <directory> [interpreter]
# Idempotent: an environment that already holds an interpreter is left as is.
# The interpreter defaults to the host `python3`, so the result matches what
# `python3 -m venv` would have produced.
ensure_python_venv() {
  local dir="$1" interpreter="${2-}"
  if [[ -x "$dir/bin/python3" || -x "$dir/bin/python" ]]; then
    return 0
  fi
  if [[ -z "$interpreter" ]]; then
    interpreter="$(command -v python3 || true)"
  fi
  if [[ -n "$interpreter" ]] && command -v uv >/dev/null 2>&1 &&
     uv venv --python "$interpreter" "$dir"; then
    return 0
  fi
  if python3 -m venv "$dir"; then
    return 0
  fi
  printf 'Cannot create a Python virtual environment in %s.\n' "$dir" >&2
  printf "Install uv (recommended) or the distribution's python3-venv package.\n" >&2
  return 1
}
