# Sub-guide: Create docs/DECISIONS.md and docs/adr/

## Goal

Produce two related outputs:

1. **`docs/DECISIONS.md`** — a navigational index and summary of all architectural
   decisions. This is what agents read first to understand the decision landscape and to
   avoid re-proposing patterns that were deliberately rejected.
2. **`docs/adr/NNNN-title.md`** (one file per decision) — full MADR-format decision records
   with context, alternatives considered, rationale, and consequences.

Agents use these documents to:
- Avoid re-litigating settled decisions
- Understand the constraints that shaped the current design
- Know which patterns are current standards vs. deprecated vs. explicitly rejected

## Existing-file behaviour — MANDATORY

> **CRITICAL:** If `docs/DECISIONS.md` already exists in `<module-dir>/`, you MUST follow this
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

## Output format reminder — MANDATORY

> **Read this before writing any ADR.** Every ADR file MUST contain ALL of these sections.
> A short prose decision record without YAML front-matter, Y-statement, or Considered Options
> table is a failure. The orchestrator's prompt included mandatory format requirements — follow them.

Every ADR MUST have (in order):
1. YAML front-matter with `status:`, `date:`, `supersedes:`, `superseded-by:`
2. **Y-statement** — first line after the title: `> **Decision (Y-statement):** In the context of <X>, facing <Y>, we decided <Z> (rejecting <A>) to achieve <Q>, accepting <D>.`
3. `## Status`
4. `## Context and Problem Statement` (2–3 sentences)
5. `## Evidence` — bullet list or table of concrete supporting evidence (file paths, config keys, code comments, or commit references)
6. `## Decision Drivers` (bullet list)
7. `## Considered Options` — a table with **Option | Summary | Why Not Chosen** columns.
   The "Why Not Chosen" cell MUST be filled for every non-selected option.
8. `## Decision`
9. `## Consequences` with **Positive:** and **Negative (accepted trade-offs):** sub-lists
10. `## Related Decisions`

An ADR that is missing any section above is incomplete and must not be written to disk.

---

If individual ADR files in `docs/adr/` already exist:
- **Never edit the body of an accepted ADR.** Accepted ADRs are immutable records.
- If a decision has been superseded, update only the `status` field in the YAML front-matter
  and add `Superseded by [ADR-NNN]` to the Status section. Create a new ADR for the new decision.
- Link bidirectionally: new ADR references what it supersedes; old ADR references its replacement.

---

## Path rule

All evidence file paths, code references, and ADR links in this document set MUST be relative
to the repository root. Never emit absolute filesystem paths such as `/Users/...`.

---

## Steps

> **Language supplement:** After identifying the tech stack from the foundation documents,
> check whether `docs/tech/<primary-language>.md` exists alongside this sub-guide. If it
> exists, read it — it describes framework defaults so you can identify genuine decisions
> (deliberate deviations from the defaults) vs. standard framework conventions.

### 1. Read foundation documents

Read all of these before doing anything else:
- `AGENTS.md` or `CLAUDE.md` — project overview and tech stack
- `docs/ARCHITECTURE.md` — component map, tech stack, module boundaries
- `docs/PATTERNS.md` — coding idioms and conventions
- `docs/DATAFLOW.md` — runtime flows and integration points

Together they surface the choices that need explaining. If any existing ADR files are in
`docs/adr/`, read those too.

---

### 2. Identify non-obvious decisions

**Early-exit check — do this first, before writing any ADR:**

1. Scan the codebase for all potential decision candidates (use the decision categories below
   as a checklist). For each candidate, record: candidate name, evidence found, and evidence count.
2. For each candidate, assess whether evidence is ≥2 independent, concrete items (distinct
   file paths, config keys, or code comments). A single config value or a single file is not
   sufficient on its own.
3. Candidates with <2 concrete evidence items go **directly to `Decision candidates (unverified)`**
   in DECISIONS.md — do not create ADR files for them.
4. Proceed to Step 4 (writing ADR files) only for candidates with ≥2 concrete evidence items.
5. **If zero candidates have sufficient evidence**, write `docs/DECISIONS.md` with only the
   `Decision candidates (unverified)` and `Deliberately Not Adopted` sections, create no ADR
   files, and report this as a successful (zero-ADR) run. This is valid — do not fabricate
   evidence to satisfy an ADR quota.

