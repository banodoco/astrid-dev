#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
source "$here/venv.sh"
skills="${2:?expected skills directory}"
workflow="${3:?expected workflow Python}"
workspace="${ASTRID_WORKSPACE:?missing workspace}"
mkdir -p "$skills"
dev="${1:?expected astrid-dev checkout}"
otto="$workspace/otto"
if [[ ! -d "$otto" ]]; then
  git clone --quiet --depth=1 --branch main https://github.com/banodoco/otto.git "$otto"
fi
(
  cd "$dev"
  export PATH="$(dirname "$workflow"):$PATH"
  if "$workflow" -c 'import sys; sys.exit(sys.prefix != sys.base_prefix)'; then
    export PIP_USER=1
  fi
  bash env/otto-setup.sh
  "$workflow" scripts/astrid_dev.py skills build
)
# Develop against Astrid's pin and against Otto upstream independently.
# A pin change gets a new checkout. Never reset a contributor's branch.
pin=$(cd "$dev" && python3 -c 'import tomllib; print(tomllib.load(open("otto.toml","rb"))["otto"]["commit"])')
[[ "$pin" =~ ^[0-9a-f]{40}$ ]]
envs="$workspace/astrid-dev.env"
mkdir -p "$envs"
joint="$envs/otto-$pin"
if [[ ! -d "$joint/.git" ]]; then
  git clone --quiet --no-checkout https://github.com/banodoco/otto.git "$joint"
  git -C "$joint" switch --quiet -c astrid-dev-local "$pin"
fi
git -C "$joint" merge-base --is-ancestor "$pin" HEAD
install_editable() (
  cd "$dev"
  local venv="$envs/$1" src="$2"
  ensure_python_venv "$venv"
  source "$venv/bin/activate"
  # Resolve the package even from /workspace, where otto/ is also a checkout name.
  printf '%s\n' "$src" > "$(python3 -c 'import sysconfig; print(sysconfig.get_path("purelib"))')/astrid-otto-source.pth"
  bash env/otto-setup.sh --editable "$src"
  printf 'export OTTO_SOURCE=%q\nsource %q\n' "$src" "$venv/bin/activate" > "$envs/$1.sh"
)
install_editable otto-dev "$joint"
install_editable otto-upstream "$otto"
(
  cd "$otto"
  "$envs/otto-upstream/bin/otto" --root dev skills build
)
# Keep Astrid's version of the two inherited Otto skills.
for src in "$dev"/.generated/skills/* "$otto"/dev/.generated/skills/otto-dev-*; do
  test -s "$src/SKILL.md"
  dest="$skills/${src##*/}"
  case "$(readlink "$dest" || true)" in
    */.generated/skills/"${src##*/}") ln -sfnT "$src" "$dest" ;;
    *) ln -sT "$src" "$dest" ;;
  esac
done
for name in astrid-dev-start astrid-dev-leader otto-dev-start; do
  test -s "$skills/$name/SKILL.md"
done
