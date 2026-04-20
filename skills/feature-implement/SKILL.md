---
name: feature-implement
description: >
  Takes feature-create outputs (PROPOSAL.md, TECHNICAL_DESIGN.md, RESEARCH.md) and produces
  three execution-ready documents: (1) EPICS.md — a hierarchical Epic → Feature → Task
  breakdown with T-shirt size estimates; (2) IMPL_PLANS.md — detailed per-task implementation
  plans with embedded code research and gap analysis; (3) FOCUS_CHAIN.md — a dependency-aware
  focus chain supporting parallel epic tracks. Use when the user wants to implement a designed
  feature, break a feature design into tasks, create an implementation plan, go from proposal
  to code, or work through a feature in phases. Triggers on "implement the feature", "create
  tasks for", "break down the implementation", "make a plan to code", or any request to act
  on feature-create outputs.
---

# feature-implement

Takes feature-create design artifacts through three sequential implementation-planning stages:
**Stage 1 — Epic Breakdown** → **Stage 2 — Implementation Planning** → **Stage 3 — Focus Chain**

Each stage produces persistent Markdown artifacts in `docs/features/<slug>/impl/`. Run one
stage, review output, then run the next. Re-running any stage enhances existing output
(seed mode) — content is never lost.

---

## Orchestrator Rules

The agent running this skill is the **orchestrator**. The orchestrator MUST:

- Load stage sub-guide docs (`docs/epic-breakdown.md`, `docs/impl-planning.md`,
  `docs/chain-generation.md`) **on demand only** — load the active stage's guide, not all
  guides at startup
- **Never read target-repo source files directly** — always delegate to subagents
- Only read: the focus chain file, subagent output summaries, and the active stage guide doc
- **Validate required inputs exist** before spawning any subagent — verify that
  `docs/features/<slug>/PROPOSAL.md` and `docs/features/<slug>/TECHNICAL_DESIGN.md` are
  present; if either is missing, halt immediately and tell the user which file is missing and
  that `feature-create` must be run first
- Pass `OUTPUT FILE STATUS: exists (seed mode) — read it fully before writing` or
  `OUTPUT FILE STATUS: does not exist — create fresh` in **every subagent prompt**
- **Report progress to the user** at each stage transition: announce when a stage starts,
  when parallel subagents are launched (e.g., "Spawning 3 parallel epic subagents…"), and
  when validation passes or fails
- Unless the user explicitly provides a different commit strategy, carry a **default commit
  strategy** into the generated planning artifacts and especially into `FOCUS_CHAIN.md`:
  1. add a commit checkpoint when roughly 700-900 LOC of related changes are expected to
     have accumulated, preferably at the nearest cohesive boundary
  2. add a commit checkpoint when a self-contained feature block completes and that block is
     larger than ~350 LOC
  3. add a commit checkpoint at the end of every epic; if a feature-level or LOC-based
     checkpoint already lands on the final task of the epic, that single checkpoint counts
  Prefer fewer, larger coherent commits over aggressive feature-by-feature splitting, and do
  not force arbitrary mid-change splits just to satisfy the thresholds mechanically.
- After each subagent writes an output file: perform **inline format validation** by reading
  the output file and checking the required markers listed in the stage guide's
  **Validation Markers** section (use the summary table below as a quick reference, but the
  guide doc checklists are authoritative). Do this directly — do not spawn a validator subagent.
  Mark the chain item `[x]` only after all markers are confirmed present.
- Before closing any stage, perform a **final requirement coverage review** against the
  implementation input set (`PROPOSAL.md`, `TECHNICAL_DESIGN.md`, `RESEARCH.md`, `EPICS.md`,
  and any seed planning docs already present): verify the generated document still contains
  all information needed to execute the work, and that the information remains specific,
  accurate, and complete. If gaps or drift are found, revisit the responsible subtask(s)
  before declaring the stage complete.
- **Failure handling:** retry a failed subagent once; if it fails again mark `[!]` and
  continue unless downstream items are blocked (then mark `[?]` and halt)
- **Cleanup:** on successful stage completion, delete the focus chain file and all
  `/tmp/fc-impl-<slug>-epic-NN.md` temp files; leave in place if any `[?]` items remain

