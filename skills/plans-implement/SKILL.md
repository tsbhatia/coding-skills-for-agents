---
name: plans-implement
description: >
  Execute dependency-ordered EPIC tasks from feature-implement delivery artifacts,
  defaulting to a continuous orchestrated implement-review-remediate loop, with
  optional one-task and one-loop modes.
---

# plans-implement

This skill executes implementation artifacts produced by `feature-implement`.
It is an execution skill, not a planning skill.

## Use This Skill When

- The user wants to implement the next task from `docs/features/<slug>/impl/FOCUS_CHAIN.md`
- The user wants one implement-review-remediate cycle for the current task and then stop
- The user wants to continue delivery from existing `EPICS.md` plus per-epic implementation plans
- The user wants a loop that implements, reviews, remediates gaps, and keeps moving through the feature

## Required Inputs

- `docs/features/<slug>/impl/FOCUS_CHAIN.md`
- `docs/features/<slug>/impl/EPICS.md`
- Stage 2 implementation plans:
  - `docs/features/<slug>/impl/IMPL_PLANS.md`, or
  - `docs/features/<slug>/impl/EPIC-NN-*.md`

If `FOCUS_CHAIN.md` is missing, stop and tell the user to run `feature-implement` Stage 3 first.
Do not generate planning artifacts here.

## Load Only What You Need

- For one task and exit: read `docs/execute-one-task.md`
- For one loop and stop: read `docs/execute-one-task.md` first, then `docs/execute-review-loop.md`
- For a continuing implement-review-remediate loop: read `docs/execute-one-task.md` first, then `docs/execute-review-loop.md`
- If the user does not specify a mode, treat the request as the continuing implement-review-remediate loop

## Global Rules

1. Treat `FOCUS_CHAIN.md` as the execution source of truth.
2. Respect chain resumability:
   - Resume any `[~]` item before starting a new `[ ]` item.
   - If there is no `[~]` item, take the first `[ ]` item in file order.
3. Never skip dependency order or jump to a later epic/task because it looks easier.
4. Work on exactly one task at a time, even in loop mode.
5. Update `FOCUS_CHAIN.md`, not `EPICS.md` or the implementation-plan documents, unless the user explicitly asks to edit planning artifacts.
6. Treat only top-level numbered task items as executable work. Indented `↳ Note:` lines, including commit checkpoint notes, are metadata and must never be selected as active tasks.
7. Use `code-tdd-impl` only when the user explicitly wants TDD or the task is a behavior-heavy code change with a clear test-first seam.
8. For pure scaffolding, build wiring, config, docs, generated structure, or straightforward direct edits, implement directly.
9. Use `code-review-java` only when the review scope contains Java source or Java tests.
10. Use `mvn-build-help` for any Maven build, test, or verification command. Never invoke `mvn` directly.
11. In implement-review-remediate loop mode, create a non-interactive git commit at the end of a clean review pass and after each remediation/re-implementation pass that changes code.
12. Before marking a task `[?]`, check whether the blocker is a small, local, clearly inferable prerequisite or missed implementation step that can be expressed as a new execution task without changing product intent.
13. If that blocker is safely auto-resolvable:
    - insert a synthetic prerequisite task immediately before the blocked task in `FOCUS_CHAIN.md`
    - return the blocked task from `[~]` to `[ ]`
    - add `↳ Note:` lines to both tasks explaining the dependency and why it was inserted
    - execute only the synthetic prerequisite task next