Look for choices where a reasonable engineer might ask "why?" — things that differ from
the obvious default or that required a deliberate trade-off.

**Document only decisions that have explicit code evidence** — a file path, config key,
config comment, commit message, or test name that confirms the decision was actually made.
Quality over quantity: 1 real ADR is better than 5 speculative ones. Fewer is always fine
if evidence is sparse. Prioritise decisions that:
- Are hard to reverse (high lock-in)
- Constrain how agents write new code
- Are conspicuously absent given the tech stack ("notably absent" decisions)
- Have already caused confusion (indicated by FIXME/HACK comments)

**Anti-fabrication rule:** If you cannot cite a file path, config key, or code comment as
evidence that a decision was actually made, do not produce an ADR for it. Instead, move it
to the `## Decision candidates (unverified)` section (see output format) with a note on
what evidence would confirm it. Mark it `[candidate — verify with team]`.

It is valid for `docs/DECISIONS.md` to contain zero verified ADR links if the codebase does not
provide enough evidence. In that case, prefer a strong `Decision candidates (unverified)` section
over speculative ADR files.

#### Decision categories to examine

**Framework / library choices**
- Primary web/API framework and why over the obvious alternatives
- ORM vs. query builder vs. raw SQL — if query builder or raw SQL, this is a deliberate ADR
- Test framework and testing philosophy (unit-heavy vs. integration-heavy, mocking strategy)
- Any library present when a more popular alternative would be expected

**Module and boundary decisions**
- What constitutes a module boundary and what may cross it
- Layering rules (what may import what)
- Shared code strategy (shared library vs. duplication tolerance vs. copy-paste rule)

**Persistence strategy**
- Primary datastore choice and schema design philosophy
- Single DB vs. per-service DBs
- Migration strategy (ORM migrations vs. raw SQL scripts vs. a migration tool — e.g., Flyway, Liquibase, Alembic, golang-migrate, Prisma migrations, sqlx migrations)
- Any denormalization decisions with stated rationale

**Communication patterns**
- Sync REST vs. async messaging vs. gRPC — and which was chosen and why
- If async: topic naming convention, delivery guarantee, retry/DLQ strategy
- If sync: retry policy, circuit breaker, timeout standards

**Auth / security**
- Token format (JWT vs. opaque vs. session) and session storage strategy
- Token lifetime and rotation policy
- Service-to-service auth mechanism

**Error handling**
- HTTP error response format (RFC 7807, custom envelope, status-only)
- Exception hierarchy strategy (checked vs. unchecked, custom hierarchy)
- Global error handler vs. per-endpoint handling

**Observability**
- Logging format (structured JSON vs. string) and library
- Distributed tracing strategy and vendor
- Metric collection (Micrometer, Prometheus, Datadog)
- Correlation ID propagation

**Testing strategy**
- Testing pyramid emphasis (unit-heavy vs. integration-heavy)
- Mocking approach (in-process fakes vs. test containers vs. WireMock)
- Contract testing presence or deliberate absence
- E2E test scope

**"Notably absent" patterns**
These are the highest-value ADRs for agents — they explicitly prohibit patterns an agent
might automatically suggest:
- No ORM → "do not add TypeORM/Prisma"
- No message queue → "do not add Kafka/RabbitMQ"
- No GraphQL → "do not add Apollo Server"
- No microservices → "do not suggest service extraction"
- No soft deletes → "deletion is permanent"
- No pagination → "known limitation; see ADR"
- No retry logic → "deliberate; callers handle failure"

---

### 3. Infer rationale from code evidence

For each decision, read the actual source files to find evidence. Do not guess.

#### Evidence signal types

**Signal 1 — Consistent patterns (strongest signal)**
A pattern applied identically in 3+ independent locations is almost certainly a
deliberate standard rather than an accident.
- All HTTP error responses use the same envelope format → error handling ADR
- All repository classes implement the same base interface → repository pattern ADR
- All async calls have the same timeout/retry configuration → reliability standard ADR
- All money values use `BigDecimal` / `Decimal` / `decimal.Decimal` → precision ADR

