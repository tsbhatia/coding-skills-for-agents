---
name: code-simplify
description: >
  Analyze and simplify existing code that works but reads like a rough AI first
  pass: over-abstracted, repetitive, weakly named, too indirect, too verbose,
  overengineered, full of ceremony, or structurally awkward for humans to
  maintain. Use when the user asks to simplify code, reduce AI slop, make code
  more understandable, clean up first-pass AI output, remove indirection,
  remove ceremony, collapse abstraction, make code less clever, make it
  readable for humans, improve naming, collapse needless helpers or wrappers,
  inline or extract logic, rename or move classes, or refactor toward clearer
  human-owned structure while preserving behavior. Supports review-only and
  apply modes. Do not use for feature work, bug fixes, or broad style-only
  rewrites.
---

# Code Simplify

## Goal

Make functioning code easier for humans to read, trust, and modify.

This skill owns behavior-preserving simplification of AI-generated or otherwise
overcomplicated code. It may recommend or apply deletions, inlining,
extractions, renames, file moves, class moves, and responsibility reshaping
when those changes materially improve readability and local ownership.

It is valid to recommend no change. Do not force simplification when the code is
already clear enough or the only gains are stylistic.

This skill does **not** own:

- feature work
- bug fixing
- speculative redesign
- broad formatting-only rewrites
- package or module refactors whose primary problem is architecture, not human
  readability

Use `code-refactor-module` instead when the main problem is package layout,
module boundaries, or dependency structure rather than first-pass code quality.

## Single-Operation Rule

When using this skill, do exactly one operation per run:

- `review only`
- `simplify and refactor`

Do not mix a discovery-only report and code edits in the same run unless the
user explicitly asks for a second run after reviewing the report.

## Core Policy

1. Preserve behavior unless the user explicitly asks for a behavior change.
2. Prefer deletion over added abstraction.
3. Prefer direct code over clever code.
4. Prefer repo-local patterns over textbook patterns.
5. Prefer domain names over generic names.
6. Prefer one obvious path over flags, wrappers, and option-heavy helpers.
7. Prefer a small coherent batch over a sweeping cleanup pass.
8. Prefer comments only for real constraints, invariants, or non-obvious tradeoffs.
9. Stop when simplification would require guessing at hidden intent.
10. Recommend no change when simplification would be mostly cosmetic.

## What Is In This Skill

- `references/anti-slop-principles.md`
  - prompt and review principles for reducing AI slop before and during edits
- `references/simplification-heuristics.md`
  - the main smell catalog for first-pass AI code and how to simplify it
- `references/naming-and-placement.md`
  - when to rename, move, inline, split, or regroup code for clearer ownership
- `references/refactor-boundaries.md`
  - where to stop, what to keep duplicated, and what not to abstract
- `references/behavior-preservation-checks.md`
  - invariants, contract inventory, and verification ladder
- `docs/prompt-analyze-simplify-scope.md`
  - reusable prompt for a bounded discovery subagent
- `docs/prompt-apply-simplify-batch.md`
  - reusable prompt for a bounded remediation subagent
- `docs/simplify-review-report.md`
  - exact handoff format for `review only` mode

## Routing

Choose exactly one operation:

| User intent | Operation |
|---|---|
| "review this AI code", "where is the slop", "analyze what should be simplified", "review only", "write a cleanup handoff", "is this overengineered", "where is the indirection", "remove ceremony later" | **Operation A - review only** |
| "simplify this code", "reduce the AI slop", "make this understandable", "clean up the first pass", "rename or move things so this is readable", "apply the cleanup", "remove indirection", "collapse abstraction", "make this less clever", "make this readable for humans" | **Operation B - simplify and refactor** |

If intent is ambiguous, ask one question: "Should I review the simplification
opportunities only, or apply a behavior-preserving cleanup?"

## Pre-Flight

1. Confirm the requested scope:
   - file
   - directory subtree
   - package or module
   - class or symbol set
   - If the request spans multiple unrelated areas, narrow it to one cohesive
     area first or split the work into multiple simplify runs.
   - If the request is broad subsystem cleanup without a clear cohesive
     boundary, stop and ask for a narrower scope or stay in `review only`.
2. Check the baseline verification state.
   - If the narrowest trustworthy verification path is already red, stop at
     analysis unless the user explicitly wants cleanup on top of a red baseline.
3. Map the local context:
   - naming conventions
   - nearby file and class layout
   - helper and utility patterns
   - test locations
   - build and verification path
