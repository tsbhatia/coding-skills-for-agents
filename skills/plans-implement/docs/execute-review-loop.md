# Implement-Review-Remediate Modes

Read `docs/execute-one-task.md` first.
This document adds EPIC-scoped orchestration rules on top of that executor.

Its job is to let the main orchestrator hand one entire active EPIC to one EPIC worker subagent.
The EPIC worker then reuses its context across the EPIC and runs the one-task executor internally for each task in that EPIC.
In this mode, the main agent is an orchestrator, not the primary implementer or reviewer.

## Inputs

- Feature slug
- Absolute path to:
  - `docs/features/<slug>/impl/FOCUS_CHAIN.md`
  - `docs/features/<slug>/impl/EPICS.md`
  - `docs/features/<slug>/impl/IMPL_PLANS.md` or the relevant `EPIC-NN-*.md`
- `LOOP MODE: continuous|one-loop`
  - `continuous` = hand off the current active EPIC and keep going until that EPIC reaches a terminal state
  - `one-loop` = hand off the current active EPIC context, but stop after the current active task reaches a terminal state

Default `LOOP MODE` is `continuous`.
This is the default operating mode for `plans-implement` unless the user explicitly asks for a bounded run.

Only top-level numbered task items are executable. Indented `↳ Note:` lines in
`FOCUS_CHAIN.md`, including commit checkpoint notes, annotate the preceding task and must
be ignored during task selection and progression. Synthetic prerequisite tasks inserted
by the executor use the blocked task ID plus `-P<n>` and are treated as normal executable
items for ordering and completion.

## Purpose

Run this document in one of two modes:

1. `one-loop` for a bounded pass on the current active task, using full EPIC context
2. `continuous` for sustained delivery through the current EPIC, then the next EPIC in chain order

## Delegation Model

1. The main orchestrator identifies the active EPIC from the current `[~]` task or the first `[ ]` task in `FOCUS_CHAIN.md`.
2. The main orchestrator spawns one EPIC worker subagent for that EPIC and passes the entire EPIC contract:
   - the relevant `EPIC-NN-*.md` file or `IMPL_PLANS.md` section source
   - the matching `FOCUS_CHAIN.md` tasks for that EPIC
   - the current loop mode and stop bound
3. The EPIC worker owns task selection, `FOCUS_CHAIN.md` updates for that EPIC, implementation, review/remediation, verification, blocker recovery, and commits within that EPIC.
4. The EPIC worker may launch short-lived child subagents only when they add clear value:
   - blocker-investigation subagents
   - specialized Java review subagents using `code-review-java`
   - narrowly scoped specialist helpers
5. The main orchestrator owns cross-EPIC sequencing, stop-condition decisions, and the user-facing summary after the EPIC worker returns.

## Core Loop

Repeat until there are no `[ ]` or `[~]` items left in `FOCUS_CHAIN.md`, or until a task
reaches `[?]`.

### 0. Front-load environment and permission checks

Before starting the first EPIC worker in a loop run:

1. Check `java -version` and `JAVA_HOME`.
2. If the JDK version required by the current project is already present in the current shell, use that toolchain. Do not hardcode a separate home-directory JDK path.
3. Choose a writable local Maven repository such as `/tmp/<feature-slug>-m2` and reuse it for the whole run.
4. Identify recurring command families likely to need approval and front-load those checks immediately, even with a lightweight probe command, so the loop does not stop mid-task.
5. Do not front-load approval requests for normal in-repo `git add` or `git commit` unless local evidence shows they actually require escalation.

### 1. Resolve and hand off the active EPIC

1. Read `FOCUS_CHAIN.md`.
2. Find the current active task:
   - resume a `[~]` task first
   - otherwise take the first `[ ]` task in file order
3. Derive the active EPIC from that task ID.
4. Spawn one EPIC worker subagent for that EPIC.
5. Pass the EPIC worker the entire EPIC contract and require it to stay inside that EPIC.

EPIC handoff rules:

- In `continuous` mode, the EPIC worker should keep running until the EPIC has no remaining `[ ]` or `[~]` tasks, or until one of its tasks reaches `[?]`.
- In `one-loop` mode, the EPIC worker should still load the full EPIC context, but stop after the originally active task reaches `[x]` or `[?]`.
- If the EPIC worker inserts and completes a synthetic prerequisite task in `one-loop` mode, that does not consume the bound by itself; the worker should continue until the originally active blocked task reaches `[x]` or `[?]`.

If the EPIC worker returns with a task at `[?]`, stop.
If the EPIC worker completes the active EPIC and `LOOP MODE: continuous`, start the next EPIC in chain order.
If `LOOP MODE: one-loop`, stop after the bound is reached.

### 2. EPIC worker execution contract

