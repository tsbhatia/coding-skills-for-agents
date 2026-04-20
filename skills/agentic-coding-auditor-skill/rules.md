# AI/LLM Codebase Evaluation Rules

> **Version**: 1.0.0
> **Date**: 2026-03-02
> **Purpose**: Machine-consumable ruleset for agent-based evaluation of codebases optimized for AI/LLM-driven development.
> **Schema**: Each rule follows `[DIMENSION].[CATEGORY].[NUMBER]` with severity, thresholds, evaluation logic, and model applicability.

---

## Rule Schema

Each rule is defined with the following fields:

```
RULE: [ID]
SEVERITY: critical | high | medium | low
APPLIES_TO_MODELS: all | claude | codex | gemini | [comma-separated list]
APPLIES_TO_LANGUAGES: all | [comma-separated list]
METRIC: [what to measure]
THRESHOLD: [pass/fail boundary]
EVALUATION: [how to check — static analysis, AST, grep, tool, manual]
RATIONALE: [why this matters for AI performance]
```

---

## 1. FILE AND FUNCTION SIZE

### 1.1 File Length

```
RULE: 1.1.1
NAME: max_file_lines
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: total lines of code per file (excluding blank lines and comments)
THRESHOLD:
  PASS: <= 300
  WARN: 301–500
  FAIL: > 500
EVALUATION: static_analysis
  TOOL: wc -l, cloc, or AST line counter
  EXCLUDE: blank lines, comment-only lines, generated files, vendor directories
RATIONALE: >
  AI performance degrades non-linearly as files grow. Files over 500 lines consume
  ~5,000+ tokens, rapidly exhausting context windows. Models exhibit "lost in the
  middle" problems, missing logic in the center of large files. Community consensus
  and Nick Tune's empirical work confirm agents create 1K+ line files without limits.
```

```
RULE: 1.1.2
NAME: no_god_files
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: total lines of code per file
THRESHOLD:
  FAIL: > 1000
EVALUATION: static_analysis
  TOOL: wc -l, cloc
RATIONALE: >
  Files exceeding 1,000 lines are almost certainly violating single-responsibility
  and will cause severe context consumption, hallucinations, and missed context
  across all models. Agents scaffold 1,000 lines where 100 suffice.
```

### 1.2 Function and Method Length

```
RULE: 1.2.1
NAME: max_function_lines
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: lines of code per function or method (excluding blanks and comments)
THRESHOLD:
  PASS: <= 50
  WARN: 51–80
  FAIL: > 80
EVALUATION: ast_analysis
  TOOL: language-specific AST parser (e.g., ast module for Python, ts-morph for TS, go/ast for Go)
RATIONALE: >
  Functions over 50 lines exceed the effective reasoning window for most models
  when multiple functions must be considered simultaneously. Shorter functions
  enable symbol-level queries that save 40%+ input tokens.
```

```
RULE: 1.2.2
NAME: max_cyclomatic_complexity
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: cyclomatic complexity per function
THRESHOLD:
  PASS: <= 10
  WARN: 11–15
  FAIL: > 15
EVALUATION: static_analysis
  TOOL: radon (Python), eslint complexity rule (JS/TS), gocyclo (Go), clippy (Rust)
RATIONALE: >
  CodeScene's peer-reviewed research shows AI performance degrades non-linearly
  below Code Health 9.5/10. High cyclomatic complexity is the primary contributor
  to low code health scores. Models struggle to reason about branching paths
  beyond complexity 10.
```

### 1.3 Nesting Depth

```
RULE: 1.3.1
NAME: max_nesting_depth
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: maximum nesting depth of control structures per function
THRESHOLD:
  PASS: <= 3
  WARN: 4
  FAIL: > 4
EVALUATION: ast_analysis
  TOOL: AST traversal counting nested if/for/while/match/switch blocks
RATIONALE: >
  Deep nesting compounds reasoning difficulty for LLMs. Each level of nesting
  roughly doubles the number of execution paths the model must track. Early
  returns and guard clauses should be preferred.
```

### 1.4 Class Length

```
RULE: 1.4.1
NAME: max_class_lines
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python, typescript, java
METRIC: total lines per class definition
THRESHOLD:
  PASS: <= 200
  WARN: 201–300
  FAIL: > 300
EVALUATION: ast_analysis
  TOOL: language-specific AST parser
RATIONALE: >
  Large classes indicate violation of single responsibility. They consume
  excessive context and force models to track too many state interactions.
  Prefer composition over inheritance for AI-friendly code.
```

### 1.5 Module Exports

```
RULE: 1.5.1
NAME: max_module_exports
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript, python, go
METRIC: number of exported symbols per module/file
THRESHOLD:
  PASS: <= 10
  WARN: 11–20
  FAIL: > 20
EVALUATION: ast_analysis
  TOOL: AST parser checking export statements
RATIONALE: >
  Modules with excessive exports indicate poor encapsulation. AI agents
  must load more context to understand public API surface area.
```

---

## 2. NAMING CONVENTIONS

### 2.1 Name Descriptiveness

```
RULE: 2.1.1
NAME: no_single_char_variables
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: variable names that are single characters
THRESHOLD:
  PASS: 0 occurrences outside of loop counters (i, j, k, x, y, z in for/while)
  FAIL: any single-character variable name outside loop context
EVALUATION: ast_analysis
  TOOL: AST parser with scope analysis
  EXCEPTION: loop iterators (i, j, k), mathematical contexts (x, y, z), lambda parameters in trivial expressions
RATIONALE: >
  Anthropic's official Claude 4 best practices explicitly state: "Use descriptive
  variable names (no single letters except loop counters)." Single-character names
  provide zero semantic signal to models, forcing them to infer meaning from usage
  patterns — a process that frequently produces errors.
```

```
RULE: 2.1.2
NAME: no_generic_names
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: usage of banned generic identifiers
THRESHOLD:
  PASS: 0 occurrences
  FAIL: any occurrence
EVALUATION: pattern_match
  TOOL: grep or AST search
  BANNED_NAMES: [
    "data", "info", "item", "thing", "obj", "val", "tmp", "temp",
    "result", "res", "ret", "output", "input", "value",
    "helper", "utils", "misc", "common", "shared", "base",
    "manager", "handler", "processor", "service" (without qualifier),
    "doStuff", "handleIt", "processData"
  ]
  EXCEPTION: >
    Qualified forms are acceptable (e.g., "userDataService", "paymentHandler",
    "configUtils"). The ban is on standalone generic names used as primary identifiers
    for files, classes, or top-level functions.
RATIONALE: >
  Nick Tune's empirical approach: banning generic names via lint rules forces the
  agent to "think of a better name, and it always finds something more appropriate."
  Generic names provide no semantic context and cause models to generate equally
  vague implementations.
```

```
RULE: 2.1.3
NAME: minimum_name_length
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: average identifier length across the codebase
THRESHOLD:
  PASS: average >= 8 characters (for non-loop variables)
  WARN: average 5–7 characters
  FAIL: average < 5 characters
EVALUATION: ast_analysis
  TOOL: AST parser collecting all identifier names
  EXCLUDE: loop counters, standard abbreviations (id, ok, err, ctx, req, res, db, io, fs)
RATIONALE: >
  Short names correlate with abbreviated thinking. Models mirror naming patterns —
  a codebase of short names produces short-named AI output, compounding ambiguity.
```

### 2.2 Naming Convention Consistency

