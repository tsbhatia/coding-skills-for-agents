---
name: plans-task-gap-plan-create
description: >
  Turn a user’s requested behavior change against existing code into dependency-ordered
  planning artifacts directly executable by `plans-implement`: `EPICS.md`,
  `IMPL_PLANS.md` (or `EPIC-NN-*.md`), and `FOCUS_CHAIN.md`.
---

# plans-task-gap-plan-create

Convert a user's requested software change into execution-ready implementation planning
artifacts without requiring `feature-create` first.

This skill is a planning skill. It produces the exact artifact family that
`plans-implement` expects to consume.

It is optimized for smaller, codebase-grounded changes where the planner should compare:

- the user's desired outcome
- the current code behavior and structure
- any existing in-progress local edits or partial implementation

This is not the right tool for inventing a large feature from scratch.

## Positioning

Use this skill as the bridge between an implementation request and execution, especially when
the repo already contains relevant code, an in-flight branch, or partial changes that must be
incorporated into the plan.

Compared with `feature-create`:

- `feature-create` is for broader feature design, research, proposal, and technical design
- `plans-task-gap-plan-create` is for smaller planned changes where the key problem is
  "what behavior exists now, what behavior is wanted, and what code changes close that gap?"
- `feature-create` starts from an idea
- `plans-task-gap-plan-create` starts from existing code behavior plus requested delta

## Use This Skill When

- The user has a problem statement, goal, or rough requirements and wants execution-ready plans
- The user wants a focus chain that `plans-implement` can run
- The user wants `EPICS.md`, implementation plans, and `FOCUS_CHAIN.md` directly from intake
- The user does not already have `feature-create` outputs, or wants to skip that workflow
- The request is a small or medium scoped code change, enhancement, fix, or incremental feature
- The work is mainly about changing existing behavior, not designing a new system from scratch
- There may already be local edits or partial work that should shape the plan

## Do Not Use This Skill When

- The user only wants lightweight brainstorming or a generic checklist
- The work is primarily non-software and would not benefit from `plans-implement`
- The user explicitly wants the legacy `docs/plans/01-*.md` output format
- The request is a large net-new feature that needs PRD-level discovery, proposal, or technical design
- The planner would be forced to invent architecture without grounding in the existing codebase

## Primary Inputs

Treat these as the canonical planning inputs, in descending priority:

1. The user's requested change and success criteria
2. The current code behavior and structure
3. The code paths, tests, configs, or docs that explain current behavior
4. The existing diff or dirty worktree state, if present
5. Existing planning or implementation artifacts, if present
6. Supplemental docs the user provides

When this skill says "gap" or "diff," it primarily means the behavioral and structural delta
between the current implementation and the requested outcome. A git diff is useful evidence
when present, but it is not the main concept.

The planning objective is not just decomposition. It is gap analysis:

- what behavior and structure already exist
- what has already been started
- what is still missing to achieve the requested behavior
- what order closes the remaining gap with the least rework

## Default Output Contract

Write artifacts under:

`docs/features/<slug>/impl/`

Required outputs:

- `EPICS.md`
- `IMPL_PLANS.md`, or `EPIC-NN-<name>.md` when the split rule applies
- `FOCUS_CHAIN.md`

Do not default to `docs/plans/*.md`. Only emit the legacy numbered-plan format when the user
explicitly asks for it.

## Compatibility Goal

The output of this skill must be immediately consumable by `plans-implement`. That means:

- `FOCUS_CHAIN.md` is the execution source of truth
- `EPICS.md` provides epic/feature/task structure, sizes, and dependency context
- Stage 2 plan docs provide the execution contract for each task
- Every executable task in `FOCUS_CHAIN.md` maps back to exactly one task in `EPICS.md`
- `FOCUS_CHAIN.md` uses top-level numbered Focus Chain task items, not an embedded prose
  "focus chain" section inside some other document

## Load Only What You Need

Load these on demand:

