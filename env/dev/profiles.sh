# The installer and doctor share the same list of required tools.
astrid_profile() {
  skills="$HOME/.agents/skills"
  receipt="$workspace/.astrid-$profile-setup"
  case "$profile" in
    linux) tools=() ;;
    claude)
      tools=(claude omp muse)
      skills="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
      ;;
    codex)
      tools=(codex omp muse)
      receipt="$workspace/.astrid-cloud-setup"
      ;;
    *) echo "Unknown profile '$profile'. Choose linux, claude or codex." >&2; return 2 ;;
  esac
}
