# Agentic Code Auditor

License status: pending legal review.

Evaluate any codebase for AI/LLM readiness. 63 rules across 11 dimensions, scored and graded with actionable fix recommendations.

## What It Does

The auditor scans your codebase and evaluates it against a comprehensive ruleset covering:

| Dimension | What's Checked |
|-----------|---------------|
| File Size | File/function/class length, complexity, nesting depth |
| Naming | Descriptive names, consistency, no generics or ambiguous abbreviations |
| Comments | WHY not WHAT, no stale comments, appropriate density |
| Structure | Single responsibility, no circular deps, clean interfaces |
| Tests | Coverage, test existence, descriptive names, isolation |
| Context Files | AI context files (CLAUDE.md, AGENTS.md, etc.) with required sections |
| Safety | No secrets, error handling, pinned deps, no dead code, no unsafe patterns |
| Types | Type annotations, strict mode, no `any` casts |
| Language | Per-language best practices (Python, TypeScript, Go, Rust, Java) |
| Tooling | Linter, formatter, CI/pre-commit |
| Repo Hygiene | README, gitignore, generated file markers |

The output is a graded report (A+ through F) with specific file/line citations and fix recommendations for every issue found.

### Key Features

- **Audit modes**: full, quick (critical rules only), differential (changed files only), or by dimension
- **Auto-fix templates**: ready-made configs for linter, formatter, TypeScript strict, gitignore, CI, and context file generation
- **Confidence levels**: llm_analysis findings include high/medium/low confidence ratings
- **Custom rules**: drop your own rule files into `rules/custom/` to extend the built-in ruleset
- **JSON reports**: machine-readable output for CI/CD integration
- **GitHub Action**: automated CI audit on every PR (critical checks) with summary comments
- **Suppression**: `.auditignore` file and inline `// audit-ignore` comments for gradual adoption
- **Baseline tracking**: save `audit-report.json` and compare scores over time (improvements/regressions)
- **Monorepo support**: per-package audits with aggregated scoring
- **Rule dependencies**: prerequisite rules auto-SKIP dependents to avoid misleading results

## Supported Platforms

| Platform | Model Optimization | Format |
|----------|-------------------|--------|
| Cursor | Claude Opus 4.6, Codex 5.3, Gemini 3.1 Pro | SKILL.md + progressive disclosure |
| Claude CLI | Claude (Opus optimized) | CLAUDE.md + @ imports |
| Claude UI | Claude (any model) | Project knowledge base |
| Codex CLI | Codex (self-contained) | AGENTS.md |
| VS Code | GitHub Copilot | copilot-instructions.md + instruction files |

## Quick Start

From your internal source location, then install for your platform:

```bash
git clone <internal-repo-url>/agentic-code-auditor-skill.git
cd agentic-code-auditor-skill
```

### Cursor (personal — available across all projects)

```bash
# Replace MODEL with: opus, codex, or gemini
cp -r adapters/cursor/MODEL ~/.cursor/skills/code-auditor && \
  cp -r rules ~/.cursor/skills/code-auditor/rules && \
  cp -r fixes ~/.cursor/skills/code-auditor/fixes
```

### Cursor (project-level — scoped to one repo)

```bash
mkdir -p .cursor/skills/code-auditor && \
  cp adapters/cursor/MODEL/SKILL.md .cursor/skills/code-auditor/ && \
  cp -r rules .cursor/skills/code-auditor/rules && \
  cp -r fixes .cursor/skills/code-auditor/fixes
```

### Claude CLI (project-level)

```bash
cp adapters/claude-cli/CLAUDE.md /path/to/your/project/CLAUDE.md && \
  cp -r rules /path/to/your/project/.audit-rules && \
  cp -r fixes /path/to/your/project/.audit-fixes
```

### Claude CLI (global)

```bash
cat adapters/claude-cli/CLAUDE.md >> ~/.claude/CLAUDE.md && \
  cp -r rules ~/.claude/audit-rules
```

### Codex CLI

