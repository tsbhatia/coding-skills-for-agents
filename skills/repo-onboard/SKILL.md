---
name: repo-onboard
description: >
  Produces a full suite of persistent AI context documents for a repository — AGENTS.md,
  CLAUDE.md, ARCHITECTURE.md, PATTERNS.md, DATAFLOW.md, DECISIONS.md, GLOSSARY.md, and ADRs
  — organised per module in depth-first order. Use when the user wants to onboard a repo for
  AI agents, generate AI context docs, create CLAUDE.md or architecture docs, document a
  project so Claude can work without re-exploring the codebase each session, or make a repo
  AI-ready.
---

# repo-onboard

Produces a suite of persistent context documents for the current repository. Phase 1 uses
focused foundation workers. Phases 2-5 use shared chunk or module synthesis workers that
read assigned source once, write reusable internal context packs, and then render the same
final onboarding documents from that shared fact set.

Published docs should stay navigable. The target size is generally **100-400 lines per
file**. When `PATTERNS.md` or `DATAFLOW.md` would exceed that budget, this skill repackages
them into a small hub file plus area-specific sibling docs for progressive discovery before
final validation.

---

## Fresh-Start Shortcut

If `docs/.repo-onboard-progress.md` does not exist, do **not** front-load the whole skill.

Read only:
- this file through the shortcut and Step 0 mode-detection block
- `skills/repo-onboard/docs/orchestration-runtime.md`
- `skills/repo-onboard/docs/phase0-bootstrap.md`

Then complete the bootstrap from `phase0-bootstrap.md` first:
1. write `docs/MODULE_ORDER.md`
2. immediately write `docs/.repo-onboard-progress.md`
3. emit a heartbeat mentioning `0a. Discovery` and `docs/.repo-onboard-progress.md`
4. only then continue with the rest of `SKILL.md`

Do not read secondary guides or Phase 1+ sections before the progress file exists.

---

## Orchestrator Rules

The agent running this skill is the **orchestrator**. The orchestrator MUST:
- Use subagents for source-heavy repository analysis, artifact synthesis, remediation, and
  bundle-level semantic validation. Deterministic helper scripts, progress-file maintenance,
  topology checks over manifests, `0b. Planning` fallback execution, and lightweight structural
  validation may run inline.
- Act as the runtime controller for the run. In addition to dispatching workers, it may
  maintain `docs/.repo-onboard-progress.md`, run helper scripts, emit heartbeat updates, and
  perform small orchestration-only checks inline.
- Never inspect repository source files directly for substantive analysis. Source-code analysis
  still belongs to workers.
- Read only orchestration inputs directly: this skill, the sub-guide docs in `skills/repo-onboard/docs/`,
  `docs/.repo-onboard-progress.md`, generated output docs when needed to collect file lists or
  cited-path lists for downstream prompts, temp chunk plans, validation reports, gate reports,
  verification reports, and subagent receipts
- Read the relevant sub-guide before each phase and copy its canonical output contract into the
  worker prompt exactly. The guide doc is the source of truth for that artifact's format.
- Before spawning any phase subagent, check whether the output file for that phase already
  exists in `<module-dir>/`. Pass this information explicitly in the subagent prompt:
  "OUTPUT FILE STATUS: exists — you MUST read it before writing" or "does not exist — create fresh".
- For `PATTERNS` / `DATAFLOW` phases, also check for sibling split docs (`PATTERNS-*.md`,
  `DATAFLOW-*.md`) and pass the exact existing-file list into the worker prompt. Existing split
  docs are part of the current published output and MUST be considered during updates.
- Treat subagent return text as a receipt only. Source-heavy review and remediation still come
  from workers that read files from disk; deterministic checks and small structural validation
  may run inline.
- Never trust a worker receipt by itself. Before marking an item complete, confirm the expected
  output files and the gate report both exist on disk and are readable. If a receipt claims
  success but the files are missing, treat it as an interrupted delivery and recover from disk.
- If only part of an expected output family lands (for example `AGENTS.md` exists but
  `CLAUDE.md` does not), salvage the landed files instead of restarting from zero: gate the
  existing file, create the deterministic missing file inline when safe, or rerun the worker
  with `OUTPUT FILE STATUS: exists` so it must merge with what already landed.

### Completion rule (CRITICAL)

The orchestrator MUST keep driving the focus chain until the run reaches a terminal state.

That means:
- Do not stop after Phase 0, Phase 1, or any other partial checkpoint just because substantial
  work remains.
- Do not end with a "checkpoint created / next pending item is ..." summary while any chain item
  is still `[ ]` or `[~]` and no blocking `[?]` item exists.
- Persisted progress exists for interruption recovery, not as permission to stop early.
- The only valid reasons to stop before completion are:
  - the user interrupts or redirects the run
  - a chain item is marked `[?]` and blocks downstream work
  - an unrecoverable tool/runtime failure has been recorded in the chain as `[?]`

### Heartbeat rule (CRITICAL)

Long runs MUST stay visible. A heartbeat is not a handoff; it is a status update while the run
continues.

That means:
- Emit a short heartbeat after each completed batch and whenever more than ~30 seconds pass
  without visible progress.
- Every heartbeat MUST include:
  - the active phase or batch
  - the module(s) or item(s) in flight
  - the path `docs/.repo-onboard-progress.md`
  - whether the run is continuing automatically or is blocked
- Continue automatically after heartbeats while runnable work remains.
- Reserve the final completion summary for the terminal state with no remaining `[ ]`, `[~]`,
  or `[?]` items.
- If a blocking `[?]` item exists, surface that blocker and the exact human decision needed.

### Interruption safety rule (CRITICAL)

The run MUST be resumable after a killed thread or unsupported interrupt path.

That means:
- Write `docs/.repo-onboard-progress.md` immediately after Phase 0a and rewrite it after every
  state change.
- Do not leave the authoritative run state only in memory.
- On resume, treat stale `[~]` items as interrupted work and reset them to `[ ]` before
  selecting the next runnable item, unless the item's output and gate artifacts prove it
  completed cleanly.
- Treat transport/session failures, including `stream disconnected before completion`, as
  interruptions to recover from on rerun. The recovery rules live in
  `skills/repo-onboard/docs/orchestration-runtime.md`.

### Concurrency cap (CRITICAL)

**Never run more than 5 subagents at the same time.** This limit applies globally across all
phases. When a phase step says "spawn in parallel", it means: batch the work into groups of
≤5, spawn the first batch, wait for all to complete and pass their gates, then spawn the next
batch. Continue until all items in that step are done.

Example — 12 leaf modules in Phase 1:
- Batch 1: spawn modules 1–5, wait for all 5 to complete and pass gates
- Batch 2: spawn modules 6–10, wait
- Batch 3: spawn modules 11–12, wait

Apply the same batching to chunk subagents, any required semantic-check subagents, and
validation subagents.
The focus-chain state (`[~]` / `[x]` / `[?]`) reflects the batch currently in flight; mark
each item `[~]` when its batch starts and `[x]` only when it passes its gates.

---

### Single-level subagent rule (CRITICAL)

**Subagents spawned by the orchestrator MUST NOT spawn their own subagents.** All subagent
spawning happens at exactly one level: the orchestrator spawns workers, workers execute and
return results. A worker that spawns further subagents creates unobservable chains that
bypass the orchestrator's format validation gate and progress tracking.

### Complete, self-contained subagent prompts (CRITICAL)

**Every subagent prompt MUST be fully self-contained.** Do NOT tell a subagent to "follow
the skill", "complete all remaining steps", or "see the guide for format requirements".
The subagent does not have access to this SKILL.md and must receive all instructions inline.

A complete subagent prompt includes:
1. **Exact list of files to read** (or directory to scan) — no open-ended exploration
2. **Exact repo-root-relative output file path(s)** to write
3. **OUTPUT FILE STATUS** (`exists` / `does not exist`)
4. **The canonical output contract** pasted inline from the relevant sub-guide's output-format section(s) — do not paraphrase or shorten it, and do not reference a guide path as a substitute for the format
5. **A concrete acceptance gate**: the specific strings/markers the output MUST contain before the subagent reports success

Never spawn a subagent with a vague mandate like "run Phase 3a" or "complete the patterns
analysis". Always break the mandate into the smallest unit that produces one output file,
then write its full prompt before spawning it.

---

## Subagent output quality contract

Every subagent spawned by this skill MUST follow these rules without exception:

