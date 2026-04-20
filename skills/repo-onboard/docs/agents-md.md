# Sub-guide: Create AGENTS.md and CLAUDE.md

## Goal

Write two context files in the repository root:

1. **`AGENTS.md`** — the tool-agnostic source of truth, readable by Codex, Cursor, Copilot,
   Gemini CLI, Devin, Aider, and any agent that follows the AGENTS.md open standard.
2. **`CLAUDE.md`** — a thin Claude Code shim that imports AGENTS.md and adds any
   Claude-specific instructions not relevant to other tools.

`AGENTS.md` is the file you write. `CLAUDE.md` points to it.

These files are the foundation that every subsequent sub-guide depends on. Keep them
**concise, specific, and accurate**. Under 200 lines for AGENTS.md is the target;
never exceed 300. Content that would exceed this limit belongs in `docs/` and should be
referenced by a link.

## Existing-file behaviour — MANDATORY

> **CRITICAL:** If `AGENTS.md` already exists in `<module-dir>/`, you MUST follow this
> protocol exactly. Skipping any step is a hard failure.

1. **Read the existing file in full** before running any analysis step.
2. **Re-run all analysis steps** against the current codebase — do not assume the existing
   content is current or complete.
3. **Verify each existing entry** is still accurate; update or remove stale items with
   evidence.
4. **Merge all new findings in** — no content from the existing file may be silently dropped.
5. **Upgrade to the full output format** if the existing file uses a minimal or different
   format. Every section in the output format below MUST be present in the result.
6. **Overwrite the file** with the merged, upgraded result.

Apply the same protocol to `CLAUDE.md` if it exists.

Remove an entry only when code/config evidence confirms it is obsolete. A merged file that
is shorter than the original is a failure unless entries were explicitly found to be stale.

This protocol applies equally to:
- repository-root `AGENTS.md` files
- module-local `AGENTS.md` files such as `libs/foo/AGENTS.md` or `services/api/AGENTS.md`
- previously generated files and human-maintained files

### Module-local preservation rule

When `<module-dir>` is not the repository root and an `AGENTS.md` already exists, treat it as
module-owned operating context, not disposable generated output.

Rules:
- Preserve module-specific build, test, runtime, deployment, and boundary notes unless current
  code/config evidence shows they are stale.
- Upgrade the file into the full Phase 1 output format by reorganizing and expanding it, not by
  flattening it into a generic module template.
- Keep module-local nuance even when the root file says something broader. The root file is for
  cross-cutting concerns; the module-local file stays authoritative for module-specific workflow.
- If the existing module-local file contains useful operational notes that do not map cleanly to
  a generated section, fold them into the closest required section instead of dropping them.

### Root-file preservation rule

When `<module-dir>` is the repository root and an `AGENTS.md` already exists, assume it may be a
real team-maintained safety/instructions file rather than a previous output of this skill.

Rules:
- Preserve repo-specific safety, build, test, and workflow constraints unless current code/config
  evidence shows they are stale.
- Upgrade the file into the Phase 1 output format by reorganizing and expanding it, not by
  replacing it with a generic template.
- If the existing root file already contains valuable operational guidance that does not map
  cleanly to a generated section, keep that guidance by folding it into the closest required
  section instead of dropping it.

---

## Write-as-you-go

Write `AGENTS.md` incrementally as each analysis step completes — do not wait until all steps are done. Start with the Overview and Tech stack sections, then add Commands, Conventions, etc. as you go. The file can be edited and expanded later.

---

## Path rule

All file paths written into `AGENTS.md` or `CLAUDE.md` MUST be relative to the repository
root. Never emit absolute filesystem paths such as `/Users/...`.

For module-local `AGENTS.md` files, links in `## Documentation index` and `## Agent task guide`
must still be repo-root-relative, which means they should normally start with the module path
(for example `services/api/docs/ARCHITECTURE.md`, not `docs/ARCHITECTURE.md` and never
`docs/tmp/...` gate artifacts).

---

## Steps

