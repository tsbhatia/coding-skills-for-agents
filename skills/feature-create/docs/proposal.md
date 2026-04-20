# Sub-guide: Stage 3 — Proposal

## Goal

Produce two output artifacts:
- `docs/features/<slug>/PROPOSAL.md` — product document: user stories, functionality,
  high-level architecture in plain terms
- `docs/features/<slug>/TECHNICAL_DESIGN.md` — implementation design: data flows,
  component specs, required changes, risk registry
- `docs/features/<slug>/UI_DESIGN.md` — (conditional) screen flows and component
  hierarchy, only when `UI_DETECTED: yes`

This stage transforms research findings into a coherent, actionable design that a
developer can implement without re-reading the source files.

Proposal is NOT research. Do not re-investigate the codebase. Do not validate
assumptions. The synthesis doc (`/tmp/fc-synth-<slug>.md`) is the source of truth —
read it instead of re-reading BRAINSTORM.md or RESEARCH.md.

---

## Existing-file behaviour — MANDATORY (seed mode)

For each output file that already exists:

1. **Read it in full** before doing any analysis.
2. Identify what is already decided — carry it forward.
3. Merge new findings in — nothing from the seed may be silently dropped.
4. A shorter output than the seed is a hard failure.

---

## Step 1 — Setup

Orchestrator confirms slug and detects UI_DETECTED from user input + BRAINSTORM.md
(if not already set from earlier stages).

---

## Step 2 — Full-Picture Synthesis Subagent

The orchestrator **must** spawn a single subagent to synthesize prior stage outputs. This
subagent **must not** spawn further subagents. It performs only this one task.

**Orchestrator must include in the prompt:**
- Absolute path to `docs/features/<slug>/BRAINSTORM.md` — **must** be read in full
- Absolute path to `docs/features/<slug>/RESEARCH.md` — **must** be read in full
- Up to 5 specific source file paths if needed to resolve contradictions between the two
  stage docs (orchestrator identifies and lists these explicitly)
- Absolute output path: `/tmp/fc-synth-<slug>.md`
- The complete required synthesis doc format (copy inline):

**Synthesis doc structure** (`/tmp/fc-synth-<slug>.md`):
```markdown
# Synthesis: <Feature Name>

## Unified Problem Statement
<one paragraph — definitive, supersedes all prior framings>

## Feature Description
<what the feature does, for whom, and what changes for users>

## Confirmed Assumptions
<all hypotheses from BRAINSTORM.md with their CONFIRMED/REFUTED/PARTIAL status from RESEARCH.md>

## All Identified Change Areas
<area name, key files, key changes — from RESEARCH.md Required Changes sections>

## All Identified Risks
<unified risk list from all research areas, de-duplicated>

## Cross-Area Dependencies
<from RESEARCH.md cross-area section>

## Blockers and Clarifications Needed
<from RESEARCH.md Issues section — anything still unresolved>

## UI Scope
<summary of UI work if UI_DETECTED; "None" otherwise>
```

**Acceptance gate the subagent must check before reporting success:**
- All 7 sections from the synthesis doc format are present and non-empty
- `## Blockers and Clarifications Needed` accurately reflects unresolved items from RESEARCH.md

**All subsequent proposal subagents read this synthesis doc** instead of re-reading
BRAINSTORM.md and RESEARCH.md.

---

## Step 3 — Product Document Subagent

The orchestrator **must** spawn a single subagent to write PROPOSAL.md. This subagent
**must not** spawn further subagents. It performs only this one task.

**Orchestrator must include in the prompt:**
- Absolute path to `/tmp/fc-synth-<slug>.md` — **must** be read in full
- `OUTPUT FILE STATUS: exists (seed mode) — read <absolute path> in full before writing`
  OR `OUTPUT FILE STATUS: does not exist — create fresh`