1. **Write the guide doc's output format exactly.** Every field in the output format template is mandatory. Omitting Status, Pattern type, Evidence, code examples, Considered Options, Y-statement, or any other required field is not acceptable.
2. **Prefer signal over filler.** Document only evidence-backed content. If evidence is sparse, write fewer entries or an explicit "none found / verify with team" note rather than inventing rows to satisfy a quota.
3. **Cite evidence for every claim.** Every pattern, decision, flow, and architectural element MUST include at least one file path, class name, or config key as evidence. Claims without evidence must be marked `[unverified — verify with team]`.
4. **Chunk intermediates are partial final documents.** When a chunk subagent writes to `docs/tmp/chunk-N-*.md`, it MUST write its portion of the final document using the exact same output format as the final file — not a summary or a bullet list of observations. The intermediate is a fragment of the finished document.
5. **Aggregation is synthesis, not just union.** When an aggregation subagent combines chunk intermediates, it MUST union all entries from all chunks AND synthesize across chunk boundaries. No entry may be dropped, compressed, or re-summarized. If two chunks document the same entity, merge them by combining all unique information — do not discard either chunk's content. Beyond simple union: identify where entries from different chunks are continuations or extensions of each other, and stitch them into coherent complete entries rather than leaving them as disconnected fragments.
6. **Existing output files MUST be enhanced, never replaced with thinner content.** If the
   output file for this phase already exists, you MUST read it in full before writing a single
   line of analysis. Your final output MUST include all content from the existing file, merged
   with new findings. It is a hard failure to produce an output that is shorter, thinner, or
   less detailed than the file that was already there. Upgrading a minimal existing file to
   the full output format is the primary goal when a file already exists.
7. **Return a compact receipt to the orchestrator.** After writing all output files, respond
   with ≤5 lines: file path(s) written, approximate line count, and 2–3 key findings (e.g.
   "AGENTS.md: 180 lines, 6 entry points, 3 known landmines"). Do NOT return document content
   in the response — full content is on disk.

### Gate, validation, and verification subagents

Gate, validation, packaging, cleanup-check, and verification use the lightest mechanism that is
safe for the question being asked.

Rules:
- Deterministic helper scripts and small structural checks run inline by default.
- Use subagents for source-heavy synthesis, remediation, and bundle-level semantic validation.
- A gate/verification subagent does not edit the published onboarding docs directly.
- Only worker or remediation subagents may rewrite published docs.
- The orchestrator uses written artifacts on disk, not subagent prose, to decide whether to
  retry, remediate, advance the chain, or mark `[?]`.

### Published artifact size budget

The final published docs should be easy to scan and safe to load progressively:
- Target **100-400 lines per published file**.
- `AGENTS.md` already has a tighter cap; keep following it.
- `ARCHITECTURE.md`, `DECISIONS.md`, and `GLOSSARY.md` should stay within the target by
  trimming low-value material rather than splitting.
- `PATTERNS.md` and `DATAFLOW.md` may exceed the target during intermediate synthesis, but the
  published result seen after Phase 5b MUST be either:
  - one file already within budget, or
  - a hub file plus `PATTERNS-*.md` / `DATAFLOW-*.md` sibling docs grouped by edit-cohesive area
    and targeting 100-400 lines each.
- Hub files may be shorter than 100 lines when they mainly act as navigation indexes.

### Repo-root-relative path rule (CRITICAL)

**Every file path emitted by this skill MUST be relative to the repository root.** This
applies to generated docs, chunk intermediates, context packs, validation reports, evidence
fields, canonical references, code-location fields, and worker receipts.

Never emit:
- absolute filesystem paths such as `/Users/...`
- `file://` URIs
- paths relative only to a nested module when a repo-root-relative path is available

The orchestrator may supply an absolute repo root for execution, but workers MUST NOT copy
that absolute path into any markdown or validation artifact.

### Shared synthesis and context packs (CRITICAL)

**Phases 2-5 MUST reuse a shared chunk/module analysis pass.** Read
`skills/repo-onboard/docs/chunk-synthesis.md` before spawning any Phase 2 worker.

Rules:
- Each single-chunk module gets one bundled synthesis worker for Phases 2-5.
- Each chunk in a multi-chunk module gets one bundled synthesis worker for Phases 2-5.
- That worker writes one reusable context pack plus all chunk/final artifacts needed for
  Phases 2-5 in the same run.
- Treat the context pack's `## Validation-ready evidence` section as the module or chunk's
  **evidence manifest**. Later gates, semantic validation, and remediation MUST use that
  manifest as the primary proof index before broad source re-reads.
- Later phases MUST prefer the context pack and existing chunk intermediates over re-reading
  the same source files.
- Parent and root modules MUST prefer child onboarding docs, manifests, and a small
  glue-file sample over descendant source. Descendant source re-read is allowed only when
  child docs plus the context pack do not resolve a concrete boundary or evidence gap.
- Raw source re-read after the synthesis pass is allowed only when validation or remediation
  cannot be completed from the context pack and existing artifacts.

### Helper script resolution (CRITICAL)

The helper scripts in this skill live in the **skill directory**, not in the target repository.

Before invoking any helper script, the orchestrator MUST resolve:
- `REPO_ONBOARD_SKILL_DIR` = the directory containing this `SKILL.md`

Use that path only for execution. Do not copy it into generated markdown, receipts, validation
reports, or published docs.

Command pattern:
```bash
python3 "$REPO_ONBOARD_SKILL_DIR/scripts/<script>.py" ...
```

### Parent and root summary mode (CRITICAL)

When a module has child modules, plan and synthesize it in **summary mode** by default.

Summary mode rules:
- Use child `AGENTS.md`, `ARCHITECTURE.md`, `PATTERNS.md`, `DATAFLOW.md`, `DECISIONS.md`,
  and `GLOSSARY.md` files as the primary evidence for child-owned behavior.
- Add manifests, top-level config, and only a small glue-file sample from the parent/root to
  document cross-module wiring, shared runtime policy, packaging, and entry-point assembly.
- Do NOT build broad collector chunks that union many child modules' raw source trees into one
  huge read set. If a parent/root plan would need that, the planner is wrong and MUST re-plan.

### Repo ignore set (CRITICAL)

Phase 0b planners and later workers MUST exclude low-signal or generated areas from normal
read sets unless the user explicitly asks for them or a concrete evidence trigger points there.

Ignore by default:
- build output and caches: `target/`, `build/`, `dist/`, `.gradle/`, `.next/`, `.turbo/`
- temporary onboarding artifacts: `docs/tmp/`, `.repo-onboard-*`
- vendored or generated code: `vendor/`, generated source dirs, protobuf/gen outputs
- fixture-heavy corpora: copied sample repos, large golden files, huge `src/test/resources/`
  trees, eval datasets, replay corpora, and snapshot fixtures
- dependency trees: `node_modules/`, `.venv/`, `.mypy_cache/`, `__pycache__/`

Only include ignored areas when they are the direct subject of a documented runtime path,
interface contract, or failing validation check.

### Lightweight reading strategy (CRITICAL)

Bundled synthesis workers MUST use a **structure-first, sample-first, expand-on-trigger**
workflow:
- Scan the assigned file list lightly to map structure, entry points, boundaries, tests,
  config, and candidate evidence.
- Deep-read only a stratified representative sample first.
- Expand to additional files only when a concrete evidence trigger fires.

Valid expansion triggers:
- a pattern candidate lacks enough repeated evidence
- a flow boundary is unclear
- a decision candidate lacks 2 independent evidence items
- a glossary alias, enum, or event mapping is ambiguous
- validation/remediation cannot be completed from the current context pack

### Validation tiers (CRITICAL)

Phase 0b MUST assign each module a `VALIDATION_TIER`:
- `low` — leaf module, one chunk, no existing split `PATTERNS` / `DATAFLOW` family, and no
  unusually inference-heavy content
- `medium` — parent module, existing outputs need enhancement, or the module already has split
  published families
- `high` — root module, any multi-chunk module, `STACK_SUPPORT = generic-only`, or any module
  with heavy cross-module flows or prior remediation failures

Use the tier later to size fallback read sets and decide whether a phase-local semantic preview
must do deeper source checks or can stay context-pack-only.

---

## Support Matrix

This skill has first-class language supplements for these module-level ecosystems:
- `java`
- `nodejs`
- `python`
- `go`
- `rust`
- `ruby`

