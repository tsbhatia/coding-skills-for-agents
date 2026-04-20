# TypeScript and React Rules

**Dimension:** Language-Specific

---

## 9.2.1 typescript_over_javascript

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

## 9.2.2 esm_over_commonjs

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

## 9.6.1 react_functional_components_only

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

## 9.6.2 react_typed_props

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

## 9.6.3 react_one_component_per_file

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

## 9.6.4 react_css_strategy_consistent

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
