# Sub-guide: Create docs/DATAFLOW.md

## Goal

Write `docs/DATAFLOW.md` — step-by-step traces of the most important data flows through
the system. Agents use this to understand how a request or event travels from entry point
to storage/output without re-reading the entire codebase. It bridges ARCHITECTURE.md
(static structure) with actual runtime behavior.

This file should optimize for:
- **Precision**: every class, method, table, and topic name matches the exact string in code
- **Navigability**: file paths at each step let agents jump directly to the relevant source
- **Completeness**: happy paths and significant error paths are both documented
- **Canonical names**: names in this document must match ARCHITECTURE.md exactly

Phase 3 writes the **working full-format draft** for data flows. A later packaging phase may
publish that content as `docs/DATAFLOW.md` plus `docs/DATAFLOW-<area>.md` siblings, but the
flow sections themselves still originate from this full-format draft.

## Existing-file behaviour — MANDATORY

> **CRITICAL:** If `docs/DATAFLOW.md` already exists in `<module-dir>/`, or if any
> `docs/DATAFLOW-*.md` siblings already exist in `<module-dir>/`, you MUST follow this
> protocol exactly. Skipping any step is a hard failure.

1. **Read the existing file family in full** before running any analysis step:
   - `docs/DATAFLOW.md`
   - every existing `docs/DATAFLOW-*.md`
2. **Re-run all analysis steps** against the current codebase — do not assume the existing
   content is current or complete.
3. **Verify each existing entry** is still accurate; update or remove stale items with
   evidence.
4. **Merge all new findings in** — no content from the existing file family may be silently
   dropped.
5. **Upgrade to the full working output format** if the existing file uses a minimal or
   different format. Every section in the output format below MUST be present in the result.
6. **Overwrite `docs/DATAFLOW.md`** with the merged, upgraded working draft. Do not assume the
   existing split siblings remain authoritative after this phase; a later packaging phase may
   rewrite or remove them.

Remove an entry only when code/config evidence confirms it is obsolete. A merged file that
is shorter than the original is a failure unless entries were explicitly found to be stale.

---

## Path rule

All file paths, evidence locations, and entry-point references in this document MUST be
relative to the repository root. Never emit absolute filesystem paths such as `/Users/...`.

---

## Steps

> **Language supplement:** After identifying the tech stack from the foundation documents,
> check whether `docs/tech/<primary-language>.md` exists alongside this sub-guide. If it
> exists, read it before tracing flows — it describes the persistence layer model, async
> patterns, and transaction conventions specific to this language ecosystem.

### 1. Read foundation documents

Read both before doing anything else:
- `CLAUDE.md` or `AGENTS.md` — project overview and tech stack
- `docs/ARCHITECTURE.md` — component map, entry points, communication mechanisms

These tell you what components exist and how they communicate, which informs which flows
are worth tracing. Every class and component named in a flow must also appear in
ARCHITECTURE.md — if it does not, add it there first.

---

### 2. Identify flows to trace

Select **2–4 primary flows** that together cover the major runtime paths through the
system. Choose candidates from these categories:

**Inbound HTTP/REST request** — a typical create or update operation (not just a
trivial GET). Pick one with meaningful logic: auth enforcement, validation, persistence,
and at least one side effect.

**Async event/message consumer** — a message arriving from a queue or topic that
triggers processing. Prioritise flows with idempotency logic or dead-letter handling.

**Scheduled/batch job** — a periodic background process that processes records in bulk.
Include if one exists.

**Outbound integration** — a call the system makes to an external service with retry or
circuit-breaker logic. Include as a standalone flow or as a step inside another flow.

**Bulk / ETL / fan-out** — a batch or pipeline job that reads many records, transforms
them, and writes to one or more sinks. Include when a significant portion of system
activity is data movement rather than request/response. Trace one representative pipeline
stage end-to-end. Use the Bulk / ETL / fan-out checklist in the Flow-type reference.

**Auth flow** — if authentication logic is non-trivial (custom JWT validation, OAuth2
token exchange, service-to-service auth), trace it as a dedicated flow or as a detailed
subsection of the HTTP flow.

If the codebase has only one flow type, trace 2–3 instances at different complexity
levels (e.g., simple read vs. write with side effects vs. write with async event).

**Multi-module repos:** Document at least one complete end-to-end flow per module.
Prefer flows that show how this module receives input from, or sends output to, sibling
modules — these cross-module flows are the most valuable for agents navigating the system.