Phase 0a MUST classify **each module** with both:
- `TECH_STACK: <java|nodejs|python|go|rust|ruby|mixed|generic>`
- `STACK_SUPPORT: <full|generic-only>`

Classification rules:
- Use `full` only when the module maps cleanly to one bundled supplement above.
- Use `mixed` + `generic-only` when a module is genuinely polyglot and no single ecosystem is
  dominant enough to drive framework-specific guidance safely.
- Use `generic` + `generic-only` when the module uses an unsupported stack.

When `STACK_SUPPORT = generic-only`:
- Workers MUST rely only on generic guidance plus direct evidence from the repository.
- Workers MUST NOT infer framework conventions from analogous ecosystems.
- Phase 1 MUST add a brief warning in the module's `AGENTS.md` overview noting that the docs
  were produced in generic-only mode and may omit framework defaults that are not directly
  evidenced in the codebase.

---

## Execution

Run phases in order. **Do not start a phase until all phases before it are complete.**

Before running Step 0 or any later phase logic, read
`skills/repo-onboard/docs/orchestration-runtime.md`. It is the source of truth for:
- mode detection and interrupted-run recovery
- heartbeat cadence and progress-file persistence
- canonical item slugs and per-item lifecycle
- inline helper-script gates, retry policy, failure handling, and verification

If `docs/.repo-onboard-progress.md` is missing, also read
`skills/repo-onboard/docs/phase0-bootstrap.md` and complete that bootstrap before loading
secondary guides or Phase 1+ sections.

**Write output files immediately**: Each subagent must write its output file(s) as soon as its analysis is complete — do not accumulate analysis and write everything at the end. Files can be edited and updated later if new information emerges.

---

### Step 0 — Mode Detection

Determine execution mode in this order:
- If the user explicitly asks for a fresh rerun, ignore any existing progress file and use
  **FRESH MODE**.
- If `docs/.repo-onboard-progress.md` does not exist, use **FRESH MODE**.
- Otherwise, run a bounded topology-check step inline over manifests and already-generated
  onboarding metadata. Use a subagent only when the repository is too large for a quick
  orchestration-only pass. The check writes
  `/tmp/repo-onboard-topology-check.md` with:
  - `TOPOLOGY_FINGERPRINT`
  - leaf-first module list
  - `TECH_STACK` and `STACK_SUPPORT` per module

Compare that report to the persisted `## RUN METADATA` and `## MODULE PLANS` blocks in
`docs/.repo-onboard-progress.md`:
- If the progress file is missing either block, use **TOPOLOGY-REFRESH MODE**
- If the fingerprint differs, any module path was added/removed/renamed, or any module's
  `TECH_STACK` / `STACK_SUPPORT` changed, use **TOPOLOGY-REFRESH MODE**
- Otherwise use **VERIFY MODE**

**FRESH MODE**:
0. Follow the fresh-run bootstrap boundary in
   `skills/repo-onboard/docs/orchestration-runtime.md`. Do not read secondary guides or helper
   scripts beyond the minimum needed for Phase 0a before the progress file exists.
1. Run the dedicated bootstrap in `skills/repo-onboard/docs/phase0-bootstrap.md`.
2. Immediately create `docs/.repo-onboard-progress.md` with `## RUN METADATA`, an empty
   `## MODULE PLANS` block, and a `## FOCUS CHAIN` skeleton covering discovery and 0b planning.
3. Emit a heartbeat pointing to the progress file.
4. Proceed to Phase 0b.

**TOPOLOGY-REFRESH MODE**:
1. Re-run Phase 0a and Phase 0b from scratch.
2. Rebuild `docs/.repo-onboard-progress.md` with fresh run metadata, module plans, and a new
   focus chain.
3. Reset all downstream chain items to `[ ]`.
4. Keep any existing generated docs on disk and treat them as existing outputs in later phases,
   but do NOT trust the previous chain state.

**VERIFY MODE**: skip Phase 0a/0b. Instead:
1. Read `docs/.repo-onboard-progress.md` to get the full phase×module×chunk graph.
2. Reset any stale `[~]` item to `[ ]` before selecting new work.
3. For every `[x]` item in the chain, run the matching deterministic gate inline first and use a
   semantic verification subagent only when `orchestration-runtime.md` requires one. Each
   verification scope:
   a. Reads the corresponding output file (or chunk file from `docs/tmp/`)
   b. Runs the same item-type gates defined for that phase/item
   c. Writes PASS or FAIL with the failing criteria
4. Collect all FAIL results. For each failing item:
   - Mark it `[ ]` in the progress file
   - Walk forward through the dependency chain: any item that depends on a failing item is
     also marked `[ ]` (e.g. if `Phase 1 (Foundation) — common` fails, then every later
     phase item for `common` is `[ ]`; if `Phase 2 (Architecture) chunk-1 — common` fails,
     then the `Phase 2` aggregate and every later phase item for `common` are `[ ]`)
5. Resume from the first `[ ]` item, processing only the invalidated items using the normal
   phase logic.
6. After all `[ ]` items are resolved, re-run Phase 6 semantic validation on affected modules.

---

### Step 0 — Focus Chain

This skill uses the **focus-chain** protocol for resumability. The chain file lives at
`docs/.repo-onboard-progress.md`. If `skills/focus-chain/SKILL.md` exists, it documents
the full protocol; if it does not exist, follow `docs/orchestration-runtime.md` plus the
Focus Chain Format section in this skill.

Follow the Resumability Protocol from focus-chain SKILL.md:
- If `docs/.repo-onboard-progress.md` already contains `## RUN METADATA`, `## MODULE PLANS`,
  and a `## FOCUS CHAIN` block, resume from the first `[ ]` or `[~]` item after mode detection
  confirms `VERIFY MODE`.
- If no chain exists, run Phase 0a, write the initial progress file immediately, then run
  Phase 0b and append module plans as each planner succeeds.

The progress file MUST contain these top-level blocks, in this order:

```markdown
## RUN METADATA
- Topology fingerprint: <stable fingerprint over module paths + workspace/build manifests>
- Generated at: <ISO timestamp>
- Module count: <N>

## MODULE PLANS
### <module-path>
- TECH_STACK: <java|nodejs|python|go|rust|mixed|generic>
- STACK_SUPPORT: <full|generic-only>
- VALIDATION_TIER: <low|medium|high>
- FOUNDATION_READ_SET: <semicolon-separated exact file paths>
- chunk-1: <dir-list>, est. ~<N>k tokens
- chunk-2: <dir-list>, est. ~<N>k tokens

## FOCUS CHAIN
...
```

During Phase 0b, `## MODULE PLANS` may be partially populated. Partial population is valid as
long as each completed planner is merged into the progress file immediately.

### Canonical item slug rule — REQUIRED

Canonical slug definitions and allowed names live in
`skills/repo-onboard/docs/orchestration-runtime.md`.

### Phase completion loop — REQUIRED for every phase item

Follow the phase lifecycle in `skills/repo-onboard/docs/orchestration-runtime.md`.
It defines:
- when a worker is required
- which deterministic checks run inline
- when preview semantic checks are skipped vs required
- how retries, `[?]` blocks, and heartbeats work

### Main run loop — REQUIRED

Run the bounded-batch loop from `skills/repo-onboard/docs/orchestration-runtime.md`. Do not hold
an entire repo run in one silent batch.

---

### Phase 0a — Module Discovery (subagent)

The minimal fresh-run bootstrap contract lives in
`skills/repo-onboard/docs/phase0-bootstrap.md`. In fresh mode, use that guide first and do not
continue reading later sections of this skill until `docs/.repo-onboard-progress.md` exists.

**Spawn a subagent** to perform module discovery. The orchestrator does not read source files directly.

The subagent checks for multi-module signals:
- **Maven**: `pom.xml` with `<modules>` — each listed module is a sub-project
- **Gradle**: `settings.gradle` / `settings.gradle.kts` with `include(...)` calls
- **npm/pnpm workspaces**: `package.json` with `"workspaces"` field or `pnpm-workspace.yaml`
- **Nx/Turborepo**: `nx.json`, `turbo.json` with `apps/` and `libs/` directories
- **Go**: `go.work` file or multiple `cmd/` subdirectories each with their own `go.mod`
- **Python**: `pyproject.toml` with `[tool.poetry.packages]` or a `packages/` workspace dir
- **Cargo workspace**: `Cargo.toml` with `[workspace]` and `members = [...]`