- If seed mode: absolute path to the existing PROPOSAL.md
- Absolute output path: `<repo>/docs/features/<slug>/PROPOSAL.md`
- The complete required output format (copy the "PROPOSAL.md Output Format" section inline)
- Scope rules (include verbatim):
  - User-facing only — what the user experiences, not how it is built
  - User stories **must** be concrete and testable — not "users can manage X" but
    the specific interaction
  - Architecture Overview: plain English — no file paths, no implementation details
  - Out of Scope: explicit list, drawn from BRAINSTORM.md scope boundary
  - Unresolved blockers from synthesis **must** appear in `## Open Questions` — never drop
  - If seed mode: **must** include all prior content merged with new; shorter = failure

**Acceptance gate the subagent must check before reporting success:**
- `## User Stories` present with ≥2 numbered entries
- `## Architecture Overview` present and contains prose
- `## Out of Scope` present with ≥1 explicit item
- Every user-visible requirement, constraint, and unresolved blocker from the synthesis doc
  is either reflected in PROPOSAL.md or explicitly captured in `## Open Questions` / `## Out of Scope`
- If seed mode: output is at least as long as the seed file

---

## Steps 4..N — Implementation Area Decomposition + Technical Design

### Step 4 — Area Decomposition Subagent

The orchestrator **must** spawn a single subagent to identify implementation areas. This
subagent **must not** spawn further subagents. It performs only this one task and returns
its output to the orchestrator.

**Orchestrator must include in the prompt:**
- Absolute path to `/tmp/fc-synth-<slug>.md` — **must** be read in full
- The slug and feature description
- Area identification criteria (include verbatim):
  - Mandatory: one area per distinct repo
  - One area per disjoint module with no shared state
  - Single area is fine for cohesive features (≤4 areas total; fewer is better)
- Required output format (returned to orchestrator, not written to disk):
  ```
  AREA: <name>
  SCOPE: <one sentence>
  KEY_FILES: <exact file paths from research — list each explicitly>
  REPO_PATH: <absolute path or ".">
  ```

**Acceptance gate the subagent must check before reporting success:**
- At least 1 area block present
- Every KEY_FILES entry is a real file path (not a module description)
- No more than 4 areas total

**After decomposition:** orchestrator **must** rewrite focus chain steps 5..N with exact
area items.

---

### Steps 5..N — Technical Design Subagents (parallel)

The orchestrator **must** spawn one subagent per implementation area. All may run in
parallel. Each subagent **must not** spawn further subagents. Each performs exactly one
area's technical design and writes one intermediate file.

**Orchestrator must include in each area subagent's prompt:**
- Area name, scope sentence, and repo path (from decomposition output)
- Absolute paths for every key file listed in `KEY_FILES` for this area — list each explicitly
- Absolute path to `/tmp/fc-synth-<slug>.md` — **must** be read in full
- Absolute path to the written PROPOSAL.md — **must** be read for user story alignment
- Absolute output path: `/tmp/fc-tech-<slug>-<area-slug>.md`
- `OUTPUT FILE STATUS: does not exist — create fresh` (intermediates are always new)
- The complete required intermediate format (copy inline):
  ```
  ## Technical Design: <Area Name>

  ### Implementation Approach
  <what changes and how — narrative describing intent and structure, not a task list>

  ### New Data Flows
  #### Flow: <Name>
  **Before:** <current behavior>
  **After:**
  ```
  [ASCII sequence diagram]
  ```
  (include only if area changes or introduces data flows)

  ### New Components
  | Component | Type | Responsibility | Integration Point |
  |-----------|------|----------------|-------------------|

  ### Required Changes
  - `path/to/file.ext` — <description>
  (every entry must be a real file path — "the auth module" is not acceptable)

  ### Pseudo-code for Non-Obvious Logic
  ```
  <pseudo-code only for non-obvious behavior>
  ```

  ### New Dependencies
  - <package/service> — <why needed>

  ### Integration with Other Areas
  - Area <name>: <what this area exposes and what it consumes>

  ### Risks
  | Risk | Likelihood | Impact | Mitigation |
  |------|-----------|--------|------------|
  ```