**Signal 2 — Consistent absence of an expected pattern**
- No ORM in `package.json` / `pom.xml` / `go.mod` despite an ORM-friendly framework → deliberate
- No cache annotations despite a cache library being present → caching is explicit by policy
- No swagger/openapi file despite a REST API → deliberate or overlooked (document which)

**Signal 3 — TODO / FIXME / HACK / DEPRECATED comments**
These are un-formalized decision fragments. Collect all of them:
```
grep -r "TODO\|FIXME\|HACK\|DEPRECATED\|NOTE:" src/ --include="*.java" --include="*.ts" --include="*.go" --include="*.py"
```

| Comment type | Decision implication |
|-------------|---------------------|
| `// TODO: Replace X with Y when Z` | X is a temporary decision; currently deprecated pattern |
| `// FIXME: Workaround for Z` | Z is a known constraint; workaround is not the standard |
| `// HACK: Can't use X because Y` | X was considered and is unavailable due to Y |
| `// DEPRECATED: Use Y instead` | Local deprecation notice; needs a formal ADR |
| `// NOTE: Do not refactor to X — see ADR-NNN` | Cross-reference exists; find and link it |

**Signal 4 — Git commit messages**
Scan recent commit messages for decision-signal keywords:
- `"Revert X"` — X was tried and rolled back; reason is often in the revert description
- `"Remove X"` — X was evaluated and discarded
- `"Migrate from X to Y"` — decision supersession event
- `"Standardize all X to use Y"` — deliberate standardization decision
- `"Fix: route through Y instead of calling X directly"` — boundary enforcement decision

**Signal 5 — Configuration values as constraints**
Config values that appear identically across multiple files signal deliberate policies:
- `TIMEOUT_MS=5000` everywhere → uniform timeout policy; document as ADR
- `MAX_CONNECTIONS=10` → hosting constraint; document as constraint ADR
- Same environment variable name in dev, staging, and prod configs → standardized config strategy

If rationale cannot be confirmed, mark it: `Inferred from code evidence — verify with team`.

---

### 4. Write individual ADR files

> **Every ADR MUST include ALL sections of the format below.** A thin ADR with only Context, Decision, and Consequences is not acceptable. The Considered Options table with "Why Not Chosen" filled for every alternative is mandatory — without it, the ADR gives agents almost no value. The Y-statement (one-sentence TL;DR at the top) is mandatory. An ADR is only complete when all sections specified in the output format below are present.

For each identified decision, create or update `docs/adr/NNNN-short-title.md`.
Use sequential zero-padded 4-digit numbers (0001, 0002, …).

Use the MADR format specified in the output section below. Every ADR must have:
- YAML front-matter with `status`, `date`, `supersedes`, and `superseded-by`
- A Y-statement as the first line after the title (one-sentence TL;DR)
- A concrete `## Evidence` section citing repo-specific proof
- "Considered Options" table with a "Why Not Chosen" column
- Consequences split into Positive and Negative lists
- A "Context for reconsideration" note if relevant
- Related decisions with directional relationship labels

---

### 5. Write docs/DECISIONS.md

Write the index file using the output format below. The index must contain:
- A decision timeline table (most recent first)
- Category-grouped tables linking each ADR with status and one-line summary
- A "Deliberately Not Adopted" table — this is the most agent-critical section
- A "Deprecated Patterns" table — what not to extend
- An "Under Active Reconsideration" table — unstable decisions

---

### 6. Quality pass before finalizing

Before writing the final output, verify:

1. **Alternatives documented**: every ADR has at least two alternatives in the
   "Considered Options" table with "Why Not Chosen" filled in.
2. **Status discipline**: every ADR has a status in YAML front-matter.
3. **Bidirectional links**: every superseded ADR links to its replacement; every
   replacement ADR links back to what it supersedes.
4. **"Deliberately Not Adopted" complete**: every pattern that was consciously excluded
   appears in this table in DECISIONS.md.
5. **Canonical names**: every class, library, and framework name matches actual names in
   the codebase — no paraphrases.
6. **Evidence cited**: every ADR has a `## Evidence` section and every inferred decision cites
   the evidence source (file path, config key, comment, or commit). Any decision without
   cited evidence MUST be moved
   to the `## Decision candidates (unverified)` section — never produced as a full ADR.
