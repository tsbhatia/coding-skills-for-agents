#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source_dir="${repo_dir}/skills"

claude_skills_dir="${CLAUDE_SKILLS_DIR:-${HOME}/.claude/skills}"
codex_skills_dir="${CODEX_SKILLS_DIR:-${HOME}/.codex/skills}"
cline_skills_dir="${CLINE_SKILLS_DIR:-${HOME}/.cline/skills}"

install_claude=0
install_codex=0
install_cline=0
list_only=0
force=0

usage() {
  cat <<'EOF'
Usage:
  ./global_install.sh [--all | --claude | --codex | --cline] [--force] [--list] [--help]

Options:
  --all       Install skills for Claude, Codex, and Cline.
  --claude    Install skills for Claude only.
  --codex     Install skills for Codex only.
  --cline     Install skills for Cline only.
  --force     Replace existing skill directories in the target.
  --list      Print bundled skill names and exit.
  --help      Show this help.

Environment overrides:
  CLAUDE_SKILLS_DIR  Default: ~/.claude/skills
  CODEX_SKILLS_DIR   Default: ~/.codex/skills
  CLINE_SKILLS_DIR   Default: ~/.cline/skills
EOF
}

list_skills() {
  find "$source_dir" -mindepth 1 -maxdepth 1 -type d -exec basename {} \; | sort
}

copy_skill() {
  local source_path="$1"
  local target_root="$2"
  local target_name="$3"
  local skill_name
  local target_path

  skill_name="$(basename "$source_path")"
  target_path="${target_root}/${skill_name}"

  mkdir -p "$target_root"

  if [[ -e "$target_path" ]]; then
    if [[ "$force" -eq 0 ]]; then
      printf 'exists    %s -> %s (skipped; use --force to replace)\n' "$skill_name" "$target_name"
      return 0
    fi
    rm -rf "$target_path"
  fi

  if command -v rsync >/dev/null 2>&1; then
    rsync -a "$source_path/" "$target_path/"
  else
    cp -R "$source_path" "$target_path"
  fi

  printf 'installed %s -> %s\n' "$skill_name" "$target_name"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all)
      install_claude=1
      install_codex=1
      install_cline=1
      ;;
    --claude)
      install_claude=1
      ;;
    --codex)
      install_codex=1
      ;;
    --cline)
      install_cline=1
      ;;
    --force)
      force=1
      ;;
    --list)
      list_only=1
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      printf 'unknown option: %s\n\n' "$1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

if [[ ! -d "$source_dir" ]]; then
  printf 'missing skills directory: %s\n' "$source_dir" >&2
  exit 1
fi

if [[ "$list_only" -eq 1 ]]; then
  list_skills
  exit 0
fi

if [[ "$install_claude" -eq 0 && "$install_codex" -eq 0 && "$install_cline" -eq 0 ]]; then
  install_claude=1
  install_codex=1
  install_cline=1
fi

found_skill=0
for skill_path in "$source_dir"/*; do
  [[ -d "$skill_path" ]] || continue
  found_skill=1

  if [[ ! -f "${skill_path}/SKILL.md" ]]; then
    printf 'invalid   %s (missing SKILL.md)\n' "$(basename "$skill_path")" >&2
    continue
  fi

  if [[ "$install_claude" -eq 1 ]]; then
    copy_skill "$skill_path" "$claude_skills_dir" "claude"
  fi

  if [[ "$install_codex" -eq 1 ]]; then
    copy_skill "$skill_path" "$codex_skills_dir" "codex"
  fi

  if [[ "$install_cline" -eq 1 ]]; then
    copy_skill "$skill_path" "$cline_skills_dir" "cline"
  fi
done

if [[ "$found_skill" -eq 0 ]]; then
  printf 'no skills found in %s\n' "$source_dir" >&2
  exit 1
fi
