# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.4] - 2026-03-04

### Added

- **Medium**: Local workflow validator script at `scripts/validate-workflows.ps1` with non-zero exit on failures (YAML parse when `ConvertFrom-Yaml` is available, structural lint fallback otherwise)

### Fixed

- **Critical**: GitHub Action now enforces a critical gate and fails CI on critical check failures (`exit 1`) instead of only posting a PR comment
- **High**: GitHub Action file-size checks now include JavaScript/JSX files consistently with discovery scope
- **High**: GitHub Action now validates `.env` hygiene as required by rule 7.1.2 (both ignore pattern presence and no tracked `.env*` files)
- **Medium**: `workflow_dispatch` mode input (`full`, `quick`, `differential`) is now implemented and used to scope audited files
- **Low**: README GitHub Action description aligned with current CI behavior and documented local validator usage

### Changed

- `.gitignore` expanded from minimal patterns to a comprehensive baseline (logs, build outputs, caches, IDE files, language artifacts)

## [1.0.3] - 2026-03-04

### Fixed

- **Low**: Claude UI adapter quick-audit wording now matches all other adapters: "critical-severity rules applicable to detected languages" (was missing applicability qualifier)

## [1.0.2] - 2026-03-04

### Fixed

- **High**: Discovery `find` command in Cursor Codex adapter now uses `\( ... \)` grouping — without it, path exclusions only applied to the first `-name` predicate, poisoning language detection from ignored directories
- **Medium**: "10 critical rules" replaced with "critical-severity rules applicable to detected languages" across all adapters — actual count is 11 (7 universal + 4 language-specific) and varies by project
- **Medium**: 5.1.1 minimum-viable wording clarified as "MVP gate: >=60%" distinct from rule PASS threshold (>=80%) to avoid implementer confusion
- **Low**: Python circular dependency AST script now handles `from . import x` (bare relative imports where `node.module` is None) — previously missed intra-package cycles

## [1.0.1] - 2026-03-04

### Fixed

- **Critical**: Minimum-viable checks now applicability-aware — 8.1.1 (py/ts only) treated as PASS for Go/Rust/Java repos instead of false-failing
- **Critical**: GitHub Action `audit.yml` variable shadowing bug — `const context` renamed to `const hasContext` to avoid shadowing the injected `context` object
- **High**: WARN results now receive 50% credit in scoring formula instead of being treated identically to FAIL
- **High**: 7.1.2 `env_file_gitignored` check now verifies both `.gitignore` patterns AND no tracked `.env` files (was only checking `.gitignore`)
- **High**: Circular dependency detection improved — Python check no longer conflates relative imports with cycles; TypeScript/JS check uses `.` instead of hardcoded `src/`
- **High**: JavaScript files now included in all concrete check commands (file size, naming, comment density) — previously several checks targeted only `.py`/`.ts`
- **Medium**: Confidence levels now required for all heuristic/sampled evaluations, not just `llm_analysis` rules
- **Medium**: Tool fallback evaluations must note confidence impact on affected rules
- **Medium**: Codex CLI adapter dead external references inlined — suppression, baseline, monorepo, and dependency info now self-contained
- **Low**: Example report now includes "Save as baseline" option (5 options, was 4)
- **Low**: `.windsurfrules` added to Codex CLI discovery phase

### Changed

- Scoring formula updated across all adapters and canonical sources: `SCORE = (PASS_weight + WARN_weight * 0.5) / TOTAL_weight * 100`
- Minimum viable thresholds updated across all adapters with applicability note

## [1.0.0] - 2026-03-03

### Added

- **63 audit rules** across 11 dimensions: file size, naming, comments, structure, tests, context files, safety, types, language-specific, tooling, repo hygiene
- **Scoring framework** with severity weights (critical=10, high=5, medium=2, low=1), letter grades (A+ through F), and minimum viable checks
- **Progressive disclosure** rule chunking: 17 dimension/language files loaded on-demand to save 55-65% context tokens
- **5 platform adapters**: Cursor (Opus/Codex/Gemini), Claude CLI, Claude UI, Codex CLI, VS Code Copilot
- **3 model optimizations**: Claude Opus 4.6 (deep reasoning, parallel subagents), Codex 5.3 (tool-first, shell commands), Gemini 3.1 Pro (structured templates)
- **4 audit modes**: full, quick (critical only), differential (changed files), dimension-specific
- **6 auto-fix templates**: context file, linter, formatter, TypeScript strict, gitignore, pre-commit/CI
- **Confidence levels** (high/medium/low) for subjective llm_analysis findings
- **Custom rules** extension point (`rules/custom/`) with schema and guidelines
- **JSON report schema** for machine-readable output
- **GitHub Action** (`.github/workflows/audit.yml`) for automated PR quick-audits
- **Few-shot example report** anchoring output format quality
- **Test fixtures**: passing (TypeScript, expected A+) and failing (JavaScript, expected F) codebases
- **Suppression mechanism** via `.auditignore` for gradual adoption
- **Baseline tracking** to save and compare audit scores over time
- **Monorepo support** with per-package scoping and score aggregation
- **Rule dependency graph** with auto-SKIP cascading
- Repository governance and policy files