### Single-level subagent rule (CRITICAL)

Subagents spawned by the orchestrator MUST NOT spawn additional subagents. All delegation
must remain one level deep so the orchestrator retains full visibility into progress,
validation failures, and retry decisions.

### Subagent prompt completeness (CRITICAL)

Every subagent prompt **must** be fully self-contained. Never tell a subagent to "follow
the guide" or "see the docs for format" as a substitute for inline instructions. The
subagent receives only what you put in the prompt — nothing else.

Every subagent prompt **must** include all of the following:
1. **Exact file paths to read** — list every file by absolute path; no open-ended exploration
2. **Exact output target file path(s)** — full absolute path; never relative
3. **`OUTPUT FILE STATUS`** — either `exists (seed mode) — read it fully before writing`
   or `does not exist — create fresh`
4. **The complete mandatory output format** — copy the required section headings and
   structure inline into the prompt; do not reference a guide doc path as a substitute
5. **A concrete acceptance gate** — the specific strings or structural checks the subagent
   **must** verify are present before reporting success; if any check fails, the subagent
   **must** fix the output before finishing
6. **Input coverage requirements** — list the epic/design requirements, constraints,
   dependencies, and seed commitments that must remain represented so task detail does not
   get thinner or lost between stages

### Seed mode

When the target stage's output file already exists, all subagents receive
`OUTPUT FILE STATUS: exists (seed mode)`. They MUST read it fully before writing. Final
output must be at least as comprehensive as the seed, enhanced with new findings. Producing
output shorter or thinner than the seed is a hard failure.

---

## Stage Detection Logic

```
IF focus chain /tmp/focus-feature-implement-<slug>.md exists:
    → Resume from first [ ] or [~] item (focus-chain resumability protocol)

ELSE:
    → Validate required inputs (HALT if either is missing — tell user to run feature-create):
        - docs/features/<slug>/PROPOSAL.md  (derive slug from user input first if given)
        - docs/features/<slug>/TECHNICAL_DESIGN.md

    → Derive <slug> from user input OR from reading PROPOSAL.md title:
        lowercase, spaces→hyphens, strip punctuation, max 40 chars

    → Detect multi-repo: scan TECHNICAL_DESIGN.md Required Changes for distinct repo paths
        (each distinct top-level path that differs is a separate repo/module)

    → Determine which stage to run (first matching rule wins):
        1. User explicitly names stage → honor that
        2. docs/features/<slug>/impl/EPICS.md missing → Stage 1
        3. EPICS.md exists, IMPL_PLANS.md (or EPIC-01-*.md) missing → Stage 2
        4. Both exist → Stage 3

    → Announce: "Running feature-implement Stage N (<name>) for '<slug>'"
    → Ensure docs/features/<slug>/impl/ directory exists (create if absent)
    → Write focus chain, then proceed
```

---

## Focus Chain File

One chain file per stage run, named:
```
/tmp/focus-feature-implement-<slug>.md
```

Status symbols: `[ ]` pending · `[~]` in progress · `[x]` complete ·
`[!]` failed (non-blocking) · `[?]` needs human input (blocking) · `[/]` skipped

Generated execution chains must follow the Focus Chain item format:

- executable task items are top-level bullets in the form
  `- [ ] N. EPIC-NN TASK-NN.M.K [SIZE | Nf | ~LOC] <Task name>`
- progress or checkpoint annotations are indented `↳ Note:` lines beneath the task that
  they describe
- commit checkpoints are annotations, not standalone task items

---

## Output Files

All artifacts live in `docs/features/<slug>/impl/`:

| Stage | File(s) | Description |
|-------|---------|-------------|
| 1 | `EPICS.md` | Hierarchical Epic → Feature → Task breakdown with size estimates |
| 2 | `IMPL_PLANS.md` or `EPIC-NN-<name>.md` | Per-task plans with research and gap analysis |
| 3 | `FOCUS_CHAIN.md` | Dependency-aware focus chain with parallel track support, protocol-compatible numbered task items, and default commit checkpoint notes |

