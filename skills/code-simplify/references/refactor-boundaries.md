# Refactor Boundaries

Use this file to decide where simplification should stop. This skill may
rename, move, inline, extract, and delete code, but it does not own semantic
redesign.

Prefer the smallest coherent refactor that makes the code easier for a human to
understand and maintain.

If the requested scope is not one cohesive area, split it into separate runs or
stay in review-only mode.

## Safe Simplification Envelope

These changes are usually in bounds when behavior remains the same:

- delete dead local code and unused one-off wrappers
- inline trivial helpers or pass-through methods
- collapse one-implementation abstractions
- rename files, classes, methods, and locals for clarity
- move methods or classes to the clearer owner
- extract one cohesive helper or class from overloaded code
- replace repeated glue with an established local pattern

Treat each batch as mechanical and reversible.

## Stop Before Redesign

Stop at analysis or ask for approval when simplification starts to become any of
these:

- new feature behavior
- public API redesign
- schema, wire-format, or persistence changes
- cross-module architecture rewrite
- speculative platform or framework migration
- broad policy changes hidden inside cleanup

This skill is for making the current design easier to live with, not for
inventing a new design.

## Behavior Preservation Checks

Do not silently change:

- output values or side effects
- exception type, timing, or message when callers may depend on them
- ordering, concurrency, or retry behavior
- logging or audit behavior that operations depend on
- visibility or dependency direction without local precedent

If a "simpler" version changes semantics, it is not a simplification refactor.

## Public And Boundary-Sensitive Surfaces

Be conservative around:

- exported classes and methods
- REST, CLI, event, or RPC contracts
- serialized field names
- dependency-injection and scanning rules
- reflection targets
- generated-code ownership
- vendored or mirrored machine-owned artifacts

Prefer review-only output when the cleanup would cross one of these surfaces and
equivalence is not obvious.

## Batch Discipline

One batch should have one main rationale:

- delete dead or redundant structure
- inline low-value indirection
- rename for clarity
- move ownership
- extract a cohesive unit

If a change needs multiple rationales, split it and verify between steps.

## Human-Readability Stop Rule

Stop simplifying when:

- the main flow becomes obvious without chasing many helpers
- names match responsibilities
- ownership is easy to predict
- remaining complexity reflects real domain or boundary needs

Do not keep polishing once the next change would be mostly aesthetic.