**Parent/root modules:** The primary flows may be build, publish, config, or orchestration flows
rather than live request/runtime flows. That is acceptable, but the flow must still anchor to
concrete identifiers found on disk: Maven execution ids, build-service step names, shell
functions, Make targets, script entrypoints, or named config workflow identifiers. Avoid generic
labels like "root command", "build step", or "module flow".

---

### 3. Trace each flow

For each selected flow, **read the actual source files** — do not guess at the flow
from class names alone.

#### 3a. Find the entry point

Locate the exact method that receives the trigger. Use language-specific signals:

**Go:**
- HTTP: handler registered via `r.POST(...)`, `http.HandleFunc(...)`, or equivalent router
- Async: goroutine started with `go consumer.Run()` or a channel-polling loop

**Python / FastAPI:**
- HTTP: `@router.post()` / `@app.get()` decorated function
- Async: `@app.on_event("startup")` + message consumer loop or `asyncio.create_task()`

**Node.js / NestJS or Express:**
- HTTP: `@Controller()` + `@Post()` / `@Get()` (NestJS) or `router.post(...)` (Express)
- Async: `@EventPattern()` or `@MessagePattern()` (NestJS microservices)

**Java / Spring Boot:**
- HTTP: `@RestController` + `@PostMapping` / `@GetMapping` method
- `application.yml` → `server.port` for the HTTP port
- Async consumers, scheduled jobs, batch entry points: see `docs/tech/java.md`

**Rust:**
- HTTP: handler function registered with `axum::Router::new().route(...)` or `actix_web::web::post()`
- Async: `tokio::spawn(async { consumer.run().await })`

Record: **file path**, **class/function name**, **trigger** (HTTP method + path, topic name, cron expression).

**Parent/root-module rule:** If the module is a parent/root module and the relevant flow is
build/publish/config driven, the entry point may be a concrete non-class identifier instead of
`ClassName.method()`. Accept only identifiers that literally exist in source/config, such as:
- Maven execution ids like `spec-conditionals-preprocess`
- build-service step names like `compile_and_test`
- shell function names or script entrypoints
- Make targets
- named config workflow identifiers

Do not write generic placeholders such as "root commands", "build flow", or "runtime path".

#### 3b. Follow the call chain layer by layer

Read each method called in sequence. Document each step that:
- Enforces auth or authorization
- Validates input
- Transforms data between representations (DTO ↔ domain object ↔ persistence entity)
- Calls an external service
- Reads from or writes to persistent storage
- Publishes an event, invalidates a cache, emits a metric, or sends a notification
- Handles an error in a non-trivial way

For each step, note:

| Concern | What to document | Example |
|---------|-----------------|---------|
| **Auth** | Filter/guard class; what it validates; token location | `JwtAuthFilter` validates `Authorization: Bearer` header |
| **Validation** | Where; what constraints; exception on failure | `@Valid` on DTO; `MethodArgumentNotValidException` → 400 |
| **Data mapping** | Identify the number of distinct type layers (request type → domain type → persistence type, or flat request → db struct). Note the mapper class/function and direction. See `docs/tech/<language>.md` for layer-specific patterns. | Go/Rust: flat struct mapping is typical; Java: 3-4 layers common |
| **Transaction** | Where transaction boundaries are set and the propagation model. Note the mechanism (annotation, explicit begin/commit, context manager). | Check tech supplement for framework-specific transaction wiring |
| **Persistence** | Exact repository method; table/collection | `OrderRepository.save(entity)` → `orders` table |
| **Event publish** | Publisher class; topic name; timing (before/after commit) | `OrderEventPublisher.publishCreated()` → `orders.order.created` after TX commit |
| **Cache** | Cache name; key; hit/miss behavior; TTL | Checks `orders` cache key `order:{id}` TTL 5min; falls through to DB on miss |
| **External call** | Client class; endpoint; timeout; retry config | `InventoryClient.checkStock()` → `GET /stock/{sku}`; timeout 2s; 2 retries on 5xx |
| **Side effects** | Audit log, metric emission, email enqueue | Increments `orders.created` Micrometer counter |

Annotate reliability concerns inline using these bracket tags:
- `[Timeout: <value> (config: <key>)]`
- `[Retry: <policy> (Resilience4j: <name>)]`
- `[Cache: <name>, key <pattern>, TTL <value>]`
- `[Idempotency: <check mechanism>]`
- `[Transaction: <annotation location>, <propagation>]`

Only annotate what actually exists in the code. Do not annotate every step — only the
ones where the annotation changes how an agent should write code touching that step.

#### 3c. Document error paths

