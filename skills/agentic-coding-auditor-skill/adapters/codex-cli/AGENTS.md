# Agentic Code Auditor

When asked to audit, evaluate, or assess this codebase for AI/LLM readiness, follow this workflow. Evaluate the codebase against the rules below and produce a scored report.

## Audit Modes

- **Full audit** (default): evaluate all rules below
- **Quick audit** ("quick audit", "critical only"): evaluate only critical-severity rules applicable to detected languages (1.1.2, 4.2.1, 5.1.1, 6.1.1, 7.1.1, 7.1.2, 7.5.1, 8.1.1 [py/ts], 8.1.2 [ts], 8.3.1 [rust], 10.1.1)
- **Differential audit** ("audit changed files"): run `git diff --name-only <ref>`, apply rules to changed files only
- **Dimension audit** ("audit tests"): evaluate only the specified dimension

## Workflow

### 1. Discovery

Run these commands to profile the project:

```bash
find . -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/vendor/*' -not -path '*/dist/*' -not -path '*/build/*' -not -path '*/target/*' \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.go' -o -name '*.rs' -o -name '*.java' \) | head -200
ls package.json pyproject.toml requirements.txt go.mod Cargo.toml pom.xml build.gradle 2>/dev/null
ls CLAUDE.md AGENTS.md GEMINI.md .cursorrules .windsurfrules .github/copilot-instructions.md 2>/dev/null
ls tsconfig.json .eslintrc* eslint.config.* .pre-commit-config.yaml 2>/dev/null
ls .auditignore audit-report.json 2>/dev/null
```

If `.auditignore` exists, parse it: each line is a rule ID to suppress (SKIP suppressed, excluded from scoring). Lines starting with `#` are comments. Format: `RULE_ID` or `RULE_ID:GLOB_PATTERN` or `DIMENSION.*`. Also check for inline suppression (`// audit-ignore RULE_ID`) in the first 5 lines of each file.

If `audit-report.json` exists, load it as baseline. After the report, append a Progress section: list improvements (FAIL->PASS, WARN->PASS), regressions (PASS->FAIL), and unchanged failures with score delta.

If monorepo detected (multiple package.json), audit each package separately, produce per-package scores, then calculate aggregate score weighted by package size (lines of code). Cross-package rules (4.2.1 circular deps, 4.3.1 dep direction, 6.6.1 nested context) apply across the whole monorepo.

### 2. Evaluate Rules

For each rule below, check the codebase and record PASS/WARN/FAIL/SKIP with evidence.

**Rule dependencies**: if 6.1.1 fails, auto-SKIP 6.2.1/6.3.1/6.4.1/6.5.1. If 10.1.1 fails, auto-SKIP linter tool_output rules. If 10.2.1 fails, auto-SKIP formatter tool_output rules. If 5.4.1 fails, auto-SKIP 5.1.1 tool_output mode. If 8.1.2 fails, auto-SKIP 8.1.3. Evaluate prerequisites first; mark dependents as SKIP (dependency: [prereq_id] failed).

### 3. Score and Report

Use severity weights (critical=10, high=5, medium=2, low=1). WARN results receive 50% credit. Score = (passing_weight + warn_weight * 0.5) / total_weight * 100.
Grade: A+ >=95, A 90-94, B+ 85-89, B 80-84, C+ 75-79, C 70-74, D 60-69, F <60.

Report format: overall grade, minimum viable checks, dimension scores table, issues with fixes.

### 4. Fix Offer

After the report, ask which issues to fix: all critical, all critical+high, pick specific, save as baseline (`audit-report.json`), or skip.

---

## Rules Reference

### Dimension 1: File Size (7 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 1.1.1 | max_file_lines | high | PASS: <=300, WARN: 301-500, FAIL: >500 LOC (excl blanks/comments) |
| 1.1.2 | no_god_files | critical | FAIL: >1000 LOC |
| 1.2.1 | max_function_lines | high | PASS: <=50, WARN: 51-80, FAIL: >80 LOC |
| 1.2.2 | max_cyclomatic_complexity | high | PASS: <=10, WARN: 11-15, FAIL: >15 |
| 1.3.1 | max_nesting_depth | medium | PASS: <=3, WARN: 4, FAIL: >4 |
| 1.4.1 | max_class_lines | medium | PASS: <=200, WARN: 201-300, FAIL: >300 (py,ts,java) |
| 1.5.1 | max_module_exports | low | PASS: <=10, WARN: 11-20, FAIL: >20 (ts,py,go) |

