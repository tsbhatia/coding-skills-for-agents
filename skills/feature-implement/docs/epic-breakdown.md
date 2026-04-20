# Stage 1: Epic Breakdown — Guide

## Goal and Philosophy

An epic is a major, independently-workable unit of the feature. Good epics map to:
- **Distinct repo or module boundaries** — if the work touches two repos, those are always
  separate epics (mandatory split)
- **Major subsystem boundaries** — e.g., data layer vs API vs UI
- **Independent deployability** — work that could ship or be tested without the other epics

Size estimates exist so engineers and agents can plan workloads and split tasks sensibly.
Use T-shirt sizes as approximations, not commitments.

---

## T-Shirt Sizing Rubric

| Size | Files | LOC | Description |
|------|-------|-----|-------------|
| XS | 1 | <50 | Trivial change following an obvious pattern |
| S | 1–3 | 50–150 | Minor new functionality using existing patterns |
| M | 3–7 | 150–400 | Moderate new functionality with new tests |
| L | 7–15 | 400–1000 | Significant subsystem or integration |
| XL | 15+ | 1000+ | Cross-cutting concern or architectural change |

Assign size to each task individually. Roll up to feature and epic totals by summing tasks.

---

## Subagent Prompt Specs

### Step 2: Epic Identification Subagent

The orchestrator must construct a prompt that includes all of the following:

**Files to provide (paste full content inline):**
- Full content of `docs/features/<slug>/PROPOSAL.md`
- Full content of `docs/features/<slug>/TECHNICAL_DESIGN.md`
- Full content of `docs/features/<slug>/RESEARCH.md` (if it exists)

**Task instructions (paste inline):**
> Analyze the provided design documents and identify 2–6 implementation epics.
>
> Use these rules to identify epic boundaries:
> 1. Distinct repo or module boundary → MANDATORY separate epic (e.g., if Required Changes
>    lists `../api-service/` and `../frontend/`, those are always separate epics)
> 2. Major subsystem boundary (e.g., auth layer vs. storage layer vs. API layer)
> 3. Independent deployable or testable unit
>
> For each epic, output:
> - Epic number (01, 02, …)
> - Name (3–5 words, noun phrase)
> - One-sentence scope statement
> - Repo or module path it lives in
> - Preliminary dependency on other epics (or "None")
>
> Do NOT write to disk. Return the structured list as your response.

**Output:** Returned to orchestrator only (not written to disk).

**Acceptance gate (orchestrator verifies inline before proceeding to step 3):**
- Every epic has a distinct, named scope — no epic is "everything else" or a catch-all
- If TECHNICAL_DESIGN.md lists changes in >1 repo, there is ≥1 epic per distinct repo
- Epic count is 2–6 (not 1, not 7+)
- If any check fails: re-prompt the same subagent with the specific failure noted; do not
  proceed to step 3 until the output is valid

---

### Steps 3..N: Feature+Task Decomposition Subagents (one per epic, parallel)

The orchestrator runs one subagent per epic simultaneously. Each prompt must include:

**Content to provide inline:**
- Epic name, number, scope, repo path (from step 2 results)
- The relevant sections from TECHNICAL_DESIGN.md for this epic's area (paste verbatim —
  do not say "see the design doc")
- The T-shirt sizing rubric (paste the table above verbatim)

**Task instructions (paste inline):**
> Break Epic NN (<name>) into 2–5 features. Break each feature into 2–6 tasks.
>
> For each feature:
> - Feature number (NN.M), name, size, file count estimate, LOC estimate
> - List of tasks belonging to this feature
>
> For each task:
> - Task number (NN.M.K), name, size tag, file count, LOC estimate
> - Complexity rationale: one sentence citing a specific pattern or file (e.g.,
>   "Follows existing provider pattern at `path/to/BaseProvider.ext`")
> - Preliminary intra-epic dependency (or "None")
> - One-sentence description of what the task accomplishes
>
> Use the T-shirt sizing rubric provided. Size each task independently.
> Do NOT write to disk. Return the structured list as your response.

**Output:** Returned to orchestrator only (not written to disk).