> **Language supplement:** Before analyzing source files, check whether
> `docs/tech/<primary-language>.md` exists alongside this sub-guide file (e.g.,
> `docs/tech/java.md`, `docs/tech/go.md`). If it exists, read it — it contains
> language-specific detection signals and examples. The primary language was identified
> in Phase 0 (`TECH_STACK` note) and is also visible in the tech stack section of any
> existing `AGENTS.md` or `README.md`.

### 1. Read existing documentation first

Before exploring the codebase:
- Read `README.md` (or `README.rst`, `README.adoc`) if present
- Check for `CONTRIBUTING.md`, `DEVELOPMENT.md`, `docs/local-setup.md`, or similar
- Check for an existing `AGENTS.md` or `CLAUDE.md` (apply existing-file behaviour above)

These files often contain exact commands and setup steps that would otherwise require
deep inference. Prefer them over re-deriving from build files.

---

### 2. Determine project type and runtime version

**Project type signals:**

| Type | Signals |
|------|---------|
| Monorepo | `nx.json`, `turbo.json`, `lerna.json`, `pnpm-workspace.yaml`, root `Cargo.toml` with `[workspace]`, root `build.gradle` with `subprojects {}` |
| Microservices | Multiple `cmd/` dirs, `services/` subdirectory with multiple deployable units |
| Monolith | Single deployable, one primary source root |
| Library / SDK | No main entry point; `lib.rs`, `index.ts`, or similar is the public root |
| CLI tool | `main()` with argument parsing framework as primary entry |

**Runtime version detection (prefer repo-declared versions over machine-local versions):**

*Java:* `.java-version`, `.tool-versions`, `<java.version>` in `pom.xml`, or
`sourceCompatibility` in `build.gradle`; only if the repo declares nothing, inspect the
local runtime and mark it `[inferred from local environment]`. See `docs/tech/java.md`.

*Node.js:* `.node-version`, `.nvmrc`, or `engines.node` in `package.json`; only if the repo
declares nothing, inspect the local runtime and mark it `[inferred from local environment]`.

*Python:* `requires-python` / `[tool.poetry].python` in `pyproject.toml`, `.python-version`,
or `.tool-versions`; only if the repo declares nothing, inspect the local runtime and mark it
`[inferred from local environment]`.

*Go:* `go` directive in `go.mod`.

*Rust:* `channel` in `rust-toolchain.toml` or `rust-version` in `Cargo.toml`; only if the
repo declares nothing, inspect the local runtime and mark it `[inferred from local environment]`.

*Ruby:* `.ruby-version` or `Gemfile` ruby declaration.

Record the **minimum required version** as declared by the project (build manifest, toolchain
file, or constraint field) — not the exact version installed on the current machine. For most
ecosystems the relevant granularity is:
- Java: major only (`17`, `21`) — from `<java.version>` in pom.xml or `sourceCompatibility` in build.gradle
- Node.js: major only (`20`, `22`) — from `engines.node` in package.json or the major in `.nvmrc`
- Python: major.minor (`3.11`, `3.12`) — from `requires-python` in pyproject.toml or `.python-version`
- Go: major.minor (`1.22`) — from the `go` directive in `go.mod`
- Rust: channel name (`stable`, `1.78`) — from `rust-toolchain.toml`

If a version manager is used, record the activation pattern (not a machine-specific exact string).
Never let the currently installed local toolchain override an explicit version declared by the repo.

---

### 3. Identify the tech stack (briefly)

Note the primary framework and key libraries that affect how agents write code. Keep
this to 3–7 items — not an exhaustive dependency list.

Read from: `package.json`, `pom.xml`, `build.gradle`, `go.mod`, `Cargo.toml`,
`pyproject.toml`, `requirements.txt`, `Gemfile`.

Also check for `.proto` files in `proto/`, `api/`, or `src/` directories — signals
gRPC or Protobuf schema usage as a cross-language contract layer.

Include:
- Language + version
- Web / API framework (Spring Boot, NestJS, FastAPI, Gin, etc.)
- Persistence layer (TypeORM, JPA/Hibernate, SQLAlchemy, GORM, etc.)
- Test framework (Jest, JUnit, pytest, Go testing, etc.)
- Any unusual or non-standard libraries that govern how code is structured

---

### 4. Discover build, run, and test commands

