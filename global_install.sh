#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source_dir="${repo_dir}/skills"

claude_skills_dir="${CLAUDE_SKILLS_DIR:-${HOME}/.claude/skills}"
codex_skills_dir="${CODEX_SKILLS_DIR:-${HOME}/.codex/skills}"
cline_skills_dir="${CLINE_SKILLS_DIR:-${HOME}/.cline/skills}"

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
    printf 'exists    %s -> %s (skipped)\n' "$skill_name" "$target_name"
    return 0
  fi

  if command -v rsync >/dev/null 2>&1; then
    rsync -a "$source_path/" "$target_path/"
  else
    cp -R "$source_path" "$target_path"
  fi

  printf 'installed %s -> %s\n' "$skill_name" "$target_name"
}

if [[ ! -d "$source_dir" ]]; then
  printf 'missing skills directory: %s\n' "$source_dir" >&2
  exit 1
fi

found_skill=0
for skill_path in "$source_dir"/*; do
  [[ -d "$skill_path" ]] || continue
  found_skill=1

  if [[ ! -f "${skill_path}/SKILL.md" ]]; then
    printf 'invalid   %s (missing SKILL.md)\n' "$(basename "$skill_path")" >&2
    continue
  fi

  copy_skill "$skill_path" "$claude_skills_dir" "claude"
  copy_skill "$skill_path" "$codex_skills_dir" "codex"
  copy_skill "$skill_path" "$cline_skills_dir" "cline"
done

if [[ "$found_skill" -eq 0 ]]; then
  printf 'no skills found in %s\n' "$source_dir" >&2
  exit 1
fi
