# Simplification Heuristics

Use this file to decide whether code should be simplified and which tactic to
apply first. Treat "AI slop" as unnecessary complexity that makes code harder
for a human to read, review, and safely change.

Prefer deletion, collapse, and clearer ownership over adding another layer.
Only keep complexity that is justified by real variation, policy, or boundary
requirements in the repo.

## High-Value Simplification Signals

### Thin Wrapper Stacks

Signals:

- one method or class mostly forwards to another with renaming only
- two or three layers exist before any real policy appears
- the wrapper adds no validation, caching, retry, translation, or boundary

Likely action:

- inline the wrapper
- delete the extra layer
- keep one explicit boundary only when the repo already uses that seam

### Speculative Extension Points

Signals:

- base classes, interfaces, or hooks with one real implementation
- option objects full of unused or always-default fields
- "future-proof" helpers that predict workflows not present in the repo

Likely action:

- collapse the hierarchy
- inline the hook
- replace the options bag with direct parameters when scope is local

### Boilerplate Explosion

Signals:

- the same guard, mapping, or adapter shape repeats with trivial differences
- comments narrate obvious steps because the structure is too noisy
- helper files exist only to hold a few pass-through calls

Likely action:

- remove duplicated ceremony first
- extract only the truly shared core
- keep policy-specific duplication visible

### Hidden Simple Logic

Signals:

- a simple transformation is split across many tiny helpers
- the reader must jump files to understand one straight-line behavior
- names become more abstract while the logic stays mechanical

Likely action:

- inline local helpers back into the main flow
- keep one level of extraction around meaningful sub-steps only

### Flag-Driven Or Mode-Driven Flows

Signals:

- booleans or mode strings switch unrelated behaviors
- one method keeps accumulating optional branches for different callers
- call sites are unreadable without tracing condition matrices

Likely action:

- split the paths into explicit methods or collaborators
- inline the mode-specific code before re-extracting shared logic

### Builder Or Factory Churn

Signals:

- a builder or factory exists for one local consumer only
- construction is spread across helper types without protecting a boundary
- the setup API is longer and more abstract than the created object needs

Likely action:

- inline the local construction path
- replace ceremony with direct construction when the scope is local
- keep the factory only if it hides real policy, validation, or boundary setup

### Internal Wrapper DTOs

Signals:

- internal request or response types mirror the callee shape exactly
- wrapper types exist only to thread a few fields through local helpers
- no public API, transport, persistence, or boundary depends on the wrapper

Likely action:

- remove the wrapper
- pass the real values directly
- extract a real value object only if the grouped fields express a stable concept

### Tiny Dispatch Layers

Signals:

- enum or string dispatch hides only one or two trivial branches
- the dispatch layer exists only to look extensible
- callers still need to understand the same tiny branch logic underneath

Likely action:

- inline the dispatch
- split to direct explicit methods
- keep the enum or dispatcher only when it represents a real public mode or boundary

## Simplification Order

Use this order when multiple issues are present:

1. delete dead or redundant code
2. inline thin wrappers and one-use helpers
3. collapse speculative abstractions
4. rename misleading code
5. move behavior to its owner
6. extract a smaller helper or class only if a stable seam remains

This order avoids preserving low-value structure by accident.

## Inline Versus Extract

Inline when:

- the helper has one caller
- the name adds less clarity than the body
- extraction forces the reader to jump for a trivial step
- the code is mechanical and short enough to read in place

Extract when:

- the body hides a real sub-decision or policy
- the same behavior is repeated with meaningfully identical semantics
- the extraction matches an established local pattern
- the extracted unit reduces branching or state juggling in the caller

Prefer one obvious extracted step over many tiny narrative helpers.

## Delete Versus Keep Duplication

Delete or consolidate when:

- duplication is exact or near-exact and policy is the same
- repeated code exists only because an earlier abstraction was rolled back
- one shared location already owns the behavior in nearby code

Keep duplication when:

- the code differs in policy, lifecycle, or error semantics
- a shared helper would mix unrelated callers
- duplication keeps a boundary or domain distinction obvious

Prefer visible duplication over a misleading shared abstraction.

## Tactic Selection Aid

Try these first-choice moves before reaching for a broader refactor:

| Smell | First tactic | Second tactic | Keep when |
|---|---|---|---|
| one-use wrapper | inline | delete | it marks a real boundary |
| generic weak name | rename | move to clearer owner | the local naming pattern is genuinely generic |
| one-implementation abstraction | collapse | inline hook | callers rely on the seam |
| parameter plumbing | inline path | extract real value object | the parameter group is a stable domain concept |
| internal wrapper DTO | delete wrapper | replace with direct parameters | an external contract depends on it |
| builder or factory churn | inline construction | keep one boundary factory | setup hides real policy or validation |
| tiny enum or string dispatch | inline branches | split explicit methods | the mode is public or semantically important |
| misplaced behavior | move method or class | rename after move | the current owner is the real policy home |
| repeated helper logic | consolidate | keep visible duplication | the differences carry policy |

## Complexity Budget

Assume first-pass AI code has overspent complexity when it shows several of
these together:

- generic names plus deep call chains
- multiple one-use helpers
- configuration layers with no real variability
- comment-heavy narration of obvious code
- long files that are mostly glue
- extra DTOs or wrappers that do not protect a boundary
- builders, factories, or dispatch layers with one narrow local use

When this pattern appears, simplify aggressively before making smaller style
edits.

## Ignore Cases

Do not simplify away complexity that is carrying real weight:

- framework seams or plugin contracts
- explicit anti-corruption boundaries
- compatibility wrappers still used by callers
- duplicated paths with different correctness or safety policy
- tracing, auditing, or retry logic that looks repetitive but is intentional
