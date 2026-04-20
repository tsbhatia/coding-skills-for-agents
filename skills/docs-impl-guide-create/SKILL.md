---
name: docs-impl-guide-create
description: >
  Discover and document project-specific implementation guidance for a user-requested type
  (for example, Authenticator, Repository, Adapter, Service). Produces a detailed
  markdown implementation guide for downstream AI agents.
---

# Skill: Targeted Implementation Guide Discovery

## Overview
This skill inspects the **current project** to infer and document conventions for implementing a
specific target type requested by the user (for example: `Authenticator`, `RetryPolicy`,
`OrderRepository`, `PaymentAdapter`).

The skill should discover and document:
- The most likely target interface/base class and implementation locus
- Closely coupled classes and collaborators
- Architecture boundaries and dependency direction
- Typical package/module placement and naming conventions
- Construction/wiring patterns (DI, factory, registry, module config)
- Error handling, observability, and testing patterns for this type
- 3–5 “golden path” examples to emulate

The skill is read-only for source code inspection, but it **must write one output markdown file**
to the analyzed repository at `docs/impl-guides/`.

---

## Safety, Privacy, and Compliance
- **Do not output secrets** (API keys, tokens, passwords, private keys, certificates, connection strings with credentials).
- If secrets are encountered in files or logs, **redact** them in all excerpts (e.g., `***REDACTED***`).
- Prefer quoting **small, relevant excerpts** rather than entire files.

---

## Skill Prompt (Integrated)
You are a senior software architect and staff engineer. Inspect the **current project** to produce a targeted implementation guide for a user-requested type.

The user may be vague (e.g., “I need a new Authenticator”) or specific (e.g., “I need `JwtAuthenticator`”). You must resolve the intended implementation locus, then infer project-specific conventions and patterns for implementing that type correctly.

Base conclusions only on repository evidence (tree, manifests, configs, representative code). If confidence is low, ask the smallest targeted follow-up question needed.

### Inputs to collect
Ask for these inputs if not already provided:
- Target implementation type (required; free text)
- Optional concrete class/object name
- Optional known interface/base class
- Optional runtime context (where it is used)

### Ambiguity handling (required)
If multiple plausible targets exist:
1. List 2–5 candidates with path + short excerpt.
2. Ask a single disambiguation question.
3. Proceed only after choosing one primary target locus.

### Language handling
- Identify the language of the resolved target locus.
- Focus the guidance on that language and its conventions (for example, Java if resolved to Java classes).

### Before analysis
- Generate a depth-limited repo tree (excluding dependencies/build artifacts).
- Identify language/framework/tooling signals from manifests.
- Select representative files centered on the target locus and adjacent layers.

### Deliverables
Produce a markdown guide with these sections (exact headings):
1. **Target type & resolved locus**
2. **Where it fits in the architecture**
3. **Required contracts (interfaces/base classes) & lifecycle**
4. **Closely coupled collaborators & dependencies**
5. **Package/module placement & naming conventions**
6. **Construction, configuration, and wiring (DI/registries/factories)**
7. **Error handling & observability conventions**
8. **Testing strategy for this type**
9. **Golden path implementations to copy**
10. **Implementation checklist (step-by-step)**
11. **Open questions / what to inspect next**

### Evidence rules
- Every claim must include `Evidence:` with file paths and brief excerpts.
- Redact any secrets or sensitive values in excerpts.

### Output file requirement
- Write the final markdown file to `docs/impl-guides/`.
- Create the directory if it does not exist.
- File naming convention:
  - `implementation-guide-<target-type>.md`
  - If a concrete class/object name is provided/resolved, prefer:
    `implementation-guide-<target-type>-<concrete-name>.md`

---

## Inputs

### Required
- Project root directory (default: current workspace)
- Target implementation type (free text)

### Optional (caller-provided)
- Concrete class/object name
- Known interface/base class
- Representative files/modules to prioritize
- Known constraints (monorepo, generated code locations, legacy module boundaries)

---

## What the skill should examine (auto-discovery)

### 1) Repository structure and architecture docs
- Top-level directories and key subtrees (depth-limited)
- Presence of `README*`, `docs/`, `adr/`, `design/`, `ARCHITECTURE*`

### 2) Build, dependency, and tooling signals
Inspect common files (as applicable):
- Java/Kotlin: `pom.xml`, `build.gradle*`, `settings.gradle*`
- JS/TS: `package.json`, `tsconfig*.json`, lint/format configs
- Python: `pyproject.toml`, `requirements*.txt`, `poetry.lock`
- Go: `go.mod`
- .NET: `*.sln`, `*.csproj`
- Rust: `Cargo.toml`

### 3) Target locus and dependency graph clues
Prioritize files showing:
- Interface/base class declarations and implementations
- `implements` / `extends` relations (or language equivalents)
- Registrations/wiring (DI modules, factory, service loader, registry)
- Callers/consumers of the target type
- Config keys, feature flags, and environment mappings
- Tests for interface contracts and concrete implementations

### 4) Golden path candidates
Identify 1–3 existing implementations of the same interface/base contract that best represent project standards.

Exclude/de-prioritize:
- `node_modules/`, `dist/`, `build/`, `target/`, vendor dirs, generated code, minified bundles

---

## Execution Steps (Procedure)

### Step A — Resolve the target locus
1. Parse user intent for target type and optional concrete name.
2. Search for candidate interfaces/base classes and implementations.
3. If ambiguous, ask one focused question and resolve one primary locus.

### Step B — Build evidence set
1. Gather representative files around the primary locus:
   - contract/interface
   - current implementations
   - wiring/configuration
   - consuming call sites
   - tests
2. Capture short excerpts that demonstrate conventions.

### Step C — Infer implementation conventions for this type
Infer and document:
- Contract semantics and lifecycle expectations
- Constructor/dependency injection patterns
- Package/folder naming and placement rules
- Common collaborators and dependency boundaries
- Error/exception taxonomy and propagation
- Logging/metrics/tracing conventions
- Test structure (unit/integration/fixtures/mocks)

### Step D — Author and write the guide
1. Produce the required sections and include evidence for every claim.
2. Provide a concrete step-by-step implementation checklist.
3. Include open questions and smallest next files to inspect when confidence is limited.
4. Write to `docs/impl-guides/<resolved-file-name>.md`.

---

## Output Requirements (Format + Content)

### Output format
Use these headings **exactly**:
1. **Target type & resolved locus**
2. **Where it fits in the architecture**
3. **Required contracts (interfaces/base classes) & lifecycle**
4. **Closely coupled collaborators & dependencies**
5. **Package/module placement & naming conventions**
6. **Construction, configuration, and wiring (DI/registries/factories)**
7. **Error handling & observability conventions**
8. **Testing strategy for this type**
9. **Golden path implementations to copy**
10. **Implementation checklist (step-by-step)**
11. **Open questions / what to inspect next**

### Evidence rules
- Under each section, use bullets.
- For each bullet, add an `Evidence:` line with:
  - file path(s)
  - short excerpt(s)
  - secret redaction where needed

---

## Acceptance Criteria
- The skill accepts a target implementation type and resolves a concrete locus.
- Output is written to `docs/impl-guides/` with the required naming convention.
- Output contains all required headings exactly.
- Claims are grounded in repository evidence (paths + excerpts).
- Closely coupled classes/dependencies are explicitly documented.
- Includes an actionable implementation checklist suitable for another AI agent.
- Secrets are not revealed (redaction applied where needed).

---