Look in: `README.md`, `Makefile`, `package.json` scripts, `pom.xml`, `build.gradle`,
`Cargo.toml`, `pyproject.toml`, `Taskfile.yml`, `justfile`, `.github/workflows/`.

Record the **exact commands** for:
- Installing / bootstrapping dependencies
- Building the project
- Running in development mode (with hot reload if available)
- Running the full test suite
- Running a single test file or test pattern (this is the command agents use most)
- Type checking (if separate from build)
- Linting / formatting
- Code generation (if a step must run before build or test)
- Starting any required backing services (Docker Compose, etc.)

For each command note: what it produces, what it requires to already be set up, and
whether it is safe to run repeatedly (idempotent) or destructive.

Never invent a template command just to fill the section. If the module does not support a
command class, write `n/a — <reason>` in the final file.

Examples:
- no standalone runtime for a library/BOM/report module: `n/a — library module; no long-running dev runtime`
- no module-local tests: `n/a — tests live only in parent integration module`
- no single-test selector: `n/a — build tool only exposes suite-level execution for this module`
- no separate type-check step: omit the row or state `n/a — compile step already enforces this`

For module-local files, prefer commands scoped to that module from the repository root when
that is how the repo is actually operated. Do not rewrite a root-scoped Maven/Gradle command
into a fake local shorthand unless the repo documents and supports it.

---

### 5. Map the directory structure

Walk two levels of the directory tree. For each **non-obvious** directory, write one
line: path + what lives there + any access rules.

Omit directories that are self-evident (`node_modules`, `dist`, `.git`, `__pycache__`).
Emphasize directories that:
- Contain entry points
- Enforce architectural boundaries (things that must not be imported from the wrong layer)
- Contain generated code that must not be edited manually
- Contain one-off scripts vs. production code

For monorepos, map the workspace layout: which directories are apps, which are shared
libraries, what the dependency rules are between them.

For module-local `AGENTS.md` files, keep this section module-local by default:
- include directories inside `<module-dir>/`
- include only the smallest set of repo-level siblings needed to work safely in that module
  (for example a shared spec module, integration-test harness, or BOM that constrains versions)
- do not dump unrelated top-level monorepo directories into a leaf-module file

---

### 5.5. Adjust for module archetype

Before writing, classify the module archetype and let that shape the Phase 1 output.

Common archetypes:
- `pom`/BOM/metadata-only module: no runtime; commands should focus on verification,
  publication inputs, and dependency/version alignment.
- report/aggregate module: no dev server; commands usually produce reports or aggregate checks;
  call out generated outputs and where they are consumed.
- script-wrapper utility: prefer the checked-in wrapper script as the canonical entrypoint and
  record any required prior build/config step the script assumes.
- live integration-test harness: make it explicit that commands are heavy, may start services,
  may require tunnels/hosts entries/test fixtures, and are not default safe-to-run validation.

Do not force every archetype into the same shape. A correct `n/a` with a reason is better than
an invented command or a misleading runtime description.

---

### 6. Extract coding conventions

Read 5–10 source files spread across different modules (controller, service, repository,
model, test). Note only conventions that **differ from the language or framework defaults**
— these are the ones agents will get wrong without documentation.

Focus on:
- File naming: PascalCase vs camelCase vs kebab-case; test file naming (`*.test.ts`, `*.spec.ts`, `_test.go`, `Test*.java`)
- Import style: absolute vs. relative; path aliases (configured in `tsconfig.json`, `pyproject.toml`, etc.)
- Dependency injection style if non-standard
- How config / environment variables are read (one central config class vs. direct `process.env`)
- Error handling conventions (custom exception hierarchy, Result types, HTTP error format)
- Async patterns: `async/await` vs. Promises vs. callbacks; Go channels vs. goroutines

Do **not** list rules that a linter or formatter already enforces automatically. Just note
that the linter exists and how to run it.

---

### 7. Identify known landmines

Scan for:
- Files or directories with comments like `// DO NOT EDIT`, `# generated`, `@generated`
- Vendor-locked config files whose keys must not change
- Scripts that destroy data (db resets, truncate scripts) — flag them
- Legacy or deprecated modules with comments warning against extension
- Non-obvious env vars that change dangerous behaviour (disabling auth, enabling debug modes)
- Environment-specific behaviour differences (macOS vs. Linux, local vs. CI)
- Modules with known fragility (mentioned in comments, issue trackers, or READMEs)
- Tests that are skipped or flaky (marked `@Ignore`, `xit`, `t.Skip()`, `pytest.mark.skip`)

