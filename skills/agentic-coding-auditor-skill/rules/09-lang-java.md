# Java-Specific Rules

**Dimension:** Language-Specific

---

## 9.5.1 java_annotation_consistency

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

---

## 9.5.2 java_build_tool_documented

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
