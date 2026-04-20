# Sub-guide: Stage 2 — Research

## Goal

Produce `docs/features/<slug>/RESEARCH.md` — a deep, evidence-grounded investigation of
every area the feature touches, validating brainstorm hypotheses and mapping required
changes.

This file should optimize for:
- **Evidence over assertion** — every finding tied to a specific file, class, or config key
- **Change mapping** — concrete "what changes where" for each area
- **Risk surface** — honest about unknowns and blockers
- **Proposal readiness** — structured so stage 3 can write the technical design without
  re-reading source files

Research is NOT proposal. Do not write implementation plans. Do not prescribe solutions.
Do not write user stories. That is stage 3's job.

---

## Existing-file behaviour — MANDATORY (seed mode)

If `docs/features/<slug>/RESEARCH.md` already exists:

1. **Read it in full** before doing any analysis.
2. Note what was previously explored — do not re-cover the same ground unless re-validation
   is needed.
3. Identify gaps or stale entries to update.
4. The final output must include all prior content, merged with new findings.
5. A shorter output than the seed is a hard failure.

---

## Step 1 — Setup

Orchestrator confirms slug, reads BRAINSTORM.md summary (not the full file — delegate to
the area decomposition subagent to read it in full).

---

## Step 2 — Area Decomposition Subagent

The orchestrator **must** spawn a single subagent to identify research areas. This subagent
**must not** spawn further subagents. It performs only this one task and returns its output
to the orchestrator.

**Orchestrator must include in the prompt:**
- Absolute path to `docs/features/<slug>/BRAINSTORM.md` — **must** be read in full
- If RESEARCH.md seed exists: its absolute path — read for strategic direction only
  (what was previously explored and what areas were defined; not to copy content)
- The slug and feature description
- Area identification criteria (include verbatim):
  - Mandatory: one area per affected repo in multi-repo features
  - One area per disjoint module with no shared state
  - One area per feature aspect (auth layer, data layer, API surface, etc.)
  - Single area is fine for narrow features (≤6 areas total)
- Required output format (returned to orchestrator, not written to disk):
  ```
  AREA: <name>
  SCOPE: <one sentence>
  SEED_FILES: <initial file paths or module names to start from>
  REPO_PATH: <absolute path if different repo; "." for current repo>
  ```
  (one block per area)

**Acceptance gate the subagent must check before reporting success:**
- At least 1 area block is present
- Every area has non-empty SCOPE and SEED_FILES fields
- No more than 6 areas total

**After decomposition:** orchestrator **must** rewrite the focus chain with exact area
items (one chain item per area, labeled `SUBAGENT: Research area <name>`).

---

## Step 3 — Area Confirmation (optional)

Present the decomposition to the user if:
- Areas are ambiguous or the user may disagree with the split
- Multi-repo paths need confirmation
- Feature is large enough that wrong decomposition wastes significant work

Skip if the decomposition is straightforward and unambiguous.

If presented: mark step 3 as `[?]` and wait for user response before spawning area
research subagents.

---

## Steps 4..N — Research Area Subagents (parallel)

The orchestrator **must** spawn one subagent per area. All area subagents **may** run in
parallel. Each subagent **must not** spawn further subagents — it performs exactly one
area's research and writes one intermediate file.

**Orchestrator must include in each area subagent's prompt:**
- Area name, scope sentence, and repo path (from decomposition output)
- Absolute paths for every seed file listed in `SEED_FILES` for this area — list each file
  explicitly; do not tell the subagent to "explore the module"
- Absolute path to BRAINSTORM.md — **must** be read to extract hypotheses to validate
- Absolute output path: `/tmp/fc-research-<slug>-<area-slug>.md`
- `OUTPUT FILE STATUS: does not exist — create fresh` (intermediates are always new)
- The complete required intermediate file format (copy inline):
  ```
  ## Research: <Area Name>
  *Intermediate for cross-reference aggregation*

  ### Scope
  <one sentence>

  ### Findings
  <detailed findings — full prose + evidence citations; never summarize>

  ### Validated Assumptions
  - Hypothesis N: [CONFIRMED|REFUTED|PARTIAL] — evidence: `path/to/file:line`
  (every hypothesis from BRAINSTORM.md that touches this area must have an entry)

  ### Required Changes
  - `path/to/file.ext` — <description of change>
  (file path citations are mandatory; "the auth module" is not acceptable)

  ### New Components
  - <name> (<type>) — <responsibility> — integration point: <where>

  ### Risks and Unknowns
  - [BLOCKER] <description>
  - [RISK] <description>
  - [UNKNOWN] <description>

  #### Additional Discoveries
  <up to 5 additional file reads within area scope; empty if nothing found>
  ```
- Citation rules (include verbatim):
  - Prefer `` `path/to/file.ext:line` `` when line precision is available
  - Otherwise use `` `path/to/file.ext` ``
  - Vague references like "the auth module" are not acceptable

