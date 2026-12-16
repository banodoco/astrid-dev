#!/usr/bin/env bash
# Fresh astrid-agent worktree for one Plan 91 card:  new_worktree.sh <card> [<dir>] [--setup] [--keep-old]
#   - ensures the base clone ~/ember/base/astrid-agent (a symlink to /home/user/astrid-agent, a shallow clone);
#   - fetches origin/release/18/plan-91 (depth 1, under a lock: only this script touches the base clone);
#   - git worktree add -b task/91/<card> <dir> origin/release/18/plan-91   (default dir /home/user/wt/91-<card>);
#   - --setup also runs scripts/worker-env/agent-setup.sh there (builds <dir>.env, shared uv/pip caches);
#   - --keep-old: if task/91/<card> already exists (an earlier attempt), rename it to
#     attempts/91/<card>/<UTC stamp> instead of refusing. Nothing is ever deleted or pushed.
# Prints the worktree path and base sha on the last line: "<dir> <sha>".
# Overrides (tests): AG_BASE_CLONE, AG_SOURCE_CLONE, AG_PLAN_BRANCH, AG_WT_ROOT, AG_CACHE_DIR.
set -euo pipefail
usage() { echo "usage: $0 <card> [<dir>] [--setup] [--keep-old]" >&2; exit 2; }
CARD=""; DIR=""; SETUP=0; KEEP_OLD=0
for arg in "$@"; do
  case "$arg" in
    --setup) SETUP=1 ;;
    --keep-old) KEEP_OLD=1 ;;
    -*) usage ;;
    *) if [ -z "$CARD" ]; then CARD=$arg; elif [ -z "$DIR" ]; then DIR=$arg; else usage; fi ;;
  esac
done
[ -n "$CARD" ] || usage
[[ "$CARD" =~ ^[A-Z][A-Za-z0-9.-]{0,40}$ ]] || { echo "bad card id: $CARD" >&2; exit 2; }
BASE=${AG_BASE_CLONE:-$HOME/ember/base/astrid-agent}
SRC=${AG_SOURCE_CLONE:-/home/user/astrid-agent}
PLAN=${AG_PLAN_BRANCH:-release/18/plan-91}
DIR=${DIR:-${AG_WT_ROOT:-/home/user/wt}/91-$CARD}
CACHE=${AG_CACHE_DIR:-$HOME/ember/cache}
BR="task/91/$CARD"

if [ ! -e "$BASE" ]; then mkdir -p "$(dirname "$BASE")"; ln -s "$SRC" "$BASE"; fi
git -C "$BASE" rev-parse --git-dir >/dev/null
[ ! -e "$DIR" ] || { echo "refusing: $DIR already exists" >&2; exit 3; }

GD=$(git -C "$BASE" rev-parse --git-common-dir); case "$GD" in /*) ;; *) GD="$BASE/$GD" ;; esac
exec 9>"$GD/ag-new-worktree.lock"; flock 9
# Shallow base clone: fetch just the plan branch tip into its remote-tracking ref.
git -C "$BASE" fetch -q --depth 1 origin "+refs/heads/$PLAN:refs/remotes/origin/$PLAN"
if git -C "$BASE" show-ref --verify -q "refs/heads/$BR"; then
  if [ "$KEEP_OLD" = 1 ]; then
    if git -C "$BASE" worktree list --porcelain | grep -qx "branch refs/heads/$BR"; then
      echo "refusing: $BR is checked out in another worktree; remove that worktree first" >&2; exit 3
    fi
    OLD="attempts/91/$CARD/$(date -u +%Y%m%dT%H%M%SZ)"
    git -C "$BASE" branch -m "$BR" "$OLD"
    echo "kept the earlier $BR as $OLD" >&2
  else
    echo "refusing: branch $BR exists (an earlier attempt); pass --keep-old to set it aside" >&2; exit 3
  fi
fi
git -C "$BASE" worktree add -q -b "$BR" "$DIR" "refs/remotes/origin/$PLAN"
flock -u 9

if [ "$SETUP" = 1 ]; then
  (cd "$DIR" && UV_CACHE_DIR="$CACHE/uv" PIP_CACHE_DIR="$CACHE/pip" bash scripts/worker-env/agent-setup.sh)
fi
echo "$DIR $(git -C "$DIR" rev-parse HEAD)"