```bash
cp adapters/codex-cli/AGENTS.md /path/to/your/project/AGENTS.md
```

### VS Code (GitHub Copilot)

```bash
cd /path/to/your/project && \
  mkdir -p .github/instructions && \
  cp /path/to/agentic-code-auditor-skill/adapters/vscode/copilot-instructions.md .github/ && \
  cp /path/to/agentic-code-auditor-skill/adapters/vscode/instructions/code-audit.instructions.md .github/instructions/ && \
  cp -r /path/to/agentic-code-auditor-skill/rules .audit-rules && \
  cp -r /path/to/agentic-code-auditor-skill/fixes .audit-fixes
```

### Claude UI (claude.ai)

See [adapters/claude-ui/project-prompt.md](adapters/claude-ui/project-prompt.md) for step-by-step instructions.

For detailed installation instructions, troubleshooting, and uninstall steps, see [INSTALL.md](INSTALL.md).

## Usage

After installing, ask your AI agent:

> "Audit this codebase for AI readiness"

Or use a specific mode:

> "Quick audit this codebase" — critical rules only
> "Audit changed files since main" — differential audit
> "Audit the tests dimension" — single dimension

The agent will:
1. **Discover** your project's languages, frameworks, and tooling
2. **Evaluate** each applicable rule, citing specific files and lines
3. **Score** your codebase across all dimensions
4. **Report** with a letter grade, dimension scores, and prioritized issues
5. **Offer to fix** issues — you choose which severity levels to address

## Example Output

```
# AI Readiness Audit Report

## Overall: B (82/100)

### Minimum Viable Checks
| Rule | Name | Result |
|------|------|--------|
| 7.1.1 | no_hardcoded_secrets | PASS |
| 4.2.1 | no_circular_dependencies | PASS |
| 5.1.1 | minimum_test_coverage | WARN (68%) |
| 6.1.1 | context_file_exists | FAIL |
| 8.1.1 | type_annotations_on_public_apis | PASS |
| 10.1.1 | linter_configured_and_enforced | PASS |

### Critical Issues
- **6.1.1 context_file_exists**: No CLAUDE.md, AGENTS.md, or similar found
  → Fix: Create a CLAUDE.md with build/test commands and project structure

### High Priority
- **1.1.1 max_file_lines**: src/api/routes.ts (847 lines)
  → Fix: Split into domain-specific route files (auth-routes.ts, user-routes.ts, etc.)
...
```

## Architecture

```
.
├── rules/                      # Context-optimized rule chunks
│   ├── index.md                # Table of contents — all 63 rules
│   ├── scoring.md              # Severity weights, formula, grade map
│   ├── 01-file-size.md         # Dimension 1 (7 rules)
│   ├── 02-naming.md            # Dimension 2 (5 rules)
│   ├── ...                     # Dimensions 3-8, 10-11
│   ├── 09-lang-python.md       # Python-specific (3 rules)
│   ├── 09-lang-typescript.md   # TypeScript/React (6 rules)
│   ├── 09-lang-go.md           # Go-specific (2 rules)
│   ├── 09-lang-rust.md         # Rust-specific (4 rules)
│   ├── 09-lang-java.md         # Java-specific (2 rules)
│   ├── custom/                 # Drop-in custom rules (12.x.x+)
│   ├── suppression.md          # .auditignore format and behavior
│   ├── baseline.md             # Save/compare audit scores over time
│   ├── monorepo.md             # Per-package scoping and aggregation
│   └── dependencies.md         # Rule prerequisite graph, auto-SKIP cascading
├── fixes/                      # Auto-fix templates
│   ├── context-file.md         # Generate CLAUDE.md / AGENTS.md
│   ├── linter-config.md        # ESLint, ruff, golangci, clippy configs
│   ├── formatter-config.md     # Prettier, ruff format, gofmt, rustfmt
│   ├── typescript-strict.md    # Enable strict + migration strategy
│   ├── gitignore.md            # Comprehensive .gitignore patterns
│   ├── precommit-ci.md         # Pre-commit hooks + CI workflows
│   ├── example-report.md       # Few-shot example of expected output
│   └── json-report-schema.md   # Machine-readable report format
├── adapters/                   # Platform-specific adapters
│   ├── cursor/{opus,codex,gemini}/SKILL.md
│   ├── claude-cli/CLAUDE.md
│   ├── claude-ui/project-prompt.md
│   ├── codex-cli/AGENTS.md
│   └── vscode/{copilot-instructions.md, instructions/}
├── test-fixtures/              # Validation codebases
│   ├── passing/                # Clean TS project (expected: A/A+)
│   └── failing/                # Deliberately bad JS project (expected: D/F)
├── .github/workflows/audit.yml # GitHub Action for automated PR audits
├── rules.md                    # Canonical ruleset (source of truth)
├── INSTALL.md                  # Detailed installation guide
└── README.md
```