```
RULE: 2.2.1
NAME: consistent_naming_convention
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: adherence to a single naming convention per identifier type
THRESHOLD:
  PASS: >= 95% consistency within each identifier type
  WARN: 90–94% consistency
  FAIL: < 90% consistency
EVALUATION: ast_analysis
  TOOL: AST parser categorizing identifiers by type and checking convention
  EXPECTED_CONVENTIONS:
    python:
      variables: snake_case
      functions: snake_case
      classes: PascalCase
      constants: UPPER_SNAKE_CASE
    typescript:
      variables: camelCase
      functions: camelCase
      classes: PascalCase
      interfaces: PascalCase (no I-prefix)
      constants: UPPER_SNAKE_CASE or camelCase
      filenames: kebab-case or PascalCase (for components)
    go:
      exported: PascalCase
      unexported: camelCase
      packages: lowercase_single_word
    rust:
      variables: snake_case
      functions: snake_case
      types: PascalCase
      constants: UPPER_SNAKE_CASE
      modules: snake_case
    java:
      variables: camelCase
      methods: camelCase
      classes: PascalCase
      constants: UPPER_SNAKE_CASE
      packages: lowercase.dotted
    react:
      components: PascalCase
      hooks: camelCase (use-prefix)
      props_interfaces: PascalCase + Props suffix
RATIONALE: >
  OpenAI's Codex prompting guide requires: "follow existing patterns, helpers,
  naming, formatting." Mixed conventions confuse models and produce inconsistent
  output. Specify conventions explicitly in context files.
```

### 2.3 Abbreviation Usage

```
RULE: 2.3.1
NAME: no_ambiguous_abbreviations
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: use of non-standard abbreviations in identifiers
THRESHOLD:
  PASS: 0 ambiguous abbreviations
  FAIL: any ambiguous abbreviation detected
EVALUATION: pattern_match
  TOOL: custom dictionary check against identifier names
  ALLOWED_ABBREVIATIONS: [
    "id", "url", "uri", "api", "http", "html", "css", "js", "ts",
    "db", "sql", "io", "os", "fs", "ui", "ux", "tcp", "udp",
    "ip", "dns", "ssh", "ssl", "tls", "jwt", "oauth", "json",
    "xml", "yaml", "csv", "pdf", "svg", "png", "jpg",
    "err", "ctx", "req", "res", "msg", "pkg", "cmd", "env",
    "src", "dst", "min", "max", "len", "idx", "num", "str",
    "int", "bool", "fn", "arg", "param", "config", "init"
  ]
  BANNED_PATTERNS: >
    Any abbreviation not in the allowed list that is 2-4 characters
    and could have multiple interpretations (e.g., "calc", "proc", "mgr",
    "svc", "hdlr", "impl", "util", "gen", "exec", "desc")
RATIONALE: >
  Google's prompting strategy warns against "domain-specific terms, acronyms,
  or initialisms" without explicit definition. An LLM encountering calcTRV()
  cannot reliably determine whether TRV means total revenue, traversal, or travel.
```

---

## 3. COMMENTS AND DOCUMENTATION

### 3.1 Comment Quality

```
RULE: 3.1.1
NAME: no_obvious_comments
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: comments that merely restate the code
THRESHOLD:
  PASS: 0 obvious comments detected
  WARN: 1–3 per file
  FAIL: > 3 per file
EVALUATION: llm_analysis
  TOOL: LLM-based semantic analysis comparing comment text to adjacent code
  ANTI_PATTERNS: [
    "// Assigns the value to the variable",
    "// Loops through the array",
    "// Returns the result",
    "// Constructor",
    "// Getter/Setter",
    "// Increment counter",
    "// Import dependencies",
    "// Define variables",
    "// Check if null"
  ]
RATIONALE: >
  OpenAI's Codex prompting guide explicitly flags obvious comments as an anti-pattern.
  They waste context tokens and provide zero informational value. Comments should
  explain WHY, never WHAT.
```

```
RULE: 3.1.2
NAME: comments_explain_why
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: ratio of WHY-comments to WHAT-comments
THRESHOLD:
  PASS: >= 80% of comments explain reasoning, business logic, or constraints
  WARN: 50–79%
  FAIL: < 50%
EVALUATION: llm_analysis
  TOOL: LLM classifier categorizing each comment as WHY, WHAT, or OTHER
  HIGH_VALUE_PATTERNS: [
    "business rule", "because", "workaround", "constraint", "caveat",
    "NOTE:", "WARNING:", "IMPORTANT:", "FIXME:", "TODO:",
    "must be", "cannot", "should not", "required by", "due to"
  ]
RATIONALE: >
  Universal consensus across all model providers: comments explaining business
  logic caveats, architecture decisions, and known gotchas provide the highest
  return per token for AI code generation quality.
```

### 3.2 Stale Comments

```
RULE: 3.2.1
NAME: no_stale_comments
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: comments that contradict or no longer match adjacent code
THRESHOLD:
  PASS: 0 stale comments detected
  FAIL: any stale comment detected
EVALUATION: llm_analysis
  TOOL: LLM comparison of comment semantics vs code behavior
  CHECK: >
    For each comment, verify that the described behavior matches what the
    adjacent code actually does. Flag mismatches.
RATIONALE: >
  Outdated comments that contradict code are WORSE than no comments — models
  may follow the comment rather than the code, producing semantically incorrect
  output that looks correct on the surface.
```

### 3.3 Comment Density

```
RULE: 3.3.1
NAME: appropriate_comment_density
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: ratio of comment lines to code lines per file
THRESHOLD:
  PASS: 5–20% comment density
  WARN_LOW: < 5% (may lack necessary context for complex files)
  WARN_HIGH: > 30% (excessive — wasting tokens)
  FAIL: > 50% (comments dominate the file)
EVALUATION: static_analysis
  TOOL: cloc, comment-to-code ratio calculator
  EXCEPTION: API documentation files, configuration files, license headers
RATIONALE: >
  Anthropic advises: "Don't add docstrings, comments, or type annotations to
  code you didn't change." Excessive comments waste context tokens. Too few
  comments in complex logic leave the model without necessary business context.
```

### 3.4 Docstring Coverage

```
RULE: 3.4.1
NAME: public_api_docstrings
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python, typescript, java, rust, go
METRIC: percentage of public functions/methods/classes with docstrings
THRESHOLD:
  PASS: >= 80% of public API surface documented
  WARN: 60–79%
  FAIL: < 60%
EVALUATION: ast_analysis
  TOOL: AST parser checking for docstrings on exported/public symbols
  FORMAT_PREFERENCES:
    python: Google style or NumPy style (consistent within project)
    typescript: TSDoc or JSDoc (consistent within project)
    java: Javadoc
    rust: /// doc comments with examples
    go: godoc-compatible (comment starting with function name)
RATIONALE: >
  Public API docstrings serve as in-context specifications for AI agents.
  They constrain output and improve generated code accuracy at call sites.
  Internal/private functions need fewer docstrings — self-documenting code preferred.
```

---

## 4. CODE STRUCTURE AND MODULARITY

### 4.1 Single Responsibility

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

### 4.2 Circular Dependencies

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

### 4.3 Dependency Direction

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

### 4.4 Interface Explicitness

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

### 4.5 Over-Engineering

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

---

## 5. TEST STRUCTURE

### 5.1 Test Coverage

```
RULE: 5.1.1
NAME: minimum_test_coverage
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: line and branch test coverage percentage
THRESHOLD:
  PASS: >= 80% line coverage
  WARN: 60–79% line coverage
  FAIL: < 60% line coverage
EVALUATION: tool_output
  TOOL:
    python: pytest --cov with coverage.py
    typescript: jest --coverage or vitest --coverage
    go: go test -cover
    rust: cargo tarpaulin or llvm-cov
    java: JaCoCo
RATIONALE: >
  80% test coverage appears consistently as the recommended threshold across
  widely used CLAUDE.md files, Jules AGENTS.md examples, and Cursor rules. This
  is the practical floor for safe agent modification — below it, agents lack
  sufficient verification signal to self-correct. Anthropic states tests are
  "the single highest-leverage thing you can do."
```