- Rules (include verbatim):
  - Every claim **must** be grounded in specific files/interfaces from the synthesis doc
  - Do not invent capabilities not present in research findings
  - For non-obvious behavior: **must** include pseudo-code
  - For non-trivial data flows: **must** include ASCII sequence diagram

**Acceptance gate the subagent must check before reporting success:**
- `### Required Changes` section has ≥1 entry with a real file path citation
- `### Integration with Other Areas` section is present (even if "None" for single-area features)
- No section uses vague module references in place of file path citations

**Intermediate file format** (`/tmp/fc-tech-<slug>-<area-slug>.md`):
```markdown
## Technical Design: <Area Name>

### Implementation Approach
<what changes and how — narrative, not steps>

### New Data Flows
<!-- Include only if the area changes or introduces data flows -->
#### Flow: <Name>
**Before:** <current behavior>
**After:**
\`\`\`
[ASCII sequence diagram]
\`\`\`

### New Components
| Component | Type | Responsibility | Integration Point |
|-----------|------|----------------|-------------------|

### Required Changes
- `path/to/file.ext` — <description of change>

### Pseudo-code for Non-Obvious Logic
\`\`\`
<pseudo-code, only for non-obvious behavior>
\`\`\`

### New Dependencies
- <package/service> — <why needed>

### Integration with Other Areas
- Area <name>: <how this area integrates — what it exposes and what it consumes>

### Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
```

---

### Step N+1 — Merge Technical Designs Subagent

The orchestrator **must** spawn a single subagent to merge all area intermediates. This
subagent **must not** spawn further subagents. It performs only this one task.

**Orchestrator must include in the prompt:**
- Absolute paths to every `/tmp/fc-tech-<slug>-*.md` intermediate — list each explicitly;
  every one **must** be read in full
- Absolute path to `/tmp/fc-synth-<slug>.md` — **must** be read for context
- `OUTPUT FILE STATUS: exists (seed mode) — read <absolute path> in full before writing`
  OR `OUTPUT FILE STATUS: does not exist — create fresh`
- If seed mode: absolute path to the existing TECHNICAL_DESIGN.md
- Absolute output path: `<repo>/docs/features/<slug>/TECHNICAL_DESIGN.md`
- The complete required output format (copy the "TECHNICAL_DESIGN.md Output Format"
  section inline; do not reference the guide doc)
- Merge rules (include verbatim):
  - Union all content — nothing dropped, nothing compressed
  - Stitch cross-area integration points into the `## Integration Points` table:
    if area A exposes X and area B consumes X, they **must** appear as one row
  - De-duplicate overlapping risk entries by merging, not discarding
  - If seed mode: **must** include all prior content; shorter = failure

**Acceptance gate the subagent must check before reporting success:**
- `## Required Changes by Area` has ≥1 `### Area:` sub-section
- Each area sub-section has ≥1 file path citation
- `## Risk Registry` table is present
- `## Integration Points` table is present (even if single area with no cross-area deps)
- All synthesized change areas, risks, blockers, and cross-area dependencies are either
  represented in TECHNICAL_DESIGN.md or explicitly flagged as unresolved
- If seed mode: output is at least as long as the seed file

**After merge:** orchestrator **must** delete all `/tmp/fc-tech-<slug>-*.md` files.

---

## Step N+2 — Validation Subagent

The orchestrator **must** spawn a single subagent to check product/technical coherence.
This subagent **must not** spawn further subagents — it **must** return its findings to
the orchestrator, which then decides whether to spawn a deficiency-fix subagent.

**Orchestrator must include in the prompt:**
- Absolute path to PROPOSAL.md — **must** be read in full
- Absolute path to TECHNICAL_DESIGN.md — **must** be read in full
- The slug
- Required checks (include verbatim):
  - Each user story in PROPOSAL.md **must** be addressed by ≥1 area in TECHNICAL_DESIGN.md
  - No area in TECHNICAL_DESIGN.md **must** introduce functionality absent from PROPOSAL.md
  - Cross-area integration points **must** be consistent: if area A exposes X, area B
    **must** describe consuming X (and vice versa)
  - Flag contradictions between areas
