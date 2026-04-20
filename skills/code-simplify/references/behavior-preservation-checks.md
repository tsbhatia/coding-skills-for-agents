# Behavior Preservation Checks

Before simplifying code, list the behaviors that must stay stable. Re-check
them after each batch.

## Baseline Gate

Prefer starting from a green baseline.

Stop at analysis when:

- the narrowest trustworthy verification path is already red
- the requested work mixes simplification with bug fixes or feature changes
- the existing behavior is unclear and no characterization path exists

If the code is hard to read but observable, prefer `review only` mode before
editing.

If the behavior is observable but unprotected by trustworthy verification,
prefer a handoff to `code-tdd-impl` for characterization tests before applying
cleanup.

## Contract Inventory

List these before choosing a batch:

- public APIs, exported types, CLI commands, routes, or workflow entry points
- package-private or file-local collaborators that depend on current placement
- config keys, environment variable names, resource paths, and string lookups
- serialized, persisted, or wire-format names
- error messages, logs, and metrics that tests, dashboards, or operators may
  rely on

## Human-Facing Contract

Preserve:

- public type names and callable entry points unless the user explicitly
  approves a compatible rename or move
- input/output behavior, nullability, and exception semantics
- side-effect ordering when callers or tests may observe it
- configuration names, resource names, and framework wiring
- externally visible class, file, command, or route names when other code or
  docs may reference them

## Safe Simplification Moves

Usually safe when verified:

- rename private or file-local helpers for clarity
- inline one-off wrappers that add no policy or reuse value
- extract small helpers when they reduce branching or repeated intent
- collapse speculative abstractions with only one real caller or implementor
- move code toward the type that already owns the behavior
- delete dead flags, unused parameters, and comments that restate the code

## Stop Conditions

Stop and report when simplification would require:

- widening visibility without clear local precedent
- changing published type names, package names, routes, or commands
- altering persistence shape, serialized field names, or framework lookup names
- merging branches that are behaviorally similar but not proven equivalent
- deleting duplication that is really policy variation
- mixing semantic cleanup into a readability refactor

## Verification Ladder

Use the narrowest trustworthy verification available:

1. focused tests for touched files, classes, or packages
2. architecture or boundary tests already present in the repo
3. module or package test suite
4. compile, typecheck, or lint validation for the edited scope
5. analysis only when no trustworthy verification exists

Run verification after each coherent batch, not only at the end.

## Report Explicitly

Always state:

- what behaviors and names you preserved
- what code shape you simplified
- what verification you ran
- what framework or boundary-sensitive wiring you checked
- what remains uncertain