**Per-module tech stack detection:**
After identifying modules (or the repo root for a single-module repo), detect the primary
ecosystem for **each module independently**:
- **Java**: `pom.xml` or `build.gradle` / `build.gradle.kts` present
- **Go**: `go.mod` present
- **Rust**: `Cargo.toml` present (without Java/Go signals)
- **Python**: `pyproject.toml`, `setup.py`, `setup.cfg`, or `requirements.txt` present
- **Ruby**: `.ruby-version`, `Gemfile`, or `Rakefile` present (when no Java/Go/Rust/Python signals are present)
- **Node.js**: `package.json` present (when no Java/Go/Rust/Python/Ruby signals are present)
- If multiple ecosystems are present in one module and no single ecosystem is clearly dominant,
  record `TECH_STACK: mixed`
- If none of the supported ecosystems match, record `TECH_STACK: generic`

**Project category detection:**
After detecting `TECH_STACK`, classify the module's project category. Include `PROJECT_CATEGORY`
in `docs/MODULE_ORDER.md` and `## MODULE PLANS` metadata.

- `PROJECT_CATEGORY: application` — default; any module with HTTP servers, message consumers, CLI entry points, or application business logic
- `PROJECT_CATEGORY: infra` — module contains primarily infrastructure-as-code files (`.tf`, `.hcl`, YAML manifests with `kind: Deployment|Service|Pod`, `cdk.json`, `pulumi.yaml`) with no application entry points
- `PROJECT_CATEGORY: data-pipeline` — module contains primarily data pipeline definitions (`dbt_project.yml`, `airflow.cfg`, `*.dag.py`, Spark jobs, Jupyter notebooks with `import pyspark` or `import dbt`)
- `PROJECT_CATEGORY: library` — module has no runnable main entry point and is consumed as a dependency by other modules

Sub-guide workers for `infra` and `data-pipeline` modules MUST:
- For `infra`: skip PATTERNS.md controller/service/repository categories; focus on resource naming, module structure, environment parameterisation, and state management conventions
- For `data-pipeline`: skip HTTP flow guidance in DATAFLOW.md; focus on DAG/pipeline topology, data lineage, and transformation logic
- For both: include a one-sentence note in `## Overview` of AGENTS.md: "These docs were produced in `<category>` mode; application-centric sections are intentionally absent."

For each module also record `STACK_SUPPORT: full | generic-only` per the Support Matrix above.
Each sub-guide checks for a language supplement at `docs/tech/<language>.md` alongside the
sub-guide files and reads it before analyzing source files when `STACK_SUPPORT = full`. If
support is `generic-only`, sub-guides proceed with the generic guidance only.

If multi-module signals are found:
1. List all modules with their directory paths.
2. Determine the dependency order — modules with no sub-modules are leaves and are processed first; parent modules are processed after all their children.

If no multi-module signals are found, the single module is the repository root.

After the module list is final (multi-module or single-module):
1. Compute a `TOPOLOGY_FINGERPRINT` from module paths plus the workspace/build manifests used to
   discover them.
2. Output the ordered module list as `docs/MODULE_ORDER.md` so subsequent phases and subagents
   can follow the same order. The file MUST include the topology fingerprint and a modules table
   with processing order, module path, `TECH_STACK`, and `STACK_SUPPORT`, even for single-module
   repos.

> **Depth-first rule**: all phases (1–5) for a child module must complete before starting Phase 1 for its parent. Parents read child output docs rather than re-exploring child source code.

**Phase 0a MUST trigger initial progress-file creation.** It still outputs only
`docs/MODULE_ORDER.md` (and the module list + per-module stack classification in its summary),
but the orchestrator must immediately write the initial `docs/.repo-onboard-progress.md`
skeleton before Phase 0b begins.

---

### Phase 0b — Submodule Planning (one subagent per module, run in batches)

**Spawn one subagent per module** in batches of at most 5. Each subagent receives: a module path
and the detected `TECH_STACK` / `STACK_SUPPORT` from Phase 0a.

**Inline fallback:** If the repository has only one module, or a planner subagent does not
materialize `docs/tmp/focus-chunk-<slug>.md` within one heartbeat window, or transport/session
instability makes delegation unreliable, the orchestrator may perform that module's `0b`
planning inline once. It must still write the same `docs/tmp/focus-chunk-<slug>.md` artifact,
run `chunk_plan_check.py`, merge the result into `docs/.repo-onboard-progress.md`, and only
then mark `0b. Planning` as `[x]`.

**Resume-first merge rule:** On rerun, before spawning a planner for a module, the orchestrator
must check whether `docs/tmp/focus-chunk-<slug>.md` already exists and the matching gate report
`docs/tmp/gates/<slug>-phase0b-planning-format.md` already contains `RESULT: PASS`. If so, do
not re-plan that module. Merge the existing draft immediately into
`docs/.repo-onboard-progress.md`, mark `0b. Planning — <module-path>` as `[x]`, emit a
heartbeat, and continue from the next runnable item.

Each submodule planner subagent:
1. Estimates token size of module content using file sizes as a proxy:
   ```
   find <dir> -type f | xargs wc -c 2>/dev/null
   ```
2. Builds a **FOUNDATION_READ_SET** for Phase 1:
   - include repo/module docs and manifests first (`README*`, `CONTRIBUTING*`, build files,
     toolchain files, env templates, workflow files)
   - add 10-25 representative source/config/test files that are sufficient to infer
     conventions and landmines
   - keep this set intentionally small enough for a holistic Foundation worker prompt
3. Groups the remaining source files for **Phases 2-5 only** into logical chunks by
   component/package/directory boundary:
   - Target ~8k-15k tokens per chunk, hard cap at 20k tokens
   - If a draft chunk exceeds 20k, the planner MUST re-chunk before returning. Do not pass an
     oversized plan downstream for later cleanup.
   - Prefer keeping a package/directory together; only split a directory if it alone exceeds 20k
   - For parent/root modules, use summary mode: chunk child docs, manifests, and glue files
     rather than descendant source trees
   - Broad collector chunks are forbidden. A parent/root chunk must not collapse many child
     modules' raw source into one read set just to stay simple.
   - If a chunk would be under ~4k tokens, merge it with an adjacent chunk only when the merged
     result stays under the hard cap and remains edit-cohesive
4. Assigns `VALIDATION_TIER` (`low|medium|high`) using the rules above.
5. Runs `python3 "$REPO_ONBOARD_SKILL_DIR/scripts/chunk_plan_check.py"` against the draft plan.
   If the script reports `RESULT: FAIL`, the planner MUST fix the plan and rerun the script
   before returning success.
6. Writes its plan to `docs/tmp/focus-chunk-<slug>.md` where `<slug>` = module path with `/`
   replaced by `-` (use `root` for the repo root)

**Focus chunk file format:**
```
## FOUNDATION READ SET — <module-path>
- TECH_STACK: <...>
- STACK_SUPPORT: <...>
- VALIDATION_TIER: <low|medium|high>
- files: <semicolon-separated exact file paths>

## CHUNK PLAN — <module-path>
- chunk-1: <dir-list>, est. ~<N>k tokens
- chunk-2: <dir-list>, est. ~<N>k tokens
...
```

Race condition prevention: Each planner writes its own `docs/tmp/focus-chunk-<slug>.md` file (not the shared focus chain), so parallel execution is safe. Each subagent MUST run `mkdir -p docs/tmp` before writing its chunk file — `mkdir -p` is idempotent and safe to call concurrently.

**After each successful 0b subagent**, the **orchestrator**:
1. Reads that module's `docs/tmp/focus-chunk-<slug>.md` file
2. Merges it immediately into `docs/.repo-onboard-progress.md`, including:
   - the module's subsection under `## MODULE PLANS`
   - the module's phase items under `## FOCUS CHAIN`
   - the `0b. Planning — <module-path>` item marked `[x]`
3. Writes the progress file back to disk before starting the next planner in the batch
4. Emits a heartbeat naming the completed module plan and the progress-file path

After all 0b subagents complete, the orchestrator MUST delete all `docs/tmp/focus-chunk-*.md` files:
```bash
rm docs/tmp/focus-chunk-*.md
```

---

### Focus Chain Format (with chunks)