Within its assigned EPIC, the EPIC worker must:

1. Run the one-task executor sequentially for one task at a time.
2. Reuse its EPIC context across tasks instead of spawning a fresh implementation worker per task by default.
3. Update `FOCUS_CHAIN.md` directly for tasks in that EPIC.
4. Preserve task boundaries even with full EPIC context; do not pull forward later tasks.
5. Create non-interactive commits inside the EPIC when a task passes clean review or when remediation changes code.

### 3. Review and remediation rules inside the EPIC worker

After each successful implementation pass, the EPIC worker must review the task-scoped diff before finalizing the task.

Review path rules:

- If the task changed Java source or Java tests, delegate review to a dedicated Java review subagent using `code-review-java`.
- Otherwise, review inline inside the EPIC worker unless a separate review specialist is clearly justified.
- Keep every review scoped to the current task only.

If review passes without material findings:

1. Confirm the implementation-pass build evidence is present before moving on to contract verification.
2. Create a non-interactive git commit for the reviewed state before moving on to contract verification.
3. Keep the commit scoped to the current task only.

If review finds material issues:

1. Remediate inside the EPIC worker by re-running the one-task executor for the same active task.
2. Fix only the review findings and task-completion gaps.
3. Create a non-interactive git commit for the remediation changes.
4. Re-run review once.
5. If material review findings remain after that second review pass, run the blocker recovery protocol.

### 4. Verification rules inside the EPIC worker

After review passes, the EPIC worker must verify the task against the plan file's:

- `Acceptance Criteria`
- `Validation Steps`

Verification rules:

1. Re-run or confirm the task validation commands.
2. Re-run or confirm the explicit project build or compile step for the smallest practical scope that still covers the changed code.
3. If Maven is required, use `mvn-build-help`.
4. Check for plan-vs-code mismatches, not just build success.

If verification finds a clear implementation gap:

1. Re-run the one-task executor for the same active task.
2. Fix only the verified gap for that task.
3. Create a non-interactive git commit for the remediation changes.
4. Re-run review once.
5. Re-run verification once.
6. If the task still fails verification after that remediation cycle, run the blocker recovery protocol.

## Blocker Recovery Protocol

Use this protocol whenever implementation, remediation, review follow-up, or verification hits a blocker that is not resolved by the normal pass.

1. Define a blocker fingerprint from the active task ID plus the materially same failing command, dependency, unresolved review finding cluster, or root-cause summary.
2. Count prior attempts for that fingerprint from the active task's `↳ Note:` lines. The budget is 3 attempts per blocker fingerprint.
3. Launch a dedicated investigation subagent that is separate from the EPIC worker.
4. Give the investigation subagent only the blocker evidence, the active task contract, and the files needed to diagnose the problem.
5. Require the investigation subagent to return:
   - the likely root cause
   - the smallest safe unblock path
   - whether the next action should stay inside the current task or become a synthetic prerequisite task inserted immediately before the blocked task
6. Keep `FOCUS_CHAIN.md` state changes in the EPIC worker. The investigation subagent must not edit the chain.
7. Record each attempt in `FOCUS_CHAIN.md` with a `↳ Note:` that includes `Blocker attempt n/3`, the blocker fingerprint, what was investigated, and the chosen next action.
8. If the unblock path is a narrow prerequisite, insert the synthetic prerequisite task immediately before the blocked task, add `↳ Note:` lines to both tasks explaining the dependency, return the blocked task to `[ ]`, and continue inside the same EPIC worker.
9. If the unblock path stays inside the current task, keep the active task `[~]`, apply the focused fix, then resume review or verification as appropriate.
10. After a successful unblock action, continue the EPIC handoff automatically from the updated `FOCUS_CHAIN.md` state instead of stopping for user input.
11. Only after 3 unsuccessful attempts for the same blocker may the EPIC worker mark the active task `[?]`, add a `↳ Note:` summarizing the investigations and failed fixes, and return control to the main orchestrator for user attention.

## Stop Conditions

Stop when any of the following is true:

- the active task reaches `[?]`
- `LOOP MODE: one-loop` and the originally active task for that handoff reaches `[x]`
- the user asked for a bounded run and that bound is reached
- `FOCUS_CHAIN.md` has no remaining `[ ]` or `[~]` items

## Required Result Report Per EPIC Handoff

After each EPIC worker run, report:

- EPIC ID and title
- tasks completed, remediated, or blocked in that EPIC handoff
- changed files
- review path(s) used
- validation commands run
- build command(s) run
- commit(s) created during that EPIC handoff
- any blocker-recovery attempts used and any synthetic prerequisite tasks inserted
- whether the EPIC is now complete, still in progress, or blocked
- the next pending task or next pending EPIC, if any