Check: `find . -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/vendor/*' \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' -o -name '*.go' -o -name '*.rs' -o -name '*.java' \) -exec wc -l {} + | sort -rn | head -20`

### Dimension 2: Naming (5 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 2.1.1 | no_single_char_variables | high | 0 outside loop counters |
| 2.1.2 | no_generic_names | medium | 0 standalone generics (data, info, utils, helper, handler, etc.) |
| 2.1.3 | minimum_name_length | low | avg >=8 chars for non-loop vars |
| 2.2.1 | consistent_naming_convention | high | >=95% consistency per identifier type |
| 2.3.1 | no_ambiguous_abbreviations | medium | 0 non-standard abbreviations |

Check: `rg '\b[a-z]\s*=' --type py --type ts --type js -l | head -10` and `find . -not -path '*/node_modules/*' \( -name 'utils.*' -o -name 'helpers.*' -o -name 'misc.*' -o -name 'common.*' \) | head -10`

### Dimension 3: Comments (5 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 3.1.1 | no_obvious_comments | medium | 0 obvious comments (restating code) |
| 3.1.2 | comments_explain_why | medium | >=80% WHY-comments |
| 3.2.1 | no_stale_comments | high | 0 stale comments |
| 3.3.1 | appropriate_comment_density | low | 5-20% comment-to-code ratio |
| 3.4.1 | public_api_docstrings | medium | >=80% public functions documented (py,ts,java,rust,go) |

Check: sample 5-10 files, read comments, classify as WHY/WHAT/stale. Include confidence (high/medium/low) for all subjective and heuristic findings (not just llm_analysis).

### Dimension 4: Structure (5 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 4.1.1 | single_responsibility_per_file | high | 1 responsibility per file |
| 4.2.1 | no_circular_dependencies | critical | 0 circular deps |
| 4.3.1 | clean_dependency_direction | medium | unidirectional flow |
| 4.4.1 | explicit_interfaces_at_boundaries | high | >=90% boundaries use interfaces (ts,java,go,rust) |
| 4.5.1 | no_premature_abstractions | medium | <10% single-implementor abstractions |

Check: `npx madge --circular --extensions ts,tsx,js,jsx . 2>/dev/null` (use `.` not `src/` — detect actual source root). For Python, trace import chains manually or use `pydeps`; relative imports alone are not cycles.

### Dimension 5: Tests (5 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 5.1.1 | minimum_test_coverage | critical | PASS: >=80%, WARN: 60-79%, FAIL: <60% |
| 5.2.1 | every_module_has_tests | high | >=90% modules have test files |
| 5.3.1 | descriptive_test_names | medium | >=90% follow action_scenario_expected |
| 5.4.1 | test_commands_documented | high | test commands in context/readme files |
| 5.5.1 | tests_are_isolated | high | 0 order-dependent tests |

Check: `find . -not -path '*/node_modules/*' \( -name '*_test.*' -o -name '*.test.*' -o -name '*.spec.*' -o -name 'test_*' \) | head -30`

### Dimension 6: Context Files (6 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 6.1.1 | context_file_exists | critical | at least one AI context file at root |
| 6.2.1 | context_file_not_too_long | high | PASS: <=150 lines, WARN: 151-300, FAIL: >300 |
| 6.3.1 | context_file_has_required_sections | high | must have: build, test, structure sections |
| 6.4.1 | no_stale_code_in_context_files | medium | 0 implementation code blocks (commands OK) |
| 6.5.1 | context_uses_progressive_disclosure | medium | root file references detail files or <100 lines |
| 6.6.1 | monorepo_has_nested_context | medium | per-package context files (if monorepo) |

Check: `wc -l CLAUDE.md AGENTS.md GEMINI.md README.md 2>/dev/null`

### Dimension 7: Safety (9 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 7.1.1 | no_hardcoded_secrets | critical | 0 secrets in source |
| 7.1.2 | env_file_gitignored | critical | .env in .gitignore, not tracked |
| 7.2.1 | no_broad_exception_catching | high | 0 silent catches (py,ts,java) |
| 7.2.2 | consistent_error_patterns | medium | >=90% same error pattern |
| 7.3.1 | dependencies_version_pinned | high | lockfile committed or versions pinned |
| 7.3.2 | no_wildcard_dependencies | high | 0 wildcard/latest deps |
| 7.4.1 | no_dead_code | medium | <=5 unused items |
| 7.4.2 | no_commented_out_code | medium | <=2 commented code blocks |
| 7.5.1 | no_unsafe_ai_patterns | critical | 0 unsafe patterns (eval, SQL concat, etc.) |