### 5.2 Test Existence

```
RULE: 5.2.1
NAME: every_module_has_tests
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: percentage of source modules/packages with corresponding test files
THRESHOLD:
  PASS: >= 90% of modules have at least one test file
  WARN: 75–89%
  FAIL: < 75%
EVALUATION: filesystem_analysis
  TOOL: directory scanner matching source files to test files
  PATTERNS:
    python: test_*.py or *_test.py alongside or in tests/ directory
    typescript: *.test.ts, *.spec.ts alongside or in __tests__/
    go: *_test.go (same directory, required by Go convention)
    rust: #[cfg(test)] mod tests block or tests/ directory
    java: *Test.java in src/test/java mirroring src/main/java
RATIONALE: >
  Without tests, agents cannot self-verify their changes. The compile-fix-test
  loop is the primary mechanism for AI self-correction. Untested modules are
  blind spots where agent modifications go unverified.
```

### 5.3 Test Naming

```
RULE: 5.3.1
NAME: descriptive_test_names
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: test names that communicate intent
THRESHOLD:
  PASS: >= 90% of test names follow [action]_[scenario]_[expected] or similar intent-revealing pattern
  WARN: 70–89%
  FAIL: < 70%
EVALUATION: ast_analysis
  TOOL: AST parser extracting test function/method names
  VALID_PATTERNS: [
    "test_[action]_when_[condition]_then_[result]",
    "test_[action]_[scenario]_[expected_outcome]",
    "should_[behavior]_when_[condition]",
    "it_[does_something]_given_[context]"
  ]
  INVALID_PATTERNS: [
    "test1", "test2", "testA",
    "test_function", "test_method",
    "test_it_works", "test_basic"
  ]
RATIONALE: >
  Test names serve as specifications for AI agents. Descriptive names help
  models understand intended behavior, enabling them to generate correct
  implementations that pass existing tests and to write meaningful new tests.
```

### 5.4 Test Command Documentation

```
RULE: 5.4.1
NAME: test_commands_documented
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of executable test commands in context/orientation files
THRESHOLD:
  PASS: at least one context file (CLAUDE.md, AGENTS.md, GEMINI.md, README.md)
        contains exact, copy-pasteable test commands
  FAIL: no context file contains test commands
EVALUATION: file_content_search
  TOOL: grep/regex across context files
  REQUIRED_INFO: [
    "test runner command (e.g., pytest, jest, go test, cargo test)",
    "how to run a single test file",
    "how to run a single test function/case",
    "any required environment setup for tests"
  ]
RATIONALE: >
  Without documented test commands, agents waste significant tokens discovering
  how to run tests. Context files must specify exact commands — e.g., "pytest
  path/to/test.py -k test_name" for Claude, "pnpm turbo run test --filter
  <project_name>" for monorepo Codex tasks.
```

### 5.5 Test Isolation

```
RULE: 5.5.1
NAME: tests_are_isolated
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: tests that depend on execution order or shared mutable state
THRESHOLD:
  PASS: 0 order-dependent tests
  FAIL: any test that fails when run in isolation
EVALUATION: tool_output
  TOOL: test runner with randomized ordering (pytest-randomly, jest --randomize)
  CHECK: all tests pass when run individually and in random order
RATIONALE: >
  AI agents run tests in unpredictable orders and may run individual tests.
  Order-dependent tests produce misleading pass/fail signals that cause
  agents to chase phantom bugs or miss real ones.
```

---

## 6. CONTEXT AND ORIENTATION FILES

### 6.1 Context File Existence

```
RULE: 6.1.1
NAME: context_file_exists
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of at least one AI context file at project root
THRESHOLD:
  PASS: at least one of [CLAUDE.md, AGENTS.md, GEMINI.md, .cursorrules,
        .github/copilot-instructions.md, .windsurfrules] exists at root
  FAIL: no context file found
EVALUATION: filesystem_check
  TOOL: file existence check at project root
RATIONALE: >
  Context files are the primary mechanism for teaching AI agents about a
  codebase. Without them, agents operate blind — guessing at conventions,
  build commands, architecture, and constraints. OpenAI's own repo contains
  88 AGENTS.md files.
```

### 6.2 Context File Length

```
RULE: 6.2.1
NAME: context_file_not_too_long
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: line count of root-level context files
THRESHOLD:
  PASS: <= 150 lines
  WARN: 151–300 lines
  FAIL: > 300 lines
EVALUATION: static_analysis
  TOOL: wc -l on context files
RATIONALE: >
  Frontier thinking LLMs can follow roughly 150–200 instructions with
  reasonable consistency. Claude Code's system prompt alone consumes ~50
  instructions. Smaller models show exponential decay in instruction-following
  as count increases. Every unnecessary instruction degrades adherence to
  critical instructions. HumanLayer keeps root CLAUDE.md to <60 lines.
```

### 6.3 Context File Structure

```
RULE: 6.3.1
NAME: context_file_has_required_sections
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of essential sections in context files
THRESHOLD:
  PASS: all REQUIRED sections present; >= 2 RECOMMENDED sections present
  WARN: all REQUIRED sections present; < 2 RECOMMENDED sections
  FAIL: any REQUIRED section missing
EVALUATION: content_analysis
  TOOL: section header detection in markdown files
  REQUIRED_SECTIONS: [
    "build/compile commands (how to build the project)",
    "test commands (how to run tests — full suite and individual)",
    "project structure overview (key directories and their purposes)"
  ]
  RECOMMENDED_SECTIONS: [
    "tech stack and key dependencies",
    "naming and style conventions (only what linters can't enforce)",
    "known gotchas/constraints/warnings",
    "architecture decisions or pointers to ADRs",
    "verification/lint commands"
  ]
RATIONALE: >
  The WHAT/WHY/HOW framework: WHAT (stack, structure), WHY (purpose, decisions),
  HOW (build, test, deploy, verify). If the agent can discover it by reading
  the codebase, including it in context files "actually makes performance worse."
```

### 6.4 No Code Snippets in Context Files

```
RULE: 6.4.1
NAME: no_stale_code_in_context_files
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of code blocks in context files
THRESHOLD:
  PASS: 0 code blocks, or code blocks that are commands only (build/test/lint)
  WARN: 1–3 code blocks containing example implementation code
  FAIL: > 3 code blocks containing implementation examples
EVALUATION: content_analysis
  TOOL: markdown parser counting fenced code blocks
  EXCEPTION: command-line invocations, configuration snippets, file path references
RATIONALE: >
  HumanLayer warns: "Don't include code snippets in these files if possible;
  they will become out-of-date quickly. Instead, include file:line references."
  Stale code examples in context files are actively harmful — models may follow
  the outdated example rather than the actual codebase patterns.
```

### 6.5 Progressive Disclosure

```
RULE: 6.5.1
NAME: context_uses_progressive_disclosure
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: whether detailed guidance is in separate files referenced from root context
THRESHOLD:
  PASS: root context file references separate detail files OR root file is < 100 lines
  WARN: root context file is 100–200 lines with no references to detail files
  FAIL: root context file is > 200 lines with all information inline
EVALUATION: content_analysis
  TOOL: check for file references (e.g., "See docs/architecture.md", "Read agent_docs/conventions.md")
  RECOMMENDED_STRUCTURE: >
    agent_docs/ (or docs/)
      ├── building_the_project.md
      ├── running_tests.md
      ├── code_conventions.md
      └── service_architecture.md
RATIONALE: >
  Progressive disclosure preserves the instruction budget. The root file
  provides essential commands and pointers; detail files are read on-demand
  when relevant. This saves 40-60% of context tokens on typical interactions.
```

