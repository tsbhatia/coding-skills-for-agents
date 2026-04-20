# One-Task Executor

This document is the execution primitive for `plans-implement`.
It implements exactly one `FOCUS_CHAIN.md` task item, validates it, updates chain state, and exits.

The looping workflow must use this document as its executor instead of inventing a separate implementation path.
When called from the looping workflow, this executor normally runs inside the current EPIC worker subagent rather than in the orchestrating main agent.
This executor may replace the originally selected task with one synthetic prerequisite task when a small, clearly inferable blocker must be resolved first.

## Inputs

- Feature slug
- Absolute path to:
  - `docs/features/<slug>/impl/FOCUS_CHAIN.md`
  - `docs/features/<slug>/impl/EPICS.md`
  - `docs/features/<slug>/impl/IMPL_PLANS.md` or the relevant `EPIC-NN-*.md`
- `FINALIZE TASK STATUS: yes|no`
  - `yes` = mark the task `[x]` after successful implementation and validation
  - `no` = leave the task `[~]` after successful implementation and validation so a caller can review and verify it first

Default `FINALIZE TASK STATUS` is `yes`.

Only top-level numbered task items are executable. Indented `↳ Note:` lines in
`FOCUS_CHAIN.md`, including commit checkpoint notes, annotate the preceding task and must
be ignored during task selection. Synthetic prerequisite tasks use the blocked task ID with
the suffix `-P1`, `-P2`, and so on, for example `TASK-02.3.1-P1`.

## Workflow

### 1. Resolve the active task

1. Read `FOCUS_CHAIN.md`.
2. Consider only top-level task items in the format `- [STATUS] N. EPIC-NN TASK-NN.M.K[-P<n>] ...`.
3. If any task is `[~]`, resume that task.
4. Otherwise select the first `[ ]` task in file order.
5. If no `[~]` or `[ ]` tasks remain, report completion and exit.
6. Mark the selected task `[~]` before making changes.

### 2. Resolve the authoritative task plan

1. Parse the active chain item to identify the epic number and task ID.
2. If the active task ID has a synthetic prerequisite suffix such as `-P1`, strip that suffix to get the base task ID.
3. Prefer `docs/features/<slug>/impl/EPIC-NN-*.md` for that epic.
4. If no per-epic file exists, use `IMPL_PLANS.md`.
5. Read only the matching `## Task NN.M.K:` section for the base task ID plus the nearby task header metadata.
6. If the active task is synthetic, treat that base-task plan section plus the synthetic task's `↳ Note:` as the narrow execution contract. Do not expand beyond the prerequisite needed to unblock the base task.

The task plan's `Acceptance Criteria` and `Validation Steps` are the contract for completion.

### 3. Check existing progress first

Before writing code, inspect the files named in the plan and determine whether the task is:

- already complete
- partially complete
- not started

If the task already satisfies its acceptance criteria and validation steps, do not reimplement it.

### 4. Auto-resolve a small blocking issue when safe

If implementation or validation reveals that the active task is blocked by a small missed
prerequisite that the agent can define confidently from local code context, do not stop
immediately.

Allowed auto-resolve cases:

- missing wiring, registration, or config needed for the active task to work
- omitted file creation or build setup that is clearly implied by the plan
- a simple compile/build prerequisite exposed by the changed code
- a small ordering error in the implementation plan

Do not auto-resolve when the blocker:

- needs a new product or API decision
- would pull in a broad refactor or later-task scope
- is ambiguous from the code and plan
- would require more than one new synthetic prerequisite chain to explain safely

Safe auto-resolve workflow:

1. Insert a new top-level task immediately before the blocked task in `FOCUS_CHAIN.md`.
2. Reuse the blocked task's epic and task ID, adding the next available `-P<n>` suffix.
3. Give the synthetic task a narrow title that describes only the prerequisite work.
4. Add a `↳ Note:` on the synthetic task explaining which blocked task it unblocks and what specific prerequisite outcome is expected.
5. Change the blocked task from `[~]` back to `[ ]`.
6. Add or update a `↳ Note:` on the blocked task explaining why the prerequisite was inserted.
7. Switch execution to the new synthetic prerequisite task for this run.

This still counts as executing exactly one task. The blocked task resumes only after the
synthetic prerequisite reaches a terminal state.

### 5. Implement exactly one task

