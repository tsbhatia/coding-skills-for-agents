# Comments and Documentation Rules

Rules for the **Comments and Documentation** dimension. Each rule follows the schema: RULE, NAME, SEVERITY, APPLIES_TO_MODELS, APPLIES_TO_LANGUAGES, METRIC, THRESHOLD, EVALUATION, RATIONALE.

---

## 3.1.1 no_obvious_comments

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

---

## 3.1.2 comments_explain_why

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

---

## 3.2.1 no_stale_comments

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

---

## 3.3.1 appropriate_comment_density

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

---

## 3.4.1 public_api_docstrings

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