**Acceptance gate (orchestrator verifies inline for each subagent's return before aggregating):**
- Every feature has 2–6 tasks (not 1, not 7+)
- Every task has a size tag from the rubric (XS/S/M/L/XL) and a one-sentence rationale
- No task is sized XL unless the rationale explicitly justifies it (citing files and scope)
- Every task has a description and a dependency declaration
- If any check fails: re-prompt that subagent with the specific failure; do not aggregate
  until all parallel subagents pass their gate

---

### Step N+1: Dependency + Size Estimation Subagent

The orchestrator aggregates all epic+feature+task data from the parallel subagents, then
spawns one subagent to map cross-epic dependencies and compute rollup sizes.

**Content to provide inline:**
- All structured epic/feature/task data from steps 2 and 3..N (paste verbatim)

**Task instructions (paste inline):**
> Review all epics, features, and tasks. For each:
> 1. Map cross-epic dependencies: which epics must complete before others can start?
>    (Within-epic deps are already noted; focus on inter-epic blocking relationships)
> 2. Assign parallel tracks: group epics that can run simultaneously into tracks
>    (Track A, Track B, …). Sequential dependencies start a new track.
> 3. Compute rollup sizes: for each feature, sum its task sizes. For each epic, sum features.
>    Use the dominant size tier: if tasks are S+S+M, feature is M.
> 4. Count total tasks per epic.
>
> Return the updated data as your response. Do NOT write to disk.

**Output:** Returned to orchestrator only (not written to disk).

**Acceptance gate (orchestrator verifies inline before proceeding to write EPICS.md):**
- Track assignments are provided for every epic
- Cross-epic dependencies are explicit task or epic IDs — not vague phrases like
  "depends on other work being done"
- Every epic has a total-size rollup and task count
- If any check fails: re-prompt the subagent with the specific gap; do not proceed
  until corrected

---

### Step N+2: Write EPICS.md Subagent

**Content to provide inline:**
- All aggregated epic/feature/task/dependency/size data from all prior subagents (verbatim)
- OUTPUT FILE STATUS (seed or fresh)
- Absolute output path: `<repo>/docs/features/<slug>/impl/EPICS.md`
- The complete EPICS.md format (paste the template below verbatim)

**Acceptance gate before finishing:**
- `## Epic Overview` table is present with Track column populated
- Every epic has a `## Epic NN:` section
- Every task has a size tag in format `[S | N files | ~NNN LOC]`
- Every task's Depends On field is populated (even if "None")
- If multi-repo, every repo appears in at least one epic's Repo/module field
- Every requirement/change area from the input design docs is represented by at least one
  epic/feature/task, or explicitly called out as a deferred or unresolved gap

---

## EPICS.md Output Format (Full Template)

```markdown
# Implementation Epics: <Feature Name>
*feature-implement | <date> | <slug>*

## Epic Overview
| # | Epic | Track | Repo/Module | Depends On | Total Size | Tasks |
|---|------|-------|-------------|-----------|-----------|-------|
| 01 | <Name> | A | <path> | — | L | 6 |
| 02 | <Name> | B | <path> | — | M | 4 |
| 03 | <Name> | C | <path> | Epic 01, 02 | S | 3 |

*Track A and B can start in parallel. Track C requires both to complete first.*

---

## Epic 01: <Name>
**Track:** A
**Repo/module:** <path>
**Depends on:** None (can start immediately)
**Summary:** <one sentence>
**Total size:** L | ~12 files | ~600 LOC

### Feature 01.1: <Name>
**Size:** M | 4 files | ~200 LOC
**Depends on:** None

#### Task 01.1.1: <Name>
**Size:** S | 2 files | ~80 LOC
**Complexity rationale:** Follows existing provider pattern at `path/to/BaseProvider.ext`
**Depends on:** None
**Description:** <what this task accomplishes, one sentence>

#### Task 01.1.2: <Name>
**Size:** M | 3 files | ~120 LOC
**Complexity rationale:** <rationale citing a file or pattern>
**Depends on:** Task 01.1.1
**Description:** <what this task accomplishes>

### Feature 01.2: <Name>
**Size:** S | 2 files | ~100 LOC
**Depends on:** Feature 01.1

#### Task 01.2.1: <Name>
...

---

## Epic 02: <Name>
...
```

---

## Validation Markers

After EPICS.md is written, the orchestrator verifies:

- [ ] `## Epic Overview` table present with columns: #, Epic, Track, Repo/Module, Depends On, Total Size, Tasks
- [ ] At least one `### Track` assignment sentence below the table
- [ ] Every epic has `## Epic NN:` heading with Track, Repo/module, Depends on, Summary, Total size fields
- [ ] Every feature has `### Feature NN.M:` heading with Size and Depends on fields
- [ ] Every task has `#### Task NN.M.K:` heading with Size, Complexity rationale, Depends on, Description
- [ ] Size format matches: `[XS|S|M|L|XL] | N files | ~NNN LOC`
- [ ] No task is un-numbered or missing a dependency declaration
- [ ] Final coverage review confirms EPICS.md preserves all implementation areas,
  dependencies, and user-facing requirements from proposal/design inputs without omission
