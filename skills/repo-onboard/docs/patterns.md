# Sub-guide: Create docs/PATTERNS.md

## Goal

Write `docs/PATTERNS.md` — a catalogue of the coding conventions and idioms used
consistently throughout this codebase. Agents use this to write new code that fits in
without triggering style or convention review comments.

This file should optimize for:
- **Actionability**: every entry answers "how do I do X here?" not "why do we do X?"
- **Precision**: exact names, file references, and code shapes — not abstract descriptions
- **Status clarity**: every pattern is marked as established, legacy, or a one-off
- **Coverage of non-obvious patterns only**: do not document what a linter or formatter
  already enforces; do not document what any competent engineer would do by default

Phase 3 writes the **working full-format draft** for patterns. A later packaging phase may
publish that content as `docs/PATTERNS.md` plus `docs/PATTERNS-<area>.md` siblings, but the
pattern entries themselves still originate from this full-format draft.

## Existing-file behaviour — MANDATORY

> **CRITICAL:** If `docs/PATTERNS.md` already exists in `<module-dir>/`, or if any
> `docs/PATTERNS-*.md` siblings already exist in `<module-dir>/`, you MUST follow this
> protocol exactly. Skipping any step is a hard failure.

1. **Read the existing file family in full** before running any analysis step:
   - `docs/PATTERNS.md`
   - every existing `docs/PATTERNS-*.md`
2. **Re-run all analysis steps** against the current codebase — do not assume the existing
   content is current or complete.
3. **Verify each existing entry** is still accurate; update or remove stale items with
   evidence.
4. **Merge all new findings in** — no content from the existing file family may be silently
   dropped.
5. **Upgrade to the full working output format** if the existing file uses a minimal or
   different format. Every section in the output format below MUST be present in the result.
6. **Overwrite `docs/PATTERNS.md`** with the merged, upgraded working draft. Do not assume the
   existing split siblings remain authoritative after this phase; a later packaging phase may
   rewrite or remove them.

Remove an entry only when code/config evidence confirms it is obsolete. A merged file that
is shorter than the original is a failure unless entries were explicitly found to be stale.

---

## Write-as-you-go

Write each section of `docs/PATTERNS.md` as you finish analysing that category — do not accumulate all findings and write at the end. Once a section is drafted, it can be edited and expanded later, but the file should be incrementally populated throughout the process.

---

## Path rule

All evidence paths and canonical references in this document MUST be relative to the repository
root. Never emit absolute filesystem paths such as `/Users/...`.

---

## Output format reminder — MANDATORY

> **Read this before starting any analysis.** Every pattern entry MUST use this exact structure.
> A numbered list (`## 1) Pattern name`), bullet list, or prose summary is a failure regardless
> of content quality. The orchestrator's prompt included mandatory format requirements — follow them.
> This format defines the Phase 3 working draft and the content-bearing split docs produced later.

Minimum required fields per entry (full template in "Output format" section below):

### <Pattern name>

**Status:** ESTABLISHED | LEGACY (do not extend) | CONFLICT (see below)
**Pattern type:** <canonical CS/SE name, e.g., "Repository Pattern", "Guard Clause", "Builder">
**Evidence:** <N occurrences across: path/to/File1.java, path/to/File2.java>

<One sentence: what the pattern is and when it applies.>

**Example**
```<lang>
<language-appropriate PATTERN comment, e.g. `// PATTERN: ...`, `# PATTERN: ...`, `<!-- PATTERN: ... -->`, `-- PATTERN: ...`>
<code snippet ≤ 20 lines>
```

**Canonical reference:** `path/to/CanonicalFile.java` (lines N–N)

Use the comment style that matches the snippet language. Do not force `// PATTERN:` into shell,
XML, SQL, YAML, or other non-`//` syntaxes.

Entries MUST be grouped under category sections (`## Naming conventions`, `## Error handling`,
`## Testing`, etc.). Begin the document with `# Patterns` and `## Pattern status legend`.

---

## Steps

> **Language supplement:** After reading foundation documents and identifying the tech
> stack, check whether `docs/tech/<primary-language>.md` exists alongside this sub-guide.
> If it exists, read it before sampling source files — it contains language-specific
> library names, DI wiring patterns, and canonical examples for this codebase.

