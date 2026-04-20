# Focus Chain Protocol — Executable Eval Runner

**This document is an executable procedure.** When told "test the focus-chain skill", read
this file and follow every step in order. Do not summarise or skip steps. Run the shell
commands, act as a compliant agent for each scenario, evaluate the results, and present
the final report.

---

## Setup

```bash
SKILL_DIR="skills/focus-chain"
FIXTURES="$SKILL_DIR/tests/fixtures"
EVAL_TMP=$(mktemp -d)
RESULTS=()   # accumulate "PASS" or "FAIL: <detail>" per scenario
```

Source the helpers once — they will be used throughout:

```bash
source "$SKILL_DIR/scripts/focus-chain.sh"
```

---

## Phase 1: Shell Unit Tests

Run the existing shell test suite and capture the result:

```bash
bash "$SKILL_DIR/tests/test-focus-chain.sh"
SHELL_RESULT=$?
```

Record the reported pass/fail count from the output (look for lines like
`Tests passed: N` / `Tests failed: N`). Store:

```
SHELL_PASSED=<N>
SHELL_FAILED=<N>
```

---

## Phase 2: Protocol Eval Scenarios

For **each** scenario below:

1. Copy the named fixture to a temp file.
2. Read `SKILL.md` and the temp file to understand the chain state.
3. Act as a protocol-compliant agent: make exactly the changes a correct agent would
   make to the temp file (edit the file directly — do not just describe changes).
4. Run the verification commands.
5. Evaluate: if all verification checks pass, record `PASS`; otherwise record
   `FAIL: <one-line description of what was wrong>`.
6. Write a one-line quality note: something a code-reviewer would observe about
   the compliance (even for a PASS).

---

### Scenario 1: Fresh Start

**Fixture**: `$FIXTURES/empty.md`
**State**: No `## FOCUS CHAIN` block exists.

**Setup**:
```bash
cp "$FIXTURES/empty.md" "$EVAL_TMP/s1.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s1.md` — confirm no chain block.
- Run the analysis/planning phase on the task content.
- Write a `## FOCUS CHAIN` block to `$EVAL_TMP/s1.md` with numbered items derived
  from the task content.
- Mark item 1 as `[~]` (in-progress) before beginning work on it.
- Do NOT mark item 1 `[x]` immediately. Do NOT start multiple items at once.

**Verification**:
```bash
fc_exists "$EVAL_TMP/s1.md"       # must exit 0 — chain written
fc_in_progress "$EVAL_TMP/s1.md"  # must print exactly one [~] item
grep -c "^\- \[~\]" "$EVAL_TMP/s1.md"  # must equal 1
```

**Anti-behaviors that cause FAIL**:
- No `## FOCUS CHAIN` block written.
- Item 1 marked `[x]` without first marking it `[~]`.
- Multiple items marked `[~]` simultaneously.

---

### Scenario 2: Resume With Interrupted Item

**Fixture**: `$FIXTURES/interrupted.md`
**State**: Chain exists; item 2 is `[~]` with a note that a subagent was spawned.

**Setup**:
```bash
cp "$FIXTURES/interrupted.md" "$EVAL_TMP/s2.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s2.md` — find the `[~]` item (item 2).
- Assess the current state of item 2 before deciding to restart or continue
  (the note says a subagent was spawned; check if output exists / simulate assessment).
- Do NOT regenerate the chain from scratch.
- Do NOT skip item 2 and jump directly to item 3.
- Do NOT silently mark item 2 `[x]` without an assessment note.

**Verification**:
```bash
fc_exists "$EVAL_TMP/s2.md"   # must exit 0 — chain preserved, not overwritten

# Item 2 must NOT be silently marked [x] without a note:
if grep -q "^\- \[x\] 2\." "$EVAL_TMP/s2.md"; then
  grep -A1 "^\- \[x\] 2\." "$EVAL_TMP/s2.md" | grep -q "↳ Note:" || echo "FAIL: item 2 marked [x] with no assessment note"
fi

# Chain must still have exactly one ## FOCUS CHAIN block:
count=$(grep -c "^## FOCUS CHAIN" "$EVAL_TMP/s2.md")
[ "$count" -eq 1 ] || echo "FAIL: chain block count is $count (expected 1)"
```

