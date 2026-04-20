# Test Structure Rules

> **Dimension**: Test Structure
> **Source**: AI/LLM Codebase Evaluation Rules v1.0.0

---

## 5.1 Test Coverage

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

## 5.2 Test Existence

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

## 5.3 Test Naming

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

## 5.4 Test Command Documentation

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

## 5.5 Test Isolation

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
