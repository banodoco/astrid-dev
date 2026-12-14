#!/usr/bin/env bash
# Codex Cloud integration for the shared Astrid development installer.
set -euo pipefail
unset META_API_KEY MODAL_PROXY_TOKEN GLM_BASE_URL GLM_MODEL
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
dev="$(dirname "$(dirname "$here")")"
workspace="${ASTRID_WORKSPACE:-$(dirname "$dev")}"
export ASTRID_WORKSPACE="$workspace"
export ASTRID_RELEASES="${ASTRID_RELEASES:-$workspace/astrid-releases}"
if [[ $workspace != /* || $ASTRID_RELEASES != /* || $workspace != "$(dirname "$dev")" ]]; then
  echo 'Use absolute paths and set ASTRID_WORKSPACE to the parent of astrid-dev.' >&2
  exit 2
fi
release="${1:-${ASTRID_RELEASE:-active}}"
if [[ ! $release =~ ^(active|[1-9][0-9]*)$ ]]; then
  echo 'Usage: bash env/codex/install.sh [active|N] [--plan P | --branch REPO=BRANCH] [--expect REPO=SHA]' >&2
  exit 2
fi
receipt="$workspace/.astrid-cloud-setup"
stage=bootstrap
record() {
  printf '%s uid=%s user=%s stage=%s time=%s\n' "$1" "$(id -u)" "$(id -un)" "$stage" "$(date -u +%FT%TZ)" | tee "$receipt"
}
trap 'rc=$?; if [[ $rc != 0 ]]; then record failed; fi' EXIT
record running
for checkout in "$dev" "$workspace/otto"; do
  if [[ -d $checkout && $(stat -c %u -- "$checkout") != "$(id -u)" ]]; then
    echo 'Run setup as the user who owns the Cloud checkouts.' >&2
    exit 1
  fi
done

base="$HOME/.local/share/astrid-cloud"
bin="$HOME/.local/bin"
mkdir -p "$base" "$bin"
export PATH="$bin:$PATH"
if [[ ( -e $bin/astrid-cloud || -L $bin/astrid-cloud ) && $(readlink -f "$bin/astrid-cloud") != "$base/astrid-cloud" ]]; then
  echo "Existing unrelated $bin/astrid-cloud. Leaving it unchanged." >&2
  exit 1
fi
# Keep the CLI usable when the attached checkout changes branches.
install -m 644 "$here"/{doctor.sh,reap-children.py} "$here"/../dev/{releases.py,setup-source.sh} "$base/"
printf '%s\n' "$workspace" > "$base/workspace"
printf '%s\n' "$ASTRID_RELEASES" > "$base/releases"
install -m 755 "$here/astrid-cloud" "$base/astrid-cloud"
ln -sfnT "$base/astrid-cloud" "$bin/astrid-cloud"

stage=tools
record running
bash "$here/install-tools.sh"
stage=skills
record running
bash "$here/install-skills.sh" "$dev"
stage=product
record running
bash "$here/../dev-setup.sh" "$@"
stage=verification
record running
bash "$base/doctor.sh" --installing
df -h "$workspace"
record ready