7. **No thin ADRs**: read every ADR you wrote and confirm it contains the Y-statement, a Considered Options table with at least 2 alternatives and all "Why Not Chosen" cells filled, and split Positive/Negative consequences. An ADR that fails this check MUST be rewritten before finalizing.
8. **No fabricated ADRs**: if an ADR's evidence section contains only vague language ("common
   pattern", "typical for this stack", "inferred from structure") with no file path, it is
   fabricated. Delete it and move the candidate to `## Decision candidates (unverified)`.

---

## Output format — Individual ADR (docs/adr/NNNN-title.md)

```markdown
---
status: accepted
date: YYYY-MM-DD
supersedes: []
superseded-by: []
---

# ADR-NNNN: <Short noun-phrase title>

> **Decision (Y-statement):** In the context of <X>, facing <Y>, we decided
> <Z> (rejecting <alternatives>) to achieve <Q>, accepting <downside D>.

## Status

Accepted  ← replace with: Proposed | Accepted | Deprecated | Superseded by [ADR-NNNN](./NNNN-title.md) | Rejected

<If inferred from code rather than team confirmation, add:>
Inferred from code evidence — verify with team.

## Context and Problem Statement

<2–3 sentences. What situation forced this decision? What forces were in tension?>
<Value-neutral. State facts, not opinions.>

## Evidence

* `<path/to/file>` — <what this proves>
* `<config.key>` — <why it supports this decision>
* `<commit hash or message>` — <optional, only when repo history materially supports the decision>

## Decision Drivers

* <Constraint or quality goal 1, e.g., "must support horizontal scaling">
* <Constraint or quality goal 2, e.g., "team has no Go expertise">

## Considered Options

| Option | Summary | Why Not Chosen |
|--------|---------|----------------|
| **<Chosen option>** | <brief> | N/A — selected |
| <Alternative B> | <brief> | <specific reason it was rejected> |
| <Alternative C> | <brief> | <specific reason it was rejected> |

## Decision

We will use <chosen option> because <rationale referencing decision drivers>.

<Precise implementation note if needed: exact library, config pattern, naming convention.>

## Consequences

**Positive:**
* <Outcome 1>
* <Outcome 2>

**Negative (accepted trade-offs):**
* <Trade-off 1>
* <Trade-off 2>

**Context for reconsideration:**
Revisit if: <condition A, e.g., team size exceeds N> or <condition B, e.g., library drops support>.
<Omit this section if no obvious trigger exists.>

## Agent notes

<Instructions specific to AI agents working in this codebase. Use IMPORTANT: sparingly.>
* Do NOT introduce <rejected alternative> — this was deliberately excluded. See "Considered Options" above.
* When <scenario>, use <pattern from this ADR> rather than <common alternative>.
<Omit this section if no agent-specific guidance is needed.>

## Related Decisions

* **Requires:** [ADR-NNNN](./NNNN-title.md) — <why this depends on that one>
* **Constrained by:** [ADR-NNNN](./NNNN-title.md) — <how that one limits this one>
* **Conflicts with:** none
* **See also:** [ADR-NNNN](./NNNN-title.md) — <relationship>
* **Supersedes:** [ADR-NNNN](./NNNN-title.md) — <what changed>
<Omit relationship types that do not apply.>
```

---

## Output format — docs/DECISIONS.md