### 1. Read foundation documents

Read both before doing anything else:
- `AGENTS.md` or `CLAUDE.md` — project overview and tech stack
- `docs/ARCHITECTURE.md` — module map and tech stack, so you know which modules exist
  and which frameworks are in use before sampling source files

---

### 2. Classify patterns before documenting them

Before writing any pattern entry, classify every pattern you find into one of three
categories. **Only document ESTABLISHED patterns as patterns to follow.** Document
LEGACY patterns as "do not extend" warnings. Ignore ONE-OFF patterns.

| Status | Definition | Signal |
|--------|-----------|--------|
| **ESTABLISHED** | Used identically in 3+ independent locations, across different modules, with recent activity | Consistent form, recent commits, test utilities match the pattern |
| **LEGACY** | Was the standard, now deprecated; still present at scale but being removed | TODO/FIXME/DEPRECATED comments, parallel newer pattern, no new usages in recent commits |
| **ONE-OFF** | 1–2 occurrences, context-specific, no evidence of team adoption | Single module, author-specific, or working around a specific third-party constraint |

Evidence signals for each classification:
- **ESTABLISHED**: 3+ consistent occurrences across distinct packages; test helpers match
  the pattern; no TODO saying "migrate away from this"
- **LEGACY**: `@Deprecated`, `// TODO: migrate to X`, parallel newer approach in same codebase,
  all recent commits to these files are refactors away from the pattern
- **ONE-OFF**: appears only in one module; context-specific constraint; no corresponding
  test helper; old with no replication elsewhere

When a pattern is ESTABLISHED but a newer alternative is being introduced, document both
with an explicit resolution rule (see "Handling conflicting patterns" in Style section).

**Class-type-specific patterns**: After classifying a pattern, check whether it varies
by base class or interface. Implementations of `ErrorHandler` may use different error
propagation than implementations of `MessageConsumer` — and both can be ESTABLISHED.
Document them as separate entries when the variation is driven by the type's contract
(not incidental). If a pattern applies identically across all types in a category,
escalate it to a single general entry rather than repeating it per type.

---

### 3. Sample source files

Select **10–20 source files** spread across different modules and layers. Read them to
extract recurring patterns. Do not read test files first — start with production source
to understand the standard, then read test files to understand the testing patterns.

**Sampling strategy:**

Read at minimum:
- 2–3 controller/handler/route files (HTTP entry points)
- 2–3 service/use-case files (business logic)
- 2–3 repository/data-access files
- 1–2 domain model/entity files
- 2–3 test files (unit and integration)
- 1–2 configuration files
- 1–2 exception/error handling files

Prioritise files that are:
- Not trivially simple (real logic, multiple dependencies, non-trivial error handling)
- Representative of the most commonly touched layer (usually the service layer)
- Recently modified (recent commits indicate current standards)

Avoid files that are:
- Generated (`@Generated`, `// auto-generated`, `// DO NOT EDIT`)
- One-off utilities used nowhere else
- Migration files, seed scripts, or test fixtures

---

### 4. Extract patterns by category

For each category below, identify the dominant pattern in this codebase.
If a category does not apply (no tests, no logging, etc.), omit it.

If a category has meaningfully different patterns for different class types (e.g., error
handling differs between `@RestController` handlers and `@KafkaListener` consumers),
document each type-specific variant as a named sub-pattern rather than forcing a single
entry. A single entry that only partially describes each type is worse than two accurate
type-specific entries.

#### Naming conventions

Extract the actual naming rules by inspecting real file and class names, not by
reading a style guide document.

- **File/module names**: PascalCase, kebab-case, snake_case? What suffix conventions
  exist? (`UserService`, `user.service.ts`, `user_service.py`, `user-service.go`)
- **Class/struct names**: Suffix conventions — `Service`, `Controller`, `Repository`,
  `Handler`, `Dto`, `Entity`, `Manager`, `Mapper`, `Factory`, `Spec`