At each step that can branch on failure, document:
- The exception or error condition
- Where it is caught (which class/method)
- Whether it is re-wrapped in a different exception
- The HTTP status code / DLQ / compensating action produced

Summarise all error paths for the flow in an Error paths table (see output format).
Draw a separate simplified diagram only for error scenarios with significant logic of
their own (multiple steps, compensating events, DLQ routing).

#### 3d. Note cross-service boundaries

When a flow crosses a service boundary (HTTP call, gRPC call, Kafka message to a
different service), mark the boundary explicitly in both the steps and the diagram.
Document:
- Which client class initiates the call (and which service it lives in)
- What correlation/tracing headers are propagated (`X-Correlation-ID`, `traceparent`)
- Timeout and retry configuration for the call
- What happens when the downstream service is unavailable

---

### 4. Format each flow

Use the output format in the next section. Key formatting rules:

**Numbered steps**: use a numbered list for the prose description. Each step begins
with a bold concern label (`**Auth**`, `**Persistence**`, `**Event publish**`, etc.)
followed by either `ClassName.methodName()` or a concrete step/config identifier in backticks,
plus the file path.

**Fenced sequence diagram**: one diagram per flow showing the happy path. Use either
` ```mermaid` or ` ```text`. Text diagrams may use ASCII arrows (`->`, `-->`) or Unicode
box-drawing / arrow glyphs when that improves readability, but the participant names must
still be real code or runtime names from the module.

**Error paths table**: a table after the diagram summarising each error condition, where
it is caught, and what response/action it produces.

**Separate error-path diagram** (optional): only for error scenarios with significant
multi-step logic (e.g., retry-then-DLQ, compensating event publish).

**Width constraint**: diagrams must be ≤ 100 characters wide and ≤ 30 lines. If a flow
has more than 5–6 participants, split into two diagrams: entry/service layer and
persistence/integration layer.

---

### 5. Quality pass before finalizing

Before writing the final output, verify:

1. **Canonical names**: every class, method, topic, and table name matches the actual
   name in code (not a paraphrase or abbreviation). For parent/root modules, the same rule
   applies to execution ids, step names, shell functions, and Make targets.
2. **File paths**: every step cites the file containing that step's logic.
3. **No hallucinations**: nothing was inferred from class names alone — all steps were
   confirmed by reading source files.
4. **Error paths complete**: every step that can fail has an error path documented.
5. **Diagram consistency**: every participant in each diagram appears in the numbered steps.
6. **Flow index accurate**: the Flow Index table reflects all flows actually documented.
7. **Cross-service boundaries labeled**: any step crossing a service boundary is clearly
   marked in both steps and diagram.

---

## Output format

This format defines the Phase 3 working draft and the content-bearing split docs produced
later.

```markdown
# Data flows

> How data moves through the system at runtime. Read `docs/ARCHITECTURE.md` first to
> understand component boundaries. Each flow names exact classes, methods, concrete step ids,
> and file paths.

## Flow index

| # | Flow name | Entry point | Trigger | Final output |
|---|-----------|-------------|---------|-------------|
| 1 | <short name> | `ClassName.method()` or `<concrete-step-id>` | <trigger> | <DB write / event / response> |
| 2 | <short name> | `ClassName.method()` or `<concrete-step-id>` | <trigger> | <output> |

---

## Flow N: <Short descriptive name>

### Overview
<One sentence: what triggers this flow and what it ultimately produces.>

### Entry point
`ClassName.methodName()` or `<concrete-step-id>` — `path/to/File.java` or `path/to/config/file`
Trigger: <POST /api/v1/path | Kafka topic `name` | cron: `0 2 * * *`>
<For async consumers: Consumer group: `<group-name>`, Delivery: at-least-once | exactly-once>

### Steps (happy path)

1. **<Concern>** — `ClassName.methodName()` or `<concrete-step-id>` (`path/to/File.java` or `path/to/config/file`) <what it does>.
   [Timeout: <value> (config: `<key>`)]      ← include only if present
   [Retry: <policy> (lib: `<name>`)]         ← include only if present
   [Cache: <name>, key `<pattern>`, TTL <v>] ← include only if present
   [Idempotency: <mechanism>]                ← include only if present
   [Transaction: `@Transactional` on `ClassName.method()`, REQUIRED]  ← include only if present
   - On <failure condition>: <exception thrown> → <caught where> → <outcome>, flow ends.
   - On <success condition>: continues to step N+1.

2. **<Concern>** — ...

### Diagram

\`\`\`text
Participant1 -> Participant2 -> Participant3 -> ExternalSystem
  Participant1    Participant2    Participant3    ExternalSystem
       │               │               │               │
       │── method() ──►│               │               │
       │               │── call() ────►│               │
       │               │               │── POST /path ─►│
       │               │               │◄── 200 ────────│
       │               │◄── result ────│               │
       │◄── response ──│               │               │
\`\`\`

<For flows crossing service boundaries, label the boundary:>
\`\`\`
┌──────────── service-a ─────────────┐   ┌───── service-b ──────┐
│  Controller   Service   ClientClass │   │  Controller  Service  │
│      │           │           │      │   │       │          │    │
│      │           │── call() ─►│      │   │       │          │    │
│      │           │           │── GET /path ─────►│          │    │
│      │           │           │      │   │       │─ logic() ─►    │
│      │           │           │◄─── 200 ──────────│          │    │
└──────────────────────────────────────┘   └─────────────────────┘
\`\`\`

### Error paths

| Error condition | Exception / signal | Caught by | Response / action |
|---|---|---|---|
| <condition> | `ExceptionClass` | `HandlerClass.method()` | HTTP <status> `{...}` |
| <condition> | timeout | `RetryConfig` → `FallbackMethod` | HTTP 503 |
| <condition> | duplicate event | `IdempotencyService` | ack, skip processing |
| <condition> | all retries exhausted | `ConsumerErrorHandler` | route to `<dlq-topic>`, ack |

---

## Flow N+1: <Next flow name>

...
```

