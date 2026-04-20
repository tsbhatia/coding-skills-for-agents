# Code Structure and Modularity Rules

Rules for the **Code Structure and Modularity** dimension. Each rule follows the schema: RULE, NAME, SEVERITY, APPLIES_TO_MODELS, APPLIES_TO_LANGUAGES, METRIC, THRESHOLD, EVALUATION, RATIONALE.

---

## 4.1.1 single_responsibility_per_file

```
RULE: 4.1.1
NAME: single_responsibility_per_file
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: number of distinct responsibilities per file
THRESHOLD:
  PASS: 1 primary responsibility per file
  WARN: 2 responsibilities
  FAIL: > 2 responsibilities
EVALUATION: llm_analysis
  TOOL: LLM analysis of file contents to identify distinct concerns
  HEURISTICS: [
    "File contains both data access and business logic",
    "File contains both UI rendering and API calls",
    "File contains both configuration and runtime logic",
    "File contains both type definitions and implementations",
    "File mixes unrelated utility functions"
  ]
RATIONALE: >
  MASAI framework formalizes this: AI excels when the unit of work is small,
  self-contained, and context-rich. Anthropic warns against over-engineering
  but strongly implies single-responsibility adherence.
```

---

## 4.2.1 no_circular_dependencies

```
RULE: 4.2.1
NAME: no_circular_dependencies
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of circular import/dependency chains
THRESHOLD:
  PASS: 0 circular dependencies
  FAIL: any circular dependency detected
EVALUATION: static_analysis
  TOOL:
    python: pydeps, import-linter, circular-import-check
    typescript: madge --circular, eslint-plugin-import/no-cycle
    go: go vet (built-in cycle detection)
    java: jdeps, ArchUnit
    rust: cargo build (compiler enforces no cycles between crates)
RATIONALE: >
  Columbia University research found agents "fix a bug in one file but cause
  breaking changes in files referencing it, simply because it didn't see the
  connection." Circular dependencies amplify this blindness exponentially.
  Clean dependency graphs are essential for agent reasoning.
```

---

## 4.3.1 clean_dependency_direction

```
RULE: 4.3.1
NAME: clean_dependency_direction
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: dependency flow direction
THRESHOLD:
  PASS: dependencies flow in one direction (e.g., handler → service → repository)
  FAIL: bidirectional dependencies between architectural layers
EVALUATION: static_analysis
  TOOL: dependency graph analyzer (madge, pydeps, ArchUnit)
  CHECK: >
    Define architectural layers in configuration. Verify that no lower layer
    imports from a higher layer. Common valid hierarchy:
    presentation → application → domain → infrastructure
RATIONALE: >
  Clean dependency direction enables agents to reason about change impact.
  When module A depends on module B, changes to B's interface affect A but
  not vice versa. Bidirectional coupling makes this reasoning impossible.
```

---

## 4.4.1 explicit_interfaces_at_boundaries

```
RULE: 4.4.1
NAME: explicit_interfaces_at_boundaries
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript, java, go, rust
METRIC: percentage of module boundaries with explicit interfaces/contracts
THRESHOLD:
  PASS: >= 90% of inter-module communication uses explicit interfaces
  WARN: 70–89%
  FAIL: < 70%
EVALUATION: ast_analysis
  TOOL: AST parser checking for interface/trait/protocol definitions at module boundaries
  CHECKS:
    typescript: exported interfaces for all public function parameters and return types
    java: interface definitions for service contracts
    go: interface definitions at consumer site (small, 1-3 methods)
    rust: trait definitions for public API boundaries
RATIONALE: >
  Explicit interfaces constrain the solution space so models have fewer wrong
  answers available. TypeScript branded types reduce ID mix-up bugs by an
  estimated 90% and accelerate LLM convergence by 3x through clear type boundaries.
```

---

## 4.5.1 no_premature_abstractions

```
RULE: 4.5.1
NAME: no_premature_abstractions
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: abstractions used by only one consumer
THRESHOLD:
  PASS: < 10% of interfaces/abstract classes have single implementor
  WARN: 10–25%
  FAIL: > 25%
EVALUATION: ast_analysis
  TOOL: AST search for interfaces/abstract classes and count implementations
  EXCEPTION: interfaces required for testing (dependency injection mocks)
RATIONALE: >
  Anthropic explicitly warns: "Don't create helpers, utilities, or abstractions
  for one-time operations. Don't design for hypothetical future requirements."
  Unnecessary abstractions add indirection that wastes agent context and
  increases hallucination risk.
```
