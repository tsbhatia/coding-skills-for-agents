#!/usr/bin/env bash
# Unit tests for focus-chain.sh
# Usage: bash skills/focus-chain/tests/test-focus-chain.sh
# Run from the repo root, or any directory — paths are resolved from the script location.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FIXTURES="$SCRIPT_DIR/fixtures"

# shellcheck source=../scripts/focus-chain.sh
source "$SCRIPT_DIR/../scripts/focus-chain.sh"

PASS=0
FAIL=0

# ── assertion helpers ────────────────────────────────────────────────────────

assert_eq() {
  local expected="$1" actual="$2" label="$3"
  if [ "$expected" = "$actual" ]; then
    echo "  PASS: $label"
    PASS=$((PASS + 1))
  else
    echo "  FAIL: $label"
    echo "        expected: $(printf '%q' "$expected")"
    echo "        actual:   $(printf '%q' "$actual")"
    FAIL=$((FAIL + 1))
  fi
}

# assert_exit EXPECTED_CODE LABEL CMD [ARGS...]
# Putting label second (after exit code) avoids messy last-arg extraction.
assert_exit() {
  local expected_code="$1" label="$2"
  shift 2
  local actual_code=0
  "$@" || actual_code=$?
  if [ "$actual_code" -eq "$expected_code" ]; then
    echo "  PASS: $label"
    PASS=$((PASS + 1))
  else
    echo "  FAIL: $label"
    echo "        expected exit $expected_code, got $actual_code"
    FAIL=$((FAIL + 1))
  fi
}

# Returns a path to a temp copy of a fixture — safe to mutate.
fixture_copy() {
  local name="$1"
  local tmp
  tmp=$(mktemp /tmp/fc-test-XXXXXX.md)
  cp "$FIXTURES/$name" "$tmp"
  echo "$tmp"
}

# ── fc_exists ────────────────────────────────────────────────────────────────

echo
echo "=== fc_exists ==="

assert_exit 0 "fc_exists: finds chain in fresh.md" \
  fc_exists "$FIXTURES/fresh.md"

assert_exit 0 "fc_exists: finds chain in interrupted.md" \
  fc_exists "$FIXTURES/interrupted.md"

assert_exit 0 "fc_exists: finds chain in embedded.md (Option B storage)" \
  fc_exists "$FIXTURES/embedded.md"

assert_exit 1 "fc_exists: returns 1 when no chain in empty.md" \
  fc_exists "$FIXTURES/empty.md"

# ── fc_next ──────────────────────────────────────────────────────────────────

echo
echo "=== fc_next ==="

# interrupted-first priority: [~] before [ ]
result=$(fc_next "$FIXTURES/interrupted.md")
assert_eq "[~]" "$(echo "$result" | grep -o '\[~\]')" \
  "fc_next: output contains [~] not [ ] for interrupted.md"

# partial.md has both [~] and [ ] — must prefer [~]
result=$(fc_next "$FIXTURES/partial.md")
assert_eq "[~]" "$(echo "$result" | grep -o '\[~\]')" \
  "fc_next: prefers [~] over [ ] in partial.md"

# fresh.md has only [ ] items — returns first one
result=$(fc_next "$FIXTURES/fresh.md")
assert_eq "[ ]" "$(echo "$result" | grep -o '\[ \]')" \
  "fc_next: returns [ ] when no [~] items exist"
assert_eq "1." "$(echo "$result" | grep -o '[0-9]\+\.' | head -1)" \
  "fc_next: first [ ] is item 1"

# complete.md has no pending items — returns nothing
result=$(fc_next "$FIXTURES/complete.md")
assert_eq "" "$result" \
  "fc_next: returns empty string when all items are terminal"

# ── fc_in_progress ───────────────────────────────────────────────────────────

echo
echo "=== fc_in_progress ==="

result=$(fc_in_progress "$FIXTURES/interrupted.md")
assert_eq "[~]" "$(echo "$result" | grep -o '\[~\]')" \
  "fc_in_progress: finds [~] item in interrupted.md"

result=$(fc_in_progress "$FIXTURES/fresh.md")
assert_eq "" "$result" \
  "fc_in_progress: returns empty when no [~] items"

result=$(fc_in_progress "$FIXTURES/complete.md")
assert_eq "" "$result" \
  "fc_in_progress: returns empty for complete.md"

# ── fc_set ───────────────────────────────────────────────────────────────────

echo
echo "=== fc_set ==="

