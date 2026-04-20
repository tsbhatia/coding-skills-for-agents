# Python-Specific Rules

**Dimension:** Type System / Language-Specific

---

## 8.2.1 python_pydantic_for_data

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

---

## 9.1.1 python_modern_practices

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

---

## 9.1.2 python_test_framework_specified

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