- **Interface names**: `I`-prefixed (Java/C#) or not (Go/TypeScript)? Are interfaces
  named by the consumer or the implementor (Go convention)?
- **Method/function names**: Are `get*`, `find*`, `fetch*` semantically distinct?
  What verb conventions exist for commands vs. queries?
- **Test class/file names**: `*Test`, `*Spec`, `*IT`, `test_*`, `*_test.go`
- **Test method names**: `should_X_when_Y()`, `testX()`, `given_X_when_Y_then_Z()`
- **Constants**: `SCREAMING_SNAKE_CASE` or `PascalCase` enum members?
- **Private members**: `_prefix`, `#private`, or access modifier only?

#### Error handling

- **Exception/error type hierarchy**: Is there a base exception class? Are there
  domain-specific subclasses? (`DomainException`, `NotFoundException`, `ValidationException`)
- **Result types**: Does the codebase use `Result<T, E>`, `Either`, `Optional`, or
  exceptions only? Is there a policy on which to use when?
- **HTTP error mapping**: Where does domain error → HTTP status translation happen?
  One global handler, or per-controller?
- **Error response shape**: Is there a standard error DTO? What fields? (`code`, `message`,
  `details`, `traceId`, `instance`)
- **Re-throw vs. wrap policy**: When catching a low-level exception, is it re-thrown as-is,
  wrapped in a domain exception, or swallowed? If wrapped, what context is added?
- **Error propagation discipline**: At which layer are exceptions logged? (Document the
  rule — e.g., "log only at the entry point, not at each layer")

#### Logging

- **Logger instantiation**: Static field, Lombok `@Slf4j`, injected logger, or language
  built-in (`logging.getLogger(__name__)`, `slog.Default()`, `zap.NewNop()`)
- **MDC / context fields**: What fields are injected into the logging context (`traceId`,
  `userId`, `requestId`, `spanId`)? Are they set by middleware automatically or manually?
- **Log level semantics**: Project-specific definitions — especially whether `WARN` means
  "action required" or is informational
- **What must not be logged**: PII fields, credentials, large payloads — and how the
  codebase enforces this (annotations, wrappers, code review convention)
- **Structured vs. string logging**: Does the project use structured JSON fields
  (`log.WithField("userId", id).Info("...")`) or string interpolation?

#### Testing

- **Test organisation**: Are tests co-located with source (`foo.ts` → `foo.test.ts`) or
  in a separate directory tree? Unit vs. integration split?
- **Test class/file naming**: Exact suffix convention with examples
- **Test method naming**: Exact convention with examples (`should_X_when_Y()`)
- **Fixture/data setup**: `@BeforeEach` setup, dedicated builder classes, in-test builder
  fluent calls, shared fixture files?
- **Mocking framework and style**: Which library? BDD-style (`given/when/then`) or
  classic (`when(...).thenReturn(...)`)? Where do mocks live relative to tests?
- **Test doubles preference**: Mocks vs. stubs vs. in-memory fakes vs. Testcontainers?
  Is there a policy on when each is appropriate?
- **Assertion library**: AssertJ, JUnit `assertEquals`, Hamcrest, pytest `assert`,
  Go `testify`? Are soft assertions used?
- **Integration test infrastructure**: Spring `@SpringBootTest`, Testcontainers,
  embedded DB (H2), WireMock? What is the policy on database state between tests?

#### Dependency injection

> See `docs/tech/<language>.md` for framework-specific DI annotations and wiring patterns.

- **Injection style**: Constructor vs. field vs. setter — and which is prohibited
- **Framework specifics**: consult the tech supplement for how this framework wires
  dependencies (annotation-driven, `Depends()`, manual wiring, code generation, etc.)
- **Test double injection**: How are dependencies replaced in tests?
- **Circular dependency handling**: Is lazy loading / forward reference present? Is it
  banned or an accepted workaround?

#### Async / concurrency (include only if async patterns are non-trivial)

- **Async model**: `CompletableFuture`, Reactor (`Mono`/`Flux`), coroutines, `async/await`,
  goroutines + channels, or a mix?
- **Thread/goroutine pool ownership**: Which layer starts background work? Named executor pools?
- **Context propagation across async boundaries**: How does `traceId` / security context
  cross thread/goroutine/coroutine boundaries?
- **Blocking call policy** (reactive only): Where are blocking calls allowed? What mechanism
  moves them off the event loop (`.subscribeOn(Schedulers.boundedElastic())`, threadpool)?

#### API / HTTP layer (include if HTTP API exists)

- **Request validation**: Where (framework-provided validation at the API boundary, middleware,
  or service layer)? What response on failure? See `docs/tech/<language>.md` for
  framework-specific validation mechanisms.
- **Auth enforcement**: How is a protected endpoint distinguished from an unprotected one?
  (middleware, decorators, guards — see tech supplement for framework specifics)
- **Pagination shape**: Cursor-based or offset-based? Standard query param names?
- **Response envelope**: Direct resource vs. wrapper (`{ data: ..., meta: ... }`)?
- **Versioning strategy**: URL path (`/v1/`), header, none?

#### Data transformation

> See `docs/tech/<language>.md` for the mapping library names and canonical examples used
> in this language ecosystem (e.g., MapStruct for Java, serde for Rust, Pydantic for Python).

- **Mapping approach**: Identify whether the codebase uses a mapping library, code generation,
  or manual struct/object assignment. Note which is current vs. legacy.
- **Layer type ownership**: How many distinct type layers exist between the API boundary and
  persistence? (e.g., request type → domain type → db struct, or flat request → db struct)
  Note what crosses each boundary and which layer owns each type.
- **Null handling in mappings**: How are absent fields represented at each layer?
- **Object construction**: Builder pattern, factory methods, or direct constructors?
  Note any naming convention for builder or factory classes.

#### Configuration

- **Config access style**: `@Value`, `@ConfigurationProperties`, `pydantic.BaseSettings`,
  `viper`, direct `os.Getenv()`, or a config singleton?
- **Config class naming and location**: Where does the config object/class live?
- **Validation at startup**: Are required config values validated at startup with fail-fast
  behavior? Which library enforces this?
- **Test config**: How are config values overridden in tests? Profiles, env var override,
  test fixtures?

#### Module / package organisation

- **Organisation axis**: Feature-based (`users/`, `payments/`) vs. layer-based
  (`controllers/`, `services/`, `repositories/`) vs. hybrid?
- **Barrel / index files** (TypeScript/JS): Are `index.ts` barrel files used? What is
  the re-export policy?
- **Package-private signal**: How does the codebase signal internal-only classes?
  (`internal/` package in Go, `package-private` in Java, leading underscore in Python)
- **Cross-module import rules**: What may import what? Is this enforced by the build tool
  (Nx module boundaries, ArchUnit, Go `internal/`) or by convention?

#### Project-specific abstractions

These are often the most valuable entries because agents cannot infer them from language knowledge.

- **Base classes / interfaces**: `BaseEntity`, `BaseService`, `AbstractController` —
  what do they provide, when must they be extended?
- **Custom annotations / decorators**: `@Audited`, `@RequiresPermission`, `@Idempotent`,
  `@Cacheable` — what do they do, when to use them, what they must not be applied to?
- **Code-generated artefacts**: Proto-generated classes, JOOQ records, OpenAPI client stubs —
  must not be edited manually; how to regenerate?
- **Domain primitives / value types**: `UserId`, `Money`, `Email` wrappers — when to use
  over raw primitives, where they are defined?
- **Frequently re-used utilities**: A utility class imported in 5+ places that agents would
  otherwise re-implement from scratch

---

### 5. Handle conflicting and related patterns

When you find two approaches to the same problem:

1. Classify each as ESTABLISHED or LEGACY using the signals in Step 2.
2. Document both **in adjacent entries** within the relevant section — put the preferred pattern first.
3. Use the `**Related:**` field (see output format) to cross-reference each entry to the other.
4. State unambiguously which to use in new code and which to leave alone in old code.

This adjacency rule is important: if an agent reads only one of the two entries (e.g., encounters the legacy approach in existing code), the `**Related:**` field points it to the preferred alternative immediately. Never place related patterns in different sections or far apart in the document.

**Example of related pattern pair** (defensive null check vs. `@NotNull` annotation):
- Entry 1 (preferred): `@NotNull` validation — ESTABLISHED, Pattern type: Fail-Fast Validation
  - `**Related:** Defensive Null Check (LEGACY) — prefer this annotation approach for new code`
- Entry 2 (legacy): Defensive null check — LEGACY, Pattern type: Defensive Programming
  - `**Related:** @NotNull Validation (ESTABLISHED) — use instead for new code`

Never silently pick one and omit the other — agents will encounter both in existing code.

---

### 6. Document anti-patterns (for high-risk violations only)

For patterns where the wrong approach is both common and causes silent or hard-to-debug
failures in this codebase, add a "Do not use" note. Only document anti-patterns that:
- An agent would plausibly generate (syntactically valid, seen in public code)
- Cause silent failure or violate a project-specific constraint
- Are present in legacy code an agent might read and replicate

Frame every anti-pattern as "prefer X; avoid Y when doing Z" — not as a list of failures.

---

### 7. Quality pass before finalizing

Before writing the final output, verify:

1. **Status on every entry**: every pattern is marked ESTABLISHED, LEGACY, or (if
   included) ONE-OFF.
2. **Evidence cited**: each ESTABLISHED pattern notes occurrence count or canonical
   file reference. Each LEGACY pattern notes migration status or tracking ticket.
3. **No linter-enforced rules**: remove any entry that a `.eslintrc`, `checkstyle.xml`,
   `golangci.yml`, or `mypy.ini` already enforces.
4. **No generic advice**: remove any entry an agent would follow by default for any
   codebase ("write readable code", "use meaningful names").
5. **Contradictions resolved**: every section with two competing patterns has an explicit
   resolution rule.
6. **File references present**: every pattern has at least one file path pointing to a
   canonical example in the codebase. **"Common pattern across the codebase" is not
   evidence** — the Evidence field MUST contain at least one real class name or file path.
7. **Real code examples only**: the code example in each entry MUST be a real excerpt from
   the codebase, not a constructed illustration. Use the file path from the Evidence field
   as the source. Copy real code; do not write a synthetic example.
8. **Minimum occurrence threshold**: if you cannot find ≥2 occurrences of a pattern with
   real file paths, do not add it. One occurrence is not a pattern — it is an implementation
   detail. Either find a second real occurrence or omit the entry.
9. **Canonical names**: every class, annotation, method, and library name matches the
   actual name in the codebase.
10. **Template compliance**: read every pattern entry you wrote and verify it contains all required fields from the template. An entry missing Status, Pattern type, Evidence, or a code example MUST be completed before finalizing.

---

## Output format

> **Every pattern entry MUST include all fields in the template below.** An entry with only a name and a description sentence is not acceptable. Status (ESTABLISHED/LEGACY/CONFLICT), Pattern type (canonical name), Evidence (file path + occurrence count), and a code example with `// PATTERN:` annotations are all mandatory. Omitting any field means the entry is incomplete and must be finished before writing the file.

Each pattern entry follows this template:

```markdown
### <Pattern name>

**Status:** ESTABLISHED | LEGACY (do not extend) | CONFLICT (see below)
**Pattern type:** <canonical software-engineering name from CS literature, e.g., "Repository Pattern", "Guard Clause", "Null Object", "Builder", "Chain of Responsibility", "Decorator", "Strategy", "Fail-Fast Validation">
**Evidence:** <occurrence count and file locations, OR canonical reference>
**Related:** <name of related pattern(s) and brief relationship — e.g., "Defensive Null Check (LEGACY) — prefer this approach for new code"> ← omit if no related patterns

<One sentence: what the pattern is and when it applies.>

**Example**
\`\`\`<language>
// PATTERN: <what makes this the pattern — annotate key elements>
<Short code snippet — ≤ 20 lines. Use `// ...` to omit irrelevant parts.>
// NOT: <wrong approach in a comment if contrast is useful>
\`\`\`

**Canonical reference:** `<path/to/File.ext>` (lines N–N)
<Omit if the snippet above is self-contained and not likely to drift.>

**Do not use:** <anti-pattern name>
**Reason:** <why it is wrong for this specific codebase>
<Omit "Do not use" block if no high-risk anti-pattern exists for this entry.>
```

Full document structure:

```markdown
# Patterns

> Coding conventions for this codebase. Follow ESTABLISHED patterns in all new code.
> Do not extend LEGACY patterns. Read `docs/DECISIONS.md` for architectural rationale.

## Pattern status legend
- **ESTABLISHED** — current standard; follow in all new code
- **LEGACY** — exists in old code; do not add new usages; migrate when touching
- **CONFLICT** — two approaches exist; resolution rule stated in the entry

## Naming conventions
### <pattern>
...

## Error handling
### <pattern>                          ← general cross-cutting pattern
...
### `<BaseClass>` — error handling    ← type-specific sub-pattern (only when it differs)
...

## Logging
### <pattern>
...

## Testing
### <pattern>
...

## Dependency injection
### <pattern>
...

## Async / concurrency
### <pattern>
...

## API / HTTP layer
### <pattern>
...

## Data transformation
### <pattern>
...

## Configuration
### <pattern>
...

## Module / package organisation
### <pattern>
...

## Project-specific abstractions
### <pattern>
...
```

---

## Style and constraints

- **Pattern type must use canonical names**: use names from established software-engineering literature (GoF patterns, POSA, Fowler's Patterns of Enterprise Application Architecture, etc.). If no canonical name fits precisely, use a short descriptive phrase in title case (e.g., "Fail-Fast Validation", "Layered Error Wrapping"). Avoid vague labels like "Custom" or "Other".
- **Group related patterns adjacently**: when two patterns address the same concern, place them next to each other in the section. Preferred pattern first. Cross-reference via `**Related:**` in both entries.
- **Evidence must be real**: every Evidence field MUST contain at least one real class name
  or file path from the codebase. "Common pattern across the codebase" is not acceptable.
  If you cannot cite a specific file, you have not confirmed the pattern.
- **Code examples must be real**: the code example MUST be an actual excerpt from the
  codebase, not a constructed illustration. Copy it from the file cited in the Evidence
  field. A synthetic example that illustrates a pattern not actually present is fabrication.
- **Two occurrences minimum**: if you cannot find ≥2 real occurrences with distinct file
  paths, do not document it as a pattern. One file is an implementation detail.
- **Use exact names**: class names, annotation names, method names, library names — match
  the actual codebase. No paraphrases.
- **File:line references over inline snippets**: prefer pointing to a live canonical example
  (`src/users/UserService.java:42–78`) over pasting code that can drift. Use inline snippets
  only when the real example is too entangled with unrelated logic.
- **Annotate what matters in snippets**: use `// PATTERN:` to mark the key element,
  `// NOT:` for inline contrast, `// WHY:` for non-obvious rationale, `// SEE:` for
  cross-references, `// ...` for deliberate omissions.
- **No generic advice**: if the entry would apply equally to any codebase in this language,
  remove it. Only document what is specific to this project.
- **PATTERNS.md vs. DECISIONS.md boundary**:
  - PATTERNS.md: "how to do X" (operational, immediate)
  - DECISIONS.md: "why we chose X over Y" (historical, contextual)
  - If the agent needs to understand the "why" to avoid violating the spirit of a pattern,
    add a cross-reference: `See docs/DECISIONS.md#DEC-NNN for rationale.`
- **Non-duplication with ARCHITECTURE.md**: module structure and tech stack are already
  documented in `ARCHITECTURE.md`. Reference with a link rather than restating them.
  PATTERNS.md focuses on *how code is written*, not *what the system does*.
- **Type-specific sub-patterns**: when a category has different established patterns for
  different class types (e.g., different error handling in REST vs. messaging layers),
  use named sub-headings to separate them. Escalate a pattern to a general entry only
  when it applies identically across all types.
- **Length**: keep the main file under 400 lines. If a category grows large (especially
  with type-specific sub-patterns), split to a separate linked file
  (e.g., `docs/patterns-testing.md`) and link from the main file.
- **Omit empty sections**: if a category has no non-obvious patterns, omit it entirely
  rather than including a placeholder.
- **Never produce a thinner document than the one you found.** If an existing file has 5
  sections and the full output format has 10, your output MUST have all 10, with the original
  5 sections preserved and expanded where evidence supports it.
