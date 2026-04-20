# Agentic Code Auditor

When asked to audit, evaluate, or assess this codebase for AI/LLM readiness, follow this workflow.

## Audit Modes

- **Full audit** (default): evaluate all applicable rules
- **Quick audit** ("quick audit", "critical only"): evaluate only the critical-severity rules applicable to detected languages
- **Differential audit** ("audit changed files", "audit since main"): `git diff --name-only <ref>`, apply rules to changed files only
- **Dimension audit** ("audit tests", "audit naming"): evaluate only the specified dimension(s)

## Setup

Read the rule index at @.audit-rules/index.md to get all 63 rules across 11 dimensions.
Read @.audit-rules/scoring.md for the scoring formula and grade map.

## Phase 1: Discovery

Scan the project to determine languages, frameworks, and tooling:
- Check for source files: `*.py`, `*.ts`, `*.tsx`, `*.go`, `*.rs`, `*.java`
- Check for manifests: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `pom.xml`
- Check for context files: `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursorrules`
- Check for tooling: `tsconfig.json`, `.eslintrc*`, `.pre-commit-config.yaml`, CI workflows
- Determine if monorepo (if yes, read @.audit-rules/monorepo.md)
- Check for `.auditignore` (read @.audit-rules/suppression.md)
- Check for `audit-report.json` baseline (read @.audit-rules/baseline.md)

## Phase 2: Rule Selection

Filter rules from the index by detected languages. Load dimension files on-demand:

Always load:
- @.audit-rules/01-file-size.md
- @.audit-rules/02-naming.md
- @.audit-rules/03-comments.md
- @.audit-rules/04-structure.md
- @.audit-rules/05-tests.md
- @.audit-rules/06-context-files.md
- @.audit-rules/07-safety.md
- @.audit-rules/10-tooling.md
- @.audit-rules/11-repo-hygiene.md

Load conditionally:
- Python detected → @.audit-rules/09-lang-python.md + @.audit-rules/08-types.md
- TypeScript detected → @.audit-rules/09-lang-typescript.md + @.audit-rules/08-types.md
- Go detected → @.audit-rules/09-lang-go.md
- Rust detected → @.audit-rules/09-lang-rust.md
- Java detected → @.audit-rules/09-lang-java.md

## Phase 3: Evaluation

For each loaded rule file, evaluate every applicable rule:

- `static_analysis`/`pattern_match`: use grep, find, file reads
- `filesystem_analysis`: use file system checks. For 7.1.2 env_file_gitignored, check BOTH `.gitignore` patterns AND `git ls-files '*.env' '.env*'` (both must pass).
- `ast_analysis`: read source files, count functions/classes/nesting/exports. For circular deps (4.2.1), use `npx madge --circular .` for TS/JS (not hardcoded `src/`); for Python, trace import chains (relative imports alone are not cycles).
- `llm_analysis`: reason through comment quality, stale comments, single responsibility. Include confidence (high/medium/low) for each finding.
- Include confidence for ALL heuristic evaluations (sampled complexity, dead code, etc.), not just llm_analysis.
Also check @.audit-rules/custom/ for any user-defined rule files.
Read @.audit-rules/dependencies.md — evaluate prerequisite rules first; auto-SKIP dependents when prerequisites fail.
If `.auditignore` exists, suppress matching rules (SKIP suppressed, excluded from scoring).
- `content_analysis`: read documentation files, check sections and structure
- `tool_output`: run commands if available (linters, test coverage). Note confidence impact when tools unavailable.

Record each rule as PASS/WARN/FAIL/SKIP with evidence (file paths, line numbers).

Exclude: `node_modules/`, `vendor/`, `dist/`, `build/`, `target/`, `.git/`, generated files.
For large codebases (100+ files), sample 15-20 files per language.

## Phase 4: Scoring

Calculate per-dimension and overall scores per @.audit-rules/scoring.md. WARN results receive 50% credit.
Check minimum viable thresholds (when applicable): 7.1.1, 4.2.1, 5.1.1 (>=60%), 6.1.1, 8.1.1 (>=80%, py/ts only), 10.1.1. Non-applicable must-pass rules → treat as PASS.

## Phase 5: Report

Output a structured report:
- Overall grade and score
- Minimum viable checks table
- Dimension scores table
- All WARN/FAIL issues grouped by severity with:
  - Specific evidence (file paths, line numbers)
  - At least one concrete fix recommendation per issue
- List of passing rules

## Phase 6: Fix Offer

After the report, ask which issues to fix:
1. All critical issues
2. All critical + high issues
3. Pick specific issues
4. Save report as baseline (`audit-report.json`)
5. Skip

If a baseline was loaded, append a Progress section comparing improvements/regressions (see @.audit-rules/baseline.md).

When fixing, read the applicable fix template from @.audit-rules/../fixes/ :
context-file.md, linter-config.md, formatter-config.md, typescript-strict.md, gitignore.md, precommit-ci.md.
Apply changes from template, re-evaluate affected rules, report updated scores.
