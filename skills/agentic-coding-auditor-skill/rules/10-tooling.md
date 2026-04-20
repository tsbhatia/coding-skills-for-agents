# Linting and Tooling Rules

**Dimension:** Linting and Tooling

---

## 10.1.1 linter_configured_and_enforced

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

---

## 10.2.1 formatter_configured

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

---

## 10.3.1 precommit_or_ci_checks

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
