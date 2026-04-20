---
name: code-auditor-gemini
description: Audit any codebase for AI/LLM readiness against 63 rules across 11 dimensions. Generates a scored report with actionable fixes. Use when the user asks to audit, evaluate, or assess a codebase for AI readiness, agent readiness, code health, or code quality.
---

# Agentic Code Auditor

Evaluate a codebase for AI/LLM readiness. Produce a structured, scored audit report with fix recommendations.

## Audit Modes

Determine the audit mode from the user's request:

| Mode | Trigger Phrases | Behavior |
|------|----------------|----------|
| Full (default) | "audit this codebase" | Evaluate all applicable rules |
| Quick | "quick audit", "critical only" | Evaluate only the critical-severity rules applicable to detected languages |
| Differential | "audit changed files", "audit since main" | Run `git diff --name-only <ref>`, apply rules only to changed files |
| Dimension | "audit tests", "audit naming" | Evaluate only the specified dimension(s) |

For non-full modes, adjust Phase 2 accordingly. Scoring applies only to evaluated rules.

## Phase 1: Discovery

**Goal**: Build a technology profile of the project.

**Steps**:
1. Search for source files by extension: `.py`, `.ts`, `.tsx`, `.js`, `.go`, `.rs`, `.java`
2. Check for manifests: `package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `pom.xml`
3. Check for context files: `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`
4. Check for tooling: `tsconfig.json`, `.eslintrc*`, `eslint.config.*`, `.pre-commit-config.yaml`, CI configs
5. Check for monorepo structure: multiple `package.json` files or independent service directories
6. Check for `.auditignore` (suppression file) — see [rules/suppression.md](rules/suppression.md)
7. Check for `audit-report.json` (baseline) — see [rules/baseline.md](rules/baseline.md)

If monorepo detected, read [rules/monorepo.md](rules/monorepo.md) for per-package scoping.

**Expected output** (record internally):

```
Languages: [python, typescript, ...]
Frameworks: [react, fastapi, ...]
Context files: [CLAUDE.md, ...]
Is monorepo: true/false
Test framework: [pytest, jest, ...]
Build tool: [npm, poetry, cargo, ...]
```

## Phase 2: Rule Selection

Read [rules/index.md](rules/index.md).

**Decision matrix** — load these files based on detected languages:

| Detected Language | Load These Files |
|-------------------|-----------------|
| Any | 01-file-size, 02-naming, 03-comments, 04-structure, 05-tests, 06-context-files, 07-safety, 10-tooling, 11-repo-hygiene, custom/*.md (if any), [dependencies.md](rules/dependencies.md) |
| Python | [09-lang-python.md](rules/09-lang-python.md), [08-types.md](rules/08-types.md) |
| TypeScript | [09-lang-typescript.md](rules/09-lang-typescript.md), [08-types.md](rules/08-types.md) |
| Go | [09-lang-go.md](rules/09-lang-go.md) |
| Rust | [09-lang-rust.md](rules/09-lang-rust.md) |
| Java | [09-lang-java.md](rules/09-lang-java.md) |

## Phase 3: Evaluation

For each dimension, read the rule file, then evaluate every applicable rule. Produce structured results.

### Dimension evaluation template

For each dimension, follow this pattern:

1. Read the dimension file (e.g., [rules/01-file-size.md](rules/01-file-size.md))
2. For each rule in the file:
   - Apply the evaluation method specified in the rule
   - Collect evidence (file paths, line numbers, counts)
   - Determine result: PASS / WARN / FAIL / SKIP
3. Record results in this format:

```
[RULE_ID] [RULE_NAME] — [RESULT]
  Evidence: [specific findings]
  Files: [affected file paths with line numbers]
```

### Evaluation methods

**static_analysis / filesystem_analysis / pattern_match**:
- Use Grep to search for patterns
- Use Glob to find files
- Run shell commands for counts (`wc -l`, `find`, etc.)

**ast_analysis**:
- Read source files and analyze structure
- Count functions, classes, nesting, exports
- Sample 10-20 files per language for large codebases

**llm_analysis** (include confidence: high/medium/low for each finding):
- Read files and apply judgment
- For comment quality (3.1.1, 3.1.2): classify comments as WHY vs WHAT
- For stale comments (3.2.1): compare comment to adjacent code
- For single responsibility (4.1.1): identify distinct concerns per file

Include **confidence** for all heuristic evaluations — not just llm_analysis. This applies to sampled complexity/nesting estimates, dead code detection, and any rule where tooling was unavailable.

**content_analysis**:
- Read context/documentation files
- Check for required sections, code blocks, file references

**filesystem_analysis** (e.g., 7.1.2 env_file_gitignored):
- Check BOTH `.gitignore` patterns AND `git ls-files '*.env' '.env*'` — both conditions must pass

**tool_output**:
- Run tool commands if available (linters, test coverage)
- Parse output for results
- Mark as SKIP if tools unavailable; note confidence impact on dependent rules
- If prerequisite rule failed (e.g., 10.1.1), auto-SKIP with `dependency: [prereq_id] failed`

**suppression** (check before evaluating each rule):
- Parse `.auditignore` for rule IDs and glob patterns
- Check first 5 lines of each file for `// audit-ignore RULE_ID` inline comments
- Suppressed rules → SKIP (suppressed), excluded from scoring

### Dimension checklist

Evaluate in this order, reading each rule file:

| # | Dimension | Rule File | Rules |
|---|-----------|-----------|-------|
| 1 | File Size | [01-file-size.md](rules/01-file-size.md) | 1.1.1, 1.1.2, 1.2.1, 1.2.2, 1.3.1, 1.4.1, 1.5.1 |
| 2 | Naming | [02-naming.md](rules/02-naming.md) | 2.1.1, 2.1.2, 2.1.3, 2.2.1, 2.3.1 |
| 3 | Comments | [03-comments.md](rules/03-comments.md) | 3.1.1, 3.1.2, 3.2.1, 3.3.1, 3.4.1 |
| 4 | Structure | [04-structure.md](rules/04-structure.md) | 4.1.1, 4.2.1, 4.3.1, 4.4.1, 4.5.1 |
| 5 | Tests | [05-tests.md](rules/05-tests.md) | 5.1.1, 5.2.1, 5.3.1, 5.4.1, 5.5.1 |
| 6 | Context | [06-context-files.md](rules/06-context-files.md) | 6.1.1, 6.2.1, 6.3.1, 6.4.1, 6.5.1, 6.6.1 |
| 7 | Safety | [07-safety.md](rules/07-safety.md) | 7.1.1, 7.1.2, 7.2.1, 7.2.2, 7.3.1, 7.3.2, 7.4.1, 7.4.2, 7.5.1 |
| 8 | Types | [08-types.md](rules/08-types.md) | 8.1.1, 8.1.2, 8.1.3 |
| 9 | Language | per-language file | varies |
| 10 | Tooling | [10-tooling.md](rules/10-tooling.md) | 10.1.1, 10.2.1, 10.3.1 |
| 11 | Hygiene | [11-repo-hygiene.md](rules/11-repo-hygiene.md) | 11.1.1, 11.2.1, 11.3.1 |

## Phase 4: Scoring

Read [rules/scoring.md](rules/scoring.md).

Calculate scores using this process:

1. For each dimension: `(sum(PASS weights) + sum(WARN weights * 0.5)) / sum(applicable weights) * 100`
2. For overall score, apply same formula across all rules
3. Map score to grade: A+ (>=95), A (90-94), B+ (85-89), B (80-84), C+ (75-79), C (70-74), D (60-69), F (<60)
4. Check minimum viable thresholds (when applicable): 7.1.1, 4.2.1, 5.1.1 (>=60%), 6.1.1, 8.1.1 (>=80%, py/ts only), 10.1.1. Non-applicable must-pass rules → treat as PASS.

## Phase 5: Report

Generate the audit report in this exact structure:

```
# AI Readiness Audit Report

## Overall: [GRADE] ([SCORE]/100)

## Minimum Viable Checks

| Rule | Name | Result |
|------|------|--------|
| 7.1.1 | no_hardcoded_secrets | PASS/FAIL |
| 4.2.1 | no_circular_dependencies | PASS/FAIL |
| 5.1.1 | minimum_test_coverage (MVP gate: >=60%) | PASS/FAIL |
| 6.1.1 | context_file_exists | PASS/FAIL |
| 8.1.1 | type_annotations_on_public_apis (py/ts only) | PASS/FAIL/N/A |
| 10.1.1 | linter_configured_and_enforced | PASS/FAIL |

Non-applicable must-pass rules (e.g., 8.1.1 in a Go/Rust/Java repo) → treat as PASS.

## Dimension Scores

| Dimension | Score | Pass | Warn | Fail | Skip |
|-----------|-------|------|------|------|------|
| File Size | X | N | N | N | N |
| Naming | X | N | N | N | N |
| Comments | X | N | N | N | N |
| Structure | X | N | N | N | N |
| Tests | X | N | N | N | N |
| Context | X | N | N | N | N |
| Safety | X | N | N | N | N |
| Types | X | N | N | N | N |
| Language | X | N | N | N | N |
| Tooling | X | N | N | N | N |
| Hygiene | X | N | N | N | N |

## Issues

### Critical
For each critical FAIL:
- **[Rule ID] [Name]**: [evidence] → Fix: [recommendation]

### High Priority
For each high FAIL/WARN:
- **[Rule ID] [Name]**: [evidence] → Fix: [recommendation]

### Medium
For each medium FAIL/WARN:
- **[Rule ID] [Name]**: [evidence] → Fix: [recommendation]

### Low
For each low FAIL/WARN:
- **[Rule ID] [Name]**: [evidence] → Fix: [recommendation]

## Passing Rules
[Bulleted list of all passing rules]
```

For every WARN or FAIL, provide at least one concrete fix recommendation with specific file paths and actions.

## Phase 6: Fix Offer

After the report, present this prompt:

> Found [N] issues ([X] critical, [Y] high, [Z] medium, [W] low). Options:
> 1. Fix all critical issues
> 2. Fix all critical + high issues
> 3. Pick specific issues to fix
> 4. Save report as baseline (`audit-report.json`)
> 5. Skip fixes

If a baseline was loaded, append a **Progress** section comparing improvements/regressions. See [rules/baseline.md](rules/baseline.md).

When fixing, read the applicable fix template:

| Issue | Template |
|-------|----------|
| No context file | [fixes/context-file.md](fixes/context-file.md) |
| No linter | [fixes/linter-config.md](fixes/linter-config.md) |
| No formatter | [fixes/formatter-config.md](fixes/formatter-config.md) |
| TS not strict | [fixes/typescript-strict.md](fixes/typescript-strict.md) |
| Gitignore gaps | [fixes/gitignore.md](fixes/gitignore.md) |
| No CI/hooks | [fixes/precommit-ci.md](fixes/precommit-ci.md) |

Apply changes from template. For structural fixes, describe the plan before executing. After fixes, re-evaluate affected rules and report updated scores.

## Example Report

For expected output format, see [fixes/example-report.md](fixes/example-report.md).

## Exclusions

Always exclude from analysis: `node_modules/`, `vendor/`, `dist/`, `build/`, `target/`, `.git/`, generated files.

For large codebases (100+ files), sample 15-20 representative files per language.

Mark rules as SKIP when required tooling is unavailable, with explanation.
