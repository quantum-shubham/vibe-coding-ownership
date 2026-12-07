#!/bin/sh
# Link every skill in this repo into each agent's personal skills folder.
# Links (not copies), so a `git pull` here updates every tool at once.
# A real folder already at the target is moved to ~/.skill-backups/<name>-<time>, never deleted.
#
#   sh install.sh             # Claude Code, Codex, Antigravity and OpenCode
#   sh install.sh --remove    # remove only the links that point into this repo
set -eu

REPO=$(cd "$(dirname "$0")" && pwd)
TARGETS="$HOME/.claude/skills $HOME/.agents/skills"
# ~/.claude/skills: Claude Code · ~/.agents/skills: Codex and Antigravity.
# OpenCode reads both of these too, so a third link would show every skill twice.
STAMP=$(date +%Y%m%d-%H%M%S)

for skill in "$REPO"/skills/*/SKILL.md; do
  dir=$(dirname "$skill"); name=$(basename "$dir")
  for t in $TARGETS; do
    dest="$t/$name"
    if [ "${1:-}" = "--remove" ]; then
      if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$dir" ]; then rm "$dest"; echo "removed $dest"; fi
      continue
    fi
    mkdir -p "$t"
    if [ -L "$dest" ]; then
      rm "$dest"
    elif [ -e "$dest" ]; then
      mkdir -p "$HOME/.skill-backups"
      mv "$dest" "$HOME/.skill-backups/$name-$STAMP"
      echo "backed up old $dest -> ~/.skill-backups/$name-$STAMP"
    fi
    ln -s "$dir" "$dest"
    echo "linked $dest"
  done
done