The agent loads only the dimension and language files relevant to the detected project, saving 55-65% of context tokens compared to loading the full 1,970-line ruleset.

## Model Optimization Notes

| Model | Optimization Strategy |
|-------|----------------------|
| **Claude Opus 4.6** | Deep reasoning for nuanced rules (comment quality, single responsibility, stale comments). Parallel subagent delegation for concurrent dimension evaluation. |
| **Codex 5.3** | Tool-first with explicit shell commands for every static analysis rule. Heuristic patterns for LLM-analysis rules. Self-contained AGENTS.md for CLI. |
| **Gemini 3.1 Pro** | Structured templates with expected outputs per phase. Decision matrix for rule loading. Tabular report format. |

## Suppression

Create a `.auditignore` file to suppress known issues during gradual adoption. See [rules/suppression.md](rules/suppression.md) for format (rule IDs, glob patterns, inline comments).

## Baseline Tracking

Save audit results and compare over time:

```
"Save this audit as a baseline"     → writes audit-report.json
"Audit and compare against baseline" → shows improvements/regressions
```

See [rules/baseline.md](rules/baseline.md) for details.

## Custom Rules

Add team-specific rules by creating `.md` files in `rules/custom/`. Use rule IDs starting at `12.x.x` to avoid conflicts. See [rules/custom/README.md](rules/custom/README.md) for the schema and an example.

## CI Integration

### GitHub Action

Copy `.github/workflows/audit.yml` to your repo for automated PR audits of critical checks. The action checks for god files, hardcoded secrets, `.env` hygiene, context file presence, linter configuration, and TypeScript strict mode (when TS is in scope), then posts a summary comment on the PR.

Validate workflow YAML locally before commit:
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts/validate-workflows.ps1`

### JSON Reports

Ask the agent for machine-readable output: "Audit with JSON output". See [fixes/json-report-schema.md](fixes/json-report-schema.md) for the schema.

## Test Fixtures

The `test-fixtures/` directory contains two example codebases for validation:

- **`passing/`** — clean TypeScript project, expected score: A/A+
- **`failing/`** — deliberately bad JavaScript project, expected score: D/F

Use these to verify auditor output quality after modifying rules or adapters.

## Self-Audit Results

This project was audited against its own rules (applicable to a Markdown/documentation codebase):

| Check | Result |
|-------|--------|
| No file > 300 lines (excl. rules.md canonical source) | PASS — all skill files <=287 lines |
| Context file exists | PASS — README.md with build/install/usage |
| No hardcoded secrets | PASS |
| .gitignore present | PASS |
| Progressive disclosure | PASS — rules chunked into 17 files |
| No stale comments | PASS |
| Generated file markers | N/A |
| Test fixtures provided | PASS — passing/ and failing/ codebases |

## Maintenance

The canonical ruleset is in [rules.md](rules.md). The `rules/` directory contains chunked versions for context-optimized loading. When modifying rules, update `rules.md` first, then propagate changes to the corresponding chunk file in `rules/`.

See [CHANGELOG.md](CHANGELOG.md) for version history.
