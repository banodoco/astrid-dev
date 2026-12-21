#!/usr/bin/env bash
# Self-contained tests for the opt-in omp-issue hook.
#
#   bash env/dev/test_omp_issue_hook.sh
#
# Uses disposable temp directories, a stub issue-channel checkout whose
# installer/doctor just echo their arguments, and never touches the network,
# a profile, OMP state or a real install.
set -euo pipefail

here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
hook="$here/omp-issue.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
fail=0

check() { # label expected actual
  if [[ "$2" == "$3" ]]; then
    echo "PASS $1"
  else
    echo "FAIL $1: expected [$2] got [$3]" >&2
    fail=1
  fi
}

# A stub checkout: only integrations/astrid/{install,doctor}.sh matter here.
repo="$tmp/repo"
mkdir -p "$repo/integrations/astrid"
printf '#!/usr/bin/env bash\necho "install $*"\n' > "$repo/integrations/astrid/install.sh"
printf '#!/usr/bin/env bash\necho "doctor $*"\n' > "$repo/integrations/astrid/doctor.sh"
chmod +x "$repo/integrations/astrid"/*.sh

# install forwards --profile and --dry-run to the extension installer.
out="$(bash "$hook" install --repo "$repo" --profile claude --dry-run)"
check 'install forwards profile+dry-run' 'install --profile claude --dry-run' "${out##*$'\n'}"

# doctor forwards --omp and --json to the extension doctor.
out="$(bash "$hook" doctor --repo "$repo" --profile codex --omp /opt/omp --json)"
check 'doctor forwards omp+json' 'doctor --profile codex --omp /opt/omp --json' "${out##*$'\n'}"

# install without --dry-run must not add the flag.
out="$(bash "$hook" install --repo "$repo" --profile linux)"
check 'install default omits dry-run' 'install --profile linux' "${out##*$'\n'}"

# --repo is required.
check 'missing --repo is refused' 2 "$(bash "$hook" install >/dev/null 2>&1; echo $?)"

# a checkout without the extension is refused with exit 3.
mkdir -p "$tmp/bare"
check 'non-extension checkout is refused' 3 "$(bash "$hook" doctor --repo "$tmp/bare" >/dev/null 2>&1; echo $?)"

# an unknown subcommand is refused with exit 2.
check 'unknown subcommand is refused' 2 "$(bash "$hook" nope >/dev/null 2>&1; echo $?)"

if [[ $fail == 0 ]]; then echo 'ALL PASS'; else echo 'FAILURES' >&2; fi
exit "$fail"