These are the highest-value items in the file — include only genuinely dangerous or
confusing items. If you find nothing surprising, this section may be brief.

---

### 8. Identify the documentation index

If a `docs/` directory exists or is being created by this skill, list the key documents
and what they cover. Agents use this index to fetch deeper context on demand rather than
re-exploring.

Phase-awareness rule:
- In Phase 1, list only documentation that exists at write time as current documentation.
- If later-phase docs are expected but not written yet, either omit them or list them in a
  clearly marked planned subsection such as `Planned repo-onboard outputs` with an explicit
  phase note.
- Never point at a future file as if it already exists.

**Monorepo decision rule:** If the root `AGENTS.md` would exceed 200 lines when written
with full detail for all packages, create per-package `AGENTS.md` files instead:
- Place each at `<package-dir>/AGENTS.md` (e.g., `apps/api/AGENTS.md`, `libs/shared/AGENTS.md`)
- Keep the root `AGENTS.md` to a high-level workspace map (≤ 100 lines) that lists packages
  and links to their per-package files
- Create a matching `CLAUDE.md` (`@AGENTS.md`) in each directory that has a per-package `AGENTS.md`
- Update the Phase 1 outputs listed in `SKILL.md` to reflect any additional files created

For non-monorepo projects, a single root `AGENTS.md` is always preferred over splitting.

**Multi-module module map (required when >1 module detected):** When the repo contains more
than one module (detected in Phase 0a), the root `AGENTS.md` MUST include a `## Module map`
section — a table of all modules so agents can orient themselves before diving into a specific
module. Include cross-links to each module's own `AGENTS.md`.

Navigation note to include verbatim in the root file:
> Agents working on a specific module should read that module's `AGENTS.md` first, then return
> here for cross-cutting concerns (commands, shared conventions, known landmines).

---

### 8.5. Discover contribution conventions (optional)

Look in: `CONTRIBUTING.md`, `CODEOWNERS`, `.github/pull_request_template.md` or
`.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/`, and recent commit messages.

Extract only what is explicitly stated or clearly evidenced:
- Branch naming convention (e.g., `feature/TICKET-123-short-desc`, `fix/TICKET-short-desc`)
- Commit message format (e.g., Conventional Commits `type(scope): description`, or ticket prefix)
- PR scope policy (e.g., one logical change per PR; squash-on-merge vs. merge commit)
- Required reviewers or code owners by area (from `CODEOWNERS`)
- Required CI checks before merge (from `.github/branch_protection` or PR template checklist)

Only include `## Contribution conventions` in AGENTS.md when genuine conventions are found in
these files. If `CONTRIBUTING.md` does not exist and no PR template or CODEOWNERS is found,
omit the section entirely.

---

### 9. Write AGENTS.md

Write the file using the output format below. Keep it **under 200 lines**. Move content
that would push it beyond 250 lines into `docs/` and reference it with a relative link.

Do **not** include:
- Generic advice Claude or other agents already know ("write clean code")
- Linting rules that belong in the linter config
- Secrets, credentials, or environment-specific tokens
- Code snippets that will become stale — reference the actual file instead
- Everything marked `IMPORTANT:` — reserve emphasis for genuinely catastrophic mistakes

---

### 10. Write CLAUDE.md

After writing `AGENTS.md`, create `CLAUDE.md` with this exact content:

```markdown
@AGENTS.md
```

This single line uses Claude Code's import syntax to load `AGENTS.md` in full. If there
are Claude-specific instructions that do not belong in the tool-agnostic `AGENTS.md`
(e.g., Claude Code slash commands, `.claude/rules/` references, CLAUDE.local.md
instructions), append them after the import line. Otherwise, the single `@AGENTS.md`
line is the entire file.

**Subdirectory CLAUDE.md files:** For monorepos or large projects where a package has
its own `AGENTS.md`, create a matching `CLAUDE.md` in that directory containing
`@AGENTS.md` (relative to that directory).