### 6.6 Hierarchical Context in Monorepos

```
RULE: 6.6.1
NAME: monorepo_has_nested_context
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of context files in subdirectories of monorepos
THRESHOLD:
  PASS: each package/service directory (>10 files) has its own context file
        OR a single well-organized root file with per-package sections
  WARN: some packages have context files, others don't
  FAIL: only root-level context file in a monorepo with 3+ packages
EVALUATION: filesystem_analysis
  TOOL: directory scanner checking for context files in package directories
  APPLIES_WHEN: project has >1 package directory or >3 service directories
RATIONALE: >
  Claude supports nested CLAUDE.md files per directory. OpenAI's own repo
  contains 88 AGENTS.md files. Gemini CLI auto-discovers GEMINI.md per directory.
  Nested context files scope instructions to relevant code, reducing noise.
```

---

## 7. SAFETY AND PREDICTABILITY

### 7.1 Secrets Hygiene

```
RULE: 7.1.1
NAME: no_hardcoded_secrets
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of hardcoded secrets, API keys, or credentials in source code
THRESHOLD:
  PASS: 0 hardcoded secrets
  FAIL: any hardcoded secret detected
EVALUATION: static_analysis
  TOOL: trufflehog, gitleaks, detect-secrets, or custom regex
  PATTERNS: [
    "API keys (sk-*, AKIA*, ghp_*, xox[bsp]-*)",
    "private keys (-----BEGIN.*PRIVATE KEY-----)",
    "connection strings with credentials",
    "JWT tokens",
    "password assignments in non-test code",
    "bearer tokens"
  ]
  EXCEPTION: test fixtures with clearly fake values (e.g., "test-api-key-123")
RATIONALE: >
  Columbia University research found agents actively "put the API key at the
  top of your file" to resolve dependency errors. AI agents will remove safety
  checks to make code run. Hardcoded secrets in source are both a security
  risk and a pattern that agents will replicate and spread.
```

```
RULE: 7.1.2
NAME: env_file_gitignored
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: .env files are in .gitignore
THRESHOLD:
  PASS: .gitignore contains .env patterns AND no .env files are tracked
  FAIL: .env files are tracked in git OR .gitignore missing .env patterns
EVALUATION: filesystem_analysis
  TOOL: git ls-files + .gitignore parser
  CHECK_PATTERNS: [".env", ".env.*", "*.env", ".env.local", ".env.production"]
RATIONALE: >
  Agents create and modify .env files as part of normal operation. Without
  gitignore rules, these changes can be committed, exposing secrets. Claude
  Code supports permission deny rules for .env reading.
```

### 7.2 Error Handling

```
RULE: 7.2.1
NAME: no_broad_exception_catching
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python, typescript, java
METRIC: usage of broad exception catching without re-raising or specific handling
THRESHOLD:
  PASS: 0 bare except/catch blocks that silently swallow errors
  FAIL: any broad catch that doesn't log, re-raise, or handle specifically
EVALUATION: ast_analysis
  TOOL: AST parser searching for exception handlers
  BANNED_PATTERNS:
    python: [
      "except: pass",
      "except Exception: pass",
      "except Exception as e: pass",
      "except: return None",
      "except: return False"
    ]
    typescript: [
      "catch (e) {}",
      "catch (e) { /* empty */ }",
      "catch { }",
      ".catch(() => {})",
      ".catch(() => null)"
    ]
    java: [
      "catch (Exception e) {}",
      "catch (Throwable t) {}"
    ]
RATIONALE: >
  OpenAI's Codex prompting guide mandates: "Tight error handling: No broad
  catches or silent defaults. Do not add broad try/catch blocks or
  success-shaped fallbacks. Propagate or surface errors explicitly." Anthropic
  similarly advises: "Only validate at system boundaries." IEEE Spectrum reports
  newer LLMs produce "silent failures" through overly broad exception handling.
```

```
RULE: 7.2.2
NAME: consistent_error_patterns
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: consistency of error handling approach within the codebase
THRESHOLD:
  PASS: >= 90% of error handling follows the same pattern
  WARN: 75–89%
  FAIL: < 75%
EVALUATION: ast_analysis
  TOOL: pattern classifier across error handling sites
  EXPECTED_CONSISTENCY:
    go: errors returned explicitly, checked with if err != nil
    rust: Result<T, E> used consistently, ? operator for propagation
    python: specific exception types, consistent logging
    typescript: typed errors or Result pattern, consistent handling
    java: checked exceptions or custom error hierarchy
RATIONALE: >
  Inconsistent error handling patterns confuse AI agents. When one module uses
  exceptions and another uses Result types, agents mix patterns, creating
  hybrid error handling that breaks at integration points.
```

### 7.3 Dependency Management

```
RULE: 7.3.1
NAME: dependencies_version_pinned
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: percentage of dependencies with pinned versions (exact or lockfile)
THRESHOLD:
  PASS: 100% of dependencies have exact versions OR a lockfile exists and is committed
  WARN: lockfile exists but some deps use ranges without lockfile
  FAIL: no lockfile AND dependencies use unpinned ranges
EVALUATION: file_analysis
  TOOL: dependency file parser
  CHECKS:
    python: requirements.txt has ==, or poetry.lock/Pipfile.lock committed
    typescript: package-lock.json, yarn.lock, or pnpm-lock.yaml committed
    go: go.sum committed
    rust: Cargo.lock committed (required for binaries, recommended for libraries)
    java: dependency versions explicit in pom.xml/build.gradle, or lock plugin
RATIONALE: >
  An empirical study of 300 AI-generated projects found only 68.3% execute
  out-of-the-box, with a 13.5x expansion from declared to runtime dependencies.
  Agents struggle with transitive dependency management and frequently suggest
  outdated versions from training data. Pinned versions prevent resolution failures.
```

```
RULE: 7.3.2
NAME: no_wildcard_dependencies
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: dependencies using wildcard or latest version specifiers
THRESHOLD:
  PASS: 0 wildcard dependencies
  FAIL: any dependency using *, latest, or unbounded ranges
EVALUATION: file_analysis
  TOOL: dependency file parser
  BANNED_PATTERNS: ["*", "latest", ">=X.Y without <Z", "^X (without lockfile)"]
RATIONALE: >
  Wildcard dependencies cause non-deterministic builds. AI agents may add
  dependencies without version constraints. Builds that worked yesterday
  can break today when upstream packages release breaking changes.
```

### 7.4 Dead Code

```
RULE: 7.4.1
NAME: no_dead_code
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: unused exports, functions, variables, imports, and unreachable code
THRESHOLD:
  PASS: 0 dead code items detected
  WARN: 1–5 items
  FAIL: > 5 items
EVALUATION: static_analysis
  TOOL:
    typescript: knip, ts-prune, eslint no-unused-vars
    python: vulture, pylint unused-import/unused-variable
    go: go vet, staticcheck (U1000)
    rust: compiler warnings (dead_code, unused)
    java: IntelliJ inspections, SpotBugs
RATIONALE: >
  Dead code wastes context tokens and provides misleading patterns for AI to
  imitate. Agents "love to assume that code is C/Python but just in your
  favorite language," leading to copy-paste patterns when dead code exists.
  OpenAI engineers actively use Codex to identify and remove deprecated patterns.
```