```
## RUN METADATA
- Topology fingerprint: <stable fingerprint>
- Generated at: <ISO timestamp>
- Module count: <N>

## MODULE PLANS
### <module-path>
- TECH_STACK: <java|nodejs|python|go|rust|mixed|generic>
- STACK_SUPPORT: <full|generic-only>
- VALIDATION_TIER: <low|medium|high>
- FOUNDATION_READ_SET: <semicolon-separated exact file paths>
- chunk-1: <dir-list>, est. ~<N>k tokens
- chunk-2: <dir-list>, est. ~<N>k tokens

## FOCUS CHAIN
*repo-onboard — <repo name> — started <date>*

- [x] 0a. Discovery — modules: <leaf-first list>
- [x] 0b. Planning — <module-path>
- [ ] 1.  Phase 1 (Foundation) — <module-path>
- [ ] 2.  Phase 2 (Architecture) chunk-1 — <module-path>
- [ ] 3.  Phase 2 (Architecture) chunk-2 — <module-path>
- [ ] 4.  Phase 2 (Architecture) aggregate — <module-path>
- [ ] 5.  Phase 3a (Patterns) chunk-1 — <module-path>
- [ ] 6.  Phase 3a (Patterns) chunk-2 — <module-path>
- [ ] 7.  Phase 3a (Patterns) aggregate — <module-path>
- [ ] 8.  Phase 3b (Data-flow) chunk-1 — <module-path>   ← concurrent with items 5–7
- [ ] 9.  Phase 3b (Data-flow) chunk-2 — <module-path>
- [ ] 10. Phase 3b (Data-flow) aggregate — <module-path>
- [ ] 11. Phase 4 (Decisions) chunk-1 — <module-path>
- [ ] 12. Phase 4 (Decisions) aggregate — <module-path>
- [ ] 13. Phase 5 (Glossary) chunk-1 — <module-path>
- [ ] 14. Phase 5 (Glossary) aggregate — <module-path>
- [ ] 15. Phase 5b (Progressive packaging) — <module-path>
- [ ] N.  Phase 6 (Semantic validation) — <module-path>
- [ ] N+1. Phase 6 (Remediation) — <module-path>   ← omit if validation finds 0 issues
- [ ] N+2. Verification — all modules
```

Aggregation items always come after all chunk items for that phase×module. For multi-module
repos, repeat the phase items for each module in leaf-first order. Phases 3a and 3b chunk
and aggregate items are marked `[~]` together (concurrent) and completed together.

**Foundation is never chunked.** `AGENTS.md` / `CLAUDE.md` must be synthesized holistically
per module because runtime version, commands, environment setup, and module maps are repo-level
facts that should not be unioned from chunk fragments.

**Single-chunk fast path for Phases 2-5:** If a module has only one chunk after Phase 0b,
omit the `chunk-1` and `aggregate` split for that phase and write a single item such as:
```
- [ ] N. Phase 2 (Architecture) — <module-path>
```
This avoids unnecessary aggregation overhead for small repos.

Phase 5b is always a single holistic item per module because it repackages the published
document family after upstream content is complete:
```
- [ ] N. Phase 5b (Progressive packaging) — <module-path>
```

Phase 6 always appears as a single item regardless of chunk count (validation and
remediation operate on finished output files, not chunks):
```
- [ ] N. Phase 6 (Semantic validation) — <module-path>
- [ ] N+1. Phase 6 (Remediation) — <module-path>   ← add only if validation finds issues
```

---

### Phase 1 — Foundation

Process modules level by level, one phase at a time:
1. Spawn one subagent per leaf module IN PARALLEL (all leaves simultaneously).
2. Wait for all to complete and pass the full phase completion loop.
3. Then spawn one subagent per parent module IN PARALLEL.
Within each module, phases remain sequential (Phase N+1 depends on Phase N for the same module).

**Phase 1 is always holistic per module. Do NOT chunk or aggregate it.**

Spawn a single subagent using **`docs/agents-md.md`**. The subagent reads the guide doc and
the module's **FOUNDATION_READ_SET** from `docs/.repo-onboard-progress.md`, then writes the
final output directly:
- `<module-dir>/AGENTS.md`
- `<module-dir>/CLAUDE.md`

Before writing, check whether `<module-dir>/AGENTS.md` already exists; if so, read it
fully and treat enhancement to the full output format as the primary objective.
If the existing `AGENTS.md` is fewer than 30 lines or is missing more than 3 of the
core section headings from the guide's output contract, treat it as **does not exist**
and create it fresh — a stub
must not constrain the new output.
This preserve-and-upgrade rule applies to module-local files as strongly as it does to a
root `AGENTS.md`; module-owned operational guidance must be merged forward, not replaced by
generic generated text.

**Prompt MUST include (copy all of this inline into the subagent prompt — do not reference the guide as a substitute):**
- `OUTPUT FILE STATUS: <exists|does not exist>` — if exists, you MUST read it fully before writing
- The exact `FOUNDATION_READ_SET` file list for this module from `docs/.repo-onboard-progress.md`
- The module's `TECH_STACK` and `STACK_SUPPORT`
- The repo-root-relative output path for `AGENTS.md` and `CLAUDE.md`
- For parent/root modules: the repo-root-relative paths to already-generated child `AGENTS.md` files
- "Commands, runtime version, environment setup, and module map are holistic module facts.
  Synthesize them from manifests/docs/child AGENTS docs; do NOT attempt to reconstruct them
  by unioning per-directory fragments."
- "Inspect source code only as needed to extract non-obvious conventions and landmines.
  Prefer manifests/docs for commands, runtime, and setup."
- The exact output contracts copied from `docs/agents-md.md`:
  - `## Output format for AGENTS.md`
  - `## Output format for CLAUDE.md`
  Paste those sections into the prompt without paraphrasing.
- Acceptance gate: "Before reporting success, verify AGENTS.md contains the required sections
  from the copied output contract: `## Overview`, `## Tech stack`, `## Runtime version`,
  `## Repository structure`, `## Commands`, `## Conventions`, `## Testing conventions`,
  `## Environment setup`, and `## Documentation index`. Include `## Known landmines` when
  evidence exists. Include `## Contribution conventions` when CONTRIBUTING.md, CODEOWNERS,
  or a PR template was found. Include `## Agent task guide` when ≥3 task rows have
  repo-specific content. Include `## Module map` for a multi-module root file. The
  documentation index must list only currently existing docs as current and may mention later
  repo-onboard outputs only when they are explicitly labeled planned by phase. Repository
  structure in a module-local file must stay scoped to that module plus only operationally
  relevant siblings. Commands must be exact supported repo commands; if a command class does
  not exist for that module archetype, write `n/a — <reason>` instead of a template placeholder.
  Use archetype-appropriate guidance for pom/BOM modules, report/aggregate modules,
  script-wrapper utilities, and live integration-test harnesses. If `STACK_SUPPORT =
  generic-only`, include a brief warning in `## Overview`."

For **parent modules**: the subagent reads the `AGENTS.md` files already written for each
child module as the primary source of information about those sub-projects. Do not re-explore
child module source code — the child docs are the authoritative summary.

For single-module projects the outputs remain at the repository root:
- `AGENTS.md`
- `CLAUDE.md`

> Phase 0 must be complete before starting Phase 1.

---

### Phase 2 — Architecture (depends on Phase 1)

Process modules level by level, one phase at a time:
1. Spawn one subagent per leaf module IN PARALLEL (all leaves simultaneously).
2. Wait for all to complete and pass the full phase completion loop.
3. Then spawn one subagent per parent module IN PARALLEL.
Within each module, phases remain sequential (Phase N+1 depends on Phase N for the same module).

Phase 2 is where the shared synthesis pass starts. Read `docs/chunk-synthesis.md` before
spawning any worker in this phase.

**If the module has only one chunk (fast path):**
Spawn **one bundled module synthesis subagent**. It reads the module source once, writes one
context pack, and renders all Phase 2-5 outputs in the same run:
- `docs/tmp/context-<module-slug>.md`
- `<module-dir>/docs/ARCHITECTURE.md`
- `<module-dir>/docs/PATTERNS.md`
- `<module-dir>/docs/DATAFLOW.md`
- `<module-dir>/docs/DECISIONS.md`
- `<module-dir>/docs/adr/NNNN-title.md` when verified decisions exist
- `<module-dir>/docs/GLOSSARY.md`

Before writing, check whether each final output file already exists; if so, read it fully and
treat enhancement to the full output format as the primary objective. For `PATTERNS.md` and
`DATAFLOW.md`, an existing published result may already be split. In that case, read the hub
file plus all sibling `PATTERNS-*.md` / `DATAFLOW-*.md` files and merge that content back into
the working draft before writing the refreshed main file.

