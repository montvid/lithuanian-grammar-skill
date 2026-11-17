#!/usr/bin/env bash
# Install the lithuanian-grammar skill for Claude Code and for the pi agent.
#
#   ./install.sh             symlink the skill (edits in this folder take effect at once)
#   ./install.sh --copy      copy it instead (independent of this folder)
#   ./install.sh --uninstall remove what this script installed
#
# Targets: ~/.claude/skills/lithuanian-grammar and ~/.pi/agent/skills/lithuanian-grammar
set -euo pipefail

NAME=lithuanian-grammar
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$NAME"
MODE=link
case "${1:-}" in
  ""|--link) MODE=link ;;
  --copy) MODE=copy ;;
  --uninstall) MODE=uninstall ;;
  *) echo "usage: $0 [--link|--copy|--uninstall]" >&2; exit 2 ;;
esac

[ -f "$SRC/SKILL.md" ] || { echo "skill not found at $SRC" >&2; exit 1; }

is_ours() {  # an earlier copy made by this script: a directory whose SKILL.md names this skill
  [ -d "$1" ] && [ ! -L "$1" ] && grep -qs "^name: $NAME\$" "$1/SKILL.md"
}

for target in "$HOME/.claude/skills/$NAME" "$HOME/.pi/agent/skills/$NAME"; do
  if [ -L "$target" ]; then
    rm "$target"
  elif is_ours "$target"; then
    rm -r "$target"
  elif [ -e "$target" ]; then
    echo "skipped: $target exists and was not created by this script" >&2
    continue
  fi
  case "$MODE" in
    uninstall) echo "removed: $target" ;;
    link) mkdir -p "$(dirname "$target")"; ln -s "$SRC" "$target"; echo "linked:  $target -> $SRC" ;;
    copy) mkdir -p "$(dirname "$target")"; cp -r "$SRC" "$target"; echo "copied:  $target" ;;
  esac
done