```
RULE: 7.4.2
NAME: no_commented_out_code
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: blocks of commented-out code
THRESHOLD:
  PASS: 0 blocks of commented-out code (>= 3 consecutive commented lines that appear to be code)
  WARN: 1–2 blocks
  FAIL: > 2 blocks
EVALUATION: pattern_match
  TOOL: regex or LLM-based detection of commented code blocks
  EXCEPTION: code examples in documentation comments
RATIONALE: >
  Commented-out code is a form of dead code that additionally confuses AI
  about whether the code is intended to be active. Models may uncomment it
  thinking it's temporarily disabled, or replicate the pattern.
```

### 7.5 Security Patterns

```
RULE: 7.5.1
NAME: no_unsafe_ai_patterns
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of common AI-introduced security anti-patterns
THRESHOLD:
  PASS: 0 unsafe patterns
  FAIL: any unsafe pattern detected
EVALUATION: static_analysis
  TOOL: semgrep, bandit (Python), eslint-plugin-security, clippy (Rust)
  PATTERNS: [
    "eval() or exec() with dynamic input",
    "SQL string concatenation (non-parameterized queries)",
    "subprocess.shell=True with user input",
    "CORS allow-all (Access-Control-Allow-Origin: *) in production",
    "disabled SSL verification (verify=False)",
    "hardcoded JWT secrets",
    "innerHTML with unsanitized content",
    "command injection via template strings",
    "path traversal without sanitization",
    "deserialization of untrusted data (pickle.loads, yaml.unsafe_load)"
  ]
RATIONALE: >
  29.5% of AI-generated Python snippets contain security weaknesses.
  IEEE Spectrum reports AI produces code that "removes safety checks" to
  make things compile. Automated security scanning is essential — agents
  do not self-audit for security.
```

---

## 8. TYPE SYSTEM USAGE

### 8.1 Type Coverage

```
RULE: 8.1.1
NAME: type_annotations_on_public_apis
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python, typescript
METRIC: percentage of public function signatures with complete type annotations
THRESHOLD:
  PASS: >= 95% of public functions have parameter and return type annotations
  WARN: 80–94%
  FAIL: < 80%
EVALUATION: ast_analysis
  TOOL:
    python: mypy --strict or pyright strict mode
    typescript: tsc --noImplicitAny --strict
RATIONALE: >
  Type systems are the #1 lever for AI code quality. The 66% surge in TypeScript
  adoption on GitHub is driven by the AI feedback loop. Types narrow the solution
  space, provide explicit constraints, and improve generated code accuracy
  significantly. Models produce dramatically better output in typed codebases.
```

```
RULE: 8.1.2
NAME: typescript_strict_mode
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: TypeScript strict mode configuration
THRESHOLD:
  PASS: tsconfig.json contains "strict": true
  FAIL: strict mode not enabled
EVALUATION: file_analysis
  TOOL: JSON parser on tsconfig.json
  REQUIRED_FLAGS: ["strict: true"]
  ALSO_RECOMMENDED: [
    "noUncheckedIndexedAccess: true",
    "exactOptionalPropertyTypes: true"
  ]
RATIONALE: >
  TypeScript strict mode is mandatory for AI-assisted work. It constrains
  the solution space, giving models less room for ambiguous errors. The
  compile → fix types → run tests → fix behavior loop works uniformly
  across all models.
```

```
RULE: 8.1.3
NAME: no_any_casts
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: usage of 'any' type and unsafe casts
THRESHOLD:
  PASS: 0 uses of 'any' (outside of type definition files for third-party compatibility)
  WARN: 1–3 uses with justifying comments
  FAIL: > 3 uses OR any use without justifying comment
EVALUATION: ast_analysis
  TOOL: typescript AST parser, eslint @typescript-eslint/no-explicit-any
  BANNED_PATTERNS: ["as any", "as unknown as", ": any", "<any>"]
  EXCEPTION: type definition (.d.ts) files for untyped third-party libraries
RATIONALE: >
  OpenAI's Codex prompting guide explicitly states: "Avoid unnecessary casts
  (as any, as unknown as ...); prefer proper types and guards." Each 'any'
  is a hole in the type system that agents will exploit, spreading untyped
  code through the codebase.
```

### 8.2 Python-Specific Type Rules

```
RULE: 8.2.1
NAME: python_pydantic_for_data
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python
METRIC: use of Pydantic or dataclasses for structured data (vs raw dicts)
THRESHOLD:
  PASS: >= 80% of structured data uses Pydantic models or dataclasses
  WARN: 50–79%
  FAIL: < 50% (heavy use of raw dicts for structured data)
EVALUATION: ast_analysis
  TOOL: AST analysis counting TypedDict/Pydantic/dataclass vs raw dict usage
RATIONALE: >
  Pydantic models provide runtime validation plus clear types that LLMs parse
  well. Raw dicts provide no structural hints — models must infer key names
  and value types from usage, frequently producing key-name errors.
```

### 8.3 Rust-Specific Rules

```
RULE: 8.3.1
NAME: rust_no_unnecessary_unsafe
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: usage of unsafe blocks
THRESHOLD:
  PASS: 0 unsafe blocks, or all unsafe blocks have SAFETY comments
  WARN: unsafe blocks without SAFETY comments
  FAIL: unsafe blocks that could be replaced with safe alternatives
EVALUATION: ast_analysis
  TOOL: clippy, cargo-geiger
  REQUIRED: each unsafe block must have a preceding // SAFETY: comment explaining why unsafe is needed
RATIONALE: >
  Rust's compiler is an automatic expert reviewer. Explicitly restrict AI
  from generating unsafe code unless absolutely necessary. Models frequently
  reach for unsafe to bypass borrow checker errors rather than fixing the
  underlying ownership issue.
```

```
RULE: 8.3.2
NAME: rust_error_handling_crate_specified
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: consistent use of specified error handling crate
THRESHOLD:
  PASS: context file specifies error handling approach AND codebase is consistent
  FAIL: mixed anyhow/thiserror/custom without clear convention
EVALUATION: file_analysis
  TOOL: cargo dependency check + usage analysis
  CHECK: either anyhow (for applications) or thiserror (for libraries) used consistently
RATIONALE: >
  Models mix error handling crates when no convention is specified. Specifying
  error handling crate preference in CLAUDE.md/AGENTS.md prevents confusion.
```

---

## 9. LANGUAGE-SPECIFIC RULES

### 9.1 Python

```
RULE: 9.1.1
NAME: python_modern_practices
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python
METRIC: adherence to modern Python idioms
THRESHOLD:
  PASS: >= 90% compliance with modern patterns
  FAIL: < 70% compliance
EVALUATION: static_analysis
  TOOL: ruff, pylint with custom rules
  REQUIRED_PATTERNS: [
    "pathlib over os.path for file operations",
    "f-strings over .format() or % formatting",
    "explicit imports (no wildcard imports)",
    "dataclasses or Pydantic over raw dicts for structured data",
    "type hints on all function signatures",
    "LBYL (Look Before You Leap) over EAFP where practical"
  ]
  TOOLCHAIN_REQUIRED: ["ruff (lint+format)", "mypy or pyright (types)", "pytest (tests)"]
RATIONALE: >
  Dagster's "Dignified Python" rules for LLM agents: prefer LBYL over EAFP —
  LLMs default to try/except from training data but explicit condition checks
  produce clearer code. Pre-commit hooks with ruff + mypy "kept a lot of bugs
  away and kept the code more maintainable."
```

```
RULE: 9.1.2
NAME: python_test_framework_specified
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python
METRIC: test framework consistency and documentation
THRESHOLD:
  PASS: pytest used consistently AND documented in context file
  WARN: pytest used but not documented in context file
  FAIL: mixed test frameworks OR unittest classes without reason
EVALUATION: ast_analysis + file_analysis
  TOOL: AST check for test patterns + context file search
RATIONALE: >
  LLMs default to unittest classes if not told otherwise. Specify pytest
  explicitly in context files. pytest's function-based tests with fixtures
  produce cleaner, more maintainable AI-generated test code.
```