**Bundled synthesis prompt MUST include (copy all of this inline):**
- `OUTPUT FILE STATUS` for each final file the worker may write
- For `PATTERNS` / `DATAFLOW`, the exact list of existing sibling split files, if any, with the
  instruction: "Read the hub plus every listed sibling file before writing the refreshed working
  draft to the main file."
- The exact list of source files for this module
- The repo-root-relative output paths for the context pack and all final outputs
- The exact output contract copied from:
  - `docs/architecture.md` under `## Output format`
  - `docs/patterns.md` under `## Output format`
  - `docs/dataflow.md` under `## Output format`
  - `docs/decisions.md` under `## Output format — Individual ADR (docs/adr/NNNN-title.md)`
  - `docs/decisions.md` under `## Output format — docs/DECISIONS.md`
  - `docs/glossary.md` under `## Output format`
- The shared synthesis instructions from `docs/chunk-synthesis.md`
- "All file paths, evidence paths, code locations, and canonical references MUST be repo-root-relative."
- "Document ONLY what is present in this module's actual code — no template rows."

After the worker returns, the orchestrator MUST:
1. Run the Phase 2 gates against `ARCHITECTURE.md`
2. Immediately run the canonical structural gates for every already-written later-phase artifact
   family from the same bundled output:
   - `phase3a-patterns`
   - `phase3b-dataflow`
   - `phase4-decisions`
   - `phase5-glossary`
   - `phase5-architecture-cleanup`
   - `phase5b-packaging`
3. Mark each matching later chain item `[x]` as soon as its canonical gate report is present and
   reports `RESULT: PASS`. Do not leave a later item `[ ]` when its published files and PASS gate
   already exist on disk.
4. If a later bundled gate fails, keep only that failing later item pending and reuse the
   already-written files for targeted remediation. Do not respawn a fresh source-analysis worker
   unless the remediation path requires it.

**If the module has multiple chunks:**

**Step A — Spawn one bundled chunk synthesis subagent per chunk (in parallel).**
Each chunk worker receives: the exact list of files for that chunk, `docs/chunk-synthesis.md`,
and the output contracts for architecture, patterns, data-flow, decisions, and glossary.
The worker reads the assigned chunk source once and writes:
- `docs/tmp/context-<module-slug>-<N>.md`
- `docs/tmp/chunk-2-<module-slug>-<N>.md`
- `docs/tmp/chunk-3a-<module-slug>-<N>.md`
- `docs/tmp/chunk-3b-<module-slug>-<N>.md`
- `docs/tmp/chunk-4-<module-slug>-<N>.md`
- `docs/tmp/chunk-5-<module-slug>-<N>.md`

Every partial file MUST use the exact output format for its final artifact, but cover only the
facts evidenced in that chunk. The worker MUST also write the context pack defined in
`docs/chunk-synthesis.md`.

**Step B — Spawn one architecture aggregation subagent per module.**
Receives: paths to all `docs/tmp/chunk-2-<module-slug>-*.md`, the matching
`docs/tmp/context-<module-slug>-*.md` files, and `docs/architecture.md`.
It reads all architecture chunk intermediates and MUST union every entry from every chunk into
the final output. No entry may be dropped or compressed. Beyond simple union: when
synthesizing the component diagram, ensure ALL cross-chunk component relationships are
represented. After synthesis, perform cross-reference validation, then write:
`<module-dir>/docs/ARCHITECTURE.md`

Chunk files and context packs are kept after aggregation — they serve as the artifact record for
later phases and verify mode.

For **parent modules**: read child `docs/ARCHITECTURE.md` files as the structural map of each
child sub-project. Do not re-explore child source. Focus on cross-module relationships,
integration points, and code that lives directly in this module. **Explicitly produce the
`## Cross-module interactions` table** (required when >1 child module exists) — this table
must document every dependency between child modules with the direction and mechanism.

> Phase 1 must be complete before starting Phase 2.

---

### Phase 3 — Patterns & Data-flow (depends on Phase 2, run in parallel)

Process modules level by level, one phase at a time:
1. Spawn one subagent per leaf module IN PARALLEL (all leaves simultaneously).
2. Wait for all to complete and pass the full phase completion loop.
3. Then spawn one subagent per parent module IN PARALLEL.
Within each module, phases remain sequential (Phase N+1 depends on Phase N for the same module).

Phase 3 MUST reuse the context pack and chunk intermediates created during Phase 2. Do NOT
spawn fresh source-analysis workers for the same chunk unless a required partial file is
missing or a targeted rerun is needed after a gate failure.

Spawn aggregation subagents **at the same time** for both Patterns and Data-flow for each module:

**Patterns (guide: `docs/patterns.md`):**

Before writing, check whether `<module-dir>/docs/PATTERNS.md` and any
`<module-dir>/docs/PATTERNS-*.md` files already exist. If any do, read the whole family and
treat enhancement to the full output format as the primary objective. Existing split siblings
are input material for this phase; Phase 3 writes the refreshed working draft to
`<module-dir>/docs/PATTERNS.md`, and Phase 5b later repackages it if it is still oversized.

**Prompt MUST include (copy all of this inline into the subagent prompt — do not reference the guide as a substitute):**
- `OUTPUT FILE STATUS: <exists|does not exist>` for `<module-dir>/docs/PATTERNS.md`
- The exact list of existing split siblings matching `<module-dir>/docs/PATTERNS-*.md`
- "If the main file or any split siblings exist, you MUST read all of them fully before writing.
   Merge their content into one refreshed working draft at `<module-dir>/docs/PATTERNS.md`.
   Do NOT leave content stranded only in a stale sibling file."
- The exact list of chunk intermediates and matching context packs to read
- The repo-root-relative output path for `<module-dir>/docs/PATTERNS.md`
- The exact output contract copied from `docs/patterns.md` under `## Output format`.
  Paste that section into the prompt without paraphrasing.
- "Reuse the existing context packs and chunk intermediates; do NOT re-read raw source unless a cited item is missing from both."
- Acceptance gate: "Before reporting success, check PATTERNS.md for:
  (1) The literal string `# Patterns` as a top-level heading
  (2) The literal string `## Pattern status legend`
  (3) At least one `### ` H3 heading (pattern entry)
  (4) At least one line matching `**Status:**`
  (5) At least one line matching `**Pattern type:**`
  (6) At least one line matching `**Evidence:**`
  (7) At least one fenced code block containing `// PATTERN:`
  If any of these markers are missing, the output is non-compliant — fix it before finishing."

- For multi-chunk modules: do NOT regenerate pattern chunk files here. Reuse the
  `docs/tmp/chunk-3a-<module-slug>-*.md` files created in Phase 2 synthesis. If any required
  file is missing or invalid, rerun the targeted Phase 2 chunk synthesis worker for that chunk.
- Step B: one aggregation subagent → reads all chunk intermediates plus matching context packs
  and MUST union every entry from every chunk into the final output. No entry may be dropped or
  compressed. Writes `<module-dir>/docs/PATTERNS.md`.
- Chunk files at `docs/tmp/chunk-3a-<module-slug>-*.md` and context packs are kept after
  aggregation — they serve as the artifact record for verify mode.

**Data-flow (guide: `docs/dataflow.md`):**

Before writing, check whether `<module-dir>/docs/DATAFLOW.md` and any
`<module-dir>/docs/DATAFLOW-*.md` files already exist. If any do, read the whole family and
treat enhancement to the full output format as the primary objective. Existing split siblings
are input material for this phase; Phase 3 writes the refreshed working draft to
`<module-dir>/docs/DATAFLOW.md`, and Phase 5b later repackages it if it is still oversized.

**Prompt MUST include (copy all of this inline into the subagent prompt — do not reference the guide as a substitute):**
- `OUTPUT FILE STATUS: <exists|does not exist>` for `<module-dir>/docs/DATAFLOW.md`
- The exact list of existing split siblings matching `<module-dir>/docs/DATAFLOW-*.md`
- "If the main file or any split siblings exist, you MUST read all of them fully before writing.
   Merge their content into one refreshed working draft at `<module-dir>/docs/DATAFLOW.md`.
   Do NOT leave content stranded only in a stale sibling file."
- The exact list of chunk intermediates and matching context packs to read
- The repo-root-relative output path for `<module-dir>/docs/DATAFLOW.md`
- The exact output contract copied from `docs/dataflow.md` under `## Output format`.
  Paste that section into the prompt without paraphrasing.
