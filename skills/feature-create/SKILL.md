---
name: feature-create
description: >
  Takes a feature idea through three sequential design stages — brainstorm, research,
  and proposal — producing persistent design artifacts in docs/features/<slug>/.
  Run once per stage; review output between stages. Use when the user wants to design a
  feature, go from idea to technical proposal, write a PRD or technical spec, plan a
  new capability, or think through how a feature would fit into a codebase.
  Each stage builds on the previous; outputs are always iterative — re-running a stage
  enhances existing output with new user input.
---

# feature-create

Guides a feature from idea through three sequential design stages:
**Stage 1 — Brainstorm** → **Stage 2 — Research** → **Stage 3 — Proposal**

Each stage produces persistent Markdown artifacts in `docs/features/<slug>/`. Run one
stage, review output, then run the next. Re-running any stage enhances existing output
(seed mode) — content is never lost.

---

## Orchestrator Rules

The agent running this skill is the **orchestrator**. The orchestrator MUST:

- Load stage sub-guide docs (`docs/brainstorm.md`, `docs/research.md`, `docs/proposal.md`)
  **on demand only** — load the active stage's guide, not all guides at startup
- **Never read target-repo source files directly** — always delegate to subagents
- Only read: the focus chain file, subagent output summaries, and the active stage guide doc
- Load `docs/ui-design.md` **only** when `UI_DETECTED: yes` AND stage 3 UI sub-step is active
- Pass `OUTPUT FILE STATUS: exists (seed mode) — read it fully before writing` or
  `OUTPUT FILE STATUS: does not exist — create fresh` in **every subagent prompt**
- After each subagent writes an output file: perform **format validation** (see table below)
  before marking the chain item `[x]`
- Before closing any stage, perform a **final requirement coverage review** against the
  original user input plus carried-forward seed content: verify the output is specific,
  accurate, and complete enough to fulfill the documented requirement; if anything is
  missing, vague, contradictory, or dropped, revisit the relevant subtask(s) to repair the
  identified gaps before declaring success
- **Failure handling:** retry a failed subagent once; if it fails again mark `[!]` and
  continue unless downstream items are blocked (then mark `[?]` and halt)
- **Cleanup:** delete focus chain on success; leave in place if any `[?]` items remain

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
6. **Input coverage requirements** — the prompt must name the user-requested requirements,
   constraints, and any seed-file commitments that the subagent must preserve and explicitly
   cover so no requirement is silently dropped

The orchestrator **must** construct each prompt in full before spawning the subagent.
Never spawn with a vague mandate like "complete the research phase" or "follow the skill".
Each subagent performs exactly one task and returns its result to the orchestrator.

---

## Subagent Quality Contract

Every subagent spawned by this skill MUST follow these rules without exception:

1. **Never summarize** — write every finding in full. Abbreviated bullet summaries are
   not acceptable output.
2. **Cite evidence for every claim** — file path, function/class name, or config key
   required. Uncited claims must be marked `[unverified]`.
3. **Existing output files are seeds** — read the file fully before writing a single
   line. Final output must be at least as comprehensive as the seed, enhanced with new
   findings and user input. Producing output shorter or thinner than the seed is a
   hard failure.
4. **Honor the output format exactly** — every required section must be present and
   populated. Omitting a required section is a hard failure.
5. **Intermediates are partial finals** — `/tmp/` intermediate files must use the same
   section format as the target doc, covering their assigned scope.
6. **Stay within stage scope** — brainstorm ≠ research ≠ proposal. Do not do another
   stage's work.
7. **Explore-freely phase always runs** — agent decides depth, may return
   `NO_NEW_FINDINGS` only if genuinely nothing new was found.

**Citation standard:** prefer `` `path/to/file.ext:line` `` when line-level evidence is
available; otherwise use `` `path/to/file.ext` ``.

---

## Stage Detection Logic

