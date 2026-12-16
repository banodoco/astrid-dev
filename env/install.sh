#!/usr/bin/env bash
# Full multi-repository setup. Product-only installs use dev-setup.sh directly.
set -euo pipefail
unset META_API_KEY MODAL_PROXY_TOKEN GLM_BASE_URL GLM_MODEL ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN OPENAI_API_KEY
# Keep the private service URL out of the product and tool installers.
qwen4_url=${MODAL_QWEN4_BASE_URL:-}
unset MODAL_QWEN4_BASE_URL
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
dev="$(dirname "$here")"
workspace="${ASTRID_WORKSPACE:-$(dirname "$dev")}"
export ASTRID_WORKSPACE="$workspace"
export ASTRID_RELEASES="${ASTRID_RELEASES:-$workspace/astrid-releases}"
usage() {
  echo 'Usage: bash env/install.sh [--profile linux|claude|codex] [--dry-run] [active|N] [--plan P | --branch REPO=BRANCH] [--expect REPO=SHA]'
}
profile=linux
preview=false
while (( $# )); do
  case $1 in
    --profile) profile="${2:?expected profile name}"; shift 2 ;;
    --dry-run) preview=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) break ;;
  esac
done
# The Cloud entrypoint already started the attempt before sourcing this file.
if ! $preview; then
  if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    source "$here/dev/install-history.sh"
    case $profile in
      codex) history_name=cloud ;;
      linux|claude) history_name=$profile ;;
      *) history_name=unknown ;;
    esac
    begin_install "$dev" "$history_name" configuration
  fi
  stage=configuration
fi
source "$here/dev/profiles.sh"
astrid_profile
if [[ $workspace != /* || $ASTRID_RELEASES != /* || $skills != /* || $workspace != "$(dirname "$dev")" ]]; then
  echo 'Use absolute paths and set ASTRID_WORKSPACE to the parent of astrid-dev.' >&2
  exit 2
fi
release="${1:-${ASTRID_RELEASE:-active}}"
if [[ ! $release =~ ^(active|[1-9][0-9]*)$ ]]; then usage >&2; exit 2; fi
printf 'Profile %s\nTools %s\nSkills %s\nReleases %s\nReceipt %s\n' \
  "$profile" "${tools[*]:-none}" "$skills" "$ASTRID_RELEASES" "$receipt"
if $preview; then
  printf 'Source setup: bash env/dev-setup.sh %s\n' "${*:-$release}"
  exit 0
fi

stage=directory
root="$HOME/.local/share/astrid-env"
mkdir -p "$root"
stage=lock
exec 9>"$root/install.lock"
flock -n 9 || { echo "Another Astrid installer is running." >&2; exit 1; }
stage=bootstrap
record() {
  printf '%s uid=%s user=%s stage=%s time=%s profile=%s attempt=%s exit=%s revision=%s\n' \
    "$1" "$UID" "$(id -un)" "$stage" "$(date -u +%FT%TZ)" "$profile" "$attempt" "${2:--}" "$revision" | tee "$receipt"
  if [[ $1 == running ]]; then install_event running -; fi
}
receipt_owned=yes
record running
for checkout in "$dev" "$workspace/otto"; do
  if [[ -d $checkout && $(stat -c %u -- "$checkout") != "$(id -u)" ]]; then
    echo 'Run setup as the user who owns the checkouts.' >&2
    exit 1
  fi
done

base="$root/$profile"
bin="$HOME/.local/bin"
mkdir -p "$base" "$bin"
export PATH="$bin:$PATH"
# Only replace links managed by this installer, including the original Cloud link.
commands=(astrid-env)
if [[ $profile == codex ]]; then commands=(astrid-cloud astrid-env); fi
for name in "${commands[@]}"; do
  link="$bin/$name"
  if [[ -L $link ]]; then
    target=$(readlink "$link")
    if [[ $name == astrid-env && $target == "$root/"*/astrid-env ]]; then continue; fi
    if [[ $name == astrid-cloud && ( $target == "$base/astrid-env" || $target == "$HOME/.local/share/astrid-cloud/astrid-cloud" ) ]]; then continue; fi
  fi
  if [[ -e $link || -L $link ]]; then
    echo "Existing unrelated $link. Leaving it unchanged." >&2
    exit 1
  fi
done

if [[ $(uname -sm) != "Linux x86_64" ]]; then
  echo 'Full setup requires Linux x86_64.' >&2
  exit 1
fi
for tool in git python3 node npm uv ffmpeg chromium; do
  command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 1; }
done
# Distro-managed Python cannot install user packages. Keep its workflow environment
# separate from both editable Otto environments and the product environment.
workflow=$(command -v python3)
stdlib=$(python3 -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')
if [[ -f $stdlib/EXTERNALLY-MANAGED ]]; then
  pinned="$workspace/astrid-dev.env/otto-pinned"
  if [[ ! -x "$pinned/bin/python3" ]]; then python3 -m venv "$pinned"; fi
  workflow="$pinned/bin/python3"
  echo "For workflow commands run: source $pinned/bin/activate"
fi

stage=tools
record running
bash "$here/dev/install-tools.sh" "${tools[@]}"
if [[ $profile == codex && -n $qwen4_url ]]; then
  MODAL_QWEN4_BASE_URL="$qwen4_url" python3 "$here/codex/qwen_catalog.py" "$workspace"
fi
stage=skills
record running
bash "$here/dev/install-skills.sh" "$dev" "$skills" "$workflow"
stage=product
record running
bash "$here/dev-setup.sh" "$@"
stage=verification
record running
bash "$here/dev/doctor.sh" --installing "$profile" "$skills" "$workflow" "$dev"
# Keep each installed profile usable across branch changes in the source checkout.
install -m 644 "$here"/dev/{profiles.sh,doctor.sh,reap-children.py,releases.py,setup-source.sh} "$base/"
install -m 755 "$here/dev/astrid-env" "$base/astrid-env"
printf '%s\n' "$workspace" > "$base/workspace"
printf '%s\n' "$ASTRID_RELEASES" > "$base/releases"
printf '%s\n' "$skills" > "$base/skills"
printf '%s\n' "$workflow" > "$base/python"
printf '%s\n' "$dev" > "$base/dev"
for name in "${commands[@]}"; do ln -sfnT "$base/astrid-env" "$bin/$name"; done
df -h "$workspace"
record ready 0