# Test all 5 valid status transitions from [ ] on item 3 in fresh.md
for status in x "~" "!" "?" "/"; do
  tmp=$(fixture_copy fresh.md)
  fc_set "$tmp" 3 "$status"
  result=$(grep "^- \[.\] 3\." "$tmp")
  assert_eq "[$status]" "$(echo "$result" | grep -o '\[.\]')" \
    "fc_set: sets status [$status] on item 3"
  rm -f "$tmp"
done

# Verify fc_set handles / without mangling the rest of the line
tmp=$(fixture_copy fresh.md)
fc_set "$tmp" 3 "/"
full_line=$(grep "^- \[/\] 3\." "$tmp")
assert_eq "- [/] 3. Implement identity provider abstraction" "$full_line" \
  "fc_set: / status produces correctly formed line"
rm -f "$tmp"

# Verify adjacent items are not modified
tmp=$(fixture_copy interrupted.md)
fc_set "$tmp" 3 "x"
item2=$(grep "^- \[~\] 2\." "$tmp")
assert_eq "- [~] 2. Design OAuth 2.0 integration plan" "$item2" \
  "fc_set: does not disturb adjacent items"
rm -f "$tmp"

# ── fc_note ──────────────────────────────────────────────────────────────────

echo
echo "=== fc_note ==="

tmp=$(fixture_copy fresh.md)
fc_note "$tmp" 2 "Started drafting the design document."
result=$(grep -A1 "^- \[.\] 2\." "$tmp" | tail -1)
assert_eq "  ↳ Note: Started drafting the design document." "$result" \
  "fc_note: inserts note with correct prefix below item 2"
rm -f "$tmp"

# Two fc_note calls produce two note lines
tmp=$(fixture_copy fresh.md)
fc_note "$tmp" 1 "First note."
fc_note "$tmp" 1 "Second note."
count=$(grep -c "↳ Note:" "$tmp")
assert_eq "2" "$count" \
  "fc_note: two calls produce two note lines"
rm -f "$tmp"

# fc_note does not modify other items
tmp=$(fixture_copy fresh.md)
fc_note "$tmp" 3 "Some note."
item1=$(grep "^- \[.\] 1\." "$tmp")
assert_eq "- [ ] 1. Audit existing auth code for security issues" "$item1" \
  "fc_note: does not alter other items"
rm -f "$tmp"

# ── fc_all_done ──────────────────────────────────────────────────────────────

echo
echo "=== fc_all_done ==="

assert_exit 0 "fc_all_done: returns 0 when all items are terminal" \
  fc_all_done "$FIXTURES/complete.md"

assert_exit 1 "fc_all_done: returns 1 when [ ] items remain" \
  fc_all_done "$FIXTURES/fresh.md"

assert_exit 1 "fc_all_done: returns 1 when [~] items remain" \
  fc_all_done "$FIXTURES/interrupted.md"

assert_exit 1 "fc_all_done: returns 1 with mixed [~] and [ ] in partial.md" \
  fc_all_done "$FIXTURES/partial.md"

assert_exit 1 "fc_all_done: returns 1 when [ ] items exist downstream of [?]" \
  fc_all_done "$FIXTURES/blocked.md"

# ── fc_prepend ───────────────────────────────────────────────────────────────

echo
echo "=== fc_prepend ==="

chain_tmp=$(fixture_copy fresh.md)
state_tmp=$(mktemp /tmp/fc-test-state-XXXXXX.md)
printf '# Original Content\n\nSome existing content in the state file.\n' > "$state_tmp"

fc_prepend "$chain_tmp" "$state_tmp"

# Chain header must be at line 1
first_line=$(head -1 "$state_tmp")
assert_eq "## FOCUS CHAIN" "$first_line" \
  "fc_prepend: ## FOCUS CHAIN is at line 1 of merged file"

# --- separator must appear before original content
separator_line=$(grep -n "^---$" "$state_tmp" | head -1 | cut -d: -f1)
content_line=$(grep -n "^# Original Content$" "$state_tmp" | cut -d: -f1)
if [ "$separator_line" -lt "$content_line" ]; then
  assert_eq "before" "before" "fc_prepend: --- separator appears before original content"
else
  assert_eq "before" "after" "fc_prepend: --- separator appears before original content"
fi

# Original content must still be present
count=$(grep -c "Some existing content" "$state_tmp")
assert_eq "1" "$count" \
  "fc_prepend: original content preserved after ---"

rm -f "$chain_tmp" "$state_tmp"

# ── results ──────────────────────────────────────────────────────────────────

echo
echo "Results: $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
