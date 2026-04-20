# Sub-guide: Create docs/ARCHITECTURE.md

## Goal

Write `docs/ARCHITECTURE.md` — a high-signal, evidence-based structural map of the
codebase that later sub-guides (`PATTERNS`, `DATAFLOW`, `DECISIONS`, `GLOSSARY`) use as
their primary source of truth.

This file should optimize for:
- **Fast onboarding** (a new agent can navigate the repo without re-exploring)
- **Correctness over completeness** (no speculation presented as fact)
- **Traceability** (every major claim tied to a file path, class name, or config key)
- **Scoped retrieval** (agents find what they need quickly; link to deeper docs rather than embed)

Guiding frameworks: arc42 (structured architectural communication), C4 model (context →
containers → components), and agent-context research showing that tables + file paths +
canonical names outperform prose for LLM comprehension.

## Existing-file behaviour — MANDATORY

> **CRITICAL:** If `docs/ARCHITECTURE.md` already exists in `<module-dir>/`, you MUST follow this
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

Remove an entry only when code/config evidence confirms it is obsolete. A merged file that
is shorter than the original is a failure unless entries were explicitly found to be stale.

---

## Write-as-you-go

Write sections of `docs/ARCHITECTURE.md` as each analysis step completes — do not wait until the full analysis is done. Start with the Overview and Entry Points table, then populate remaining sections as you finish them. Sections can be edited and expanded later.

---

## Path rule

All file paths, evidence locations, and config file references in this document MUST be
relative to the repository root. Never emit absolute filesystem paths such as `/Users/...`.

---

## Steps

> **Language supplement:** After identifying the tech stack from the foundation documents,
> check whether `docs/tech/<primary-language>.md` exists alongside this sub-guide file.
> If it exists, read it before analyzing entry points and modules — it contains
> language-specific detection signals, entry-point patterns, and layer models.

### 1. Read the foundation

Read the best available foundation document before doing anything else — it contains the
project overview, tech stack hints, and key directories that orient the rest of this analysis.
Check in order and use the first one that exists:
1. `CLAUDE.md` — preferred; created by Phase 1 of this skill
2. `AGENTS.md` — fallback if CLAUDE.md is absent (e.g., running Phase 2 standalone)
3. `README.md` (or `README.rst`, `README.adoc`) — last resort; useful but less structured

Then inspect the top-level repo structure to confirm system boundaries and deployment units:
- List top-level directories and note what each contains
- Check for `package.json`, `pom.xml`, `build.gradle`, `go.mod`, `Cargo.toml`,
  `pyproject.toml`, `requirements.txt` — these identify language and package manager
- Check for monorepo signals: `nx.json`, `turbo.json`, `lerna.json`, `pnpm-workspace.yaml`,
  `Cargo.toml` with `[workspace]`, root `build.gradle` with `subprojects`
- Check for infrastructure: `docker-compose.yml`, `Dockerfile`, `k8s/`, `infra/`, `.github/workflows/`

### 2. Identify the project type

Determine which category applies — this shapes which sections are most important:

| Type | Signals | Focus areas |
|------|---------|-------------|
| **Monolith** | Single deployable, one source root | Layering, module boundaries, DB schema |
| **Modular monolith** | Single deployable with explicit module boundaries | Module interfaces, internal event bus |
| **Microservices** | Multiple `cmd/` dirs or `services/` subdirectories | Service map, inter-service contracts |
| **Monorepo** | Workspace config, `apps/`+`libs/` dirs, multiple entry points | Workspace layout, dependency rules |
| **Library/SDK** | No `main()`, `lib.rs` or `index.ts` as root, semver | Public API surface, package layout |
| **CLI tool** | `main()` entry, argument parsing framework | Command tree, config resolution |

---

### 3. Find entry points

Entry points are the highest-priority elements — they are where agents start reading code.
Identify **all** entry points, not just the primary one.

**Detection strategies by language/framework:**

