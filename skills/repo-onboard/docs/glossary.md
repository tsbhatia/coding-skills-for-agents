# Sub-guide: Create docs/GLOSSARY.md

## Goal

Write `docs/GLOSSARY.md` — a structured reference of domain terms, abbreviations,
code-level aliases, status/state enums, events, external integrations, and deprecated
names used throughout the codebase.

Agents use this file to decode unfamiliar names, select the correct spelling of a concept
when writing new code, and understand what business reality a technical name refers to —
without hunting through source files each session.

---

## Existing-file behaviour — MANDATORY

> **CRITICAL:** If `docs/GLOSSARY.md` already exists in `<module-dir>/`, you MUST follow this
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

Remove an entry only when code/config evidence confirms the concept no longer exists. A merged
file that is shorter than the original is a failure unless entries were explicitly found to be stale.

---

## Path rule

All code locations and file-path evidence in this document MUST be relative to the repository
root. Never emit absolute filesystem paths such as `/Users/...`.

---

## Steps

> **Language supplement:** After reading prior documents, check whether
> `docs/tech/<primary-language>.md` exists alongside this sub-guide. If it exists, read
> it — it contains language-specific naming conventions and struct/type detection patterns
> that affect how domain terms map to code artefacts.

### 1. Read prior documents

Read all five of these before touching the codebase:
- `AGENTS.md` (or `CLAUDE.md`)
- `docs/ARCHITECTURE.md`
- `docs/PATTERNS.md`
- `docs/DATAFLOW.md`
- `docs/DECISIONS.md`

Collect every term, abbreviation, acronym, or name that appears without a clear
plain-English definition in those documents. These become the seed list for Step 2.

---

### 2. Scan the codebase for terms — seven source categories

You MUST work through all seven source categories below. Do not skip a category because it
seems sparse — document what you find, even if only 2-3 terms.

For each term found, record:
- The exact spelling/casing used in code (this becomes the **Canonical name**)
- At least one file path where it appears
- Any other names the same concept uses in different contexts (aliases)

#### Category A — Domain model: entities, aggregates, value objects

Read domain model classes — typically in packages/directories named `domain/`,
`model/`, `entity/`, `aggregate/`, `core/`.

**What to look for:**
- Class and record names that carry business meaning (`Order`, `Tenant`, `Settlement`,
  `Fulfillment`, `Shipment`, `Policy`, `Claim`, `Ledger`).
- Words that mean something different in this business domain than in everyday English.
  ("Saga" in an e-commerce system, "Journal" in a finance system, "Channel" in a
  messaging platform.)
- Aggregate roots — these are the most important domain objects; they have the most
  aliases across layers.
- Value objects with domain-specific naming (`Money`, `UserId`, `Sku`, `Isin`).

**Detection patterns by language:**
```
Java:         @Entity, @Aggregate, @AggregateRoot, @Embeddable, extends AggregateRoot<>
TypeScript:   @Entity(), class *Entity, class *Aggregate
Python:       dataclass with domain prefix, pydantic BaseModel in domain/
Go:           struct in domain/ or models/ package
Rust:         struct in domain/ or model/ module; #[derive(Debug, Clone, PartialEq)] +
              domain-named fields; trait bounds like `impl Repository for OrderRepository`
Protobuf:     message types in *.proto files; canonical name = proto message name (PascalCase);
              generated code in proto/ or gen/; field names use snake_case in .proto,
              camelCase in generated JSON. Enum values use SCREAMING_SNAKE_CASE.
```

#### Category B — Technical abbreviations and acronyms

Scan variable names, field names, method names, and class names for short forms.
Two sub-types to find separately:

**Industry-standard abbreviations with local meaning:**
`DTO`, `DAO`, `ACL`, `SLA`, `SKU`, `UPC`, `EAN`, `ISIN`, `CUSIP`, `PII`, `KYC`,
`AML`, `ETA`, `ETD`, `ERP`, `CRM`, `MFA`, `OTP`, `SSO`, `RBAC`, `ABAC`, `IAM`.
These have known general definitions but document how *this codebase* uses them.

**Project-specific abbreviations** (highest priority — nowhere else to find these):
Patterns like `CGID`, `PMT`, `TXN`, `REF`, `ORD`, `CUST`, `PROD`, `INV`, `WO`, `PO`
appearing in variable names, column names, or topic names.