---

## Flow-type reference

Use these checklists when tracing each flow type to ensure complete documentation.

### Inbound HTTP/REST request

Mandatory steps to check for and document:
- [ ] Auth filter/middleware: class name, what it validates, where token is sourced
- [ ] Authorization: annotation or guard class, permission/role string checked
- [ ] Deserialization: DTO class name and file
- [ ] Validation: constraint source (`@Valid`, manual), exception class, HTTP status on failure
- [ ] Data mapping: how input types flow to persistence types (layer count and mapper — see tech supplement)
- [ ] Transaction boundary: where scoped and propagation model
- [ ] Primary persistence: exact method and table/collection
- [ ] Response serialization: what fields are excluded from the response
- [ ] Post-commit side effects: event publish, cache evict, audit log, metric, notification
- [ ] HTTP response: status code, body type, key headers (e.g., `Location`)

### Async event/message consumer

Mandatory steps to check for and document:
- [ ] Topic/queue name (exact string) and consumer group name
- [ ] Delivery guarantee: at-least-once vs. exactly-once
- [ ] Message deserialization: event class name
- [ ] Idempotency check: where, mechanism (Redis key, DB lookup), TTL, what happens on duplicate
- [ ] Business logic: service class and method
- [ ] Persistence: repository method and table
- [ ] Side effects: downstream events published, external calls made
- [ ] Acknowledgment: where `ack()` / `nack()` / `reject()` is called
- [ ] Dead-letter queue: topic/queue name, conditions that route to it
- [ ] Error handling: what happens on each category of failure (not found, parse error, downstream error)

### Scheduled/batch job

Mandatory steps to check for and document:
- [ ] Cron expression and what it means in plain English
- [ ] Cluster exclusivity: distributed lock mechanism (advisory lock, framework lock, etc.); see tech supplement for specifics
- [ ] Lock name and maximum hold duration (if applicable)
- [ ] What records are selected: query method, filter criteria, ordering
- [ ] Page/batch size and configuration key
- [ ] Per-record transaction scope: one TX per record vs. one TX for batch
- [ ] What constitutes "processed" for idempotency (status column, flag, etc.)
- [ ] Where failed records go: error table, DLQ, retry queue, logged and skipped
- [ ] Completion reporting: what is logged/metriced at job end
- [ ] Lock release

### Bulk / ETL / fan-out

For batch processing pipelines, ETL jobs, report generation, and event fan-out patterns.

Mandatory steps to check for and document:
- [ ] Input trigger: cron expression, upstream event, manual invocation, or pipeline dependency
- [ ] Input source: query method, filter criteria, ordering, and batch/page size + config key
- [ ] Transformation class/function: what type or shape changes occur per record or per batch
- [ ] Fan-out logic: if one input record produces multiple outputs, where the multiplication
      occurs and how output count is bounded
- [ ] Output sink(s): each distinct target — table name, topic name, file path, external API
- [ ] Ordering / partitioning requirements: whether output ordering is required and how maintained
- [ ] Progress tracking: checkpoint column, watermark, cursor file, or offset that enables resume
      from mid-stream on failure