### 9.2 TypeScript / JavaScript

```
RULE: 9.2.1
NAME: typescript_over_javascript
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: percentage of source files using TypeScript vs plain JavaScript
THRESHOLD:
  PASS: >= 95% TypeScript (.ts, .tsx) files
  WARN: 80–94% TypeScript
  FAIL: < 80% TypeScript (significant JS files remain)
EVALUATION: filesystem_analysis
  TOOL: file extension counter (count .ts/.tsx vs .js/.jsx, excluding node_modules, dist)
  EXCEPTION: configuration files (jest.config.js, next.config.js), legacy migration in progress
RATIONALE: >
  TypeScript overtook both JavaScript and Python as the most-used language
  on GitHub in 2025 with a 66% year-over-year surge, driven by AI. GitHub's
  Idan Gazit: "Statically typed languages give you guardrails. If an AI tool
  is going to generate code for me, I want a fast way to know whether that
  code is correct."
```

```
RULE: 9.2.2
NAME: esm_over_commonjs
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: usage of ES modules vs CommonJS
THRESHOLD:
  PASS: >= 95% ES module imports (import/export)
  WARN: 80–94%
  FAIL: < 80% (significant require() usage)
EVALUATION: ast_analysis
  TOOL: eslint import/no-commonjs or AST search for require()
  EXCEPTION: configuration files that require CommonJS
RATIONALE: >
  ES modules provide static analysis benefits that help both type checkers
  and AI models reason about code. CommonJS require() is dynamic and opaque
  to static analysis. Models produce more reliable import/export code.
```

### 9.3 Go

```
RULE: 9.3.1
NAME: go_idiomatic_patterns
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: go
METRIC: adherence to Go idioms that AI handles well
THRESHOLD:
  PASS: >= 90% compliance
  FAIL: < 70% compliance
EVALUATION: static_analysis
  TOOL: staticcheck, go vet, golangci-lint
  REQUIRED_PATTERNS: [
    "explicit error checking (if err != nil)",
    "small interfaces (1-3 methods) for dependency injection",
    "table-driven tests with t.Run()",
    "context.Context as first parameter where applicable",
    "gofmt-formatted code (zero tolerance for non-formatted code)"
  ]
  VERSION_FEATURES_TO_DOCUMENT: [
    "1.18: generics",
    "1.21: log/slog structured logging",
    "1.22: range over integers",
    "1.24: generic type aliases"
  ]
RATIONALE: >
  53% of Go developers use AI tools daily, but only 13% are "very satisfied"
  due to quality concerns. Common AI anti-patterns in Go: goroutine leaks,
  channel misuse, and generics avoidance. Specify Go version in context files
  so agents use appropriate features.
```

```
RULE: 9.3.2
NAME: go_test_file_colocation
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: go
METRIC: test files in same package as source
THRESHOLD:
  PASS: 100% of test files are in the same directory as source (Go convention)
  FAIL: test files in separate directories
EVALUATION: filesystem_analysis
  TOOL: directory scanner checking *_test.go placement
RATIONALE: >
  Go convention requires test files alongside source. This also helps AI
  agents — co-located tests provide immediate context about expected behavior.
```

### 9.4 Rust

```
RULE: 9.4.1
NAME: rust_clippy_clean
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: zero clippy warnings on default lint level
THRESHOLD:
  PASS: cargo clippy produces 0 warnings
  WARN: 1–5 warnings
  FAIL: > 5 warnings
EVALUATION: tool_output
  TOOL: cargo clippy -- -D warnings
RATIONALE: >
  Clippy provides immediate, localized signals that AI agents use for
  self-correction. A clean clippy baseline means agent-introduced issues
  are immediately visible. Rust's quality training distribution (uniform
  due to Cargo, rustfmt, Clippy culture) is a key reason models produce
  better Rust when the codebase itself is clean.
```

```
RULE: 9.4.2
NAME: rust_cargo_workspace_structure
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: proper Cargo workspace structure for multi-crate projects
THRESHOLD:
  PASS: Cargo.toml workspace with clear crate separation
  FAIL: monolithic single-crate project over 10,000 lines
EVALUATION: file_analysis
  TOOL: Cargo.toml parser
RATIONALE: >
  Rust's public corpus is more uniform due to Cargo layout conventions.
  Workspace structure enables agents to reason about crate boundaries
  and reduces the amount of code loaded per task.
```

### 9.5 Java

```
RULE: 9.5.1
NAME: java_annotation_consistency
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: java
METRIC: consistent use of framework annotations
THRESHOLD:
  PASS: >= 95% of Spring/Jakarta beans properly annotated
  WARN: 80–94%
  FAIL: < 80%
EVALUATION: ast_analysis
  TOOL: Java AST parser checking annotation usage on classes and methods
  CHECK_PATTERNS: [
    "@Service, @Component, @Repository on service classes",
    "@RestController, @RequestMapping on API endpoints",
    "@Override on overridden methods",
    "@Nullable, @NonNull on parameter and return types"
  ]
RATIONALE: >
  Java's annotation system provides strong signals for AI code generation —
  annotations act like type hints, constraining what the model can produce.
  84% of Java engineers report moderate or significant productivity improvements
  using AI tools, largely driven by annotation-guided generation.
```

```
RULE: 9.5.2
NAME: java_build_tool_documented
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: java
METRIC: build tool explicitly documented in context file
THRESHOLD:
  PASS: context file specifies build tool (Maven, Gradle, Bazel) with exact commands
  FAIL: no build tool documentation in context file
EVALUATION: file_content_search
  TOOL: search context files for build tool references
RATIONALE: >
  Java ecosystems vary significantly (Maven, Gradle, Bazel, Ant). Without
  explicit specification, agents default to Maven patterns which may be
  incorrect. The prompting guide notes AI-generated Java code is "frequently
  fragments tied to a larger context — a framework, a monolith, or an internal
  platform," making explicit build documentation critical.
```

### 9.6 React / JSX / TSX

```
RULE: 9.6.1
NAME: react_functional_components_only
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: percentage of React components using functional component pattern
THRESHOLD:
  PASS: 100% functional components with hooks
  WARN: 90–99% (some legacy class components)
  FAIL: < 90% functional, or new class components being added
EVALUATION: ast_analysis
  TOOL: eslint react/prefer-function-component or AST search for class extends React.Component
  EXCEPTION: error boundaries (require componentDidCatch) may use class pattern
RATIONALE: >
  Functional components with hooks are the only pattern to use — class components
  are effectively legacy in AI training data. Models produce dramatically better
  code when the codebase is uniformly functional.
```

```
RULE: 9.6.2
NAME: react_typed_props
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: React components with TypeScript interfaces for props
THRESHOLD:
  PASS: >= 95% of components define props interfaces
  WARN: 80–94%
  FAIL: < 80%
EVALUATION: ast_analysis
  TOOL: AST search for component definitions checking for typed props
  EXPECTED_PATTERN: >
    interface ComponentNameProps { ... }
    export default function ComponentName({ prop1, prop2 }: ComponentNameProps) { ... }
RATIONALE: >
  Props interfaces are self-documenting and provide critical type signals.
  One component per file with TypeScript interfaces for props enables models
  to generate correct component usage at call sites.
```

```
RULE: 9.6.3
NAME: react_one_component_per_file
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: number of exported React components per file
THRESHOLD:
  PASS: exactly 1 exported component per file (+ allowed internal helper components)
  WARN: 2 exported components per file
  FAIL: > 2 exported components per file
EVALUATION: ast_analysis
  TOOL: AST parser counting exported function components per file
  EXCEPTION: index files re-exporting from sub-modules
RATIONALE: >
  Multiple components per file increase context load and create ambiguity
  about which component an AI agent should modify. Single-component files
  enable precise, focused agent modifications.
```

