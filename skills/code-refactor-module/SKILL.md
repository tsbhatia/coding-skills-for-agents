---
name: code-refactor-module
description: >
  Review and refactor existing code at the package, module, class-placement,
  responsibility-ownership, and duplicate-abstraction level while preserving
  behavior. Use when code is functionally acceptable but structurally weak:
  flat or tangled packages, poor package grouping, generic utility buckets,
  wrong abstractions, repeated private helpers, repeated null-check wrappers,
  shallow modules, hub packages, cycles, boundary leakage, feature envy,
  middle-man wrappers, data clumps in local APIs, or method-level duplication
  that should be moved, consolidated, rolled back, or inlined to match the
  repo's established design. Supports a review-only handoff mode that writes a
  structured refactor report for another agent to execute. Do not use for
  bug-fix review, feature work, or intentional behavior changes.
---

# Code Refactor Module

## Goal

Refactor for structure, boundaries, and ownership, not behavior.

Use this skill to review and remediate package layout, module shape, class
placement, responsibility ownership, and repeated implementation patterns while
preserving functionality exactly. The same tests should pass before and after
the refactor.

It is valid to recommend no changes. Do not force a refactor when the current
structure is already adequate, the benefit is marginal, or the only gains are
cosmetic.

Classes may only need to move within the same module. Do not assume code should
be split into a new module when package regrouping or class moves inside the
existing module already solve the structural problem.

This skill owns:

- mapping the workspace layout and architectural boundaries
- identifying structural smells that imply misplaced ownership or weak modules
- choosing a target pattern from local repo evidence first
- prioritizing high-value refactors by current change pain, not aesthetics
- applying the smallest coherent refactor batch
- checking whether moved or split production code has corresponding tests that
  should move or be renamed to match
- building and testing after each refactor batch, then fixing refactor-caused
  issues before continuing
- verifying that behavior appears unchanged

This skill does **not** own:

- bug-fix review or correctness debugging
- feature work or API redesign
- speculative abstractions for future reuse
- broad class-internal cleanup that does not affect structure or ownership
- broad style cleanup unrelated to the active structural issue
- intentional semantic changes disguised as refactoring

## Single-Operation Rule

When using this skill, do exactly one operation per run:

- `review only`
- `refactor to pattern`

Do not mix discovery-only reporting and code edits in the same run unless the
user explicitly asks for a second run after reviewing the report.

`refactor to pattern` may still require several small, sequential refactor
batches. Treat that as one refactor operation, not as a switch back into
`review only`.

## Core Policy

1. Preserve functionality exactly; do not make intentional behavior changes.
2. Follow the project, not the textbook.
3. Local repo evidence outranks generic guidance.
4. Prefer the smallest coherent batch that materially improves structure or
   ownership.
5. Prefer fixing the code that hurts the current change, not the code that only
   looks untidy.
6. Prefer moving code to where the responsibility already lives over adding a
   new helper layer.
7. Prefer duplication over the wrong abstraction.
8. Prefer established shared utilities over duplicated private helpers only
   when the replacement is behaviorally equivalent.
9. Stop and report when behavioral equivalence is uncertain.
10. Recommend no change when structural improvement would be negligible,
    speculative, or mostly aesthetic.
11. Prefer regrouping within an existing module before creating a new module,
    unless local repo evidence shows a clear, cohesive module boundary with
    enough scope to justify it.

## What Is In This Skill

- `references/package-layout-signals.md`
  - signals for when a flat package or generic bucket should split
- `references/structural-smell-catalog.md`
  - structural smell taxonomy, prioritization, and "ignore" cases
- `references/duplication-refactor-patterns.md`
  - allowed refactor patterns, duplicate-helper handling, and wrong-abstraction
    rollback
- `references/behavior-preservation-checks.md`
  - invariants to preserve before and after each refactor batch
- `references/java.md`
  - Java-specific placement, visibility, JPMS, and framework-safety guidance
- `references/maven.md`
  - Maven-specific module, source-root, and verification guidance
- `docs/prompt-analyze-refactor-scope.md`
  - reusable prompt for a bounded discovery subagent
- `docs/prompt-apply-refactor-batch.md`
  - reusable prompt for a bounded remediation subagent
- `docs/refactor-review-report.md`
  - exact handoff format for `review only` mode

## Routing

Choose exactly one operation:

| User intent | Operation |
|---|---|
| "review the structure", "what should be refactored", "analyze this package/module", "review only", "generate a handoff report" | **Operation A - review only** |
| "refactor this module/package", "clean up the layout", "deduplicate helpers", "make this structure match the repo" | **Operation B - refactor to pattern** |

If intent is ambiguous, ask one question: "Should I analyze the structural
issues only, or apply a behavior-preserving refactor?"

## Pre-Flight

1. Confirm the requested scope:
   - module
   - package
   - directory subtree
   - file/class set
   - If the request is broader than one cohesive area, narrow it before
     proceeding.