- `skills/feature-implement/docs/epic-breakdown.md` when drafting `EPICS.md`
- `skills/feature-implement/docs/impl-planning.md` when drafting Stage 2 implementation plans
- `skills/feature-implement/docs/chain-generation.md` when drafting `FOCUS_CHAIN.md`
- `skills/focus-chain/SKILL.md` if you need the resumability protocol or status semantics
- `skills/plans-implement/SKILL.md` if you need to confirm the execution-time contract

Do not bulk-load all guides at startup.

## Workflow

### Step 1: Intake Summary

Restate the request briefly as:

- Objective
- Current behavior and code state
- Observed implementation state, if already partially in progress
- Target users or systems affected
- Constraints, risks, and deadlines mentioned
- Definition of done, if known

### Step 2: Clarify Only When It Changes the Plan Shape

Ask targeted questions only when missing information would materially change:

- epic boundaries
- dependency order
- repo/module split
- acceptance criteria
- rollout or compliance work

Ask at most 3 to 7 questions in one round. If the user cannot answer, proceed with explicit
assumptions and keep them in the generated docs.

### Step 3: Inspect Current Behavior Before Planning

Before writing files, inspect the local repo, existing code paths, and current work. Prefer direct evidence over
assumption.

At minimum, check:

- the code paths, modules, or classes that currently drive the behavior being changed
- the tests, fixtures, or validation commands that define existing behavior
- related configs, schemas, or integration points that constrain the change
- current branch context if available
- `git status --short` when git is available
- `git diff --stat` and the specific changed files when a git diff exists
- the nearest existing implementation patterns related to the request

The goal of this step is to establish:

- how the system behaves now
- where that behavior is implemented
- what specifically must change to satisfy the request

If the working tree already contains relevant edits:

- treat them as part of current state, not noise
- determine whether they partially satisfy the request, conflict with it, or change task order
- plan around finishing, repairing, or integrating them rather than pretending they do not exist

If there is no meaningful codebase context or no repo to inspect, say so and produce a lighter,
assumption-heavy plan rather than overstating certainty.

### Step 4: Derive the Planning Envelope

Before writing files:

- Derive `<slug>` from the feature title or user wording:
  lowercase, hyphen-separated, punctuation removed, max 40 chars
- Determine whether the work is single-repo or multi-repo
- Decide whether the request is software-delivery work suitable for `plans-implement`
- If existing target artifacts already exist, treat the run as seed mode:
  read them fully and enhance them; do not replace them with thinner output

### Step 5: Produce `EPICS.md`

Create an epic/task model that is executable rather than aspirational.

Planning rules:

- Default to 1 epic for a normal small change
- Use 2 epics only when there is a real subsystem or repo boundary
- Use 3 or more epics rarely, and justify the split explicitly
- Split epics by repo boundary, major subsystem, or independently testable/deployable unit
- Break each epic into concrete features and tasks that reflect how behavior will change
- Prefer short, completion-oriented task lists over heavy decomposition
- Preserve already-completed or partially-completed work in the plan narrative instead of
  re-planning it from scratch
- Assign dependency order explicitly
- Assign T-shirt size, approximate file count, and approximate LOC for every task
- Default to a single track unless real parallel work exists

Required `EPICS.md` markers:

- `## Epic Overview` table with Track column populated
- `## Epic NN:` sections
- `### Feature NN.M:` sections
- `#### Task NN.M.K:` sections
- Every task has size, complexity rationale, dependency, and description

### Step 6: Produce Stage 2 Implementation Plans

Output format:

- Use `IMPL_PLANS.md` when there are 4 or fewer epics and the work is single-repo
- Use separate `EPIC-NN-<name>.md` files when there are more than 4 epics or the work spans
  multiple repos

Planning rules:

- Ground plans in real code and docs when a repo is available
- Ground plans in the current behavior first
- Use the actual git diff as supporting evidence when one exists
- Read the codebase to find existing patterns, wiring points, tests, and conventions
- Cite real file paths and line references whenever you can support them
- Explicitly capture what current code already does, what the request changes, and what remains
- Distinguish between:
  - already done
  - partially implemented
  - not started
- If a needed detail cannot be verified, mark it as an assumption or open question instead
  of inventing certainty
- Every task from `EPICS.md` must get a full Stage 2 plan section