**Detection:**
- Scan field names and column names for 2–5 character ALL_CAPS sequences.
- Scan class name prefixes/suffixes that are not in the domain term list.
- Check enum value names for short codes (`PYMT_PEND`, `ORD_CNCL`).

#### Category C — Code-level aliases (the same concept under different names in different layers)

This is the most agent-critical category. When a concept has different names across
layers, an agent writing code in one layer will use the wrong name in another.

**What to look for** — read across all four layers simultaneously for each core entity:

| Layer | Where to look | Typical naming |
|-------|--------------|----------------|
| Database | Migration files, schema files, `@Table(name=)`, `@Column(name=)` | `snake_case` plural: `purchase_orders` |
| Domain class | Entity/aggregate files | `PascalCase` singular: `PurchaseOrder` |
| API request/response | DTO files, OpenAPI spec, proto files | May differ: `OrderRequest`, `order_id` in JSON |
| Event/message | Event class names, topic names, schema registry | `order.created`, `OrderCreatedEvent` |
| UI / external label | README, comments, integration tests | "order", "purchase", "booking" |

Document any case where the name differs across two or more layers.

**Common aliasing patterns to detect:**
- `@Table(name = "purchases")` on class `Order` — DB name differs from class name
- JSON field `customer_id` on DTO class with Java field `customerId` (naming convention
  difference is fine to note but low priority; focus on semantic differences)
- `OrderCreatedEvent` in Java vs. topic `orders.order.created` vs. proto `OrderCreated`
- OpenAPI response field `shipment_ref` vs. domain field `trackingNumber`

#### Category D — Status and state enums

Every enum representing a state machine or lifecycle is a glossary-worthy entry because
the values have business semantics that are not obvious from the code.

**What to look for:**
- All `enum` types in domain or persistence layers.
- String fields named `status`, `state`, `type`, `category`, `phase`, `stage`.
- Database columns of type `VARCHAR` or `ENUM` named `*_status`, `*_state`.
- Kotlin `sealed class` hierarchies, TypeScript discriminated unions, Go `iota` const blocks.

**For each enum, document:**
- The enum type name
- Each value with its business meaning (what business state does it represent?)
- Valid state transitions (if determinable — look for `@StateMachine`, guard methods,
  or transition service classes)
- Which events trigger each transition (if event-driven)

**Detection:**
```
Java:    enum *, @Enumerated, @Column(columnDefinition = "VARCHAR") with status field
TypeScript: enum *, type * = "A" | "B" | "C", discriminated union
Python:  class *Status(Enum), class *State(Enum), class *Type(Enum)
Go:      const ( ... iota ), type *Status string
SQL:     ENUM('...', '...'), CHECK constraint on VARCHAR column
```

#### Category E — Event and message names

Events and messages are particularly opaque to agents because the same event often has
three names: the Java class, the topic string, and the schema/proto type.

**What to look for:**
- Classes named `*Event`, `*Message`, `*Command`, `*Notification`
- Kafka/RabbitMQ/SQS topic or queue names in config, annotations, or constants
- Proto message types, Avro schema names, JSON schema `$id` fields
- `@KafkaListener(topics = "...")`, `@EventPattern(...)`, `@SqsListener(...)` annotations
- `EventBus.publish(new ...)` call sites

**For each event, document:**
- Canonical name (as used in code — class name or topic string, whichever is more stable)
- Topic/queue/channel name (exact string)
- Producer (class that emits it)
- Consumer(s) (classes that handle it)
- Trigger condition (what business action causes it)

#### Category F — External system and integration names

External systems get called by multiple names in code, config, comments, and conversation.

**What to look for:**
- HTTP client classes (`*Client`, `*Gateway`, `*Adapter`, `*Connector`)
- Config keys referencing external URLs or credentials (`STRIPE_API_KEY`, `SALESFORCE_BASE_URL`)
- Third-party library names in dependency manifests that represent external integrations
- Comments like `// calls Salesforce`, `// Twilio API`

Document: the common internal name, what the system does, and the client class/config key.

#### Category G — Deprecated and renamed terms

Terms that appear in old code but have been replaced create dangerous confusion when an
agent encounters them during reading and uses the old name in new code.

