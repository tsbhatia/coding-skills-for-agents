# Sub-guide: Stage 1 — Brainstorm

## Goal

Produce `docs/features/<slug>/BRAINSTORM.md` — an honest, hypothesis-driven exploration
of a feature idea, grounded in codebase context and bounded by YAGNI.

This file should optimize for:
- **Clarity over completeness** — capture what is known, flag what is unknown
- **Architectural grounding** — place the feature in the real codebase context
- **Scope discipline** — explicit in-scope/out-of-scope boundary
- **Forward-feeding** — structure that research (stage 2) can build on directly

Brainstorm is NOT research. Do not deep-dive into implementations. Do not validate
assumptions against code. Do not write technical specs. That is stage 2's job.

---

## Existing-file behaviour — MANDATORY (seed mode)

If `docs/features/<slug>/BRAINSTORM.md` already exists:

1. **Read it in full** before doing any analysis.
2. Extract existing hypotheses, open questions, and scope boundary — carry these forward.
3. Run all analysis steps against current user input AND prior content.
4. Merge new findings in — nothing from the seed may be silently dropped.
5. Write the enhanced, merged result. A shorter output than the seed is a hard failure.

---

## Step 2 — Input Ingestion Subagent

The orchestrator **must** spawn a single subagent to extract and structure the user's
intent. This subagent **must not** spawn further subagents. It performs only this one task
and returns its output to the orchestrator.

**Orchestrator must include in the prompt:**
- All user-provided text verbatim (feature description, linked docs, ticket text,
  constraints, goals)
- `OUTPUT FILE STATUS: exists (seed mode) — read BRAINSTORM.md at <path> before writing`
  OR `OUTPUT FILE STATUS: does not exist`
- If seed exists: the absolute path to `docs/features/<slug>/BRAINSTORM.md`
- Instruction: "Do NOT read any source files — that is the context scan's job"
- Required output: a structured summary returned to the orchestrator (not written to disk)
  containing: stated problem, solution hints, constraints, out-of-scope signals,
  referenced files/systems, success criteria, identified actors, trigger events, outcomes;
  if seed exists: carry forward existing hypotheses and open questions

**Acceptance gate the subagent must check before reporting success:**
- Summary contains at least one identified actor and one stated problem
- If seed mode: carried-forward hypotheses and open questions are present in the summary

---

## Step 3 — Context Scan Subagent

The orchestrator **must** spawn a single subagent to gather architectural context. This
subagent **must not** spawn further subagents. It performs only this one task and returns
its output to the orchestrator.

**Orchestrator must include in the prompt:**
- The feature description and slug
- Absolute path to `AGENTS.md` (or `CLAUDE.md`) — **must** be read
- Absolute path to `docs/ARCHITECTURE.md` (or `ARCHITECTURE.md`) — **must** be read
- Absolute paths to ≤3 source files the orchestrator judges most related to the feature
  (hard limit: ≤5 total files including AGENTS.md and ARCHITECTURE.md)
- `OUTPUT FILE STATUS` (same value as step 2)
- Required output: a structured summary returned to the orchestrator (not written to disk)
  containing: architectural context, relevant patterns, integration points, list of files
  read; answer the question "how does this feature fit architecturally?"

**Acceptance gate the subagent must check before reporting success:**
- Summary names at least one existing component or module the feature would touch
- At least one file path citation is present in the summary

---

## Step 4 — Clarifying Questions Protocol

**Skip entirely if:** feature is unambiguous AND context scan found clear integration
points AND no contradictions between user input and codebase reality.

**If questions are needed:**
- Present ≤3 questions total, one at a time
- Prefer multiple-choice questions — they are faster to answer and reveal assumptions
- Mark step 4 as `[?]` and halt
- Resume from step 5 after user answers
- Do not re-ask questions already answered by the codebase context

**Good question triggers:**
- Actor is ambiguous (who actually uses this?)
- Integration point has multiple options with different trade-offs
- Scope boundary is unclear (does X belong in this feature or a follow-up?)
- Constraint contradiction found (user says X, but codebase does Y)

---

## Step 5 — Explore Freely Subagent

The orchestrator **must** spawn a single subagent for open-ended discovery. This subagent
**must not** spawn further subagents. It performs only this one task and returns its output
to the orchestrator.