- "Reuse the existing context packs and chunk intermediates; do NOT re-read raw source unless a cited item is missing from both."
- Acceptance gate: "Before reporting success, check DATAFLOW.md for:
  (1) The literal string `# Data flows` as a top-level heading
  (2) A `## Flow index` table
  (3) At least one flow section beginning with `## Flow `
  (4) A `### Entry point` subsection
  (5) A `### Steps (happy path)` subsection with numbered steps
  (6) A `### Diagram` subsection with a fenced code block containing `->` or `-->`
  (7) A `### Error paths` table
  If any of these markers are missing, fix the output before finishing."

- For multi-chunk modules: do NOT regenerate data-flow chunk files here. Reuse the
  `docs/tmp/chunk-3b-<module-slug>-*.md` files created in Phase 2 synthesis. If any required
  file is missing or invalid, rerun the targeted Phase 2 chunk synthesis worker for that chunk.
- Step B: one aggregation subagent → reads all chunk intermediates plus matching context packs
  and MUST union every entry from every chunk AND stitch cross-chunk flow continuations. After
  collecting all partial flows: identify flows that start in one chunk and continue in another
  (look for same entity name at entry/exit, same operation context, same request thread).
  Stitch these into complete end-to-end flows — a flow starting at an HTTP handler in chunk-1
  that ends at a DB write in chunk-2 must appear as ONE unified flow, not two fragments. Flag
  any flow still lacking a termination point with `[INCOMPLETE — chunk boundary, verify manually]`.
  Writes `<module-dir>/docs/DATAFLOW.md`.
- Chunk files at `docs/tmp/chunk-3b-<module-slug>-*.md` and context packs are kept after
  aggregation — they serve as the artifact record for verify mode.

For single-chunk modules, Phase 2 already wrote the working `PATTERNS.md` and `DATAFLOW.md`
files. Do not spawn a new source-analysis worker here. Run the normal phase gates and only
spawn targeted remediation if those files fail. Phase 5b may still repackage those published
docs if they exceed the size target.

For **parent modules**: read each child module's published `PATTERNS` family and `DATAFLOW`
family (`docs/PATTERNS.md` / `docs/PATTERNS-*.md`, `docs/DATAFLOW.md` / `docs/DATAFLOW-*.md`).
Focus on patterns and flows that span multiple child modules or originate in code owned by this
parent module. Do not repeat patterns already documented in a child unless they differ at this
level.

> Phase 2 must be complete before starting Phase 3.
> Patterns and Data-flow subagents may run concurrently.

---

### Phase 4 — Decisions (depends on Phase 3)

Process modules level by level, one phase at a time:
1. Spawn one subagent per leaf module IN PARALLEL (all leaves simultaneously).
2. Wait for all to complete and pass the full phase completion loop.
3. Then spawn one subagent per parent module IN PARALLEL.
Within each module, phases remain sequential (Phase N+1 depends on Phase N for the same module).

Phase 4 MUST reuse the synthesis artifacts created in Phase 2.

**If the module has only one chunk (fast path):**
Phase 2 already wrote `<module-dir>/docs/DECISIONS.md` and any ADR files. Do not spawn a new
source-analysis worker here. Run the normal phase gates and only spawn targeted remediation if
those files fail.

**If the module has multiple chunks:**

- Step A does not exist in this phase. Reuse the `docs/tmp/chunk-4-<module-slug>-*.md` files
  created by Phase 2 synthesis. If any required chunk file is missing or invalid, rerun the
  targeted Phase 2 chunk synthesis worker for that chunk.
- Step B: one aggregation subagent → reads all decision chunk intermediates plus matching
  context packs and MUST union every entry from every chunk into the final output. No entry may
  be dropped or compressed. Writes `<module-dir>/docs/DECISIONS.md` + ADR files (each ADR MUST
  include all MADR sections as described above).
- Chunk files at `docs/tmp/chunk-4-<module-slug>-*.md` and context packs are kept after
  aggregation — they serve as the artifact record for verify mode.

For **parent modules**: read child `docs/DECISIONS.md` files. Document only decisions made
at this level (cross-module or root-level decisions). Link to child decision docs rather than
repeating them.

> Both Phase 3 subagents must be complete before starting Phase 4.

---

### Phase 5 — Glossary (depends on Phase 4)

Process modules level by level, one phase at a time:
1. Spawn one subagent per leaf module IN PARALLEL (all leaves simultaneously).
2. Wait for all to complete and pass the full phase completion loop.
3. Then spawn one subagent per parent module IN PARALLEL.
Within each module, phases remain sequential (Phase N+1 depends on Phase N for the same module).

Phase 5 MUST reuse the synthesis artifacts created in Phase 2.

**If the module has only one chunk (fast path):**
Phase 2 already wrote `<module-dir>/docs/GLOSSARY.md`. Do not spawn a new source-analysis
worker here. Run the normal phase gates and only spawn targeted remediation if that file fails.

**If the module has multiple chunks:**

- Step A does not exist in this phase. Reuse the `docs/tmp/chunk-5-<module-slug>-*.md` files
  created by Phase 2 synthesis. If any required chunk file is missing or invalid, rerun the
  targeted Phase 2 chunk synthesis worker for that chunk.
- Step B: one aggregation subagent → reads all chunk intermediates plus matching context packs
  and MUST union every entry from every chunk into the final output. No entry may be dropped or
  compressed. Writes `<module-dir>/docs/GLOSSARY.md`.
- Chunk files at `docs/tmp/chunk-5-<module-slug>-*.md` and context packs are kept after
  aggregation — they serve as the artifact record for verify mode.

For **parent modules**: start from the union of child glossaries, add or override terms that
differ at this level, and remove duplicates.

> Phase 4 must be complete before starting Phase 5.

---

## Cross-reference validation (aggregation subagents)

Every aggregation subagent must perform cross-reference validation before writing its final output:

1. Extract all component/service/entity names defined across all chunk intermediates.
2. Flag any name that appears in multiple chunks with different spellings or casing.
3. Flag any API/interface referenced in one chunk that is not defined in any chunk's output.
4. Append a `<!-- VALIDATION NOTES -->` section at the end of the output doc listing any flagged issues. Remove this section entirely if there are no flagged issues.

---

## Item-type gates

The canonical gate tables and preview-semantic policy live in
`skills/repo-onboard/docs/orchestration-runtime.md`.

---

**Post-Phase 5 cleanup — strip internal sections from ARCHITECTURE.md:**
After Phase 5 completes (before Phase 5b), spawn one cleanup subagent per module to remove the
`## Next-doc handoff notes (INTERNAL — removed after Phase 5)` section and all its contents from
`ARCHITECTURE.md`. The cleanup-check gate uses the canonical item slug
`phase5-architecture-cleanup`. It fails if the string
`Next-doc handoff notes` still appears anywhere in that file family.

---
---

### Phase 5b — Progressive Discovery Packaging (depends on Phase 5)

Run one packaging subagent per module (all modules in parallel). This phase converts oversized
published `PATTERNS` and `DATAFLOW` outputs into smaller document families for progressive
discovery before semantic validation.

The orchestrator MUST read `docs/progressive-discovery-packaging.md` before spawning any worker
for this phase.

Each packaging subagent receives:
- `<module-dir>/docs/PATTERNS.md` plus all existing `<module-dir>/docs/PATTERNS-*.md`
- `<module-dir>/docs/DATAFLOW.md` plus all existing `<module-dir>/docs/DATAFLOW-*.md`
- `<module-dir>/docs/ARCHITECTURE.md`
- `<module-dir>/AGENTS.md`

The packaging worker MUST:
1. Read the full existing family for both artifacts before deciding whether to split, merge, or
   rebalance files.
2. Leave a doc unsplit when it already fits the size budget and no existing split family needs
   rebalancing.
3. Split docs larger than 400 lines into a hub plus area-specific siblings targeting 100-400
   lines each.
4. Group sibling docs by information that would be discovered together while editing the same
   area of the codebase: bounded context, integration surface, entry-point family, persistence
   area, testing area, or a similarly edit-cohesive slice.
5. Use stable sibling names such as `PATTERNS-<area>.md` and `DATAFLOW-<area>.md` with
   lowercase kebab-case slugs derived from real module/feature terminology.
6. Rewrite the hub file so it points readers to the right child doc first. The hub is the
   landing page; the siblings hold the detailed entries and flows.