**What to look for:**
- `@Deprecated` annotations with replacement notes
- Comments containing `// renamed to`, `// replaced by`, `// use X instead`
- Migration files showing a column or table was renamed (`ALTER TABLE old_name RENAME TO new_name`)
- TODO/FIXME comments referencing name changes (`// TODO: rename to X for consistency`)
- Git log for class renames within the last 6 months (if git history is available):
  ```
  git log --diff-filter=R --name-status --pretty=format: | grep -v "^$" | head -60
  ```

Document: old name → new name, where old name still appears, and when to use which.

---

### 3. Identify inconsistent naming (same concept, multiple spellings)

After collecting terms, look for the same concept spelled differently across files.
This is a signal that either:
(a) a rename is in progress and the old name needs a deprecated entry, or
(b) there is a genuine domain split (the same word means different things in different contexts).

**Detection technique:**
For each major entity name found (e.g., `Order`), search for near-synonyms and variants:
```
Search for: order, Order, purchase, Purchase, booking, Booking
Compare which files use which and whether they refer to the same concept.
```

If the same thing is called `Invoice` in the API layer and `Bill` in the domain layer,
document both with a cross-reference and flag it as a naming inconsistency to verify.

---

### 4. Write definitions

For each term, write a definition that:
- States the meaning in **this project's specific context**, not the generic dictionary meaning.
- Is precise enough that an agent could use it to write correct code.
- States the canonical name — the exact spelling and casing used in code that agents
  should reproduce when writing new code.
- References where it lives in code.

Use this precision test: could an agent read only this definition and correctly choose the
right class name, table name, and topic string when implementing a feature involving this
term? If no, add more specificity.

If a term's meaning is genuinely uncertain: write `(definition uncertain — verify with team)`
rather than guessing.

---

### 5. Sort and organise

Sort all entries case-insensitively (A → Z). Do not group by the seven source categories —
alphabetical order takes priority for scannability.

If a term has multiple distinct meanings in different bounded contexts or modules, add a
separate row with a disambiguating qualifier in parentheses:
- `Settlement (financial)` — refers to payment clearing
- `Settlement (infrastructure)` — refers to service deployment finalization

---

## Output format

> **The output MUST contain a Markdown table of evidence-backed terms in the Terms section.**
> Target 10+ entries for medium or large codebases, but do not invent or pad rows to hit a
> quota. If the codebase is genuinely small or the terminology surface is sparse, fewer rows
> are acceptable. Placeholder/example rows are always a failure.

### Standard entries (domain terms, abbreviations, external systems)

```markdown
# Glossary

> Alphabetical reference of domain terms, abbreviations, code aliases, enums, events,
> and deprecated names. **Canonical name** is the exact spelling to use in new code.
> Read `docs/ARCHITECTURE.md` for component context.

---

## Terms

| Term | Definition | Canonical name | Aliases | Code location | Status |
|------|-----------|----------------|---------|--------------|--------|
| ACH | Automated Clearing House — the US electronic bank-to-bank transfer network; used in this project for payout disbursements (not card payments). | `AchTransfer` | `ach_payment`, `bank_transfer` (in legacy UI) | `src/payments/ach/AchTransfer.java` | Active |
| Fulfillment | The process of picking, packing, and shipping a confirmed order to the customer. Distinct from "Order" (intent to purchase) and "Shipment" (physical carrier record). | `Fulfillment` | `fulfil` (UK spelling in some older comments) | `src/domain/fulfillment/Fulfillment.java` | Active |
| Settlement (financial) | The process by which funds from a completed transaction are transferred from the acquiring bank to the merchant's account, typically T+1 or T+2. | `Settlement` | `payout`, `remittance` (in legacy reports) | `src/domain/finance/Settlement.java` | Active |
| SKU | Stock Keeping Unit — the unique internal product identifier used for inventory tracking. Distinct from `ProductId` (our UUID-based domain key) and `UPC` (the external barcode). | `Sku` | `product_code`, `item_code` (in import files) | `src/domain/catalog/Sku.java` | Active |
| TXN | Transaction — internal shorthand for a financial transaction record. Appears in variable names (`txnId`), column names (`txn_id`), and log messages. | `Transaction` | `TXN`, `txn` | `src/domain/finance/Transaction.java`, column `txn_id` in `transactions` table | Active |
```

### Alias mapping entries

For concepts with significantly different names across layers, use an extended row format
with the aliases column populated in detail:

```markdown
| Order | A customer's confirmed intent to purchase one or more products. The central aggregate in the system. | `Order` | DB: `orders` table · API request: `CreateOrderRequest` · API response: `OrderResponse` · Event class: `OrderCreatedEvent` · Kafka topic: `orders.order.created` · Legacy: `Purchase` (pre-2023, still in some reports) | `src/domain/order/Order.java` | Active |
```

### Status/state enum entries

For enums with business-meaningful values, use an extended section rather than a single
table row:

```markdown
## Enums

### `OrderStatus`
**Location:** `src/domain/order/OrderStatus.java`
**DB column:** `status` (VARCHAR) in `orders` table
**API field:** `status` in `OrderResponse` (string-serialized)

| Value | Business meaning | Entered from | Exits to |
|-------|-----------------|-------------|---------|
| `PENDING` | Order received; payment not yet confirmed. | Initial state on `Order.create()` | `CONFIRMED`, `CANCELLED` |
| `CONFIRMED` | Payment captured; awaiting fulfillment. | `OrderService.confirmPayment()` | `FULFILLING`, `CANCELLED` |
| `FULFILLING` | Picked up by the warehouse for processing. | `FulfillmentService.accept()` | `SHIPPED`, `CANCELLED` |
| `SHIPPED` | Handed to the carrier; tracking number assigned. | `ShipmentService.dispatch()` | `DELIVERED`, `RETURNED` |
| `DELIVERED` | Confirmed delivery to customer address. | `ShipmentService.confirmDelivery()` | `RETURNED` (within 30 days) |
| `CANCELLED` | Order void — no charge or partial refund. | `OrderService.cancel()` or payment failure | Terminal |
| `RETURNED` | Customer return accepted; refund initiated. | `ReturnService.accept()` | Terminal |
```

### Event entries

```markdown
## Events

| Event name | Topic / queue | Producer | Consumer(s) | Trigger | Payload class |
|-----------|--------------|---------|-------------|---------|--------------|
| `OrderCreatedEvent` | `orders.order.created` | `OrderEventPublisher` (`src/events/OrderEventPublisher.java`) | `InventoryService`, `NotificationService` | `OrderService.createOrder()` completes | `src/events/dto/OrderCreatedEvent.java` |
| `PaymentCapturedEvent` | `payments.payment.captured` | `PaymentEventPublisher` | `OrderService` | Payment gateway webhook confirms capture | `src/events/dto/PaymentCapturedEvent.java` |
```

### Deprecated/renamed entries

```markdown
## Deprecated and renamed terms

| Old name | New name | Reason | Still appears in | Since |
|---------|---------|--------|-----------------|-------|
| `Purchase` | `Order` | Domain language standardized to DDD ubiquitous language. | Legacy reports in `src/reports/legacy/`, `purchase_id` column (aliased view exists) | 2023-Q1 |
| `customer_ref` | `customerId` | Standardized to UUID key across all layers. | Migration script `V12__rename_customer_ref.sql` (completed); old mobile API v1 | 2024-Q2 |
| `ItemService` | `CatalogService` | Renamed to reflect domain model restructure. | `ItemServiceTest.java` (marked `@Deprecated`) | 2024-Q4 |
```

---

## Full document template

```markdown
# Glossary

> Alphabetical reference of domain terms, abbreviations, code aliases, enums, events,
> and deprecated names used in this codebase. Read this before writing code that
> touches domain objects, APIs, database tables, or event topics.
>
> **Canonical name** is the exact spelling agents must use in new code.
> When the same concept has different names in different layers, the Aliases column
> shows all of them. If a term is deprecated, see the Deprecated section at the end.

---

## Terms

| Term | Definition | Canonical name | Aliases | Code location | Status |
|------|-----------|----------------|---------|--------------|--------|
| ... | ... | ... | ... | ... | Active |

---

## Enums

### `<EnumName>`

...

---

## Events

| Event name | Topic / queue | Producer | Consumer(s) | Trigger | Payload class |
|-----------|--------------|---------|-------------|---------|--------------|
| ... | ... | ... | ... | ... | ... |

---

## External integrations

| Internal name | What it is | Client class | Config key | Notes |
|--------------|-----------|-------------|-----------|-------|
| Stripe | Payment processing — card charge, refund, and dispute handling. | `StripePaymentClient` | `STRIPE_API_KEY`, `STRIPE_WEBHOOK_SECRET` | Idempotency key pattern required; see `docs/PATTERNS.md` |
| SendGrid | Transactional email delivery for order confirmations and alerts. | `SendGridEmailClient` | `SENDGRID_API_KEY` | |

---

## Deprecated and renamed terms

| Old name | New name | Reason | Still appears in | Since |
|---------|---------|--------|-----------------|-------|
| ... | ... | ... | ... | ... |
```