- Required output format (returned to orchestrator, not written to disk):
  - Traceability mapping: `Story <N> → Area <name>[, Area <name>]` for every story
  - Either `VALIDATION: PASS` or a structured deficiency report listing each specific
    gap with: which story or area is affected, what is missing, suggested fix

**Acceptance gate the subagent must check before reporting success:**
- Every user story from PROPOSAL.md has a traceability mapping entry
- Validation explicitly checks for missing, vague, inaccurate, or incomplete coverage of
  the original feature requirements across both PROPOSAL.md and TECHNICAL_DESIGN.md
- Output ends with either `VALIDATION: PASS` or a deficiency report (never ambiguous)

**After validation:** the orchestrator reads the result and decides:
- If `VALIDATION: PASS` → proceed to step N+5 (UI design) or N+6 (format validation)
- If `VALIDATION: PASS` → proceed to step N+5 (UI design) or N+6 (format validation), then
  still run a final stage-level coverage review against the original input + seed content
- If deficiency report → orchestrator spawns the deficiency-fix subagent (step N+3)

Only one deficiency-fix loop is allowed per stage run. After re-validation (step N+4),
any remaining deficiencies **must** be marked `[?]` and surfaced to the user — never
enter a second silent repair loop.

---

## Step N+3 — Deficiency-Fix Subagent (conditional — spawned by orchestrator if N+2 found issues)

The orchestrator **must** spawn a single subagent to fix specific deficiencies identified
by the validation subagent. This subagent **must not** spawn further subagents. It
performs only this one task: fix the specific gaps listed, then return confirmation.

**Orchestrator must include in the prompt:**
- The complete deficiency report from the validation subagent (verbatim)
- For each affected file: its absolute path — **must** be read in full before editing
- The traceability mapping from validation showing which stories lack coverage
- Absolute output path(s) for the file(s) being fixed
- Rules (include verbatim):
  - Fix only the specific gaps listed in the deficiency report — do not rewrite sections
    that passed validation
  - Every fix **must** reference a real artifact (user story number, area name, file path)
  - If a story has no corresponding technical area: add the minimum required content to
    TECHNICAL_DESIGN.md to cover it
  - If an area has no corresponding story: either map it to an existing story or flag it
    as `[UNTRACED — verify with team]`
  - Do not introduce new sections or content not directly addressing a listed deficiency

**Acceptance gate the subagent must check before reporting success:**
- Every deficiency listed in the report has been addressed (fixed or explicitly flagged)
- Every fix preserves previously valid content and restores any missing requirement detail
  called out by the deficiency report
- No new content was added beyond what the deficiency report required

---

## Step N+4 — Re-Validation Subagent (conditional — spawned by orchestrator after N+3)

The orchestrator **must** spawn a single subagent to re-run the validation checks after
deficiency-fix. This subagent **must not** spawn further subagents.

**Orchestrator must include in the prompt:**
- The same prompt structure as Step N+2
- The original deficiency report from Step N+2 — include so the subagent can confirm each
  specific gap is now resolved
- "This is a re-validation run. Focus only on whether the deficiencies from the original
  report are resolved. Do not introduce new checks."

**Acceptance gate the subagent must check before reporting success:**
- Output clearly states either `VALIDATION: PASS` or lists remaining deficiencies

---

## Step N+5 — UI Design Subagent (conditional)

**Spawned only if `UI_DETECTED: yes`.** The orchestrator **must** read `docs/ui-design.md`
before constructing this prompt, then copy the format inline.

The orchestrator **must** spawn a single subagent for UI design. This subagent **must not**
spawn further subagents. It performs only this one task.

**Orchestrator must include in the prompt:**
- Absolute path to PROPOSAL.md — **must** be read in full for user stories and functionality
- Absolute path to `/tmp/fc-synth-<slug>.md` — **must** be read for UI scope
- `OUTPUT FILE STATUS: exists (seed mode) — read <absolute path> in full before writing`
  OR `OUTPUT FILE STATUS: does not exist — create fresh`
