#!/bin/sh
# Installs the r36s-port-perf skill for Claude Code, Codex (GPT), OpenCode and Antigravity (macOS, Linux, Git Bash).
#
#   sh install.sh                              # user-wide: claude, codex, antigravity
#   sh install.sh claude codex                 # only some (claude, codex, antigravity, opencode)
#   sh install.sh --project ~/src/nfsu2-recompiled-r36s   # into one repo instead
#   sh install.sh --uninstall [agents... | --project DIR]
#   sh install.sh --devicehub DIR | --no-devicehub   # save the DeviceHub folder, or don't ask
#
# Folders: claude ~/.claude/skills, codex ~/.agents/skills, antigravity ~/.gemini/config/skills (+ legacy
# ~/.gemini/antigravity/skills), opencode ~/.config/opencode/skills (OpenCode also reads the claude and codex
# folders). Project mode: <repo>/.claude/skills and <repo>/.agents/skills. Copies are replaced on re-run.
set -eu
name=r36s-port-perf
here=$(cd "$(dirname "$0")" && pwd)
src="$here/skills/$name"
[ -f "$src/SKILL.md" ] || { echo "SKILL.md not found under $src" >&2; exit 1; }

uninstall=0; project=""; agents=""; devicehub=""; ask_hub=1
while [ $# -gt 0 ]; do
  case "$1" in
    --uninstall) uninstall=1 ;;
    --project) project="$2"; shift ;;
    --devicehub) devicehub="$2"; shift ;;
    --no-devicehub) ask_hub=0 ;;
    *) agents="$agents $1" ;;
  esac
  shift
done
[ -n "$agents" ] || agents="claude codex antigravity"

targets=""
if [ -n "$project" ]; then
  [ -d "$project" ] || { echo "No such folder: $project" >&2; exit 1; }
  targets="$project/.claude/skills $project/.agents/skills"
else
  for a in $agents; do
    case "$a" in
      claude) targets="$targets $HOME/.claude/skills" ;;
      codex) targets="$targets $HOME/.agents/skills" ;;
      antigravity) targets="$targets $HOME/.gemini/config/skills $HOME/.gemini/antigravity/skills" ;;
      opencode) targets="$targets $HOME/.config/opencode/skills" ;;
      *) echo "Unknown agent '$a' (claude, codex, antigravity, opencode)" >&2; exit 1 ;;
    esac
  done
fi

for t in $targets; do
  dest="$t/$name"
  rm -rf "$dest"
  if [ "$uninstall" = 1 ]; then echo "removed   $dest"; continue; fi
  mkdir -p "$t"
  cp -R "$src" "$dest"
  rm -rf "$dest/evals"          # test cases stay in the source folder
  chmod +x "$dest/scripts/"*.py "$dest/scripts/"*.sh 2>/dev/null || true
  echo "installed $dest"
done
# DeviceHub folder (optional): saved once, outside the skill copies, so reinstalling keeps it.
if [ "$uninstall" = 0 ] && [ "$ask_hub" = 1 ]; then
  cfg="$HOME/.config/r36s-port-perf/devicehub-dir"
  if [ -z "$devicehub" ] && [ ! -f "$cfg" ] && [ -t 0 ]; then
    printf 'DeviceHub folder (the one with devhub.py; Enter to skip): '
    read -r devicehub || devicehub=""
  fi
  if [ -n "$devicehub" ]; then
    if [ -f "$devicehub/devhub.py" ]; then
      mkdir -p "$(dirname "$cfg")"
      (cd "$devicehub" && pwd) > "$cfg"
      echo "DeviceHub $devicehub (saved in $cfg)"
    else
      echo "No devhub.py in $devicehub; DeviceHub folder not saved." >&2
    fi
  fi
fi
[ "$uninstall" = 1 ] || echo "Restart the agent (or start a new session) to load the skill."
