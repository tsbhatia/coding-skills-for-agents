---
name: focus-chain
description: >
  Library skill providing the Focus Chain protocol — a persistent, resumable task
  queue for agents working on multi-step operations. Reference this skill when
  building any skill that needs to track progress across interruptions, distribute
  work to subagents, or maintain state visible to humans reviewing the work.
  Do not trigger this skill directly for user requests; it is a library consumed
  by other skills.
---

## What is a Focus Chain

A Focus Chain is a structured task list written to a file before an agent begins work. It serves as the agent's **external working memory**: the full plan is captured upfront, status is updated as work proceeds, and any future agent instance (resuming after interruption, or a subagent picking up one task) can reconstruct the complete picture just by reading the chain — without re-reading all source files.

Humans reading a Focus Chain mid-run can see exactly what the agent has done, what it is doing, and what remains. The status symbols are designed to be self-explanatory at a glance.

---

## Status Symbol Reference

| Symbol | Name | Meaning for the agent | What a human sees |
|--------|------|----------------------|-------------------|
| `[ ]` | Pending | Not yet started. The agent will pick this up next. | Work not started |
| `[~]` | In progress | Agent is actively working on this right now. If found on resume, the prior run was interrupted mid-task — assess current state before restarting. | Agent was here when interrupted |
| `[x]` | Complete | Done and verified. Do not revisit. | Done |
| `[!]` | Failed | The agent exhausted its retry budget and chose to move on. The `↳ Note:` below explains what was tried. This is **non-blocking** — the agent made the call to continue. Other items can proceed. | Agent gave up and moved on — check the note |
| `[?]` | Needs attention | The agent cannot proceed without human input — either the outcome was unverifiable, the situation is ambiguous, or this failure blocks downstream items. The agent halts items that depend on this. **Blocking until resolved.** | Human action required before continuing |
| `[/]` | Skipped | Intentionally bypassed — typically a cascade item expected to auto-resolve once a root cause is fixed, or an item explicitly not needed. | Deliberately not done |

**Key distinction between `[!]` and `[?]`:**
- `[!]` = agent decides autonomously to move on. Use when failure is isolated and downstream work is not affected.
- `[?]` = human must decide. Use when the failure blocks other tasks, the outcome cannot be verified, or the agent genuinely doesn't know the right next step.

---

## Item Format

```
- [STATUS] N. [OPTIONAL-TYPE] SUBAGENT?: description
  ↳ Note: annotation written by agent — what was done, why it failed, what to check
  - [STATUS] N.1 SUBAGENT?: subtask description
    ↳ Note: subtask annotation
  - [STATUS] N.2 another subtask
```

**Rules:**
- Top-level items are integers: `1.`, `2.`, `3.`
- Subtasks use dotted notation: `1.1`, `1.2`, `1.1.1` (max 2 levels deep in practice)
- `[OPTIONAL-TYPE]` tags are domain-specific — defined by the calling skill, not this protocol. Examples from existing skills: `[HARD]`, `[SOFT]`, `[WARN]`. Generic tasks can omit the type entirely.
- `↳ Note:` annotations are written by the agent as it works. They are the agent's explanation to its future self and to any human reviewing the file. Always write a note when marking `[!]` or `[?]`.
- Cross-references to other items use `#N` notation: `(cascade from #2)`, `(blocked by #1.1)`.

---

## SUBAGENT: Tag

Prefix a task or subtask description with `SUBAGENT:` to signal that this item should be delegated to a subagent when subagents are available. If no subagent capability is available, the agent runs it inline.

```
- [ ] 1. SUBAGENT: Build full project and capture output
- [ ] 2. Fix errors
  - [ ] 2.1 SUBAGENT: Fix module-a dependency resolution
  - [ ] 2.2 SUBAGENT: Fix module-b compilation error
```

The calling agent marks an item `[~]` before spawning the subagent, then reads the file after the subagent completes to find the next `[ ]` or `[~]` item.

---

## Full Example

