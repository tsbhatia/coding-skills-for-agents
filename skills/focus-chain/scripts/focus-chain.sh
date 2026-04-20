#!/usr/bin/env bash
# Focus Chain protocol helpers
# See skills/focus-chain/SKILL.md for the full protocol.

# Check if a file contains a Focus Chain block
fc_exists() {
  grep -q "^## FOCUS CHAIN" "$1"
}

# Find the next actionable item: first [~] (interrupted), then first [ ] (pending)
# Prints: "LINE_NUM:full line text" or nothing if none found
fc_next() {
  local file="$1"
  local in_progress
  in_progress=$(grep -n "^- \[~\]" "$file" | head -1)
  if [ -n "$in_progress" ]; then
    echo "$in_progress"
  else
    grep -n "^- \[ \]" "$file" | head -1
  fi
}

# Find any in-progress items (were running when interrupted)
fc_in_progress() {
  grep -n "^- \[~\]" "$1"
}

# Set the status of a top-level item by number
# STATUS: x (complete), ~ (in-progress), ! (failed), ? (needs attention), / (skipped)
fc_set() {
  local file="$1" num="$2" fc_status="$3"
  local tmpfile
  tmpfile=$(mktemp)
  # Use awk to avoid sed delimiter conflicts with status chars like /
  awk -v num="$num" -v s="$fc_status" \
    'BEGIN{pat="^- \\[.\\] "num"\\. "} $0 ~ pat {sub(/^\- \[.\] /, "- ["s"] "); print; next} 1' \
    "$file" > "$tmpfile" && mv "$tmpfile" "$file"
}

# Append a note line below a top-level item
fc_note() {
  local file="$1" num="$2" text="$3"
  local tmpfile
  tmpfile=$(mktemp)
  # Insert after the matching item line using awk for portability
  awk -v num="$num" -v note="$text" \
    '/^- \[.\] / && $0 ~ "^- \\[.\\] "num"\\. " { print; print "  \xe2\x86\xb3 Note: " note; next } 1' \
    "$file" > "$tmpfile" && mv "$tmpfile" "$file"
}

# Check if all items are in a terminal state (no [ ] or [~] remaining)
fc_all_done() {
  ! grep -qE "^- \[[ ~]\]" "$1"
}

# Prepend a focus chain file to the top of a state file, with --- separator
fc_prepend() {
  local chain_file="$1" state_file="$2"
  { cat "$chain_file"; echo "---"; echo ""; cat "$state_file"; } > /tmp/fc_merge.md
  mv /tmp/fc_merge.md "$state_file"
}
