# Structural Smell Catalog

Use this file to classify structural smells and to decide whether a refactor is
worth doing now. Smells are indicators of change pain, not automatic failures.

Prefer refactoring the smells that increase blast radius, review size, or
verification risk for the current task. Do not refactor purely for aesthetic
symmetry.

## Responsibility And Boundary Smells

### Flat Package Or Mixed-Concern Bucket

Signals:

- one package mixes API, orchestration, persistence, mapping, and validation
- tests already group the area by smaller concerns than production code does
- naming falls back to generic buckets because the package has no clear purpose

Likely action:

- regroup by responsibility, lifecycle stage, or bounded business area

### Cycle, Tangle, Or Hub Package

Signals:

- bidirectional package dependencies or repeated back-edges
- one package becomes a routing hub for unrelated concerns
- stable or high-fan-in code depends on volatile implementation details
- a move would reduce crossings and make dependency direction clearer

Likely action:

- untangle one edge at a time
- move a misplaced class or helper toward its real owner

### Feature Envy Or Boundary Leakage

Signals:

- a method mostly reads another type's data or calls another package's helpers
- a class depends more on another package than on its own neighbors
- local ownership would become clearer if behavior moved closer to the data

Likely action:

- move the method or helper to the owning type or package
- stop if ownership is split or semantics are unclear

### Divergent Change Or Shotgun Surgery

Signals:

- one class changes for unrelated reasons across different tasks
- one small behavior change repeatedly touches many files or packages
- change-together evidence points to a tighter ownership boundary

Likely action:

- split overloaded classes by responsibility
- consolidate scattered responsibility only when the target owner is obvious

### Coordinator Or Service Dumping

Signals:

- behavior accumulates in manager/service classes while domain types are passive
- the repo already places similar behavior on richer collaborators nearby

Likely action:

- move behavior toward the owning collaborator in small mechanical steps
- prefer review-only mode if the move would be semantically subtle

### Bounded-Context Or External-Model Leakage

Signals:

- two areas share names but need different rules, fields, or change cadence
- one package exports DTOs or schema types directly into another business area
- translation logic is missing and external models bleed through local modules

Likely action:

- separate the models and make translation explicit at the boundary
- stop at analysis if the split becomes a feature or domain redesign

### Architecture Violation

Signals:

- dependency rules documented by the repo are no longer respected
- internal packages are imported directly across module seams
- architecture tests or module descriptors already describe the intended shape

Likely action:

- restore the intended dependency direction in the smallest possible batch
- prefer existing architecture checks as both evidence and verification

## Abstraction Smells

### Generic Utility Bucket

Signals:

- names such as `Utils`, `Helper`, `Common`, or `Shared`
- a supposedly generic helper imports domain-specific collaborators
- callers across unrelated areas depend on a misc bucket

Likely action:

- move logic to its owner
- keep only truly stateless and broadly established utilities shared

### Wrong Abstraction

Signals:

- selector booleans or mode strings control caller-specific behavior
- one helper contains branches for unrelated callers
- names keep broadening as new edge cases arrive
- an abstraction exists with only one real consumer

Likely action:

- inline the abstraction back to callers
- delete irrelevant branches per caller
- re-extract a smaller abstraction only if a real common core remains

### Middle Man Wrapper

Signals:

- a wrapper only forwards to another collaborator with no policy of its own
- callers learn more from the wrapped API than from the wrapper name

Likely action:

- inline the wrapper or move the behavior to the real owner
- keep the wrapper when it is an intentional boundary, proxy, or decorator

### Speculative Generality

Signals:

- empty extension hooks or base classes with no real variants
- optionality or hierarchy added "for later"
- abstraction cost exceeds present reuse

Likely action:

- inline, collapse, or delete the unused extension point
- keep it when the repo intentionally uses framework or plugin seams that way

## API-Shape Smells

### Data Clumps Or Long Parameter Groups

Signals:

- the same parameter group appears repeatedly
- parameters travel together and share a stable meaning
- boolean selector parameters make callers obscure

Likely action:

- extract a local parameter object only for non-public or clearly internal APIs
- prefer explicit methods over selector arguments when the repo already does so

Stop when:

- the change would reshape a public API or wire format without approval

## Ignore Cases

Do not auto-refactor when the smell may be intentional:

- strategy, visitor, proxy, decorator, or adapter seams
- stable framework extension points
- compatibility wrappers still required by callers
- duplicated code that differs in policy or lifecycle
- deliberate domain-language repetition that makes behavior clearer