---

## Completeness checklist — MANDATORY

Before finalising, verify ALL of the following. A missing item is a failure, not an omission.

- [ ] Every domain entity named in `docs/ARCHITECTURE.md` has a glossary entry.
- [ ] Every entity entry lists its table name, domain class name, API DTO name, and
      event name (if applicable) in the Aliases column.
- [ ] Every status/state enum with 3 or more values has its own enum table with
      business meanings and transitions.
- [ ] Every event topic string that appears in `docs/DATAFLOW.md` has an Events row.
- [ ] Every external system named in `docs/ARCHITECTURE.md` has an External integrations row.
- [ ] Every project-specific abbreviation (not a widely known industry acronym) has a Terms row.
- [ ] Every renamed or deprecated term found in Step 2G has a Deprecated row.
- [ ] Every entry has at least one **real** code location (file path, class name, or table
      name that actually exists in the codebase). An entry without a verifiable code location
      MUST NOT be added — if the term exists but you cannot find where it lives, mark the
      Code location `[unverified — location unknown]` rather than inventing one.
- [ ] Generic software terms (`cache`, `request`, `response`, `service`, `handler`) are NOT
      included unless this project gives them a specific domain meaning that differs from the
      technical default. Test: would a developer who knows the technology stack but not this
      specific codebase need this definition? If no, omit it.
- [ ] Any uncertain definition is marked `(definition uncertain — verify with team)`. Use
      this freely for terms found only once in the codebase.
- [ ] Terms are sorted alphabetically (case-insensitive) within each section.
- [ ] The Terms table contains every evidence-backed term found. Target 10+ entries for
      medium or large codebases, but never add filler rows to satisfy a quota.

---

## Style and constraints

- **Canonical name = what agents must type in new code.** Use the exact spelling and
  casing from the production source, not documentation prose or comments.
- **Aliases are for reading, canonical name is for writing.** An agent should recognise
  all aliases but produce only the canonical name in new code.
- **One row per concept, not one row per name.** Put all names for the same concept on
  one row in the Aliases column. Add a second row only when the same word genuinely
  means two different things.
- **Prefer tables over prose.** Tables are parsed more reliably by agents than
  definition lists or paragraph descriptions.
- **Every entry MUST have a real Code location.** If you cannot find where a term is
  defined or used in the codebase (a specific file path or class name), do not add it.
  An entry with a made-up or approximate code location causes more harm than no entry.
- **Do not explain general software terms** (`REST`, `HTTPS`, `JSON`, `UUID`, `cache`,
  `request`, `response`, `service`). Only document terms that have a project-specific
  meaning or are project-specific abbreviations an outsider would not recognise. Check:
  would a developer who knows the technology stack but not this codebase need this
  definition? If no, omit it.
- **Non-duplication**: glossary entries decode terminology — they do not describe how
  components work. Architecture belongs in `ARCHITECTURE.md`, patterns in `PATTERNS.md`.
  Use cross-references (`see docs/ARCHITECTURE.md`) rather than restating content already
  documented elsewhere.
- **Progressive disclosure**: if the Enums or Events sections grow large (>30 rows, or
  individual enum tables with complex state diagrams), split to a separate linked file
  (e.g., `docs/glossary-enums.md`) and link from the main Glossary.
- **Code location beats description.** A file path to the actual class is more valuable
  than a long prose description.
- **Do not guess.** If a term's meaning is uncertain, note it rather than speculating.
  Wrong glossary entries cause more harm than missing entries.
- **Deprecated entries are mandatory.** A deprecated term that exists without a glossary
  entry will be used in new code by an agent that read old files. This is the most
  common glossary-related agent failure mode.
- Mark anything uncertain with `[unverified]` rather than silently omitting it.
- **Never produce a thinner document than the one you found.** If an existing file has 5
  sections and the full output format has 10, your output MUST have all 10, with the original
  5 sections preserved and expanded where evidence supports it.
