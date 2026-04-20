# Naming And Placement

Use this file when simplification requires renaming or moving code. Choose names
and locations that help a human predict responsibility without reading the full
implementation.

Prefer repo-local naming and placement patterns over generic textbook advice.

## Rename Signals

Rename when the current name is broader, vaguer, or more technical than the
real responsibility.

Common signals:

- generic file or class names such as `Helper`, `Util`, `Manager`, `Processor`,
  `Handler`, `Common`, or `Base`
- method names that describe mechanics instead of outcome
- names that mention an old design after the implementation changed
- abbreviations that save characters but hide meaning

Preferred response:

- name by domain responsibility or observable outcome
- use nouns for owned concepts and verbs for actions
- keep names specific enough that nearby files do not need comments to explain
  them

## Rename Rules

Prefer these patterns:

- `XHelper` -> the real policy or transformation name
- `process`, `handle`, `execute` -> the concrete action performed
- `data`, `info`, `context`, `result` -> a domain term when one is available
- `doThing`, `run`, `work` -> a verb tied to the actual effect

Avoid renaming only for style symmetry. Rename when it reduces ambiguity or
removes stale design language.

## Move Signals

Move a method or class when ownership is clearer elsewhere.

Common signals:

- a method mostly reads or mutates another type's data
- a class depends more on another package than on its current neighbors
- the current package exists only because code was added quickly
- test placement already reveals a better responsibility split

Preferred response:

- move behavior toward the type or package that owns the policy
- keep boundary translation at the edge, not in generic helper buckets

## Class Placement Rules

Keep a class where a reader would look first for that responsibility.

Prefer:

- domain logic near related domain collaborators
- mapping or translation near the boundary it serves
- validation near the contract or value object it protects
- orchestration in the coordination layer, not buried in utilities

Avoid:

- dumping unrelated work into `service`, `util`, or `common` packages
- leaving a class in place only because moving it feels noisy
- creating a new package for one class unless local patterns already do that

## Extract Class Versus Rename Class

Rename only when one responsibility already exists but the label is weak.

Extract a class when:

- two responsibilities change for different reasons
- one coherent sub-policy can stand alone with a small interface
- extraction matches a pattern already used nearby

Do not extract a class merely to shorten a file. File length alone is not a
reason if the logic is cohesive and readable.

## Move Method Versus Extract Helper

Move method when:

- the behavior belongs to another type's state or invariants
- the current host type is only delegating

Extract helper when:

- the logic is local to the current owner
- the helper clarifies a real sub-step without changing ownership

If both are possible, prefer the option that makes ownership clearer.

## Stop Cases

Stop and report instead of renaming or moving when:

- the better name depends on domain intent that is still unclear
- the move would reshape a public API or published package
- reflection, serialization, scanning, or generated-code assumptions are in play
- several placements are plausible and the repo has no strong precedent