```
IF focus chain /tmp/focus-feature-create-<slug>.md exists:
    → Resume from first [ ] or [~] item (focus-chain resumability protocol)

ELSE:
    → Derive <slug> from user's feature description:
        lowercase, spaces→hyphens, strip punctuation, max 40 chars
        Example: "Add dark mode to dashboard" → "add-dark-mode-to-dashboard"

    → Determine UI_DETECTED flag:
        Scan user input for: UI / frontend / screen / component / page / form /
        dashboard / modal / UX / design-system / layout / view / widget / button
        If any keyword found → UI_DETECTED: yes
        Also scan BRAINSTORM.md if it exists (stage 2+)

    → Determine which stage to run (first matching rule wins):
        1. User explicitly names stage ("redo brainstorm", "run research", etc.) → honor that
        2. docs/features/<slug>/BRAINSTORM.md missing → Stage 1
        3. BRAINSTORM.md exists, RESEARCH.md missing → Stage 2
        4. BRAINSTORM.md + RESEARCH.md both exist → Stage 3

    → Announce: "Running feature-create Stage N (<name>) for '<slug>'"
    → Ensure docs/features/<slug>/ directory exists (create if absent)
    → Write focus chain, then proceed
```

**Iterative (seed) mode:** When the target stage's output file already exists, all
subagents receive `OUTPUT FILE STATUS: exists (seed mode)`. They MUST read it fully
before writing. This is how re-running a stage works — existing files are always seeds,
never overwritten with thinner content.

**Multi-repo:** User provides repo paths in their feature description (e.g., "feature
touches `../api-service` and `../frontend`"). The area decomposition subagent (stage 2
step 2 or stage 3 step 4) extracts and validates these paths. Each repo becomes a
mandatory separate research/implementation area.

---

## Focus Chain File

One chain file per stage run, named:
```
/tmp/focus-feature-create-<slug>.md
```

Format (see `skills/focus-chain/SKILL.md` for full protocol):
```
## FOCUS CHAIN
*feature-create Stage N (<name>) — <slug> — started <date>*

- [ ] 1. ...
- [ ] 2. ...
```

Status symbols: `[ ]` pending · `[~]` in progress · `[x]` complete ·
`[!]` failed (non-blocking) · `[?]` needs human input (blocking) · `[/]` skipped

---

## Output Files

All output artifacts live in the target repo at `docs/features/<slug>/`:

| Stage | File | Description |
|-------|------|-------------|
| 1 | `BRAINSTORM.md` | Hypotheses, scope boundary, open questions, architectural fit |
| 2 | `RESEARCH.md` | Deep findings per area, validated assumptions, required changes |
| 3 | `PROPOSAL.md` | User stories, functionality, high-level architecture |
| 3 | `TECHNICAL_DESIGN.md` | Implementation design, data flows, risk registry |
| 3 (conditional) | `UI_DESIGN.md` | Screen flows, component hierarchy (only if UI_DETECTED) |

Temporary intermediates live in `/tmp/` and are deleted by the orchestrator after use.

---

## Post-Phase Format Validation

After each subagent writes an output file, verify presence of required markers before
marking the chain `[x]`. If a check fails, re-run the subagent before proceeding.

After marker checks pass, run a second **coverage validation**: compare the stage output to
the user's stated requirements, clarifications, and carried-forward seed content. Confirm
that all required details are still present, specific, and accurate for the stage's goal.
If coverage is incomplete, revisit the responsible subtask(s) and repair the gaps before
continuing.

| Stage | Output file | Required markers |
|-------|-------------|-----------------|
| 1 | `BRAINSTORM.md` | `## Feature Concept`; `## Hypotheses` with numbered list; `## Scope Boundary` containing "In scope" and "Out of scope"; `## Open Questions` |
| 2 | `RESEARCH.md` | `## Issues and Clarifications Needed` is first content section; ≥1 `### Area:` heading; each area has `#### Findings` with ≥1 file path citation; `## Cross-Area Dependencies` table present |
| 3 | `PROPOSAL.md` | `## User Stories` with ≥2 numbered entries; `## Architecture Overview`; `## Out of Scope` |
| 3 | `TECHNICAL_DESIGN.md` | `## Required Changes by Area` with ≥1 `### Area:` sub-section; each area has ≥1 file path citation; `## Risk Registry` table present |