14. Only auto-create prerequisite tasks when the gap is narrow and execution-local, such as missing wiring, omitted config, compile/build prerequisites, or a small plan ordering error. If the gap needs a new product decision, spans multiple future tasks, or would materially expand scope, mark `[?]` instead.
15. Every implementation or remediation pass must end with an explicit project build or compile step for the smallest practical project scope that still covers the changed code. Address build errors attributable to the active task before handing work to review or finalizing the task.
16. Do not treat the first persistent implementation, validation, review-remediation, or verification failure as a user-visible blocker. Run a blocker-recovery loop first.
17. Each blocker-recovery loop gets up to 3 attempts for the same blocker fingerprint on the same task. A blocker fingerprint is the active task ID plus the materially same failing command, dependency, or root-cause summary.
18. Each blocker-recovery attempt must:
    - launch a dedicated investigation subagent scoped only to the blocker
    - have that subagent gather evidence, identify the likely root cause, and propose the smallest safe unblock path
    - keep `FOCUS_CHAIN.md` updates in the active EPIC worker, not the investigation subagent
    - record the attempt count, blocker fingerprint, and chosen next action in `↳ Note:` lines
19. If the investigation finds a narrow, execution-local unblock step, update `FOCUS_CHAIN.md` immediately and continue automatically:
    - insert a synthetic prerequisite task immediately before the blocked task when the unblocker should happen first
    - otherwise keep the active task `[~]` and run a focused fix pass inside the current task
20. After a blocker-recovery attempt yields a safe next action, the active EPIC worker must continue from the updated chain state instead of stopping to ask the user.
21. Only after 3 unsuccessful blocker-recovery attempts for the same blocker may the owning execution agent mark the chain item `[?]`, write a `↳ Note:` summarizing what was investigated and tried, and stop for user attention.
22. In implement-review-remediate loop mode, the main agent is an orchestrator:
    - determine the active epic from the current `[~]` task or first pending task in `FOCUS_CHAIN.md`
    - delegate the entire active epic to one EPIC worker subagent
    - have that EPIC worker own task selection, `FOCUS_CHAIN.md` state updates for that epic, implementation, task-scoped review/remediation, validation, and commits inside that epic
    - allow the EPIC worker to launch short-lived blocker-investigation or specialized review subagents when needed
    - keep epic-to-epic sequencing, global stop conditions, and user-facing rollup reporting in the main agent
23. Do not use parallel task execution in loop mode unless the user explicitly asks for it. Sequential delegation is still the default.
24. At loop start, front-load recurring environment and permission checks:
    - inspect `java -version` and `JAVA_HOME`
    - determine whether the JDK version required by the current project is already available without extra setup
    - choose a writable local Maven repo such as `/tmp/<slug>-m2`
    - proactively invoke any recurring escalated command family you truly expect to reuse, so the loop is less likely to stop mid-task for approvals
25. Do not request escalation for normal `git add` or `git commit` in the repo worktree unless the environment demonstrably requires it.
26. Do not hardcode home-directory JDK paths when the repo shell already exposes the JDK version required by the project. Prefer the current shell environment and only escalate if local inspection proves it is necessary.

## Artifact Mapping Rules

- `FOCUS_CHAIN.md` chooses the active task.
- Executable chain items use the format `- [STATUS] N. EPIC-NN TASK-NN.M.K[-P<n>] [SIZE | Nf | ~LOC] <Task name>`.
- A `-P<n>` suffix marks a synthetic prerequisite task inserted by execution to unblock a small plan or ordering gap.
- A synthetic prerequisite task uses the blocked base task's Stage 2 plan section as its contract, narrowed by its own `↳ Note:`.
- Indented `↳ Note:` lines annotate the preceding task and may contain commit checkpoint guidance; they are never separate tasks.
- `EPICS.md` provides track order, task title, and dependency context.
- The Stage 2 plan file provides the execution contract:
  - `### Current State`
  - `### Desired State`
  - `### Gap Analysis`
  - `### Implementation Research`
  - `### Files to Create or Modify`
  - `### Acceptance Criteria`
  - `### Validation Steps`

Prefer a per-epic file `EPIC-NN-*.md` when it exists for the active task's epic.
Fall back to `IMPL_PLANS.md` only when per-epic files are absent.

## Default Behavior

If the user does not specify a mode, use the continuing implement-review-remediate loop in `docs/execute-review-loop.md`.
Use the one-task executor only when the user explicitly asks for a single task or otherwise clearly requests a bounded run.