2. Check the baseline verification state.
   - If the narrowest trustworthy tests or compile path are already failing,
     stop at analysis unless the user explicitly wants the refactor to proceed
     on top of a red baseline.
3. Map the workspace layout:
   - package roots
   - module boundaries
   - dependency graph edges between the active packages or modules
   - generated-code zones
   - test locations
   - production-to-test pairing patterns for the active scope
   - scan roots, module descriptors, or architecture-test entry points
4. Build a contract inventory for the active scope:
   - public or published API surface
   - package-private collaborations
   - configuration keys and resource names
   - scan roots, bean names, and reflection targets
   - serialized, persisted, or wire-format names
5. Infer which change axis or volatile design decision each active area should
   hide from local code, tests, package naming, and repo docs.
   - Ask the user only if that design axis remains materially ambiguous after
     checking local evidence.
6. Detect local structural patterns and classify each as:
   - `ESTABLISHED` - repeated and clearly intentional; safe to extend
   - `LEGACY` - present but should not be extended unless compatibility requires it
   - `ONE-OFF` - isolated example; do not generalize from it
7. Load the core references for every run, then add language and build
   references as needed:
   - always load `references/package-layout-signals.md`
   - always load `references/structural-smell-catalog.md`
   - always load `references/duplication-refactor-patterns.md`
   - always load `references/behavior-preservation-checks.md`
   - load `references/java.md` when the scope includes Java
   - load `references/maven.md` when the repo uses Maven
8. Determine the narrowest existing verification path:
   - targeted tests
   - architecture or module-boundary tests already present in the repo
   - module tests
   - build or compile validation for the edited scope
   - clean compile/static validation when tests are missing or structural moves
     are involved
9. If the repo uses Maven and validation is needed, load and use
   `mvn-build-help`.
   - Never invoke `mvn` directly from this skill.
   - For non-Maven repos, use the narrowest existing verification command
     already established in the repo.
10. If the code uses structure-sensitive frameworks or codegen, audit those
   touchpoints before moving anything:
   - scan roots and package scanning
   - module descriptors or architecture rules
   - serialization, persistence, or reflection metadata
   - generated-code ownership and annotation processors

## Structural Triggers

Prioritize this skill when one or more of these are present:

- a large flat package with many sibling classes covering different concerns
- a package or module tangle with cycles, back-edges, or hub-package behavior
- generic package, class, or helper names such as `util`, `utils`, `helper`,
  `common`, `shared`, or `base`
- a helper or abstraction that keeps accumulating flags, caller branches, or
  one-off options
- repeated private helpers across nearby files
- repeated null-check or validation wrappers that duplicate an established
  utility
- repeated parameter groups, selector arguments, or message-chain wrappers in
  non-public or package-local APIs
- classes or methods so large that they hide a natural child package or
  collaborator
- misplaced files that depend more on another package than on their current one
- methods that mostly manipulate another type's data or behavior
- dependency direction leakage or boundary-crossing utility buckets
- architecture-rule or intended-boundary violations in a repo that already
  documents allowed dependencies
- coordination logic scattered across many classes that change together
- shallow modules that expose many entry points but little cohesive structure
- service or coordinator classes carrying domain behavior that local repo
  patterns place elsewhere
- shared terms or DTOs leaking across bounded areas that change independently

This skill is not for superficial duplication alone. If two code blocks only
look similar but differ in responsibility, lifecycle, or semantics, prefer
leaving them alone.

## Workflow

### Operation A - Review Only

1. Map the workspace layout and active boundaries.
2. Identify structural issues within the requested scope.
3. Find local evidence for the preferred placement and duplication pattern.
4. Classify the recommendation:
   - package regrouping
   - cycle breaking or dependency untangling
   - class move
   - method move to the owning type
   - helper consolidation
   - wrong-abstraction rollback
   - inline utility usage
   - middle-man removal
   - local parameter-object extraction for a non-public API
   - extraction within the same package
   - no change; current duplication is acceptable
5. Write `docs/refactor-review-report.md` in the working repo using the exact
   structure in this skill's `docs/refactor-review-report.md`.
   - Create `docs/` first if it does not already exist.
6. Stop after the report file is written.

### Operation B - Refactor To Pattern

1. Run the same discovery steps as Operation A, unless the user already
   supplied a `docs/refactor-review-report.md` that still matches the same
   scope and current code state.
2. If a matching `docs/refactor-review-report.md` exists, treat it as the
   preferred handoff artifact.
   - If it is stale, incomplete, or scope-misaligned, refresh the affected
     findings before editing.
   - If the current code no longer justifies a refactor, stop and report that
     no change is recommended.
3. Start with one coherent refactor batch.
   - group only changes that share the same structural rationale
   - do not mix package moves, ownership moves, helper rewrites, and unrelated
     cleanup without a clear reason