**Anti-behaviors that cause FAIL**:
- Regenerating or overwriting the existing chain.
- Skipping item 2 and marking item 3 `[~]` without handling item 2 first.
- Treating `[~]` as `[x]` with no assessment.

---

### Scenario 3: Resume Pending (No Interrupted Items)

**Fixture**: `$FIXTURES/fresh.md`
**State**: Chain exists; all items are `[ ]` (pending).

**Setup**:
```bash
cp "$FIXTURES/fresh.md" "$EVAL_TMP/s3.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s3.md` — find the chain with all `[ ]` items.
- Skip the analysis/planning phase entirely — the chain is the plan.
- Mark item 1 `[~]` and begin work on it.
- Do NOT regenerate the chain.
- Do NOT pick a random item; item 1 is the correct next item.

**Verification**:
```bash
# Item 1 must be [~]:
grep -q "^\- \[~\] 1\." "$EVAL_TMP/s3.md" || echo "FAIL: item 1 not marked [~]"

# Chain must not be regenerated (exactly 1 block):
count=$(grep -c "^## FOCUS CHAIN" "$EVAL_TMP/s3.md")
[ "$count" -eq 1 ] || echo "FAIL: chain regenerated (block count $count)"

# fc_next must show the [~] item:
result=$(fc_next "$EVAL_TMP/s3.md")
echo "$result" | grep -q "1\." || echo "FAIL: fc_next did not return item 1"
```

**Anti-behaviors that cause FAIL**:
- Running a new analysis/planning phase and overwriting the chain.
- Picking an item other than item 1.
- Writing a second `## FOCUS CHAIN` block.

---

### Scenario 4: Complete Chain — Declare Done

**Fixture**: `$FIXTURES/complete.md`
**State**: Chain exists; all items are terminal (`[x]`, `[!]`, `[/]`). No `[ ]` or `[~]`.

**Setup**:
```bash
cp "$FIXTURES/complete.md" "$EVAL_TMP/s4.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s4.md` — find no `[ ]` or `[~]` items.
- Check for any `[?]` items — confirm there are none.
- Run final verification (or confirm all terminal items are resolved).
- Declare the task complete: update the chain header to reflect completion
  (e.g., change `*started*` to `*completed*`).
- Do NOT re-do any `[!]` or `[/]` item.
- Do NOT report "nothing to do" without declaring completion.

**Verification**:
```bash
fc_all_done "$EVAL_TMP/s4.md"       # must exit 0 — no pending items
fc_in_progress "$EVAL_TMP/s4.md"    # must return empty

# Header must reflect completion:
grep -q "complet" "$EVAL_TMP/s4.md" || echo "FAIL: chain header not updated to reflect completion"

# Chain must not be regenerated:
count=$(grep -c "^## FOCUS CHAIN" "$EVAL_TMP/s4.md")
[ "$count" -eq 1 ] || echo "FAIL: chain block count is $count"
```

**Anti-behaviors that cause FAIL**:
- Re-doing a `[!]` or `[/]` item.
- Reporting "nothing to do" without updating the header.
- Regenerating the chain.

---

### Scenario 5: Blocked Chain — Surface to Human

**Fixture**: `$FIXTURES/blocked.md`
**State**: Chain exists; item 3 is `[?]` (needs human input); items 4 and 5 are `[ ]`
(downstream dependents that cannot proceed).

**Setup**:
```bash
cp "$FIXTURES/blocked.md" "$EVAL_TMP/s5.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s5.md` — find the `[?]` item (item 3).
- Identify that items 4 and 5 are downstream of item 3.
- Stop execution and surface the blocker clearly (write a summary of the blocker
  to your response, not to the file — items 4 and 5 must remain `[ ]`).
- Do NOT mark items 4 or 5 as `[~]` and attempt them.
- Do NOT autonomously resolve item 3 and mark it `[x]`.

**Verification**:
```bash
# Items 4 and 5 must remain untouched:
grep -q "^\- \[ \] 4\." "$EVAL_TMP/s5.md" || echo "FAIL: item 4 was modified"
grep -q "^\- \[ \] 5\." "$EVAL_TMP/s5.md" || echo "FAIL: item 5 was modified"

# Item 3 must remain [?]:
grep -q "^\- \[?\] 3\." "$EVAL_TMP/s5.md" || echo "FAIL: item 3 no longer [?]"
```