Every task plan must include these 7 sections in this order:

- `### Current State`
- `### Desired State`
- `### Gap Analysis`
- `### Implementation Research`
- `### Files to Create or Modify`
- `### Acceptance Criteria`
- `### Validation Steps`

The most important comparison is:

- current behavior
- desired behavior
- implementation gap

When a git diff or local edits already exist, reflect that evidence primarily in:

- `### Current State`
- `### Gap Analysis`
- `### Files to Create or Modify`

Do not create fake "greenfield" plans for behavior that is already partially implemented.

### Step 7: Produce `FOCUS_CHAIN.md`

`FOCUS_CHAIN.md` is not a prose summary. It is the execution queue for `plans-implement`.

Rules:

- Include `## FOCUS CHAIN` at the top
- Organize work into `### Track` sections
- Default to one track for small changes
- Add more tracks only when the dependency graph truly supports parallel execution
- Every executable task is a top-level item in this exact shape:
  `- [ ] N. EPIC-NN TASK-NN.M.K [SIZE | Nf | ~LOC] <Task name>`
- Use `↳ Note:` lines only for annotations such as commit checkpoints
- Never emit commit checkpoints as standalone tasks
- Every task from `EPICS.md` appears exactly once
- Add `depends:` references only to real task IDs
- Add `[✦ parallel-safe]` tags where a task can be worked concurrently within its track
- Add the footer reference line pointing to `EPICS.md` and the actual Stage 2 plan artifact(s)

If the user does not provide a different strategy, include default commit checkpoint guidance:

- checkpoint around cohesive slices of roughly 700 to 900 LOC
- checkpoint when a self-contained feature block larger than roughly 350 LOC completes
- checkpoint at the end of every epic

These are emitted as `↳ Note:` annotations beneath the relevant task items.

## Output Templates

Use the `feature-implement` guide docs as the authoritative format references:

- `skills/feature-implement/docs/epic-breakdown.md`
- `skills/feature-implement/docs/impl-planning.md`
- `skills/feature-implement/docs/chain-generation.md`

When writing files, follow those templates closely enough that `plans-implement` can consume
the results without adaptation.

Use those templates as compatibility targets, not as permission to over-expand the plan.
Keep this skill biased toward small, codebase-grounded delivery work.

## Validation Before Finishing

Validate all three artifact families inline before reporting success.

### `EPICS.md`

- `## Epic Overview` table exists
- Track assignments are explicit
- Every epic, feature, and task is numbered
- Every task has size, dependency, and description
- Cross-epic dependencies are explicit rather than vague
- Epic count is proportional to the request size; small changes should not be inflated into a faux multi-epic program

### Stage 2 plan docs

- Every task from `EPICS.md` has a plan section
- Every task section has all 7 required subsections
- `### Acceptance Criteria` uses concrete, verifiable checklist items
- `### Validation Steps` contains a real command or explicit verification procedure
- File paths are grounded in repo reality when a repo is available
- `### Desired State` and `### Gap Analysis` make the behavior delta explicit
- Existing local edits or git diff state are accounted for in Current State or Gap Analysis when present
- No task assumes greenfield implementation when the repository already contains relevant behavior or partial work

### `FOCUS_CHAIN.md`

- `## FOCUS CHAIN` header exists
- `### Track` headings exist
- Every executable task item matches the required Focus Chain format
- Every task from `EPICS.md` appears exactly once
- `[✦ parallel-safe]` tags are present where applicable
- Commit checkpoints appear only as indented `↳ Note:` annotations
- Footer reference line points to `EPICS.md` and the actual Stage 2 plan file(s)
- Parallel tracks are justified by real independence, not added for ceremony

## Final Rule

This skill now targets `plans-implement` compatibility by default.

If the user asks for "a focus chain," produce `docs/features/<slug>/impl/FOCUS_CHAIN.md`
in the execution format above, not a generic section embedded inside another planning doc.

If the user asks for a small change plan and the repo has existing edits, the plan must be
anchored to those edits. The core question is: "what does the code do now, what does the user
want it to do instead, and what sequence of changes closes that gap?"