**Go**
- `cmd/*/main.go` — each `cmd/` subdirectory is a deployable binary
- `func main()` + `http.ListenAndServe` / `r.Run()` (gin) / `e.Start()` (echo)
- `cobra.Command` with `RunE:` field — CLI entry points
- `go consumer.Run()` goroutine — async consumer entry point

**Python / FastAPI**
- `FastAPI()` instance + `app.include_router()` calls + `uvicorn.run()`
- `@router.get`, `@router.post` decorators in router files
- `@app.on_event("startup")` / `@app.lifespan` — initialization hooks

**Python / Django**
- `manage.py` for CLI, `wsgi.py` / `asgi.py` for HTTP
- Root `urls.py` → `urlpatterns` → `include()` chains to app urls

**Node.js / Express or NestJS**
- `src/main.ts`, `src/server.ts`, or `src/index.ts` — look for `listen()` or `NestFactory.create()`
- NestJS: `*.module.ts` define module boundaries; `*.controller.ts` with `@Controller()` define route groups
- Express: `app.use()` and `app.listen()` locations

**Java / Spring Boot**
- `@SpringBootApplication` annotation → class with `public static void main()`
- `@RestController` / `@Controller` classes — HTTP entry points
- `application.yml` → `server.port` declares the HTTP port
- Async consumers, scheduled jobs, batch jobs: see `docs/tech/java.md`

**Rust**
- `src/main.rs` for binary, `src/lib.rs` for library
- `#[tokio::main]` async entry point
- `axum::Router::new()`, `actix_web::HttpServer::new()` for HTTP servers

**gRPC (any language)**
- `.proto` files in `proto/`, `api/`, or `src/` — service and message definitions
- Generated stub files: `*_grpc.pb.go` (Go), `*_pb2_grpc.py` (Python), `*Grpc.java` (Java), `*.grpc.ts` (Node)
- Server startup registers services with a gRPC server instance

Document each entry point with: file path, function/class name, trigger type, and port/topic/schedule.

---

### 4. Map modules and packages

Walk the source tree. For each significant module, package, or service:
- Name it (use the exact directory/package name from code).
- State its primary responsibility in one sentence.
- Identify its public interface: exported classes, REST endpoints, CLI commands, events, SDK symbols.
- Note ownership boundaries: internal-only vs. externally consumed.
- Identify what it must NOT import (layering rules, if any).
- Add evidence: file paths, key class names, route prefixes, config entries.

For monorepos: map top-level workspace members first, then recurse one level into large members.
For microservices: create a service map table first, then detail each service's internal structure.
For modular monoliths: emphasize module interface contracts and what crosses boundaries.

Prioritise architecturally significant modules. Omit trivially simple utility folders unless
they are imported unusually widely.

---

### 5. Identify the tech stack

List every framework, library, or external service that shapes how the codebase is
structured — not exhaustive dependency lists, but those that drive architecture.

Verify each item by one of:
- Dependency manifest / lockfile (`pom.xml`, `package.json`, `go.mod`, `Cargo.toml`, `pyproject.toml`)
- Runtime config (`application.yml`, `.env.example`, `docker-compose.yml`)
- Import/annotation usage in source files
- Infrastructure or deployment manifests

**Categories to cover:**
- Language + runtime version (from toolchain file or build manifest)
- Web / API framework (FastAPI, Gin, Express, NestJS, Axum, Spring Boot, …)
- Persistence (Prisma, SQLAlchemy, GORM, TypeORM, sqlc, JPA/Hibernate, raw SQL, …)
- Messaging / eventing (Kafka, RabbitMQ, SQS, NATS, …)
- Caching (Redis, Memcached, in-memory, …)
- Auth (JWT library, OAuth2, Passport, Spring Security, …)
- Observability (OpenTelemetry, Datadog, Prometheus, …)
- Testing (pytest, Go testing, Jest, JUnit, cargo test, …)
- Build tooling (Make, Cargo, pnpm, Gradle, Maven, esbuild, …)
- Schema / contracts (Protobuf `.proto` files, OpenAPI spec, JSON Schema)
- External services called (third-party APIs, internal platform services)