- If seed mode: absolute path to the existing UI_DESIGN.md
- Absolute output path: `<repo>/docs/features/<slug>/UI_DESIGN.md`
- The complete required output format from `docs/ui-design.md` — copy it inline; do not
  tell the subagent to "read docs/ui-design.md" as a substitute for the format
- Scope rules (include verbatim):
  - Cover: screen flows, component hierarchy, key interaction patterns, state changes,
    edge cases, empty states
  - Do NOT prescribe visual style (colors, typography) — focus on structure and behavior
  - Every screen **must** map to ≥1 user story from PROPOSAL.md
  - If seed mode: **must** include all prior content; shorter = failure

**Acceptance gate the subagent must check before reporting success:**
- Every user story from PROPOSAL.md is referenced by at least one screen or flow
- No section describes colors, fonts, or visual style
- Every UI-facing requirement from the feature input and proposal is represented by at least
  one screen, state, edge case, or explicit out-of-scope/open-question note
- If seed mode: output is at least as long as the seed file

---

## PROPOSAL.md Output Format

```markdown
# Proposal: <Feature Name>
*Stage 3 of 3 | <date>*

## Summary

One paragraph: what this feature does, for whom, and why we're building it.

## User Stories

1. As a <actor>, I want <capability>, so that <benefit>.
2. As a <actor>, I want <capability>, so that <benefit>.
<!-- At least 2 stories required -->

## Functionality Description

Plain-language description of the feature's behavior. No implementation detail.
Group by user-facing capability, not by technical area.

## Architecture Overview

How the feature fits into the system at a high level. What existing systems it extends
or integrates with. No file paths or implementation specifics.

## Out of Scope

- <explicit exclusion>

## Open Questions

<!-- Items still needing resolution; empty section is fine if none remain -->
```

---

## TECHNICAL_DESIGN.md Output Format

```markdown
# Technical Design: <Feature Name>
*Stage 3 of 3 | <date>*

## Design Overview

One paragraph synthesizing the technical approach across all areas.

## New Data Flows

<!-- Include one subsection per new or modified flow -->
### Flow: <Name>
**Before:** <current behavior, or "N/A — new flow">
**After:**
\`\`\`
[ASCII sequence diagram — use Actor → System → Component notation]
\`\`\`

## New Components

| Component | Type | Responsibility | Integration Point |
|-----------|------|----------------|-------------------|

## Required Changes by Area

<!-- One subsection per implementation area -->
### Area: <Name>

**Key files:**
- `path/to/file.ext` — <description of change>

**New dependencies:**
- <package/service> — <why needed>

**Pseudo-code for non-obvious logic:**
\`\`\`
<pseudo-code — only include if behavior is non-obvious>
\`\`\`

## Integration Points

| Area A | Exposes | Area B Consumes |
|--------|---------|-----------------|

## Risk Registry

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
```

---

## Validation Markers (orchestrator checks these)

After subagents write their output files, the orchestrator verifies:

**PROPOSAL.md:**
- [ ] `## User Stories` with ≥2 numbered entries (`1.`, `2.`, etc.)
- [ ] `## Architecture Overview` section present
- [ ] `## Out of Scope` section present

**TECHNICAL_DESIGN.md:**
- [ ] `## Required Changes by Area` with ≥1 `### Area:` sub-section
- [ ] Each area sub-section has ≥1 file path citation (`` `path/to/file` ``)
- [ ] `## Risk Registry` table present (even if only header row)

**Stage-level final coverage review:**
- [ ] Combined PROPOSAL.md + TECHNICAL_DESIGN.md (+ UI_DESIGN.md when present) fully cover the
  feature requirements, constraints, blockers, and seed commitments with no material loss of
  specificity from earlier stages
- [ ] Any remaining gap is either repaired by revisiting the relevant subtask or surfaced to
  the user explicitly as unresolved

If any marker missing: re-run the relevant subagent before marking `[x]`.