4. Build a contract inventory before simplifying:
   - public APIs
   - local coupling and package-private access
   - config keys and resource names
   - framework wiring, annotations, scan roots, and reflection targets
   - serialized or persisted names
5. Load references:
   - always load `references/anti-slop-principles.md`
   - always load `references/simplification-heuristics.md`
   - always load `references/behavior-preservation-checks.md`
   - load `references/naming-and-placement.md` when names, files, or classes may move
   - load `references/refactor-boundaries.md` when deciding whether to inline,
     extract, split, or keep duplication
6. Determine the narrowest trustworthy verification path.
   - If no trustworthy verification exists and the behavior is observable but
     unprotected, stop at `review only` or hand off to `code-tdd-impl` for
     characterization tests before cleanup.
7. If the active harness exposes a native `/simplify` command or simplify
   workflow, confirm it exists locally before using it.
   - Do not assume such a command exists.
   - If it exists, it may be used as an execution shortcut only when it still
     respects the constraints in this skill.

## Simplification Triggers

Prioritize this skill when one or more of these are present:

- obvious "AI first draft" structure with many thin helpers or wrappers
- obvious overengineering or ceremony relative to the amount of real behavior
- generic names such as `Helper`, `Manager`, `Processor`, `Impl`, `Util`,
  `Common`, or `Base` without strong local meaning
- repeated comments that restate the code
- methods split so aggressively that the control flow is hard to follow
- helpers with one caller and no meaningful reuse boundary
- boolean flags or option bags controlling unrelated behavior branches
- builder or factory churn with one real consumer
- internal DTO, request, or response wrappers that protect no external boundary
- enum or string dispatch layers that hide only a tiny local branch
- duplicated defensive code that should either disappear or move to one clear boundary
- classes that mostly pass data between other classes without owning behavior
- speculative abstractions added "for flexibility" without actual local need
- tiny files or classes whose separation makes navigation worse, not better
- parameter lists, wrapper types, or indirection layers that obscure the real domain action
- class or file placement that makes the code harder to discover than nearby repo patterns

Do not use this skill for cosmetic rewrites alone.

## Operation A - Review Only

1. Analyze the scoped code without editing files.
2. Identify simplification opportunities only.
3. Order them by human-maintainability impact, not by volume.
4. Cite local repo evidence for the target pattern where possible.
5. Recommend the smallest coherent cleanup batches.
6. Write the report using `docs/simplify-review-report.md`.

Use `docs/prompt-analyze-simplify-scope.md` when delegating bounded discovery to
another agent.

## Operation B - Simplify And Refactor

1. Start from the smallest high-value simplification batch.
2. Keep each batch to one main rationale:
   - rename for clarity
   - inline or delete needless indirection
   - extract one real responsibility
   - move code to the file or class that already owns the behavior
   - collapse speculative abstraction
   - regroup one confusing local API surface
3. Re-run the narrowest trustworthy verification after each batch.
4. If no trustworthy verification exists, stop at `review only` or hand off to
   `code-tdd-impl` before applying more cleanup.
5. Stop and report if the next step would require semantic guessing.
6. Summarize what became simpler, what remained intentionally unchanged, and
   what still looks suspicious but was deferred.

Use `docs/prompt-apply-simplify-batch.md` when delegating one bounded
remediation batch to another agent.

## Stop Conditions

Stop and report instead of editing when:

- the baseline is already failing
- the request actually needs feature or bug work
- the code depends on unclear framework, reflection, serialization, or codegen behavior
- the proposed cleanup would widen visibility or reshape public APIs without clear precedent
- the simplification depends on intent you cannot prove from local evidence
- the user is asking for a broad rewrite instead of a bounded simplification
- the scoped files are generated, vendored, mirrored, or otherwise machine-owned
  artifacts unless the user explicitly scoped them in

## Output Requirements

For `review only`, return:

- why this skill applies
- baseline verification status
- code state reviewed if obvious
- contract inventory
- local pattern inventory
- prioritized findings
- recommended cleanup batches
- deferred or rejected changes
- blockers and uncertainty

For `simplify and refactor`, return:

- changed files
- batch rationale
- simplifications applied
- what was intentionally left unchanged
- why any duplication or complexity was kept
- deferred follow-up batches
- invariants preserved
- verification run and result, or an explicit note that verification could not
  be run
- blockers or residual risks