### Cross-artifact coherence validation (Stage 3)

Before marking Stage 3 complete, the orchestrator verifies:
- Every `PROPOSAL.md` user story is addressed by ≥1 technical design area
- `UI_DESIGN.md` (if present) maps each screen to a user story and supporting data flow
- Unmapped items are explicitly tagged `[unverified]` and surfaced to the user

### Cleanup behavior for temporary files

- On full success (no `[?]` items): delete focus chain and all stage temp files (`/tmp/fc-*`)
- On blocked runs (`[?]` present): keep focus chain for resumability, but remove completed
  temp intermediates not required for the blocked step

---

## Stage 1 — Brainstorm

**Load `docs/brainstorm.md` before proceeding.**

### Focus Chain Structure

```
- [ ] 1. Setup — derive slug, create docs/features/<slug>/, detect UI flag
- [~] 2. SUBAGENT: Input ingestion — read all user inputs and BRAINSTORM.md seed   } concurrent
- [~] 3. SUBAGENT: Context scan — read AGENTS.md, ARCHITECTURE.md, ≤3 related files } concurrent
- [ ] 4. [?] Clarifying questions — if ambiguity found (max 3 Qs, one at a time)
- [ ] 5. SUBAGENT: Explore freely — open-ended discovery within brainstorm scope
- [ ] 6. SUBAGENT: Write BRAINSTORM.md
- [ ] 7. Format validation
- [ ] 8. Final coverage review against input + seed; revisit brainstorm steps if gaps remain
```

Items 2 and 3 run concurrently (both marked `[~]`, orchestrator waits for both before
step 4). Item 4 is conditional — skip if feature is unambiguous.

**Full instructions:** See `docs/brainstorm.md`

---

## Stage 2 — Research

**Load `docs/research.md` before proceeding.**

### Focus Chain Structure

```
- [ ] 1. Setup — confirm slug, read BRAINSTORM.md summary
- [ ] 2. SUBAGENT: Area decomposition — identify independent research areas
- [ ] 3. [?] Area confirmation — present decomposition to user (optional; skip if unambiguous)
- [ ] 4..N SUBAGENT: Research area <X> — (parallel, one per area)
- [ ] N+1. SUBAGENT: Explore freely per area — within area scope (inline per area agent)
- [ ] N+2. SUBAGENT: Cross-reference aggregation — combine all findings into RESEARCH.md
- [ ] N+3. Format validation
- [ ] N+4. Final coverage review against brainstorm input + research findings; revisit area/aggregation tasks if gaps remain
```

Items 4..N are determined after step 2. Orchestrator rewrites the chain with exact area
items after decomposition completes.

**Full instructions:** See `docs/research.md`

---

## Stage 3 — Proposal

**Load `docs/proposal.md` before proceeding.**

### Focus Chain Structure

```
- [ ] 1. Setup — confirm slug, read BRAINSTORM.md + RESEARCH.md summaries
- [ ] 2. SUBAGENT: Full-picture synthesis → /tmp/fc-synth-<slug>.md
- [ ] 3. SUBAGENT: Product document → PROPOSAL.md
- [ ] 4. SUBAGENT: Area decomposition → identify implementation areas
- [ ] 5..N SUBAGENT: Technical design — area <X> (parallel)
- [ ] N+1. SUBAGENT: Merge technical designs → TECHNICAL_DESIGN.md
- [ ] N+2. SUBAGENT: Validation — check product+technical coherence
- [ ] N+3. [conditional] SUBAGENT: Deficiency fix (if validation found issues)
- [ ] N+4. [conditional] SUBAGENT: Re-validate (if N+3 ran)
- [ ] N+5. [conditional] SUBAGENT: UI design → UI_DESIGN.md (if UI_DETECTED)
- [ ] N+6. Format validation — all output files
- [ ] N+7. Final coverage review — verify proposal/design/UI outputs fully cover the feature requirements; revisit deficient subtask(s) if gaps remain
- [ ] N+8. Cleanup — delete /tmp/fc-synth-<slug>.md and focus chain
```

**Full instructions:** See `docs/proposal.md`