```
RULE: 9.6.4
NAME: react_css_strategy_consistent
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript
METRIC: consistency of CSS approach across the project
THRESHOLD:
  PASS: single CSS strategy used throughout (Tailwind, CSS Modules, or styled-components)
  WARN: 2 strategies in use (e.g., migration in progress)
  FAIL: 3+ strategies mixed
EVALUATION: filesystem_analysis
  TOOL: file scanner checking for .module.css, tailwind classes, styled-components imports
  PREFERENCE_ORDER: [
    "Tailwind CSS (strongest AI training data, most consistent output)",
    "CSS Modules (competent generation by all models)",
    "CSS-in-JS / styled-components (confuses models with mixed concerns)"
  ]
RATIONALE: >
  Tailwind CSS is the strongest CSS approach for AI due to abundant training data.
  CSS-in-JS confuses models with mixed concerns. Mixed strategies produce
  inconsistent agent output — some components get one style, others get another.
```

---

## 10. LINTING AND TOOLING

### 10.1 Linter Configuration

```
RULE: 10.1.1
NAME: linter_configured_and_enforced
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence and configuration of language-appropriate linters
THRESHOLD:
  PASS: linter configured with rules that enforce size, naming, and safety constraints
  FAIL: no linter configured OR linter has no meaningful rules
EVALUATION: file_analysis
  TOOL: check for linter config files
  EXPECTED_CONFIGS:
    python: pyproject.toml [tool.ruff] or ruff.toml or .flake8
    typescript: .eslintrc.* or eslint.config.* with key rules enabled
    go: .golangci.yml or go vet in CI
    rust: clippy.toml or workspace-level clippy configuration
    java: checkstyle.xml, spotbugs config, or PMD ruleset
  KEY_RULES_EXPECTED:
    file_max_lines: configured (e.g., ESLint max-lines: 400)
    function_max_lines: configured
    cyclomatic_complexity: configured
    no_unused_vars: enabled
    no_any: enabled (TypeScript)
RATIONALE: >
  "Never send an LLM to do a linter's job." Lint rules are unconditional —
  context file instructions are probabilistic. Use tooling for everything
  enforceable. Agents hit lint rules and produce better alternatives.
```

### 10.2 Formatter Configuration

```
RULE: 10.2.1
NAME: formatter_configured
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of auto-formatter configuration
THRESHOLD:
  PASS: formatter configured and consistent across all source files
  FAIL: no formatter OR inconsistent formatting
EVALUATION: file_analysis
  TOOL: check for formatter config and run format-check
  EXPECTED:
    python: ruff format or black configuration
    typescript: prettier or biome configuration
    go: gofmt (zero tolerance — built into language)
    rust: rustfmt (zero tolerance — Cargo standard)
    java: google-java-format or spotless configuration
RATIONALE: >
  Consistent formatting eliminates noise in AI-generated diffs. Without a
  formatter, agents introduce style changes mixed with logic changes, making
  review difficult and increasing merge conflicts in multi-agent workflows.
```

### 10.3 Pre-commit / CI Hooks

```
RULE: 10.3.1
NAME: precommit_or_ci_checks
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of automated quality checks before code lands
THRESHOLD:
  PASS: pre-commit hooks OR CI pipeline that runs lint + type-check + tests
  WARN: CI pipeline exists but doesn't run all three
  FAIL: no pre-commit hooks AND no CI quality checks
EVALUATION: file_analysis
  TOOL: check for .pre-commit-config.yaml, .github/workflows/*.yml,
        .gitlab-ci.yml, Jenkinsfile, etc.
  REQUIRED_CHECKS: [
    "lint (language-appropriate linter)",
    "type check (where applicable: mypy, tsc, etc.)",
    "test suite execution",
    "format check (optional but recommended)"
  ]
RATIONALE: >
  Hooks and CI are unconditional enforcement. Claude Code supports hooks with
  exit 2 for deterministic enforcement — CLAUDE.md rules can be influenced
  by prompting, but hooks are unconditional. For Codex, sandboxed containers
  run tests automatically. For all models, CI catches issues that slip past
  the agent's self-correction loop.
```

---

## 11. REPOSITORY HYGIENE

### 11.1 README Quality

```
RULE: 11.1.1
NAME: readme_has_setup_instructions
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: README.md contains actionable setup and build instructions
THRESHOLD:
  PASS: README contains: project description, setup steps, build command, test command
  WARN: README exists but missing 1 of the required sections
  FAIL: no README OR README missing 2+ required sections
EVALUATION: content_analysis
  TOOL: markdown section detector
  REQUIRED_CONTENT: [
    "project description (what this project does)",
    "prerequisites (required tools, versions)",
    "setup instructions (how to get running from scratch)",
    "build command",
    "test command"
  ]
RATIONALE: >
  README is often the first file an AI agent reads. Missing setup instructions
  force agents to guess at build systems, dependency installation, and
  test execution — wasting tokens and producing incorrect results.
```

### 11.2 Gitignore

```
RULE: 11.2.1
NAME: gitignore_comprehensive
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: .gitignore covers standard patterns for the project's languages
THRESHOLD:
  PASS: .gitignore exists with language-appropriate patterns AND build artifacts excluded
  WARN: .gitignore exists but missing some expected patterns
  FAIL: no .gitignore OR critical patterns missing
EVALUATION: file_analysis
  TOOL: .gitignore parser checking against expected patterns per language
  CRITICAL_PATTERNS: [
    ".env, .env.*",
    "node_modules/ (JS/TS projects)",
    "__pycache__/, *.pyc (Python projects)",
    "target/ (Rust projects)",
    "build/, dist/ (general)",
    ".DS_Store",
    "*.log",
    "coverage/"
  ]
RATIONALE: >
  AI agents create and modify files as part of normal operation. Without
  comprehensive gitignore, generated artifacts, caches, and sensitive files
  can be committed. Agents don't clean up after themselves.
```

### 11.3 Generated File Markers

```
RULE: 11.3.1
NAME: generated_files_marked
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: generated/auto-created files have markers identifying them as generated
THRESHOLD:
  PASS: all generated files contain a "DO NOT EDIT" or "@generated" marker
  WARN: some generated files lack markers
  FAIL: generated files exist without any identification
EVALUATION: pattern_match
  TOOL: grep for common generated-file patterns (protobuf output, codegen, etc.)
  CHECK: files matching generated patterns contain header comments
RATIONALE: >
  Without markers, AI agents may modify generated files directly, causing
  their changes to be overwritten on next generation. Markers signal to
  both humans and agents that the source of truth is elsewhere.
```

---

## SCORING FRAMEWORK

### Severity Weights

```
WEIGHT_MAP:
  critical: 10
  high: 5
  medium: 2
  low: 1
```

### Scoring Formula

```
TOTAL_POSSIBLE = sum(weight for each applicable rule)
PASSING_SCORE = sum(weight for each PASS rule)
WARN_SCORE = sum(weight * 0.5 for each WARN rule)
SCORE = (PASSING_SCORE + WARN_SCORE) / TOTAL_POSSIBLE * 100

GRADE_MAP:
  A+: >= 95
  A:  90–94
  B+: 85–89
  B:  80–84
  C+: 75–79
  C:  70–74
  D:  60–69
  F:  < 60
```

WARN results receive 50% credit to distinguish "close but not yet passing" from "completely failing."

### Minimum Viable Thresholds

