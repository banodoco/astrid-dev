#!/usr/bin/env bash
# Keep the Claude Cloud host's existing board-read command and stdout contract.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$here/board_watch.py" read --github-transport "${BOARD_GITHUB_TRANSPORT:-proxy}" "$@"