If a technology is only suspected but not confirmed, include it under
**Unknowns / needs verification** instead of asserting it as fact.

---

### 6. Document configuration

Configuration is frequently opaque to agents. Document:
- Where config values come from: environment variables, config files, secrets manager, CLI flags
- The `.env.example` or equivalent template file (list key variables)
- Runtime profiles / environments if present (`application-{profile}.yml`, `NODE_ENV`, etc.)
- Config validation: where and how invalid config fails at startup
- Feature flags: which flags exist and what they gate

For each config variable that materially affects runtime behaviour, document:
- Variable name
- Whether required or optional
- Default value if any
- What it controls

---

### 7. Map data models (if applicable)

For systems with persistent state, document the core entities:

For each core entity:
- Canonical storage: table name, collection, file path
- Schema / migration file
- Domain object / class name and file
- API representation (DTO, response type) if different
- Key fields: enums, foreign keys, timestamps with semantics
- Events emitted when the entity changes (if event-sourced or event-driven)

Focus on 3–6 central domain entities. Omit lookup/reference tables unless they drive architecture.

---

### 8. Describe component communication

For each pair (or group) of components that communicate, note:
- Mechanism: synchronous REST/gRPC, async messaging, shared DB, in-process call, file system
- Directionality: caller → callee
- Trigger type: request-driven, event-driven, scheduled
- Protocol and transport detail: HTTP+JSON, gRPC, Kafka topic name, SQL table
- Key reliability behaviour: retry, idempotency, at-least-once (only if evident)

Document inter-service contracts where available:
- REST: OpenAPI spec file path or base URL + key endpoints
- Events: topic name, schema file, producer, consumers
- gRPC: `.proto` file path

Focus on major runtime interactions. Omit internal helper method calls.

---

### 9. Draw the ASCII component diagram

Produce a simple ASCII diagram showing the major components and their connections.
Keep it compact — aim for ≤ 35 lines. Use arrows to show direction.

Arrow conventions:
- `──►` synchronous call (REST, gRPC, in-process)
- `- -►` async / message (queue, topic)
- `◄──` return / response
- `[label]` annotates the edge (protocol, topic name, etc.)

**Diagram quality rules:**
- Include a title line (system name + what the diagram represents).
- Use consistent abstraction level (avoid mixing low-level classes with high-level systems).
- Label important edges with protocol or intent.
- Include external actors/systems (users, external APIs, managed services like RDS, Kafka).
- Every node in the diagram must appear in at least one table entry.
- For microservices, draw a C4 Container-level diagram showing all services + shared infra.
- For monoliths, draw a C4 Component-level diagram showing layers/modules.

Example style (adapt to the actual project):
```
┌──────────────┐   REST    ┌──────────────┐   JDBC   ┌──────────────┐
│   API Layer  │ ───────►  │ Service Layer│ ───────►  │  PostgreSQL  │
└──────────────┘           └──────────────┘           └──────────────┘
                                  │ publish
                                  ▼
                           ┌──────────────┐      ┌──────────────────┐
                           │  Kafka topic │ - -► │ notifications-svc │
                           └──────────────┘      └──────────────────┘
```

---

### 10. Document deployment topology (if evidence exists)

If infrastructure files exist (`Dockerfile`, `docker-compose.yml`, `k8s/`, `infra/`, CI configs):
- List deployable units and their runtime environments
- Note container orchestration (Kubernetes, ECS, Heroku, etc.)
- Note managed services (RDS, ElastiCache, MSK, etc.) vs. self-hosted
- Note CI/CD pipeline entry: which file triggers builds/deploys
- Note environment names if multiple exist (dev, staging, prod)

If no infra evidence exists, omit this section rather than speculating.

---

### 11. Run a quality pass before finalizing

Before writing the final output, verify:

1. **Canonical names**: every module/service/entity name in the doc matches the actual
   name in code (directory name, class name, table name). No renamed or generalized names.
2. **Coverage**: all major runtime components are represented; no silent gaps.
3. **Evidence**: every non-trivial claim has a file path or config key reference. **Every
   row in every table MUST have a specific Evidence field — generic descriptions without
   file path citations are a failure.**
4. **No hallucinations**: any uncertain item is explicitly flagged as unverified. Document
   what is UNIQUE to this module's domain. Generic tables copied from the guide template
   that do not reflect this module's actual code are a failure.
5. **Entry points complete**: at least one entry point per deployable unit is documented.
6. **Readability**: tables are scannable; wording is concise and specific.
7. **Diagram consistency**: every node in the diagram appears in the tables.
8. **Cross-module interactions**: for parent/root modules with >1 child module, the
   `## Cross-module interactions` table is present and documents dependency direction.

If confidence is low for any section, include that uncertainty explicitly under
"Unknowns / needs verification".

---

## Output format

```markdown
# Architecture

## Overview
<3–5 sentences: what the system does, its scope and boundary, project type
(monolith / microservices / library / CLI), and top-level decomposition>

## Scope and assumptions
- Scope: <what codebase/subsystems this document covers>
- Project type: <Monolith | Modular monolith | Microservices | Monorepo | Library | CLI>
- Assumptions: <important assumptions made during analysis>
- Unknowns / needs verification:
  - <item — state what is unclear and where to look>

## Entry points

| Type | File | Function / Class | Trigger | Notes |
|------|------|-----------------|---------|-------|
| HTTP server | `src/main.ts` | `bootstrap()` | process start | NestJS, port 3000 |
| Kafka consumer | `src/consumers/order.consumer.ts` | `OrderConsumer.handleOrder()` | event: `orders.order.created` | at-least-once |
| Scheduled job | `src/jobs/sync.job.ts` | `SyncJob.run()` | cron: `0 */5 * * *` | every 5 min |

## Modules / packages

| Module | Path | Responsibility | Public interface | Must NOT import | Key dependencies | Evidence |
|--------|------|---------------|-----------------|-----------------|-----------------|---------|
| `<name>` | `src/<path>/` | <one sentence> | <exports / route prefix / events> | <forbidden imports> | <depends on> | `<key file>` |

## Tech stack

| Concern | Technology | Version | Role in architecture | Evidence |
|---------|-----------|---------|----------------------|----------|
| Web framework | NestJS | 10.x | HTTP routing, DI container, module system | `package.json` |
| Persistence | TypeORM | 0.3.x | ORM for PostgreSQL; entities in `src/**/*.entity.ts` | `package.json`, `src/app.module.ts` |
| Messaging | Kafka | 3.x | Async inter-service events | `docker-compose.yml`, `src/consumers/` |
| Auth | JWT (custom) | — | Bearer tokens validated in `AuthGuard` | `src/auth/auth.guard.ts` |

## Configuration

Config source: <environment variables | config files | both>
Template: <path to .env.example or equivalent>

| Variable | Required | Default | Controls | Evidence |
|----------|----------|---------|---------|----------|
| `DATABASE_URL` | yes | — | PostgreSQL connection | `.env.example`, `src/config/...` |
| `KAFKA_BROKERS` | yes | — | Comma-separated Kafka broker addresses | `.env.example`, `src/config/...` |
| `LOG_LEVEL` | no | `info` | Log verbosity (debug/info/warn/error) | `.env.example`, `src/config/...` |
| `FEATURE_NEW_CHECKOUT` | no | `false` | Enables new checkout flow (see `src/checkout/`) | `.env.example`, `src/config/...` |

## Core data models (optional — include if system has significant domain entities)

### `<EntityName>`
- Storage: `<table_name>` (PostgreSQL) — schema: `db/migrations/001_<entity>.sql`
- Domain object: `src/domain/<entity>.entity.ts`
- API DTO: `src/api/dto/<entity>-response.dto.ts`
- Key fields: `id` (UUID), `status` (enum: `pending|active|cancelled`), `created_at` (UTC)
- Events emitted: `<domain>.<entity>.<action>` on state change

## Component communication

| From | To | Mechanism | Trigger | Contract / topic / endpoint | Evidence |
|------|----|-----------|---------|----------------------------|---------|
| API layer | Service layer | in-process call | request | — | `src/orders/orders.controller.ts` |
| orders-service | inventory-service | REST HTTP | request | `GET /inventory/{sku}` | `src/clients/inventory.client.ts` |
| orders-service | Kafka | publish | on order create | topic: `orders.order.created` | `src/events/order.publisher.ts` |
| Kafka | notifications-service | consume | event | topic: `orders.order.created` | `services/notifications/src/consumers/` |

## Component diagram

```
<title: system name — component/container view>