**Acceptance gate the subagent must check before reporting success:**
- Every hypothesis from BRAINSTORM.md that touches this area has a validation entry
- Every file listed in Required Changes has a path citation
- No section uses vague module references in place of file path citations

**Intermediate file format** (`/tmp/fc-research-<slug>-<area-slug>.md`):
```markdown
## Research: <Area Name>
*Intermediate for cross-reference aggregation*

### Scope
<one sentence>

### Findings
<detailed findings — full prose + evidence citations>

### Validated Assumptions
- Hypothesis N: [CONFIRMED|REFUTED|PARTIAL] — evidence: `path/to/file:line`

### Required Changes
- `path/to/file.ext` — <description>

### New Components
- <name> (<type>) — <responsibility> — integration point: <where>

### Risks and Unknowns
- [BLOCKER] <description> (if it would prevent implementation)
- [RISK] <description>
- [UNKNOWN] <description>

#### Additional Discoveries
<explore-freely findings, or empty>
```

---

## Step N+2 — Cross-Reference Aggregation Subagent

The orchestrator **must** spawn a single subagent to merge all area intermediates into the
final RESEARCH.md. This subagent **must not** spawn further subagents. It performs only
this one task.

**Orchestrator must include in the prompt:**
- Absolute paths to every `/tmp/fc-research-<slug>-*.md` intermediate — list each
  explicitly; every one **must** be read in full
- `OUTPUT FILE STATUS: exists (seed mode) — read <absolute path> in full before writing`
  OR `OUTPUT FILE STATUS: does not exist — create fresh`
- If seed mode: absolute path to the existing RESEARCH.md
- Absolute output path: `<repo>/docs/features/<slug>/RESEARCH.md`
- The complete required output format (copy the "RESEARCH.md Output Format" section inline;
  do not tell the subagent to "see the guide" — paste the format directly)
- Merge rules (include verbatim):
  - Union all findings — nothing dropped, nothing compressed
  - If seed mode: all prior content **must** be present in final output; shorter = failure
  - Map cross-area dependencies: where area A's changes depend on area B's
  - Identify cross-area conflicts: incompatible approaches or duplicated work
  - For each conflict: record a resolution direction or `[CLARIFY]` in Issues section

**Acceptance gate the subagent must check before reporting success:**
- Every intermediate file's area appears as a `### Area:` block in the output
- No area from the decomposition is missing
- Each area block has ≥1 file path citation in `#### Findings`
- `## Cross-Area Dependencies` table is present
- `## Cross-Area Conflicts` section is present
- Every brainstorm hypothesis, constraint, open question, and required change surfaced by
  the area intermediates is either represented in the final research doc or explicitly
  called out as unresolved/not-applicable
- If seed mode: output is at least as long as the seed file

**After aggregation:** orchestrator **must** delete all `/tmp/fc-research-<slug>-*.md` files.

---

## RESEARCH.md Output Format

```markdown
# Research: <Feature Name>
*Stage 2 of 3 | <date>*

## Issues and Clarifications Needed

<!-- FIRST SECTION — list blockers, risks, and clarification needs surfaced by research -->
<!-- May be empty if research surfaced no blockers -->

- [BLOCKER] <description — something that must be resolved before implementation>
- [CLARIFY] <description — ambiguity that needs human input>
- [RISK] <description — concern that may affect approach or timeline>

## Research Areas

### Area: <Name>
**Scope:** <one sentence>
**Repo:** <path or "current repo">

#### Findings

<detailed findings — full prose, no abbreviation>

#### Validated Assumptions

| Hypothesis | Status | Evidence |
|-----------|--------|----------|
| N: <text> | CONFIRMED / REFUTED / PARTIAL | `path/to/file:line` |

#### Required Changes

- `path/to/file.ext` — <description of change>

#### New Components

| Component | Type | Responsibility | Integration Point |
|-----------|------|----------------|-------------------|

#### Risks and Unknowns

- [BLOCKER/RISK/UNKNOWN] <description>

#### Additional Discoveries

<explore-freely findings, or "None." if nothing found>

<!-- Repeat ### Area: block for each research area -->

## Cross-Area Dependencies

| Area A | → | Area B | Nature of Dependency |
|--------|---|--------|----------------------|

## Cross-Area Conflicts

<!-- List conflicts between areas' proposed approaches, or "None identified." -->
```

---

## Validation Markers (orchestrator checks these)

After the aggregation subagent writes `RESEARCH.md`, the orchestrator verifies:

- [ ] `## Issues and Clarifications Needed` is the first content section (after title/date)
- [ ] ≥1 `### Area:` heading present
- [ ] Each area section has `#### Findings` with ≥1 file path citation (`` `path/to/file` ``)
- [ ] `## Cross-Area Dependencies` table present (even if empty with "None identified.")
- [ ] `## Cross-Area Conflicts` section present ("None identified." allowed)
- [ ] Final coverage review confirms all brainstorm requirements and validated findings are
  preserved accurately, with no dropped areas, hypotheses, blockers, or required changes

If any marker missing: re-run the aggregation subagent before marking `[x]`.
