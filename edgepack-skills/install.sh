#!/usr/bin/env bash
# Install the Edge Pack agent skill into the dirs Claude Code, Cursor, and
# GitHub Copilot read from.
#
# Safe to re-run: correct symlinks are left untouched; stale edgepack links are
# repaired. Existing non-symlink entries are skipped unless --force is passed.
#
# Usage:
#   ./install.sh                                   # claude + cursor (user) + copilot (./)
#   ./install.sh --targets claude,cursor           # selected targets
#   ./install.sh --targets copilot --project .     # Copilot prompt files into ./.github
#   ./install.sh --targets cursor-project --project /path/to/repo
#   ./install.sh --copy                            # copy instead of symlink
#   ./install.sh --force                           # replace existing edgepack entries
#
# Targets:
#   claude          -> ~/.claude/skills/
#   cursor          -> ~/.cursor/skills/
#   claude-project  -> <project>/.claude/skills/
#   cursor-project  -> <project>/.cursor/skills/
#   copilot         -> <project>/.github/prompts/ + <project>/AGENTS.md
#
# SPDX-License-Identifier: MIT

set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_DIR/skills"
COPILOT_SRC="$REPO_DIR/copilot"

MODE=symlink
TARGETS="claude,cursor,copilot"
PROJECT_DIR="."
FORCE=0

while [ $# -gt 0 ]; do
  case "$1" in
    --copy) MODE=copy; shift ;;
    --force) FORCE=1; shift ;;
    --targets) [ $# -ge 2 ] || { echo "--targets requires a value"; exit 1; }; TARGETS="$2"; shift 2 ;;
    --targets=*) TARGETS="${1#--targets=}"; shift ;;
    --project) [ $# -ge 2 ] || { echo "--project requires a path"; exit 1; }; PROJECT_DIR="$2"; shift 2 ;;
    --project=*) PROJECT_DIR="${1#--project=}"; shift ;;
    --help|-h) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown argument: $1"; exit 1 ;;
  esac
done

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; BLUE='\033[0;34m'; NC='\033[0m'
ok()   { echo -e "${GREEN}  OK${NC} $*"; }
skip() { echo -e "${YELLOW}   ~${NC} $*"; }
err()  { echo -e "${RED}   x${NC} $*"; }
info() { echo -e "${BLUE}   i${NC} $*"; }

want_target() { case ",${TARGETS}," in *,"$1",*) return 0 ;; *) return 1 ;; esac; }

is_edgepack_entry() {
  local path="$1" base; base="$(basename "$path")"
  case "$base" in edgepack-*|AGENTS.md) ;; *) return 1 ;; esac
  [ -L "$path" ] && return 0
  [ -e "$path/SKILL.md" ] || [ "${base##*.}" = "md" ]
}

install_entry() {
  local src="$1" dst="$2" name; name="$(basename "$src")"
  if [ "$MODE" = symlink ]; then
    if [ -L "$dst" ]; then
      local cur; cur="$(readlink "$dst")"
      [ "$cur" = "$src" ] && { skip "$name (already linked)"; return; }
      skip "$name (repairing stale link)"; rm "$dst"
    elif [ -e "$dst" ]; then
      if [ "$FORCE" -eq 1 ] && is_edgepack_entry "$dst"; then skip "$name (replacing, --force)"; rm -rf "$dst";
      else err "$name - $dst exists and is not our symlink; skipping (use --force)"; return; fi
    fi
    ln -s "$src" "$dst"; ok "$name -> $src"
  else
    if [ -e "$dst" ]; then
      if [ "$FORCE" -eq 1 ] && is_edgepack_entry "$dst"; then skip "$name (replacing, --force)"; rm -rf "$dst";
      else err "$name - $dst exists; skipping (use --force)"; return; fi
    fi
    if [ -d "$src" ]; then rm -rf "$dst"; cp -r "$src" "$dst"; else cp "$src" "$dst"; fi
    ok "$name (copied)"
  fi
}

install_skill_into() {
  local dst_dir="$1" label="$2" skill_dir name
  mkdir -p "$dst_dir"
  echo ""; echo "[$label] Skills -> $dst_dir"
  for skill_dir in "$SKILLS_SRC"/*/; do
    [ -f "$skill_dir/SKILL.md" ] || continue
    name="$(basename "$skill_dir")"
    install_entry "$SKILLS_SRC/$name" "$dst_dir/$name"
    [ -f "$dst_dir/$name/SKILL.md" ] && ok "$name verified" || err "$name verification failed"
  done
}

install_copilot_into() {
  local proj="$1"
  local prompts_dst="$proj/.github/prompts"
  mkdir -p "$prompts_dst"
  echo ""; echo "[copilot] Prompts -> $prompts_dst"
  for src in "$COPILOT_SRC"/prompts/*.prompt.md; do
    [ -f "$src" ] || continue
    install_entry "$src" "$prompts_dst/$(basename "$src")"
  done
  echo "[copilot] AGENTS.md -> $proj/AGENTS.md"
  install_entry "$COPILOT_SRC/AGENTS.md" "$proj/AGENTS.md"
}

for t in ${TARGETS//,/ }; do
  case "$t" in
    claude|cursor|claude-project|cursor-project|copilot) ;;
    *) echo "Unknown target: '$t'"; exit 1 ;;
  esac
done

if want_target claude-project || want_target cursor-project || want_target copilot; then
  [ -d "$PROJECT_DIR" ] || { echo "--project path not found: $PROJECT_DIR" >&2; exit 1; }
  PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
fi

echo "Mode: $MODE"; echo "Targets: $TARGETS"; echo "Source: $REPO_DIR"

want_target claude         && install_skill_into "$HOME/.claude/skills" "claude"
want_target cursor         && install_skill_into "$HOME/.cursor/skills" "cursor"
want_target claude-project && install_skill_into "$PROJECT_DIR/.claude/skills" "claude-project"
want_target cursor-project && install_skill_into "$PROJECT_DIR/.cursor/skills" "cursor-project"
want_target copilot        && install_copilot_into "$PROJECT_DIR"

echo ""; echo "Done."
echo "Restart Claude Code / Cursor, or start a new chat, to pick up the skill."
echo "For GitHub Copilot, use the /edgepack-install or /edgepack-detect prompt in Copilot Chat."