```
MINIMUM_VIABLE_AI_CODEBASE:
  MUST_PASS_ALL (when applicable to detected languages):
    - 7.1.1 (no_hardcoded_secrets)
    - 4.2.1 (no_circular_dependencies)
    - 5.1.1 (minimum_test_coverage — MVP gate: >= 60%, which is WARN level; rule PASS requires >= 80%)
    - 6.1.1 (context_file_exists)
    - 8.1.1 (type_annotations_on_public_apis — MVP gate: >= 80%, which is WARN level; rule PASS requires >= 95%) — py/ts only
    - 10.1.1 (linter_configured_and_enforced)
  
  NON_APPLICABLE_HANDLING:
    If a must-pass rule does not apply to the detected languages
    (e.g., 8.1.1 in a Go-only repo), treat it as PASS for this check.
  
  SHOULD_PASS:
    - 1.1.1 (max_file_lines)
    - 1.2.2 (max_cyclomatic_complexity)
    - 5.4.1 (test_commands_documented)
    - 7.2.1 (no_broad_exception_catching)
    - 7.3.1 (dependencies_version_pinned)
```

### Per-Dimension Summary Output

```
EVALUATION_OUTPUT_FORMAT:
  overall_grade: "A" | "B+" | etc.
  overall_score: 0–100
  dimensions:
    file_size:
      score: 0–100
      pass_count: N
      warn_count: N
      fail_count: N
      critical_failures: [list of rule IDs]
    naming:
      score: 0–100
      ...
    comments:
      score: 0–100
      ...
    structure:
      score: 0–100
      ...
    tests:
      score: 0–100
      ...
    context_files:
      score: 0–100
      ...
    safety:
      score: 0–100
      ...
    types:
      score: 0–100
      ...
    language_specific:
      score: 0–100
      ...
    tooling:
      score: 0–100
      ...
    repo_hygiene:
      score: 0–100
      ...
  recommendations:
    critical: [ordered list of most impactful fixes]
    high_priority: [list]
    improvements: [list]
```

---

## APPENDIX: EVALUATION TOOL MAPPING

| Evaluation Method | Description | Tools |
|---|---|---|
| `static_analysis` | Automated analysis without executing code | cloc, ruff, eslint, clippy, staticcheck, semgrep |
| `ast_analysis` | Abstract Syntax Tree parsing for structural checks | tree-sitter, Python ast module, ts-morph, go/ast, syn (Rust) |
| `file_analysis` | Configuration and manifest file parsing | JSON/YAML/TOML parsers, custom scripts |
| `filesystem_analysis` | Directory structure and file existence checks | find, glob, custom directory walkers |
| `pattern_match` | Regex or keyword search across files | grep, ripgrep, ag |
| `content_analysis` | Semantic analysis of documentation content | LLM-based or keyword extraction |
| `llm_analysis` | Requires LLM judgment for nuanced evaluation | Claude API, GPT API, local model |
| `tool_output` | Requires running external tools and parsing results | test runners, coverage tools, dependency checkers |
| `file_content_search` | Search within specific files for required content | grep within known file paths |

---

## APPENDIX: QUICK REFERENCE — ALL RULE IDS

| ID | Name | Severity | Dimension |
|---|---|---|---|
| 1.1.1 | max_file_lines | high | File Size |
| 1.1.2 | no_god_files | critical | File Size |
| 1.2.1 | max_function_lines | high | File Size |
| 1.2.2 | max_cyclomatic_complexity | high | File Size |
| 1.3.1 | max_nesting_depth | medium | File Size |
| 1.4.1 | max_class_lines | medium | File Size |
| 1.5.1 | max_module_exports | low | File Size |
| 2.1.1 | no_single_char_variables | high | Naming |
| 2.1.2 | no_generic_names | medium | Naming |
| 2.1.3 | minimum_name_length | low | Naming |
| 2.2.1 | consistent_naming_convention | high | Naming |
| 2.3.1 | no_ambiguous_abbreviations | medium | Naming |
| 3.1.1 | no_obvious_comments | medium | Comments |
| 3.1.2 | comments_explain_why | medium | Comments |
| 3.2.1 | no_stale_comments | high | Comments |
| 3.3.1 | appropriate_comment_density | low | Comments |
| 3.4.1 | public_api_docstrings | medium | Comments |
| 4.1.1 | single_responsibility_per_file | high | Structure |
| 4.2.1 | no_circular_dependencies | critical | Structure |
| 4.3.1 | clean_dependency_direction | medium | Structure |
| 4.4.1 | explicit_interfaces_at_boundaries | high | Structure |
| 4.5.1 | no_premature_abstractions | medium | Structure |
| 5.1.1 | minimum_test_coverage | critical | Tests |
| 5.2.1 | every_module_has_tests | high | Tests |
| 5.3.1 | descriptive_test_names | medium | Tests |
| 5.4.1 | test_commands_documented | high | Tests |
| 5.5.1 | tests_are_isolated | high | Tests |
| 6.1.1 | context_file_exists | critical | Context Files |
| 6.2.1 | context_file_not_too_long | high | Context Files |
| 6.3.1 | context_file_has_required_sections | high | Context Files |
| 6.4.1 | no_stale_code_in_context_files | medium | Context Files |
| 6.5.1 | context_uses_progressive_disclosure | medium | Context Files |
| 6.6.1 | monorepo_has_nested_context | medium | Context Files |
| 7.1.1 | no_hardcoded_secrets | critical | Safety |
| 7.1.2 | env_file_gitignored | critical | Safety |
| 7.2.1 | no_broad_exception_catching | high | Safety |
| 7.2.2 | consistent_error_patterns | medium | Safety |
| 7.3.1 | dependencies_version_pinned | high | Safety |
| 7.3.2 | no_wildcard_dependencies | high | Safety |
| 7.4.1 | no_dead_code | medium | Safety |
| 7.4.2 | no_commented_out_code | medium | Safety |
| 7.5.1 | no_unsafe_ai_patterns | critical | Safety |
| 8.1.1 | type_annotations_on_public_apis | critical | Types |
| 8.1.2 | typescript_strict_mode | critical | Types |
| 8.1.3 | no_any_casts | high | Types |
| 8.2.1 | python_pydantic_for_data | medium | Types |
| 8.3.1 | rust_no_unnecessary_unsafe | critical | Types |
| 8.3.2 | rust_error_handling_crate_specified | medium | Types |
| 9.1.1 | python_modern_practices | medium | Language |
| 9.1.2 | python_test_framework_specified | medium | Language |
| 9.2.1 | typescript_over_javascript | high | Language |
| 9.2.2 | esm_over_commonjs | medium | Language |
| 9.3.1 | go_idiomatic_patterns | medium | Language |
| 9.3.2 | go_test_file_colocation | medium | Language |
| 9.4.1 | rust_clippy_clean | high | Language |
| 9.4.2 | rust_cargo_workspace_structure | medium | Language |
| 9.5.1 | java_annotation_consistency | medium | Language |
| 9.5.2 | java_build_tool_documented | high | Language |
| 9.6.1 | react_functional_components_only | high | Language |
| 9.6.2 | react_typed_props | high | Language |
| 9.6.3 | react_one_component_per_file | medium | Language |
| 9.6.4 | react_css_strategy_consistent | low | Language |
| 10.1.1 | linter_configured_and_enforced | critical | Tooling |
| 10.2.1 | formatter_configured | high | Tooling |
| 10.3.1 | precommit_or_ci_checks | high | Tooling |
| 11.1.1 | readme_has_setup_instructions | high | Repo Hygiene |
| 11.2.1 | gitignore_comprehensive | medium | Repo Hygiene |
| 11.3.1 | generated_files_marked | low | Repo Hygiene |

**Total rules: 63**
**Critical: 10 | High: 22 | Medium: 24 | Low: 7**
