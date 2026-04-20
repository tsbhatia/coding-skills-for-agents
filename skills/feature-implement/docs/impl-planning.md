# Stage 2: Implementation Planning — Guide

## Goal and Philosophy

Implementation plans answer the question "exactly how do I build this task?" before anyone
writes a line of code. Good plans are research-first: the subagent reads the codebase,
finds the closest existing pattern, and describes the gap between what exists and what must
exist. This eliminates guesswork and prevents re-invention.

The key insight from `plans-group` gap analysis: current state + desired state + delta is
all a developer needs to start. Every task plan must have all three.

---

## Research Subagent Guidelines

When an implementation-plan subagent reads source files, it should look for:

1. **Base classes and interfaces** — what contract does the new code implement?
2. **Golden path examples** — what is the closest existing implementation of the same type?
   (see `docs-impl-guide-create` research pattern)
3. **Construction and wiring** — how are objects of this type registered/injected/created?
4. **Test patterns** — how are similar things tested? What fixtures/mocks exist?
5. **Error handling conventions** — what exception types does this layer use?
6. **Naming and package conventions** — where do files of this type live?
7. **Anti-patterns to avoid** — any old or deprecated implementations that should NOT be copied

For each finding: cite `path/to/file.ext:line` where line-level evidence is available.

---

## Splitting Logic: IMPL_PLANS.md vs Per-Epic Files

| Condition | Output format |
|-----------|--------------|
| ≤4 epics AND single repo | Single `IMPL_PLANS.md` |
| >4 epics OR multi-repo | Separate `EPIC-NN-<slug-name>.md` per epic |

When writing per-epic files: update the FOCUS_CHAIN.md (Stage 3) to reference each file
separately so agents working a specific epic only need to load their file.

---

## Subagent Prompt Specs

### Steps 2..N: Research + Plan Subagents (one per epic, all parallel)

The orchestrator runs one subagent per epic simultaneously. Each prompt must include:

**Content to provide inline:**
- Epic name, number, scope, repo path (from EPICS.md — paste verbatim)
- All features and tasks for this epic (paste from EPICS.md verbatim)
- The relevant sections from `docs/features/<slug>/TECHNICAL_DESIGN.md` for this epic's
  area (paste verbatim — specifically the Required Changes entries for this epic's repo/path)
- Relevant `docs/features/<slug>/RESEARCH.md` Required Changes entries for this epic's files
  (paste verbatim if they exist)
- List of source files most relevant to this epic — orchestrator derives from TECHNICAL_DESIGN.md
  Required Changes; list as absolute paths (e.g., `/Users/.../src/auth/BaseProvider.ts`)

**Task instructions (paste inline):**
> You are writing implementation plans for Epic NN: <name>.
>
> Step 1 — Read source files: Read each source file in the list provided. For each, note:
>   - Current state: what the file does, relevant classes/interfaces/functions
>   - Any patterns that should be followed for this epic's tasks
>
> Step 2 — For each task in this epic:
>   a. Identify exact files to CREATE or MODIFY (use real paths from what you read)
>   b. Document current state (what exists) vs desired state (what must exist after)
>   c. Identify the gap (what is absent or must change)
>   d. Find the closest existing pattern in the codebase for this task's implementation type
>   e. Write acceptance criteria: specific, verifiable outcomes
>   f. Write a validation command to verify completion
>
> OUTPUT FILE STATUS: does not exist — create fresh
> (Temp files in /tmp are always fresh — this status is always "does not exist" for this step.)
> Write your output to: /tmp/fc-impl-<actual-slug>-epic-<actual-NN>.md
> (Substitute the real feature slug and zero-padded epic number — e.g., /tmp/fc-impl-user-auth-epic-02.md)
>
> Use the per-task format provided below exactly. Every section is required.
> [paste the per-task format inline — see template below]
>
> ACCEPTANCE GATE — verify ALL of the following before reporting success; fix any
> failures before finishing:
> - Every task section has all 7 required sub-sections in this order:
>   Current State, Desired State, Gap Analysis, Implementation Research,
>   Files to Create or Modify, Acceptance Criteria, Validation Steps
> - Every file reference in the Files to Create or Modify table is a real path you
>   confirmed by reading the source files — no invented or assumed paths
> - Acceptance Criteria use `- [ ]` checkbox format with specific, verifiable outcomes
>   (not vague phrases like "works correctly")
> - Validation Steps contains a concrete, runnable bash command — not a placeholder like
>   "run the tests"
> - Implementation Research cites actual file paths and line numbers from what you read
> - No task section is missing or empty
> - Every requirement, dependency, and nuance from the task/design input for this epic is
>   either covered in the plan content or explicitly flagged as a blocker/open question

**Output:** Written to `/tmp/fc-impl-<slug>-epic-NN.md`

---

### Step N+1: Aggregate Subagent

The orchestrator collects all `/tmp/fc-impl-<slug>-epic-NN.md` paths, then spawns one
aggregation subagent.

**Content to provide inline:**
- Absolute paths to all `/tmp/fc-impl-<slug>-epic-NN.md` files (list each explicitly)
- OUTPUT FILE STATUS for IMPL_PLANS.md (seed or fresh)
- Absolute output path: `<repo>/docs/features/<slug>/impl/IMPL_PLANS.md`
  (or per-epic file paths if splitting applies — see splitting logic above)
- The complete IMPL_PLANS.md format (paste the full header template below)
- Splitting rule: if >4 epics, write separate `EPIC-NN-<name>.md` files instead; list each
  output path explicitly

**Task instructions (paste inline):**
> Read each temp file listed. Combine all content into IMPL_PLANS.md (or per-epic files).
> Preserve every section from every temp file exactly — do not summarize or abbreviate.
> Add the document header (paste inline).
>
> ACCEPTANCE GATE — verify ALL of the following before reporting success; fix any
> failures before finishing:
> - Every task ID listed here is present as a `## Task NN.M.K:` section:
>   [orchestrator: paste the complete task ID list from EPICS.md here]
> - Every task section has all 7 required sub-sections: Current State, Desired State,
>   Gap Analysis, Implementation Research, Files to Create or Modify,
>   Acceptance Criteria, Validation Steps
> - Document header is present with feature name, date, slug, and epic list
> - No content was summarized or abbreviated from the source temp files
> - No task, dependency, acceptance requirement, or cited implementation detail from the
>   source temp files or EPICS.md task list is missing in the final output

---

## IMPL_PLANS.md / Per-Epic File Format

### Document Header

```markdown
# Implementation Plans: <Feature Name>
*feature-implement | <date> | <slug>*

> Plans cover: [list epic names and numbers]
> Source: docs/features/<slug>/impl/EPICS.md
```

### Per-Task Section Format

```markdown
## Task NN.M.K: <Name>
**Epic:** NN — <Epic name> | **Feature:** NN.M — <Feature name>
**Size:** M | 4 files | ~200 LOC | **Track:** A

### Current State
<What exists today in the codebase — cite specific files, classes, interfaces>
- `path/to/File.ext` — <relevant current behavior or structure>
- `path/to/Interface.ext` — <relevant contract>

### Desired State
<What must exist after this task — specific interfaces, behaviors, endpoints, or behaviors>
- <Bullet: specific outcome>
- <Bullet: specific outcome>

### Gap Analysis
<The delta — what is absent, what needs changing, what must be created>
- Missing: <what does not exist yet>
- Changes: <what exists but needs to be modified>
- Blockers: <any prerequisite task or pattern that must exist first>

### Implementation Research
<Findings from reading the codebase — how similar things are done here>
- Pattern: <name> — see `path/to/Example.ext` lines N-N
- Convention: <name> — evidence: `path/to/Config.ext`
- Base class to extend: `path/to/BaseClass.ext`
- Test pattern: see `path/to/ExistingTest.ext` for fixture/mock approach
- Avoid: <anti-pattern found> — see `path/to/OldImpl.ext`

### Files to Create or Modify
| Action | Path | Purpose |
|--------|------|---------|
| CREATE | `path/to/NewClass.ext` | <purpose> |
| MODIFY | `path/to/Existing.ext` | <what changes> |
| MODIFY | `path/to/ExistingTest.ext` | <new test cases needed> |

### Acceptance Criteria
- [ ] <Specific verifiable outcome 1>
- [ ] <Specific verifiable outcome 2>
- [ ] All existing tests pass
- [ ] New tests cover <specific behavior>

### Validation Steps
\`\`\`bash
# specific command to verify this task is complete
\`\`\`

---
```

---

## Validation Markers

After IMPL_PLANS.md (or per-epic files) are written, the orchestrator verifies:

- [ ] Document header present with feature name, date, slug, and epic list
- [ ] Every task from EPICS.md has a `## Task NN.M.K:` section
- [ ] Every task section has all 7 sub-sections: Current State, Desired State, Gap Analysis,
  Implementation Research, Files to Create or Modify, Acceptance Criteria, Validation Steps
- [ ] Files to Create or Modify table uses CREATE/MODIFY action column
- [ ] Acceptance Criteria use `- [ ]` checkbox format
- [ ] No file paths in Files table are invented — all verified against read files
- [ ] Validation Steps contains a concrete bash command (not a placeholder)
- [ ] Final coverage review confirms every task from EPICS.md retains all implementation
  detail needed to execute it accurately and completely; missing details trigger a revisit