**Splitting rule for Stage 2:** Use `IMPL_PLANS.md` (single file) when ≤4 epics and
single-repo. Use separate `EPIC-NN-<name>.md` files when >4 epics or multi-repo.

Temporary intermediates: `/tmp/fc-impl-<slug>-epic-NN.md` — deleted after aggregation.

---

## Post-Phase Format Validation

After each subagent writes an output file, the orchestrator reads the file directly and
verifies the required markers are present before marking the chain `[x]`. If any check
fails, re-run the subagent before proceeding. Do not spawn a validator subagent — this
check is done inline by the orchestrator.

After marker checks pass, run a second **coverage validation** against the stage inputs and
seed files. Confirm that every required task, dependency, acceptance criterion, cited file,
constraint, and execution detail needed for implementation is still present and accurate.
If coverage is incomplete, revisit the responsible subtask(s) and repair the gaps before
continuing.

The table below is a quick-reference summary. The **authoritative checklists** (with finer
granularity) are in each guide doc's **Validation Markers** section.

| Stage | Output file | Required markers |
|-------|-------------|-----------------|
| 1 | `EPICS.md` | `## Epic Overview` table present; Track column populated; every task has size tag (XS/S/M/L/XL); `## Epic 01:` heading exists |
| 2 | `IMPL_PLANS.md` or per-epic files | Every task from EPICS.md has all 7 required sections: `### Current State`, `### Desired State`, `### Gap Analysis`, `### Implementation Research`, `### Files to Create or Modify`, `### Acceptance Criteria`, `### Validation Steps` |
| 3 | `FOCUS_CHAIN.md` | `## FOCUS CHAIN` header; `### Track` headings; top-level numbered task items in Focus Chain format; `[✦ parallel-safe]` tags present where applicable; commit checkpoints encoded as `↳ Note:` annotations; every task from EPICS.md appears exactly once |

---

## Stage 1 — Epic Breakdown

**Load `docs/epic-breakdown.md` before proceeding.**

### Focus Chain Structure

```
- [ ] 1. Setup — confirm slug, read PROPOSAL.md + TECHNICAL_DESIGN.md headers
- [ ] 2. SUBAGENT: Epic identification — identify major parallel work units
- [ ] 3..N SUBAGENT: Feature+task decomposition — one per epic (parallel)
- [ ] N+1. SUBAGENT: Dependency + size estimation — map cross-epic deps, assign sizes
- [ ] N+2. SUBAGENT: Write EPICS.md
- [ ] N+3. Format validation
- [ ] N+4. Final coverage review against proposal/design inputs; revisit decomposition if gaps remain
```

Items 3..N are determined after step 2. Orchestrator rewrites the chain with exact epic
items after identification completes. Steps 3..N run in parallel (all marked `[~]`).

**Full instructions:** See `docs/epic-breakdown.md`

---

## Stage 2 — Implementation Planning

**Load `docs/impl-planning.md` before proceeding.**

### Focus Chain Structure

```
- [ ] 1. Setup — read EPICS.md, confirm impl/ directory
- [ ] 2..N SUBAGENT: Research + plan — one per epic (parallel)
- [ ] N+1. SUBAGENT: Aggregate into IMPL_PLANS.md (or write per-epic files if >4 epics)
- [ ] N+2. Format validation — every task has acceptance criteria and file citations
- [ ] N+3. Final coverage review against EPICS.md + design docs; revisit epic plans/aggregation if gaps remain
```

Items 2..N run in parallel (all marked `[~]` simultaneously).

**Full instructions:** See `docs/impl-planning.md`

---

## Stage 3 — Focus Chain Generation

**Load `docs/chain-generation.md` before proceeding.**

### Focus Chain Structure

```
- [ ] 1. Setup — read EPICS.md + IMPL_PLANS.md (or per-epic files)
- [ ] 2. SUBAGENT: Generate FOCUS_CHAIN.md
- [ ] 3. Format validation — all tasks present, deps valid, parallel tracks marked
- [ ] 4. Final coverage review against EPICS.md + implementation plans; revisit chain generation if execution detail is missing
```

**Full instructions:** See `docs/chain-generation.md`