7. Delete or rewrite stale sibling docs so the on-disk family matches the hub index exactly.

**Prompt MUST include (copy all of this inline into the subagent prompt — do not reference the guide as a substitute):**
- The exact list of existing `PATTERNS` family files and `DATAFLOW` family files
- The repo-root-relative hub paths:
  - `<module-dir>/docs/PATTERNS.md`
  - `<module-dir>/docs/DATAFLOW.md`
- The allowed sibling naming forms:
  - `<module-dir>/docs/PATTERNS-<area>.md`
  - `<module-dir>/docs/DATAFLOW-<area>.md`
- The exact output contract copied from `docs/progressive-discovery-packaging.md` under
  `## Output format`
- "Keep all evidence-bearing content. Do not silently drop any pattern entry, flow, evidence
   path, canonical reference, or error-path note while repackaging."
- "Split by edit-cohesive area, not by arbitrary heading count or alphabetic bucketing."
- "Aim for 100-400 lines per published content doc. A hub file may be shorter. Do not create
   tiny split docs just to satisfy symmetry."
- Acceptance gate: "Before reporting success, check that:
  (1) `PATTERNS.md` begins with `# Patterns`
  (2) If any `PATTERNS-*.md` siblings exist, `PATTERNS.md` contains `## Document map` with
      repo-root-relative links to each sibling and every linked file exists
  (3) `DATAFLOW.md` begins with `# Data flows`
  (4) If any `DATAFLOW-*.md` siblings exist, `DATAFLOW.md` contains a `## Flow index` table
      with repo-root-relative links to each sibling and every linked file exists
  (5) No published `PATTERNS` / `DATAFLOW` content file exceeds 400 lines after repackaging
      unless the hub contains a brief explicit note explaining why a tighter cohesive split
      would be misleading
  (6) No stale split file remains on disk without a matching hub reference"

> Phase 5 and the post-Phase 5 ARCHITECTURE.md cleanup must be complete before starting Phase 5b.

---

### Phase 6 — Semantic Validation and Remediation (depends on Phase 5b)

Structural markers being present does not mean the content is correct. This phase catches
the most common failure mode: subagents that fill in format markers with generic, template,
or invented content instead of content actually extracted from the module's source files.

**Run one validation subagent per module (all modules in parallel).** Phase 6 validates the
published doc family as one bundle. Each validation subagent receives the module's output files,
the relevant context pack(s), and a risk-tier-sized fallback sample of source files. It writes
its findings to
`/tmp/validate-<module-slug>.md`.

**Prompt for each validation subagent (include all of the following inline):**

Before building the prompt, the orchestrator MUST:
1. Read each output file family:
   - `PATTERNS.md` plus any `PATTERNS-*.md`
   - `DATAFLOW.md` plus any `DATAFLOW-*.md`
   - `ARCHITECTURE.md`
   - all ADRs
   Then extract every file path cited in `Evidence:` fields, `### Entry point` lines, hub index
   file columns that point at split siblings, and `## Evidence` sections.
2. Gather the relevant context pack(s):
   - single-chunk module: `docs/tmp/context-<module-slug>.md`
   - multi-chunk module: all `docs/tmp/context-<module-slug>-*.md`
3. Size the fallback source read set by `VALIDATION_TIER`:
   - `low`: every cited evidence path plus 3-7 representative source files
   - `medium`: every cited evidence path plus 8-12 representative source files
   - `high`: every cited evidence path plus 12-20 representative source files
   Every file cited in any Evidence field MUST be in the fallback set. The validator should use
   this source set only when the context pack or child docs do not already contain enough
   evidence to prove or disprove a claim.
4. Prepend the validation prompt with the module's `VALIDATION_TIER` and this directive:
   "Validate the published doc family as one bundle. Reuse the context pack's
   Validation-ready evidence manifest and child onboarding docs before raw source."

Then read `docs/phase6-validation.md` and copy its validation prompt template inline into the
subagent prompt, substituting:
- `<module-dir>` — the module path
- `<context-pack-list>` — the context pack path or paths from step 2 above
- `<source-files-list>` — the fallback read set from step 3 above

**After all validation subagents complete**, the orchestrator reads the written
`/tmp/validate-<module-slug>.md` reports only to route follow-up work. It extracts the
`(module, output-file, specific-issue)` tuples where Status = FAIL and builds the remediation plan.
Do not perform an additional inline quality review at this stage; the validation reports are the
source of truth for what failed.

If ISSUES = 0 for all modules, skip to Verification.

**Remediation: one targeted subagent per failing file per module.**

For each file with FAIL entries, spawn ONE remediation subagent. Its prompt MUST include:

```
You are a remediation agent. Your job is to fix specific quality failures in one output
file by using the context pack first and re-reading source only when required.

Module path: <module-dir>
Output file to fix: <path to PATTERNS.md | PATTERNS-*.md | DATAFLOW.md | DATAFLOW-*.md | ARCHITECTURE.md | ADR file>
Context pack(s) to read first: <matching docs/tmp/context-... path(s)>
Source files to read only if needed: <the same representative source files used in validation,
                                      PLUS any specific files cited in failing Evidence fields>

SPECIFIC ISSUES TO FIX (from validation report):
<paste each FAIL row from /tmp/validate-<module-slug>.md that applies to this file>

For each issue listed above:
1. Use the context pack to find the real content that should replace the generic content.
2. Re-read raw source only if the context pack does not contain the needed evidence.
3. Edit the output file to replace ONLY the failing entries — do not rewrite sections
   that passed validation.
4. After editing, re-run the same check that failed to confirm the fix.

RULES:
- Do NOT invent content. Every replacement must be extracted from the context pack or source files you read.
- Do NOT change sections not listed in the issues above.
- If you cannot find real content for a failing entry after thorough search, mark the entry
  with `[UNVERIFIED — manual review required]` rather than leaving generic content.
- When fixing PATTERNS code examples: paste an actual code snippet from source (grep for
  the pattern first to locate a real example).
- When fixing split PATTERNS / DATAFLOW families: keep the hub index consistent with the files
  that remain on disk. If you change the scope of a child file, update the hub entry too.
- When fixing DATAFLOW Entry points: grep the source for the actual entry class and method.
- When fixing ARCHITECTURE Evidence: run `ls` to verify each path exists before writing it.
- When fixing ADR Y-statements: the statement must name a real framework, config key,
  class, or architectural concept from this module.
- All file paths written back into the output MUST be repo-root-relative.
```

After each remediation subagent completes, delete its `/tmp/validate-<module-slug>.md` file.
If remediation introduced new content, re-run the validation subagent for that module once
to confirm the fixes hold. A module is ready for Verification only when the re-run reports
`ISSUES: 0`.

> Phase 5b must be complete before starting Phase 6.

---

## Phase failure handling

Failure handling and verification rules live in
`skills/repo-onboard/docs/orchestration-runtime.md`.

---

### Cleanup

Delete temp chunk plans, `docs/tmp/gates/*.md`, and `/tmp/validate-<module-slug>.md` files after
they are no longer needed.

During cleanup, also remove stale legacy gate aliases that do not match the canonical item slug
rule. Do not preserve both a canonical report and an older alias for the same chain item.

Keep `docs/tmp/context-<module-slug>*.md` and `docs/tmp/chunk-*-<module-slug>-*.md` while:
- a run is still in progress
- any `[?]` items remain
- resumability state is being preserved for verify mode

If the run completes cleanly and the user did not ask to preserve resumability, delete those
context packs and chunk intermediates together with the progress file.

Progress file retention rule:
- If any `[?]` items remain, keep `docs/.repo-onboard-progress.md` so a later run can resume.
- If the run completes cleanly and the user did not explicitly ask to preserve resumability
  state, delete `docs/.repo-onboard-progress.md`.
- If the user explicitly asks to keep resumability state after a clean run, keep the file, but
  future runs MUST still pass through Step 0 topology checking before using `VERIFY MODE`.

---

## Git strategy (optional but recommended)

After verification passes, consider staging and committing the generated docs:

```bash
git add AGENTS.md CLAUDE.md docs/ARCHITECTURE.md docs/PATTERNS*.md docs/DATAFLOW*.md \
        docs/DECISIONS.md docs/GLOSSARY.md docs/adr/
git commit -m "docs: add AI context documents (repo-onboard)"
```

This is a suggestion, not a requirement. Ask the user if they want to commit before running
`git commit`. Leave files untracked if the user prefers to review them first.