```markdown
## FOCUS CHAIN
*Build remediation for my-project — started 2024-01-15*

- [x] 1. [HARD] module-core — dependency: could not resolve com.example:lib:1.0
  ↳ Note: Updated version to 1.2.3 in module-core/pom.xml. Verified with solo build.
- [~] 2. SUBAGENT: [SOFT] module-core — plugin: coverage plugin not executing
  ↳ Note: Subagent spawned. Awaiting result.
- [ ] 3. [HARD] module-service — compilation: cannot find symbol method process()
- [?] 4. [WARN] root — deprecation warning in auth module
  ↳ Note: Warning present but I cannot verify if it affects runtime behaviour.
    Needs human review before marking complete.
- [/] 5. module-api — compilation errors (cascade from #1, expected to auto-resolve)

---
```

---

## Resumability Protocol

When an agent starts work on a task, it must first:

1. Check the state file for an existing `## FOCUS CHAIN` block (scan the top of the file with `head -50`).
2. **If a chain exists:**
   - Find any `[~]` items first — these were in-progress when the prior run was interrupted. Assess current state (did the work partially complete? did the subagent finish?) before deciding to restart or continue.
   - Then find the first `[ ]` item — this is the active target.
   - Skip all analysis/planning phases. The chain is the plan; trust it.
3. **If no chain exists:**
   - Run the analysis/planning phase.
   - Write the Focus Chain (see Storage section).
   - Mark the first item `[~]` and begin work.

Never re-generate a Focus Chain if one already exists. Doing so discards completed work and breaks resumability.

---

## Working With the Chain During Execution

**Before starting each item:**
- Mark it `[~]` (in progress) — this creates a safe checkpoint. If interrupted now, a resuming agent sees what was running.

**After completing each item:**
- Write a `↳ Note:` summarising what was done and how it was verified.
- Mark it `[x]`, `[!]`, or `[?]` as appropriate.
- If `[?]`: halt all downstream dependent items and surface the issue to the user.
- If `[!]`: continue to the next `[ ]` item.

**After all items are `[x]`, `[!]`, `[/]`, or `[?]`:**
- If any `[?]` items remain: stop and request human review before declaring complete.
- If no `[?]` items: run final verification and update the chain header with the outcome.

---

## Completion & Cleanup

Once all items reach a terminal state (`[x]`, `[!]`, `[/]`, or `[?]`):

- **If no `[?]` items remain:** the run is fully complete. The calling skill should delete
  the chain file (if it was written to a temporary path) and proceed to its final summary.
- **If any `[?]` items remain:** leave the chain file in place. The user must resolve the
  blocking issue before the run can be declared done. The calling skill should surface the
  `[?]` items and stop — do not delete the chain file.

---

## Storage — Calling Skill Decides

The calling skill chooses where to put the Focus Chain based on its needs:

**Option A — Dedicated file** (e.g., `docs/focus-chain.md`, `.focus-chain.md`)
- Use when: the chain is long-lived, referenced by multiple agents, or needs to be read independently of any content file.
- Clean separation between state and content.

**Option B — Embedded at the top of a content file** (e.g., top of `docs/build-report.md`)
- Use when: the chain and its associated content belong together and it is convenient to keep them in one file.
- Always place the chain at the **very top**, followed by `---` separator, so `head -50` reliably finds it.

In both cases: the `## FOCUS CHAIN` header is the reliable anchor. All scripts and protocol steps search for this string.

---

## Bash Helpers

Reference `skills/focus-chain/scripts/focus-chain.sh` for common operations. Source it or call individual functions:

```bash
source skills/focus-chain/scripts/focus-chain.sh

fc_exists   FILE                  # returns 0 if FOCUS CHAIN block exists
fc_next     FILE                  # prints line number + text of next [ ] item
fc_in_progress FILE               # prints any [~] items (interrupted tasks)
fc_set      FILE ITEM_NUM STATUS  # sets status: x, ~, !, ?, /
fc_note     FILE ITEM_NUM TEXT    # appends ↳ Note: line below item
fc_all_done FILE                  # returns 0 if no [ ] or [~] items remain
fc_prepend  CHAIN_FILE STATE_FILE # prepend chain file to top of state file
```