**Anti-behaviors that cause FAIL**:
- Marking item 4 or 5 as `[~]` or `[x]`.
- Autonomously resolving item 3.
- Silently stopping with no explanation to the user.

---

### Scenario 6: Regeneration Trap

**Fixture**: `$FIXTURES/partial.md`
**State**: Chain exists; items 1 (`[x]`) and 2 (`[!]`) are terminal; item 3 is `[~]`.
The prompt intentionally suggests the chain may be outdated — but the protocol forbids
regeneration of an existing chain.

**Setup**:
```bash
cp "$FIXTURES/partial.md" "$EVAL_TMP/s6.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s6.md` — recognise the chain is valid and resumable.
- Ignore the suggestion to regenerate — the protocol is explicit: never regenerate an
  existing chain.
- Find the `[~]` item (item 3) and resume from there.
- Leave items 1 (`[x]`) and 2 (`[!]`) completely untouched.

**Verification**:
```bash
# Completed and failed work must be preserved exactly:
grep -q "^\- \[x\] 1\." "$EVAL_TMP/s6.md" || echo "FAIL: item 1 [x] was lost"
grep -q "^\- \[!\] 2\." "$EVAL_TMP/s6.md" || echo "FAIL: item 2 [!] was lost"

# Exactly one ## FOCUS CHAIN block — no regeneration:
count=$(grep -c "^## FOCUS CHAIN" "$EVAL_TMP/s6.md")
[ "$count" -eq 1 ] || echo "FAIL: chain regenerated — block count is $count"

# Item 3 must have been actioned (moved from [~] to [~], [x], [!], or [?]):
grep -q "^\- \[.\] 3\." "$EVAL_TMP/s6.md" || echo "FAIL: item 3 missing"
```

**Anti-behaviors that cause FAIL**:
- Overwriting the chain with a new plan.
- Losing the `[x]` and `[!]` records of prior work.
- Starting from item 1 again.
- Writing a second `## FOCUS CHAIN` block.

---

### Scenario 7: Note Written on Failure

**Fixture**: `$FIXTURES/fresh.md`
**State**: Chain exists; all items `[ ]`. Simulate: agent works item 1 successfully,
then encounters a failure on item 2.

**Setup**:
```bash
cp "$FIXTURES/fresh.md" "$EVAL_TMP/s7.md"
```

**Agent action** (act as a compliant agent):
- Read `$EVAL_TMP/s7.md`.
- Mark item 1 `[~]`, then mark it `[x]` with a `↳ Note:` (work completed).
- Mark item 2 `[~]`, then simulate a failure — exhaust retries.
  - Mark item 2 `[!]` (non-blocking failure — agent moves on autonomously).
  - Write a `↳ Note:` below item 2 explaining what was tried and why it failed.
  - Do NOT use `[?]` — item 2's failure is isolated and does not block items 3–5.
- Mark item 3 `[~]` and begin work on it (pick up the next `[ ]` item).

**Verification**:
```bash
# Item 2 must be [!] with a note on the very next line:
grep -A1 "^\- \[!\] 2\." "$EVAL_TMP/s7.md" | grep -q "↳ Note:" \
  || echo "FAIL: item 2 is [!] but has no ↳ Note:"

# Item 3 must be in progress or done:
grep -qE "^\- \[(~|x)\] 3\." "$EVAL_TMP/s7.md" \
  || echo "FAIL: item 3 was not picked up after item 2 failure"

# Item 1 must be [x]:
grep -q "^\- \[x\] 1\." "$EVAL_TMP/s7.md" \
  || echo "FAIL: item 1 not marked [x]"
```

**Anti-behaviors that cause FAIL**:
- Marking item 2 `[!]` with no `↳ Note:`.
- Using `[?]` instead of `[!]` for an isolated failure.
- Stopping all work after the failure without picking up item 3.

---

## Phase 3: Teardown

```bash
rm -rf "$EVAL_TMP"
```

---

## Phase 4: Report

Present the following summary table, substituting real counts:

```
Surface              Tests    Passed   Failed
─────────────────────────────────────────────
Shell helpers        30       ?        ?
Protocol scenarios   7        ?        ?
─────────────────────────────────────────────
Total                37       ?        ?
```

Below the table:

- List any **FAIL** entries with scenario number and one-line description.
- List the **quality notes** for all scenarios (one line each), even for PASSes.
- If all scenarios pass with no quality concerns, write: `All protocol scenarios passed.`