**CLAUDE.local.md:** Do not create this file. It is for personal developer overrides and
must be gitignored. Mention its existence in the AGENTS.md "Environment Setup" section
so developers know it is available.

---

## Output format for AGENTS.md

```markdown
# <Project Name>

## Overview
<2–4 sentences: what this project does, its domain, primary users or consumers, and
project type (monolith / microservices / library / CLI / monorepo)>

## Tech stack
- Language: <e.g., TypeScript 5.x, Java 21, Go 1.22, Python 3.12>
- Framework: <e.g., NestJS 10, Spring Boot 3.2, FastAPI 0.110, Gin>
- Persistence: <e.g., PostgreSQL 15 via TypeORM, Redis 7 for session cache>
- Testing: <e.g., Jest 29, JUnit 5, pytest>
- Build: <e.g., pnpm, Maven, Gradle, Cargo>
<add further entries only if they materially affect how agents write code>

## Runtime version
<Language>: <minimum required version, e.g., `17`, `21`, `3.11`, `1.22`>
Activate: <version manager command using the required major version, not a machine-specific string>
  Examples (adapt to actual version manager and required version):
  - SDKMAN: `sdk install java 21-ms` (any 21.x distribution; do not pin to a patch-specific vendor build)
  - nvm: `nvm use 20` (major only, not `20.11.1`)
  - pyenv: `pyenv shell 3.11` (major.minor, not `3.11.6`)
  - Go/Rust: no activation command needed — version is declared in `go.mod` / `rust-toolchain.toml`

## Repository structure
<top-level dirs only; one line each; omit obvious dirs>
src/           — <what lives here and any layer rules>
tests/         — <test organisation; unit vs integration split>
docs/          — <architecture and decision docs; see Documentation index below>
infra/         — <Terraform/K8s/Docker; skip if absent>
scripts/       — <maintenance scripts; note any destructive ones>

For monorepos, add:
apps/          — <deployable applications; each has its own AGENTS.md>
libs/          — <shared libraries; may not import from apps/>

## Commands
```bash
# Install
<exact command>

# Build
<exact command>

# Run (development)
<exact command>

# Run tests (full suite)
<exact command>

# Run a single test file / pattern
<exact command with placeholder, e.g.: npm test -- --testPathPattern=src/foo>

# Type check (if separate from build)
<exact command or omit>

# Lint / format
<exact command>