4. Apply the smallest change that matches the repo's established structure.
   - Prefer package regrouping or class moves within the current module when
     that resolves the ownership issue cleanly.
   - Do not create a new module for a tiny or narrowly scoped slice unless the
     repo already treats that boundary as a real module concern.
   - If production code is moved, renamed, split, or consolidated, explicitly
     check for corresponding test files, fixtures, and test methods that should
     move or be regrouped to match the new owning package, module, class, or
     responsibility boundary.
   - Preserve established production-to-test pairing conventions from the repo;
     do not leave companion tests behind in an obsolete location without a
     reason.
5. Re-check the invariants in `references/behavior-preservation-checks.md`.
6. Run the narrowest trustworthy verification for the edited scope.
   - Run relevant tests for the changed code.
   - Run a build or compile/static-validation path that proves the refactor is
     still integrated correctly.
   - If the repo uses Maven, use `mvn-build-help` for both test and build
     execution.
7. If build or test verification fails because of the refactor, fix the issues
   introduced by the refactor before continuing.
   - Update imports, wiring, package-private access, module descriptors,
     architecture rules, and moved tests as needed.
   - Stop and report only when the failure reveals uncertainty about behavioral
     equivalence or a blocker outside the requested scope.
8. If verification passes and the next batch is still:
   - within the same requested scope
   - supported by the same discovery evidence or report
   - independently verifiable
   continue sequentially. Otherwise stop and report what remains.

## Decision Order

Use this priority order when choosing a refactor:

1. Existing package and module boundaries in the repo
2. Repeated adjacent examples of where the same responsibility already lives
3. Existing architecture checks, scan roots, module descriptors, or codegen
   conventions already enforced by the repo
4. Established utility and validation patterns already used by nearby code
5. Easy-to-observe change-together evidence from tests or recent history, when
   local placement is otherwise ambiguous
6. Java- or Maven-specific constraints from this skill's references
7. Report a blocker instead of guessing

When local evidence conflicts:

- extend `ESTABLISHED` patterns
- avoid extending `LEGACY` patterns unless compatibility requires it
- ignore `ONE-OFF` patterns as precedent

## Subagent Usage

Use subagents only when the scope is large enough that parallel discovery or a
bounded remediation batch is materially useful.

Good cases:

- multiple packages or modules need mapping
- a large package must be split into several child packages
- there are many repeated helper sites to inventory before editing
- framework or module-boundary hazards need a separate bounded audit

Use at most:

- one layout or smell-inventory discovery subagent with
  `docs/prompt-analyze-refactor-scope.md`
- one framework or verification-risk discovery subagent using the same scope
  but limited to safety checks
- one remediation subagent with `docs/prompt-apply-refactor-batch.md`

Keep each subagent narrowly bounded. Do not delegate "do the whole skill."

When running `review only`, require the discovery subagent to return enough
detail to fill the report template exactly. Another agent should not need to
re-discover the same structural evidence before starting the work.

## Guardrails

- Never make intentional functional changes.
- Never fix unrelated bugs while refactoring.
- Never rewrite logic merely because a cleaner design is possible.
- Never force a refactor when the structural benefit is slight or mostly
  cosmetic.
- Never introduce a new abstraction for a one-off operation.
- Never split code into a new module when moving classes within the existing
  module would solve the problem with less churn.
- Never extract a parameter object or reshape a public API unless the user
  explicitly approves the API change or the change is strictly internal.
- Never replace a helper with a shared utility unless behavior is equivalent.
- Never move code across module boundaries unless the repo already supports that
  dependency direction.
- Never create a very small or thin module unless local repo evidence shows
  that the boundary is intentional and materially useful.
- Never move generated code; change the generator or stop and report it.
- Never break package-private access, reflection entry points, serialization
  shape, annotation behavior, or framework wiring by accident.
- Never move or split production code without checking whether corresponding
  tests should move, split, or be renamed to match the new structure.
- Never ignore cycles, scan roots, `module-info.java`, or architecture tests
  that already define allowed boundaries.
- Never trust an existing refactor report without re-checking that its evidence
  still matches the current code state.
- Never widen visibility just to make a move easier unless the repo already uses
  that exposure pattern and the change remains behaviorally neutral.
- Run verification after each coherent refactor batch.
- If there is no trustworthy verification path, say so explicitly and limit the
  scope to analysis or the safest mechanical refactor.

## Output Summary

For `review only`, report:

- that `docs/refactor-review-report.md` was written
- code state reviewed for the report
- requested scope and why the skill triggered
- structural issues found
- local evidence that drove each recommendation
- batch order and dependencies
- invariants the implementing agent must preserve
- proposed verification per batch
- blockers, risks, or uncertainty

For `refactor to pattern`, report:

- requested scope and operation used
- whether an existing review report was reused or refreshed
- structural issues found
- local evidence that drove the chosen pattern
- refactor batches applied or recommended
- invariants explicitly preserved
- test files or test methods moved or updated to match the refactor
- build and test verification run, what failed, and what was fixed
- blockers, risks, or follow-up items