<ASCII diagram, ≤ 35 lines>
```

## Deployment topology (omit section if no evidence)

- Platform: <Kubernetes on EKS | Docker Compose | Heroku | bare metal | …>
- IaC: <path to Terraform/Pulumi/CDK> (if present)
- Deployable units: <list service name → image/chart name>
- Managed services: <RDS, ElastiCache, MSK, etc.>
- CI/CD: <.github/workflows/deploy.yml | Jenkinsfile | …>
- Environments: <dev | staging | prod> → <how they differ>

## Architectural risks / hotspots (optional but recommended)
- <single point of failure, tight coupling, unclear ownership, known tech debt>
- <deprecated subsystem that must not be extended>
- <non-obvious constraint that changes how agents should write code>

## Cross-module interactions (include only when >1 module — parent/root ARCHITECTURE.md only)

> Document the dependency direction, not just the existence of a relationship.

| From module | To module | Mechanism | Data exchanged | Evidence |
|-------------|-----------|-----------|----------------|---------|
| `<module-a>` | `<module-b>` | <REST \| gRPC \| Kafka topic \| shared DB \| in-process> | <what is sent/received> | `<client class or config key>` |

## Next-doc handoff notes (INTERNAL — removed after Phase 5)

> **This section is for agent orchestration only. The repo-onboard orchestrator will strip
> it before publishing. Do not include it in the final committed ARCHITECTURE.md.**

- For `docs/PATTERNS.md`: <where coding idioms are concentrated; exemplary files to read>
- For `docs/DATAFLOW.md`: <top 2–4 flows worth tracing; entry class for each>
- For `docs/DECISIONS.md`: <non-obvious choices; ADR files if they exist>
- For `docs/GLOSSARY.md`: <domain terms/acronyms discovered; any name aliasing found>
```

---

## Style and constraints

- Use **exact names** from the codebase: module directories, class names, table names, topic names.
  The same concept must have the same name everywhere in this document.
- **Prefer tables and lists** over prose for factual mappings — they are parsed more reliably.
- **Do not paste large code blocks** — this is a map, not a source dump. File paths and
  function signatures are sufficient evidence.
- **Link, don't embed**: if a section would exceed ~30 lines, create a separate file and link to it.
- **Non-duplication with AGENTS.md**: project overview, runtime version, commands, and
  coding conventions are authoritative in `AGENTS.md`. Reference them with a link rather
  than repeating them here. ARCHITECTURE.md adds depth — component structure, data models,
  communication, deployment — not a restatement of the basics.
- **No speculation as fact**: if you cannot find evidence, say so explicitly rather than guessing.
- Keep tables readable: split dense entries into multiple rows rather than cramming.
- Omit sections where no evidence exists (e.g., omit "Deployment topology" for a library).
- Mark anything uncertain with `[unverified]` inline rather than silently omitting it.
- **Never produce a thinner document than the one you found.** If an existing file has 5
  sections and the full output format has 10, your output MUST have all 10, with the original
  5 sections preserved and expanded where evidence supports it.