Check: `rg '(sk-|AKIA|ghp_|xox[bsp]-)' --type-not md -l 2>/dev/null` and `rg '\.env' .gitignore && git ls-files '*.env' '.env*' 2>/dev/null` (7.1.2 requires BOTH .gitignore patterns AND no tracked .env files) and `ls *lock* 2>/dev/null`

### Dimension 8: Types (3 rules, py/ts only — skip for other languages)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 8.1.1 | type_annotations_on_public_apis | critical | >=95% typed public functions (py,ts) |
| 8.1.2 | typescript_strict_mode | critical | tsconfig strict: true (ts only) |
| 8.1.3 | no_any_casts | high | 0 uses of `any` (ts only) |

Check: `rg '"strict":\s*true' tsconfig.json 2>/dev/null` and `rg 'as any|: any' --type ts -c 2>/dev/null`

### Dimension 9: Language-Specific

**Python** (if detected):
| 8.2.1 | python_pydantic_for_data | medium | >=80% structured data uses Pydantic/dataclasses |
| 9.1.1 | python_modern_practices | medium | pathlib, f-strings, type hints, no wildcard imports |
| 9.1.2 | python_test_framework_specified | medium | pytest used consistently and documented |

**TypeScript/React** (if detected):
| 9.2.1 | typescript_over_javascript | high | >=95% .ts/.tsx files |
| 9.2.2 | esm_over_commonjs | medium | >=95% import/export (no require) |
| 9.6.1 | react_functional_components_only | high | 100% functional components |
| 9.6.2 | react_typed_props | high | >=95% components define props interfaces |
| 9.6.3 | react_one_component_per_file | medium | 1 exported component per file |
| 9.6.4 | react_css_strategy_consistent | low | single CSS strategy |

**Go** (if detected):
| 9.3.1 | go_idiomatic_patterns | medium | error checking, small interfaces, table tests |
| 9.3.2 | go_test_file_colocation | medium | *_test.go in same directory |

**Rust** (if detected):
| 8.3.1 | rust_no_unnecessary_unsafe | critical | unsafe blocks have SAFETY comments |
| 8.3.2 | rust_error_handling_crate_specified | medium | consistent anyhow/thiserror |
| 9.4.1 | rust_clippy_clean | high | 0 clippy warnings |
| 9.4.2 | rust_cargo_workspace_structure | medium | workspace for multi-crate |

**Java** (if detected):
| 9.5.1 | java_annotation_consistency | medium | >=95% proper annotations |
| 9.5.2 | java_build_tool_documented | high | build tool in context file |

### Dimension 10: Tooling (3 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 10.1.1 | linter_configured_and_enforced | critical | linter with meaningful rules |
| 10.2.1 | formatter_configured | high | auto-formatter configured |
| 10.3.1 | precommit_or_ci_checks | high | pre-commit or CI runs lint+types+tests |

Check: `ls .eslintrc* eslint.config.* .pre-commit-config.yaml .github/workflows/*.yml 2>/dev/null`

### Dimension 11: Repo Hygiene (3 rules)

| ID | Name | Sev | Threshold |
|----|------|-----|-----------|
| 11.1.1 | readme_has_setup_instructions | high | description, setup, build, test in README |
| 11.2.1 | gitignore_comprehensive | medium | .gitignore covers .env, build artifacts, caches |
| 11.3.1 | generated_files_marked | low | generated files have @generated or DO NOT EDIT |

Check: `head -50 README.md` and `cat .gitignore`

---

## Minimum Viable Thresholds

Must pass ALL (when applicable): 7.1.1, 4.2.1, 5.1.1 (>=60%), 6.1.1, 8.1.1 (>=80%, py/ts only), 10.1.1

If a must-pass rule does not apply to detected languages (e.g., 8.1.1 in a Go repo), treat as PASS.

## Exclusions

Always exclude: node_modules/, vendor/, dist/, build/, target/, .git/, generated files.
For large codebases, sample 15-20 files per language.
Include confidence (high/medium/low) for all heuristic, sampled, or tool-fallback evaluations.
