# Behavior Preservation Checks

Before editing, list the invariants that must stay true. Re-check them after
each batch.

## Baseline Gate

Prefer starting from a green baseline.

Stop at analysis when:

- the narrowest trustworthy verification path is already red
- the current failure could be either a pre-existing issue or a new regression
- the requested work would mix refactoring with bug fixes or feature changes

If behavior is poorly specified but observable, prefer characterization tests or
review-only mode before structural edits.

## Contract Inventory

List these before choosing a batch:

- published APIs and externally consumed types
- package-private or same-package collaborations
- configuration keys, resource names, and bean names
- scan roots, reflection targets, and string-based lookups
- serialized, persisted, or wire-format names

## Public Contract

Preserve:

- public class and method signatures unless the user explicitly approves a
  compatible API move
- public package names and type names when callers, configs, or serialized
  values may refer to them
- thrown exception behavior
- return values and nullability behavior
- log side effects that callers or tests may rely on
- resource names, configuration keys, and wiring names

## Structural Compatibility

Preserve:

- package-private access relied on by nearby classes or tests
- annotations used by dependency injection, serialization, reflection, or
  framework scanning
- serialization shape and stable field names where applicable
- registration or discovery mechanisms based on package scanning
- module descriptors, exported packages, and opened packages where applicable
- existing architecture-test rules that define allowed boundaries
- imports and module dependencies needed for compilation

## Refactor Risk Checks

Stop and report when the refactor would require:

- visibility widening with unclear precedent
- cross-module moves that change dependency direction
- changes to generated sources
- changes to reflection targets or externally referenced class names
- changes to scan roots, type ids, persistence access mode, or codegen package
  conventions without a clear verification path
- semantic edits hidden inside a structural cleanup

## Verification Ladder

Use the narrowest trustworthy verification available:

1. focused tests for touched classes or packages
2. architecture or module-boundary tests already present in the repo
3. module test suite
4. clean module compile or static validation
5. analysis only when no trustworthy verification exists

Run verification after each coherent batch, not only at the end.

If structural moves touch Java or Maven source layout, prefer a clean
verification path over incremental compilation.

If the touched code is a published Java API and the repo already uses API-diff
tooling such as Revapi or japicmp, run that too and treat unexplained deltas as
blockers.

## Report Explicitly

Always state:

- what invariants you intended to preserve
- what verification you ran
- what boundary or framework-sensitive wiring you checked
- what remains uncertain
