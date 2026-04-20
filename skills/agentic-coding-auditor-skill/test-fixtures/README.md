# Test Fixtures

Two example codebases for validating the auditor skill.

## `passing/`

A clean TypeScript calculator API that should score A or A+ across all dimensions:
- Context file (CLAUDE.md) with build/test/lint commands
- TypeScript strict mode enabled
- Small, focused files with clear naming
- Tests for every module with descriptive names
- JSDoc on public APIs
- Linter + formatter configured
- Proper .gitignore
- No secrets, no dead code, no obvious comments

## `failing/`

A deliberately bad JavaScript codebase that should score D or F:
- No context file
- JavaScript instead of TypeScript (no types)
- Hardcoded API key (sk-...)
- eval() usage (unsafe AI pattern)
- Single-char variable names, generic file names (utils.js)
- Deeply nested code (4+ levels)
- Obvious comments ("// Format the date")
- Commented-out code blocks
- Bare exception catching
- Wildcard dependencies ("*")
- No tests, no linter, no formatter, no CI
- Incomplete README

## Usage

Point the auditor at either directory to validate output quality:

```
Audit the test-fixtures/passing directory for AI readiness
Audit the test-fixtures/failing directory for AI readiness
```