Scope is limited to the active task only.
Do not pull forward work from later tasks, even if the code is nearby.

Implementation rules:

1. Use `code-tdd-impl` only when the user asked for TDD or the task is a behavior-heavy code change with a clear public test seam.
2. For config, build, pom, XML, YAML, docs, scaffolding, wiring, or direct structure tasks, implement directly.
3. Follow the plan file's `Files to Create or Modify` table unless you discover a necessary correction from real code context.
4. If you need extra files beyond the plan, keep the change minimal and explain why in your final note.
5. If this executor is being used from implement-review-remediate loop mode, the active EPIC worker should normally implement the task inline to preserve EPIC context.
6. Only delegate a nested implementation helper when a narrowly scoped specialist is clearly beneficial. Keep that helper owned by the active task only and do not let it update `FOCUS_CHAIN.md`.
7. Before deciding that a blocker needs user attention, use a dedicated investigation subagent to diagnose it and recommend either a direct task-scoped fix or a synthetic prerequisite.

### 6. Validate the task

1. Run the task's `Validation Steps`.
2. Run an explicit project build or compile command for the smallest practical scope that still covers the changed code, even if the plan did not list a build step.
3. Verify the `Acceptance Criteria` against the resulting code and test/build output.
4. If any validation or build step uses Maven, use `mvn-build-help`. Never invoke `mvn` directly.
5. If validation or build fails with errors attributable to the active task, fix the task and re-run validation once.
6. If the failure is really a small missed prerequisite, use the auto-resolve workflow above instead of marking the task blocked immediately.
7. If implementation or validation still hits a blocker, run the blocker recovery protocol before marking the task `[?]`.

## Blocker Recovery Protocol

Use this protocol for any blocker that prevents implementation or validation from completing cleanly.

1. Define a blocker fingerprint from the active task ID plus the failing command, dependency, or concise root-cause summary.
2. Count prior recovery attempts for that same fingerprint from the active task's `↳ Note:` lines. The total budget is 3 attempts.
3. Launch an investigation subagent scoped to the blocker evidence, the active task contract, and only the files relevant to the failure.
4. Require the investigation subagent to return:
   - the likely root cause
   - the smallest safe unblock action
   - whether the unblock action belongs inside the current task or as a new synthetic prerequisite immediately before it
5. Keep `FOCUS_CHAIN.md` edits in the active EPIC worker. The investigation subagent must not edit planning artifacts or chain state.
6. Record each attempt as a `↳ Note:` that includes `Blocker attempt n/3`, the blocker fingerprint, the evidence examined, and the chosen next action.
7. If the unblock action belongs inside the current task, keep the active task `[~]`, apply the focused fix, and re-run the blocked validation or implementation step.
8. If the unblock action is a narrow prerequisite, insert a synthetic prerequisite task immediately before the blocked task, add `↳ Note:` lines to both tasks explaining the dependency, return the blocked task to `[ ]`, mark the new prerequisite `[~]`, and execute that prerequisite as this run's single task.
9. Only after 3 unsuccessful attempts for the same blocker may the owning execution agent mark the task `[?]`, write a `↳ Note:` summarizing the investigations and failed fixes, and stop for user attention.

### 7. Update chain state

On success:

- Write a concise `↳ Note:` that states what changed and how it was validated.
- If `FINALIZE TASK STATUS: yes`, mark the item `[x]`.
- If `FINALIZE TASK STATUS: no`, leave the item `[~]` and say it is ready for review and verification.

On failure:

- Mark the item `[?]` only after the blocker recovery protocol exhausts its 3-attempt budget for the same blocker.
- Write a `↳ Note:` with the blocker fingerprint, what was investigated, what was tried, and what remains unresolved.
- Stop immediately.

## Required Result Report

Return all of the following:

- Active task ID and title
- Epic file used as the execution contract
- Files changed
- Validation commands run
- Build command run
- Any blocker-recovery attempts used and whether a synthetic prerequisite was inserted
- Whether the task is now `[x]`, `[~]`, or `[?]`
- The next expected action

## Hard Boundaries

- Do not start a second task in the same run.
- Do not edit planning artifacts just to reflect progress; only `FOCUS_CHAIN.md` progress state changes here.
- Do not treat a task as complete because the code looks close. Use the plan contract.
- In loop mode, this executor should normally run inside the active EPIC worker, not in the main orchestrator.
