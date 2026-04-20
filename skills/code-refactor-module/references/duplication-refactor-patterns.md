# Duplication Refactor Patterns

Not all duplication deserves a refactor. Only change repeated code when the
shared behavior, ownership, and target pattern are all clear.

Treat duplication as evidence, not as an extraction order. Prefer leaving
duplication in place over cementing the wrong abstraction.

## Preferred Pattern Selection

Use this order:

1. existing repo utility or helper pattern
2. adjacent package-local pattern
3. move the behavior to the type or package that already owns it
4. simple in-place extraction inside the current class or package
5. no refactor; keep the duplication

Do not invent a new shared abstraction unless repetition is real and the repo
already favors that kind of reuse.

## Allowed Refactor Types

Use these when behavior can stay the same:

- replace duplicated private helper bodies with an established shared utility
- inline a one-off wrapper helper and call the established utility directly
- extract a helper inside the same class when the duplication is local and exact
- move a helper or class into the package that already owns the responsibility
- move a method to the collaborator that already owns the data or policy
- consolidate identical private helpers into one package-local utility when the
  repo already uses package-local support classes that way
- inline a wrong abstraction back to callers and re-extract a smaller helper
  only if a real common core remains
- extract a local parameter object for a repeated non-public parameter group when
  the group has a stable meaning and the repo already uses such value objects
- collapse a speculative extension point when it has no real variants
- rename generic helper files to a specific purpose when no semantic change is
  introduced

## Wrong-Abstraction Signals

Be suspicious of abstractions that show these signals:

- boolean selectors or mode strings
- branching by caller identity or caller-specific policy
- one helper that keeps gaining optional parameters
- a wrapper whose only job is to rename or relay another API
- a base type or extension hook with only one real implementation

Preferred response:

1. inline the abstraction or wrapper
2. remove caller-specific branches at the call site
3. re-extract only the truly shared core, if one still exists

## Null-Checking and Validation

Repeated local null-check helpers are a common false abstraction.

Prefer this order:

1. keep the current behavior if the repo has no established validation utility
2. replace the helper with an established repo utility
3. in Java, use `Objects.requireNonNull` inline when the repo already uses it
   and the exception type and message remain equivalent

Do not change:

- exception type
- exception timing
- message text when callers or tests may depend on it
- constructor or method contract semantics

## Ownership Smells

Treat these as structural duplication-adjacent smells:

- a method mostly manipulates another object's data
- repeated message chains that only reach a collaborator's real API
- a utility class that secretly carries domain policy

Prefer moving behavior to the owning type or package over creating another
helper layer.

## Do-Not-Refactor Cases

Leave the code alone when:

- duplicated code only looks similar but encodes different policy
- extracting a helper would hide a domain difference that should stay visible
- a shared helper would create a new dependency direction violation
- a new abstraction would have only one user
- a middle-man layer is an intentional proxy, adapter, or compatibility seam
- a parameter object would reshape a public API without approval
- a framework or plugin seam intentionally keeps extension points wider than
  current usage needs
- the refactor would widen visibility or alter package-private behavior without
  strong local precedent

## Batching Rule

One batch should have one rationale:

- package regrouping
- helper consolidation
- wrong-abstraction rollback
- ownership move
- wrapper inlining
- class move

If multiple rationales are present, split them into separate batches and verify
between them.
