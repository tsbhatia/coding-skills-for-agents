# File and Function Size Rules

Rules for the **File and Function Size** dimension. Schema: RULE, NAME, SEVERITY, APPLIES_TO_MODELS, APPLIES_TO_LANGUAGES, METRIC, THRESHOLD, EVALUATION, RATIONALE.

## 1.1.1 max_file_lines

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

## 1.1.2 no_god_files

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

## 1.2.1 max_function_lines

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

## 1.2.2 max_cyclomatic_complexity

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

## 1.3.1 max_nesting_depth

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

## 1.4.1 max_class_lines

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

## 1.5.1 max_module_exports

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
