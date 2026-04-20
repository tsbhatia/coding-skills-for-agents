# Repository Hygiene Rules

**Dimension:** Repository Hygiene

---

## 11.1.1 readme_has_setup_instructions

```
RULE: 11.1.1
NAME: readme_has_setup_instructions
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: README.md contains actionable setup and build instructions
THRESHOLD:
  PASS: README contains: project description, setup steps, build command, test command
  WARN: README exists but missing 1 of the required sections
  FAIL: no README OR README missing 2+ required sections
EVALUATION: content_analysis
  TOOL: markdown section detector
  REQUIRED_CONTENT: [
    "project description (what this project does)",
    "prerequisites (required tools, versions)",
    "setup instructions (how to get running from scratch)",
    "build command",
    "test command"
  ]
RATIONALE: >
  README is often the first file an AI agent reads. Missing setup instructions
  force agents to guess at build systems, dependency installation, and
  test execution — wasting tokens and producing incorrect results.
```

---

## 11.2.1 gitignore_comprehensive

```
RULE: 11.2.1
NAME: gitignore_comprehensive
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: .gitignore covers standard patterns for the project's languages
THRESHOLD:
  PASS: .gitignore exists with language-appropriate patterns AND build artifacts excluded
  WARN: .gitignore exists but missing some expected patterns
  FAIL: no .gitignore OR critical patterns missing
EVALUATION: file_analysis
  TOOL: .gitignore parser checking against expected patterns per language
  CRITICAL_PATTERNS: [
    ".env, .env.*",
    "node_modules/ (JS/TS projects)",
    "__pycache__/, *.pyc (Python projects)",
    "target/ (Rust projects)",
    "build/, dist/ (general)",
    ".DS_Store",
    "*.log",
    "coverage/"
  ]
RATIONALE: >
  AI agents create and modify files as part of normal operation. Without
  comprehensive gitignore, generated artifacts, caches, and sensitive files
  can be committed. Agents don't clean up after themselves.
```

---

## 11.3.1 generated_files_marked

```
RULE: 11.3.1
NAME: generated_files_marked
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: generated/auto-created files have markers identifying them as generated
THRESHOLD:
  PASS: all generated files contain a "DO NOT EDIT" or "@generated" marker
  WARN: some generated files lack markers
  FAIL: generated files exist without any identification
EVALUATION: pattern_match
  TOOL: grep for common generated-file patterns (protobuf output, codegen, etc.)
  CHECK: files matching generated patterns contain header comments
RATIONALE: >
  Without markers, AI agents may modify generated files directly, causing
  their changes to be overwritten on next generation. Markers signal to
  both humans and agents that the source of truth is elsewhere.
```
