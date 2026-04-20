# Type System Rules

> **Dimension**: Type System Usage
> **Source**: AI/LLM Codebase Evaluation Rules v1.0.0

---

## 8.1 Type Coverage (General)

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