- [ ] Partial failure handling: are failed records retried individually, dead-lettered, or
      skipped with logging? What marks a record as "poison"?
- [ ] Idempotency: if the job is re-run from the start, what prevents duplicate output writes?
- [ ] Completion signal: what is logged/emitted/committed at job end to signal success and
      record count?

### Outbound integration call

Mandatory steps to check for and document:
- [ ] Client class name and file path
- [ ] Target service/system name and base URL (or config key)
- [ ] HTTP method + path called, request body/params
- [ ] Timeout value and config key
- [ ] Retry policy: max attempts, backoff strategy, retryable status codes / exceptions
- [ ] Circuit breaker: library, config name, open/half-open behavior
- [ ] Idempotency key if used (e.g., Stripe idempotency key)
- [ ] Response mapping: how the external response is converted to the internal domain model
- [ ] Failure behavior: fallback value, exception thrown, circuit open behavior

---

## ASCII diagram conventions

### Arrow types

| Arrow | Meaning |
|-------|---------|
| `──►` | Synchronous call or send |
| `◄──` | Return value or response |
| `- -►` | Async / fire-and-forget (queue publish, event emit) |
| `◄- -` | Async response or callback |

### Annotations

```
──── methodName(args) ────►        method call with arguments
──── POST /path {body} ────►       HTTP request
◄─── HTTP 200 {body} ────          HTTP response
─[Timeout: 2s] ────►               annotate reliability concern
─[error: ExceptionClass] ─►        error branch
─[Cache miss] ────►                conditional branch label
```

### Notes

Place inline annotations beside the arrow or on the next line, indented:

```
  Service          Repository
     │                 │
     │── save(order) ──►│   [Transaction: @Transactional]
     │                 │── INSERT INTO orders
     │                 │     [Idempotency: UNIQUE(idempotency_key)]
     │◄── OrderEntity ──│
```

---

## Aggregation synthesis (for chunk-based analysis)

When a module is large enough to be split into multiple analysis chunks, the aggregation
subagent MUST do more than paste chunk outputs together. Follow these rules:

### Stitch cross-chunk flows into complete end-to-end flows

After collecting all chunk partial flows, identify flows that are continuations of each other.
Look for these signals across chunk boundaries:
- **Same entity name** in a chunk's exit step and another chunk's entry step
- **Same operation context** (same HTTP request, same Kafka message thread)
- **Same request thread** (same correlation ID, same DTO class being passed)

When continuation signals are found, stitch the partial flows into a **single unified flow**
spanning the full module. A flow that starts at an HTTP handler in chunk-1 and ends at a
DB write in chunk-2 MUST appear as one complete flow — not two separate flows that start and
stop mid-process.

### Flag incomplete flows

If a flow still lacks a clear termination point after attempting to stitch across chunks,
flag it explicitly:

```
[INCOMPLETE — chunk boundary, verify manually]
```

Do not silently drop the incomplete portion or leave it as a dangling partial flow.

### Update the Flow index

After stitching, update the `## Flow index` table to reflect the complete flows, not the
chunk-level partial flows. Every stitched flow must have a single entry in the index.

---

## Style and constraints

- Use **exact names** from the codebase: class names, method names, table names, topic names.
  A renamed or paraphrased name causes agent navigation failures.
- **One diagram per flow, one concern per step.** Do not combine multiple flows in one diagram.
- **Show the happy path in the main diagram.** Add separate error-path diagrams only for
  error scenarios with significant multi-step logic.
- **Do not infer from class names.** Read the actual source file before documenting a step.
- **Reference ARCHITECTURE.md names.** Every component named here must also be named there.
- **Non-duplication with ARCHITECTURE.md**: component descriptions (responsibility, tech stack,
  module boundaries) live in `ARCHITECTURE.md`. In flow steps, name the component and link
  to `ARCHITECTURE.md` rather than re-describing it.
- **Progressive disclosure**: if a single flow's documentation exceeds ~60 lines, split it
  to a separate file (e.g., `docs/flows/flow-name.md`) and link from the Flow index.
- **Annotate reliability inline.** Timeout, retry, cache, idempotency — bracket-tagged,
  adjacent to the relevant step. Only annotate what actually exists.
- If evidence for a step cannot be found, mark it `[unverified]` rather than guessing.
- **Never produce a thinner document than the one you found.** If an existing file has 5
  sections and the full output format has 10, your output MUST have all 10, with the original
  5 sections preserved and expanded where evidence supports it.