# Code generation (if required before build/test)
<exact command or omit>
```

## Conventions
<Non-obvious conventions only — things agents get wrong without documentation.>
<Each bullet: state the rule and briefly explain why it exists.>
- <convention: what + why>
- <convention: what + why>

## Testing conventions
- Tests live at: <location relative to source, e.g., `src/**/*.test.ts` or `tests/`>
- Test naming: <e.g., `*Test.java`, `*_test.go`, `test_*.py`>
- Mocking: <framework + pattern, e.g., `jest.mock()` / MSW for HTTP>
- Integration tests: <how to run; what services they require>

## Environment setup
- Prerequisites: <exact tool versions>
- Config: copy `<template file>` to `<target file>` and fill required values
- Local services: <e.g., `docker compose up` starts Postgres + Redis>
- Personal overrides: create a gitignored `CLAUDE.local.md` for session-specific notes

## Known landmines
<Only include items that are genuinely dangerous or non-obvious. Omit if none.>
- `<path>` — <why it must not be edited / what will break>
- `<command>` — <destructive; when it is safe to run>
- `<env var>` — <dangerous effect; where it is documented>

## Contribution conventions
<Only include when CONTRIBUTING.md, CODEOWNERS, or a PR template is found. Omit this section if absent.>
- Branch naming: <e.g., `feature/TICKET-123-short-desc` | `fix/TICKET-short-desc`>
- Commit format: <e.g., Conventional Commits `type(scope): description` | `TICKET-NNN: description`>
- PR scope: <e.g., one logical change per PR; squash-on-merge>
- Code owners: <e.g., `src/auth/` requires approval from `@security-team`> — see `CODEOWNERS`
- Required checks: <e.g., CI must pass + 1 approval from CODEOWNERS before merge>

## Documentation index
- Current documentation:
  - `AGENTS.md` — agent operating guide for this module/repo
  - `CLAUDE.md` — Claude shim that imports `AGENTS.md`
<add the rest of the entries based only on files that actually exist right now>

- Planned repo-onboard outputs (optional; include only when useful and label them clearly):
  - `docs/ARCHITECTURE.md` — planned in Phase 2
  - `docs/PATTERNS.md` — planned in Phase 3a
  - `docs/DATAFLOW.md` — planned in Phase 3b
  - `docs/DECISIONS.md` — planned in Phase 4
  - `docs/GLOSSARY.md` — planned in Phase 5

For module-local files, replace the examples above with module-local repo-root-relative paths,
for example:
- `<module-dir>/AGENTS.md`
- `<module-dir>/CLAUDE.md`
- `<module-dir>/docs/ARCHITECTURE.md` [planned in Phase 2]
- `<module-dir>/docs/PATTERNS.md` [planned in Phase 3a]
- `<module-dir>/docs/DATAFLOW.md` [planned in Phase 3b]
- `<module-dir>/docs/DECISIONS.md` [planned in Phase 4]
- `<module-dir>/docs/GLOSSARY.md` [planned in Phase 5]

Do not point the documentation index at `docs/tmp/`, gate reports, progress files, or other
ephemeral orchestration artifacts.

## Agent task guide
<Only include when at least 3 of the rows below have non-trivial, repo-specific content
derivable from ARCHITECTURE.md and PATTERNS.md. Omit rows that would just say "read the source".>

| Task | Start here | Then read | Watch out for |
|------|-----------|-----------|---------------|
| Add a new endpoint | `docs/ARCHITECTURE.md` → Entry points table | `docs/PATTERNS.md` → API / HTTP layer | <e.g., must register route in module; auth guard required on all non-public routes> |
| Trace a bug or production issue | `docs/DATAFLOW.md` → Flow index | relevant flow's Steps section | <e.g., check DLQ before assuming data loss; idempotency key may suppress retries> |
| Add or modify a test | `docs/PATTERNS.md` → Testing conventions | relevant source + test file | <e.g., Testcontainers must be running; never mock the DB — use integration tests> |
| Understand an architectural choice | `docs/DECISIONS.md` | relevant ADR in `docs/adr/` | <e.g., decision may be "inferred" — verify with team before acting on it> |
| Add a new module or service | `docs/ARCHITECTURE.md` → Module map | `docs/PATTERNS.md` → Module / package organisation | <e.g., apps/ must not import from sibling apps/; all cross-module calls go through the shared lib> |

## Module map (include only when >1 module detected)

> Agents working on a specific module should read that module's `AGENTS.md` first, then
> return here for cross-cutting concerns (commands, shared conventions, known landmines).

| Module | Path | Primary responsibility | Key entry point |
|--------|------|----------------------|----------------|
| `<module-name>` | `<path/to/module>/` | <one sentence> | `<entry file or class>` |
<one row per module; link module name to its AGENTS.md: [`module-name`](<path>/AGENTS.md)>
```

---

## Output format for CLAUDE.md

```markdown
@AGENTS.md
```

Append Claude-specific sections below the import only if needed. Examples of
Claude-specific content worth adding:
- References to `.claude/rules/` files for scoped instructions
- Slash command references specific to this project
- Instructions about CLAUDE.local.md usage

---

## Style and constraints

- **Exact commands only.** Never write approximate or conceptual commands.
- **Reference live files, don't duplicate them.** Use relative links or Claude's `@path`
  import syntax rather than copying content that will drift.
- **One bullet = one actionable fact.** No nested lists more than one level deep.
- **Do not mark everything as important.** Reserve `IMPORTANT:` or `NEVER:` for
  genuinely catastrophic mistakes (data loss, broken auth, blocked deploys).
- **Omit sections with no content.** A missing section is better than a placeholder.
- **Committed = team-shared.** AGENTS.md and CLAUDE.md go in git. Personal workflow
  notes belong in the gitignored CLAUDE.local.md, not here.
- **Never produce a thinner document than the one you found.** If an existing file has 5
  sections and the full output format has 10, your output MUST have all 10, with the original
  5 sections preserved and expanded where evidence supports it.
