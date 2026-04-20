---
name: docs-arch-summary-create
description: >
  Create the architecture summary of a project including codebase patterns, conventions, and technology discovery.
---

## Overview
This skill inspects the **current project** to infer and document:
- Technology stack and tooling
- Architecture and module boundaries
- Design patterns and idioms
- API, persistence, observability, and testing conventions
- Code organization and style guidelines
- “Golden path” example modules that represent preferred patterns

The skill is **read-only**: it must not modify files.

---

## Safety, Privacy, and Compliance
- **Do not output secrets** (API keys, tokens, passwords, private keys, certificates, connection strings with credentials).
- If secrets are encountered in files or logs, **redact** them in all excerpts (e.g., `***REDACTED***`).
- Prefer quoting **small, relevant excerpts** rather than entire files.

---

## Skill Prompt (Integrated)
You are a senior software architect and staff engineer. Inspect the **current project** (read-only) to infer the architectural patterns, coding conventions, and key technologies used. Base your conclusions only on what you can observe in the repository (tree, build files, configs, and representative code). If you cannot confidently infer something, say so and ask for the smallest specific artifact needed.

### Before analysis
- Generate a depth-limited repo tree (excluding dependencies/build artifacts).
- Identify languages/frameworks from build and dependency manifests.
- Select 5–15 representative source files across layers (entry point, API layer, business logic, data access, shared utils, observability, tests).

### Deliverables
Produce an output with these sections (exact headings):
1. **Tech stack & tooling**
2. **High-level architecture**
3. **Design patterns & idioms**
4. **API / interface conventions (if applicable)**
5. **Data access & persistence**
6. **Observability & operational conventions**
7. **Testing strategy**
8. **Code conventions & style**
9. **Golden path examples**
10. **Open questions / what to inspect next**
11. **Conventions checklist**

### Evidence rules
- Every claim must include `Evidence:` with file paths and brief excerpts.
- Redact any secrets or sensitive values in excerpts.

### Golden path
- Identify 1–3 exemplary modules/files that best represent preferred patterns and explain why.

### Open questions
- End with a prioritized list of additional files/directories to inspect next to increase confidence.

---

## Inputs
### Required
- Project root directory (default: current workspace)

### Optional (if the caller can provide)
- A short list of “representative” files/modules to prioritize
- Any known constraints (e.g., monorepo, multi-language, generated code locations)

---

## What the skill should examine (auto-discovery)
### 1) Repository structure
- Top-level directories and key subtrees (depth-limited)
- Presence of `README*`, `docs/`, `adr/`, `design/`, `ARCHITECTURE*`

### 2) Build, dependency, and tooling signals (by language)
Inspect common files such as:
- Java/Kotlin: `pom.xml`, `build.gradle*`, `settings.gradle*`, `gradle.properties`
- JavaScript/TypeScript: `package.json`, `tsconfig*.json`, `pnpm-lock.yaml`, `yarn.lock`, `eslint*`, `prettier*`
- Python: `pyproject.toml`, `requirements*.txt`, `poetry.lock`, `setup.cfg`, `tox.ini`
- Go: `go.mod`, `go.sum`
- .NET: `*.sln`, `*.csproj`, `Directory.Build.props`
- Rust: `Cargo.toml`
- General: `Makefile`, `justfile`, `Dockerfile*`, `compose*.yml`, `.tool-versions`, `.nvmrc`

### 3) Configuration and deployment
- `config/`, `conf/`, `application*.yml`, `application*.properties`
- `helm/`, `k8s/`, `manifests/`, `terraform/`, `deploy/`
- Environment-variable conventions (`.env.example`, config templates)

### 4) Representative code sampling (heuristics)
Select 5–15 files across layers (as applicable), prioritizing:
- Entry points / bootstrapping (main, server startup, app module)
- Routing/controllers/handlers
- Core business logic modules
- Data access layer / repositories
- Shared utilities and error types
- Observability hooks (logging/metrics/tracing)
- One or two “feature” modules end-to-end
- Test examples (unit + integration)

Exclude or de-prioritize:
- `node_modules/`, `dist/`, `build/`, `target/`, vendor dirs, generated code, minified bundles

---

## Execution Steps (Procedure)
### Step A — Scan the project
1. Capture a **directory tree** (depth-limited; exclude build artifacts and dependencies).
2. Identify languages and frameworks by:
    - build files
    - dependency manifests
    - imports and package/module naming
3. Identify CI/tooling indicators:
    - `.github/workflows/*`, `.gitlab-ci.yml`, `Jenkinsfile`, etc. (if present)
    - lint/format config files

### Step B — Select representative files
1. Choose files that show:
    - application wiring (DI/container, modules)
    - request handling and validation
    - error handling
    - persistence transactions/migrations
    - logging/metrics/tracing patterns
    - tests and fixtures
2. If uncertainty remains, ask for (or automatically locate) one additional example per layer.

### Step C — Infer conventions and patterns
From the sampled files, infer and document:
- Architectural style and layering
- Module boundaries and dependency direction rules
- Naming conventions and folder layout
- Error handling taxonomy and propagation
- Async/concurrency model
- API conventions (routing, versioning, pagination, idempotency)
- Data access patterns (ORM/query builder/raw SQL, transactions, migrations)
- Observability conventions (structured logging fields, correlation IDs, metric naming)
- Testing strategy (frameworks, naming, mocking, integration test setup)

### Step D — Produce structured output with evidence
1. For each claim, include:
    - **Evidence:** file paths and a short excerpt (redacted if needed)
2. Identify 1–3 “golden path” modules/files and explain why they are exemplary.
3. List open questions and the smallest set of additional files needed to increase confidence.

---

## Output Requirements (Format + Content)

### Output format
Use the following headings **exactly** (so downstream systems can parse it):
1. **Tech stack & tooling**
2. **High-level architecture**
3. **Design patterns & idioms**
4. **API / interface conventions (if applicable)**
5. **Data access & persistence**
6. **Observability & operational conventions**
7. **Testing strategy**
8. **Code conventions & style**
9. **Golden path examples**
10. **Open questions / what to inspect next**
11. **Conventions checklist**

### Evidence rules
- Under each section, add bullets.
- For each bullet, add an `Evidence:` line with:
    - file path(s)
    - short excerpt(s) (few lines)
    - redact secrets

---

## Acceptance Criteria
- Output is structured with the required headings.
- Claims are grounded in repository evidence (paths + excerpts).
- Secrets are not revealed (redaction is applied where needed).
- Includes a concise “Conventions checklist” (10–20 bullets).
- Includes actionable “Open questions / what to inspect next”.

---