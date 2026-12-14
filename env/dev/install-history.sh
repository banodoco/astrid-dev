# Source once per real installation. Only record fixed fields, never command
# arguments, environment values, dependency output or credentials.
install_event() {
  local line file
  line="astrid-hook attempt=$attempt time=$(date -u +%FT%TZ) uid=$UID event=$1 exit=$2 stage=$stage revision=$revision"
  printf '%s\n' "$line" >&2
  for file in "${history_files[@]}"; do
    # A missing home or read-only checkout must not mask the install result.
    if [[ -L $file || ( -e $file && ! -f $file ) ]] ||
       ! (umask 077; printf '%s\n' "$line" >> "$file"); then
      echo 'Astrid hook history unavailable at one location.' >&2
    fi
  done
}

finish_install() {
  local rc=$1
  trap - EXIT
  set +e
  install_event finished "$rc"
  if (( rc != 0 )) && [[ $receipt_owned == yes ]]; then
    record failed "$rc"
  fi
  exit "$rc"
}

begin_install() {
  local checkout=$1 name=".astrid-$2-hook.history"
  stage=$3
  attempt="$(date -u +%Y%m%dT%H%M%S%NZ)-$$"
  revision=unknown
  receipt_owned=no
  history_files=("${checkout%/*}/$name")
  if [[ -n ${HOME:-} && $HOME != "${checkout%/*}" ]]; then
    history_files+=("$HOME/$name")
  fi
  trap 'finish_install "$?"' EXIT
  install_event entered -
  revision="$(git -C "$checkout" rev-parse --verify HEAD 2>/dev/null)" || revision=unknown
}