```markdown
# Architectural Decisions

Navigational index of all architectural decisions. Each entry links to a full ADR in
`docs/adr/`. Agents should read this file before proposing changes that could conflict
with settled decisions.

Status key: ✓ Accepted | ~ Deprecated | ✗ Superseded | ? Proposed | ✗✗ Rejected

---

## Decision timeline

| Date | ADR | Decision | Impact |
|------|-----|----------|--------|
| YYYY-MM | [ADR-NNNN](docs/adr/NNNN-title.md) | <one-line summary> | High / Medium / Low |
<Most recent first>

---

## Decisions by category

### Core technology stack
| ADR | Title | Status | One-line summary |
|-----|-------|--------|-----------------|
| [ADR-0001](docs/adr/0001-title.md) | <Title> | ✓ | <summary> |

### API and communication
| ADR | Title | Status | One-line summary |
|-----|-------|--------|-----------------|

### Data access and persistence
| ADR | Title | Status | One-line summary |
|-----|-------|--------|-----------------|

### Auth and security
| ADR | Title | Status | One-line summary |
|-----|-------|--------|-----------------|

### Error handling and observability
| ADR | Title | Status | One-line summary |
|-----|-------|--------|-----------------|

### Testing strategy
| ADR | Title | Status | One-line summary |
|-----|-------|--------|-----------------|

---

## Deliberately Not Adopted

Patterns that were evaluated and explicitly rejected. **Do not re-propose these without
a new ADR superseding the listed one.**

| Pattern | ADR | Reason (brief) |
|---------|-----|----------------|
| <Library/pattern name> | [ADR-NNNN](docs/adr/NNNN-title.md) | <one-line reason> |
| GraphQL | [ADR-NNNN](docs/adr/NNNN-title.md) | Team expertise; caching complexity |
| ORM (TypeORM / Prisma / Hibernate) | [ADR-NNNN](docs/adr/NNNN-title.md) | Query complexity; deliberate absence |

---

## Deprecated patterns (do not extend)

Code using these patterns may still exist but must not appear in new code.

| Pattern | Replaced by | ADR |
|---------|-------------|-----|
| <old pattern> | <new pattern> | [ADR-NNNN (deprecated)](docs/adr/NNNN-title.md) |

---

## Under active reconsideration

These decisions are unstable. Do not make new architectural commitments to them.

| Decision | Status | Ticket | Expected resolution |
|----------|--------|--------|---------------------|
| <Decision summary> | Evaluating | <TICKET-NNN> | <YYYY-QN or "TBD"> |

<Omit this section if no decisions are currently under reconsideration.>

---

## Decision candidates (unverified)

Patterns that look like deliberate decisions but lack hard code evidence. Do not treat
these as established ADRs. Verify with the team before promoting to a full ADR.

| Candidate decision | Suspected reason | Evidence needed to confirm |
|-------------------|-----------------|---------------------------|
| <what appears to be a decision> | <why it looks intentional> | <what file/comment/commit would confirm it> |

<Omit this section if all identified decisions have been confirmed with evidence.>
```

---

## Status taxonomy

Use these exact status values (case-sensitive). The YAML front-matter status is
machine-parseable; keep it consistent.

| Status | Meaning | What agents should do |
|--------|---------|----------------------|
| `proposed` | Under active discussion | Do not treat as an established standard |
| `accepted` | Current standard | Follow this pattern in all new code |
| `deprecated` | Tolerated in existing code; forbidden in new code | Leave existing uses alone; do not add new uses |
| `superseded` | Replaced by a newer ADR; bidirectional link required | Use the replacement ADR; treat old code as tech debt |
| `rejected` | Explicitly considered and ruled out | Do not re-propose without a new ADR |

**DEPRECATED vs. SUPERSEDED distinction:**
- **Deprecated** — The old pattern still exists throughout the codebase and is being
  gradually removed. A migration is underway but not complete. Leave it alone unless
  specifically migrating.
- **Superseded** — The old pattern has been fully replaced. Any remaining code using
  the old pattern is technical debt. A new ADR describes the replacement.

---

## Style and constraints

- **Never edit the body of an accepted ADR.** Create a new ADR and cross-link bidirectionally.
- **"Why Not Chosen" is mandatory.** An alternatives list without rejection rationale gives agents almost no value.
- **Agent notes section**: use `IMPORTANT:` and `NEVER:` sparingly — only for patterns
  that would cause data loss, security holes, or broken deployments if violated.
- **Mark inferred decisions explicitly**: `Inferred from code evidence — verify with team`.
- **Keep ADR bodies under 200 lines**; move supplementary analysis to linked docs.
- **Non-duplication**: architectural context (component structure, tech stack detail) belongs
  in `ARCHITECTURE.md`. ADR bodies state the decision, drivers, and trade-offs — not a
  re-explanation of how the system works. Reference `ARCHITECTURE.md` sections rather than
  restating their content.
- **Omit empty sections** — a DECISIONS.md with an empty "Under active reconsideration"
  table is noise. Omit sections that have no content.
- If evidence for a decision cannot be found, state `TODO: verify with team` rather than
  speculating.
- **Never produce a thinner document than the one you found.** If an existing file has 5
  sections and the full output format has 10, your output MUST have all 10, with the original
  5 sections preserved and expanded where evidence supports it.