**Orchestrator must include in the prompt:**
- The input ingestion summary (verbatim from step 2)
- The context scan summary (verbatim from step 3)
- Any clarifying question answers from step 4
- The feature slug and description
- File budget: "Read ≤10 additional files beyond the context scan. Allowed: similar feature
  implementations, test files, related configs, linked docs. Not allowed: deep method-level
  analysis (that is stage 2's job)."
- Required output format (returned to orchestrator, not written to disk):
  ```
  ### Additional Context Found
  <new files/patterns discovered with path citations>

  ### Refined Hypotheses
  <updates to initial hypotheses based on exploration>

  ### Unexpected Discoveries
  <things that meaningfully change the picture>
  ```
  May return `NO_NEW_FINDINGS` only if genuinely nothing new was found.

**Acceptance gate the subagent must check before reporting success:**
- Output uses the three headings above
- Any file mentioned includes its path as a citation

---

## Step 6 — Write BRAINSTORM.md Subagent

The orchestrator **must** spawn a single subagent to write the final BRAINSTORM.md. This
subagent **must not** spawn further subagents. It performs only this one task.

**Orchestrator must include in the prompt:**
- The input ingestion summary (verbatim from step 2)
- The context scan summary (verbatim from step 3)
- The explore-freely output (verbatim from step 5)
- Any clarifying question answers from step 4
- `OUTPUT FILE STATUS: exists (seed mode) — read <absolute path> in full before writing`
  OR `OUTPUT FILE STATUS: does not exist — create fresh`
- Absolute output path: `<repo>/docs/features/<slug>/BRAINSTORM.md`
- The complete required output format (copy inline — see "BRAINSTORM.md Output Format"
  section below; do not tell the subagent to "see the guide" — paste the format directly)
- Rules:
  - Every hypothesis **must** be numbered
  - Scope boundary **must** have both "In scope" and "Out of scope (YAGNI)" subsections
  - Open Questions **must** contain only genuinely open items — not ones already answered
  - Every architectural claim **must** include a file path citation
  - If seed mode: **must** include all content from the seed, merged with new findings;
    producing output shorter than the seed is a hard failure

**Acceptance gate the subagent must check before reporting success:**
- `## Feature Concept` section present and contains prose (not empty)
- `## Hypotheses` section present with ≥1 numbered entry
- `## Scope Boundary` section contains both "In scope" and "Out of scope"
- `## Open Questions` section present
- `## Signals from Codebase` contains ≥1 file path citation formatted as `` `path/to/file` ``
- Every concrete requirement, constraint, actor, success criterion, and carried-forward seed
  commitment from the orchestrator prompt appears in the output or is explicitly captured as
  an open question/out-of-scope item
- If seed mode: output is at least as long as the seed file

---

## BRAINSTORM.md Output Format

```markdown
# Brainstorm: <Feature Name>
*Stage 1 of 3 | <date>*

## Feature Concept

One paragraph: what the feature is, who it's for, and why it matters. No jargon.

## Problem Context

What user or system problem does this solve? Evidence of the problem if found in the
codebase (e.g., workarounds, TODOs, user complaints in code comments).

## Architectural Fit

Where does this feature live in the system? What existing components does it touch or
extend? Reference specific files/modules from the context scan.
Include at least one citation using `` `path/to/file.ext` `` (or `` `path/to/file.ext:line` ``)
for each major integration point described.

## Hypotheses

Numbered list of assumptions we're working from. Each will be validated in stage 2.

1. Hypothesis: ... — Confidence: HIGH / MEDIUM / LOW — Basis: <why we think this>
2. ...

## Scope Boundary

**In scope:**
- ...

**Out of scope (YAGNI):**
- ...

## Open Questions

- Q: ... (reason it's unclear)

List only genuinely unresolved questions. Do not repeat questions already answered in
`Problem Context`, `Architectural Fit`, or `Signals from Codebase`.

## Signals from Codebase

Evidence from the context scan and exploration:
- `path/to/file.ext` — <what it tells us about this feature>

Add at least 2 citations when available (context-scan only in low-evidence repos is
acceptable with explicit note).

## Additional Discoveries

Unexpected findings from the explore-freely phase. Empty section is fine if nothing
notable found.
```

---

## Validation Markers (orchestrator checks these)

After the subagent writes `BRAINSTORM.md`, the orchestrator verifies:

- [ ] `## Feature Concept` section present
- [ ] `## Hypotheses` section with ≥1 numbered entry (`1.`, `2.`, etc.)
- [ ] `## Scope Boundary` section containing both "In scope" and "Out of scope"
- [ ] `## Open Questions` section present (may be empty if all questions answered)
- [ ] Final coverage review confirms the brainstorm preserves all input requirements,
  constraints, and seed commitments with no material omissions or inaccurate statements

If any marker missing: re-run the write subagent before marking step 6 `[x]`.
