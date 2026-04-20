# Stage 3: Focus Chain Generation — Guide

## Goal and Philosophy

The FOCUS_CHAIN.md is the execution document: it tells an engineer (or agent) exactly what
to work on, in what order, and which tasks can proceed in parallel. The chain is designed
for two use cases:

1. **Single developer** — work through tracks sequentially, picking the next `[ ]` item
2. **Multiple agents** — start Track A and Track B simultaneously; tasks marked
   `[✦ parallel-safe]` within a track can also be farmed to separate agents

Good chains make parallelism explicit and dependency violations impossible to miss. Every
task from EPICS.md appears exactly once. When the user does not provide a different commit
strategy, the chain should also make default commit checkpoints explicit so execution work
can group related changes coherently. The file must still obey the Focus Chain protocol:
top-level executable items are numbered, and non-task annotations such as commit guidance
must be emitted as indented `↳ Note:` lines under the relevant task.

---

## Parallel Track Assignment Rules

- Epics with no inter-dependency get separate tracks starting simultaneously (Track A, B, …)
- An epic that depends on one or more completed epics starts a new track labeled sequential:
  `(sequential — depends: Track A + Track B complete)`
- If a single epic depends on only one other epic, it may share a track with that epic as
  a continuation, labeled `(continues Track A — depends: Epic 01 complete)`
- Within a track, tasks are ordered by their `Depends on` field from EPICS.md
- Tasks within a track that have no intra-track dependency on each other are tagged
  `[✦ parallel-safe]`

---

## `[✦ parallel-safe]` Tagging Rules

A task within a track is `[✦ parallel-safe]` when:
- Its `Depends on` field in EPICS.md is "None" OR depends only on tasks in a different track
  that are already complete
- AND no other task in the same track with status `[ ]` must complete first

When two tasks are both parallel-safe relative to each other, tag both with:
`[✦ parallel-safe with TASK-NN.M.K]`

---

## Default Commit Strategy (When User Does Not Provide One)

If the user does not provide a commit strategy, the generated `FOCUS_CHAIN.md` must carry
default commit guidance:

- Add a commit checkpoint when roughly 700-900 LOC of related changes are expected to have
  accumulated, preferably at the nearest cohesive task boundary
- Add a commit checkpoint when a self-contained feature block completes and that block is
  larger than ~350 LOC
- Add a commit checkpoint at the end of every epic; if a feature-level or LOC-based
  checkpoint already lands on the final task of the epic, that single checkpoint counts

These checkpoints are grouping guidance, not a reason to split a single logical change into
awkward partial commits. Prefer fewer, larger coherent commits over rigid threshold chasing.
Emit each checkpoint as a `↳ Note: Commit checkpoint ...` annotation beneath the task where
the checkpoint should land. Do not emit standalone checkpoint items.

---

## Subagent Prompt Spec

### Step 2: Generate FOCUS_CHAIN.md Subagent

The orchestrator must construct a prompt including all of the following:

**Content to provide inline:**
- Full content of `docs/features/<slug>/impl/EPICS.md` (verbatim)
- Full task list extracted from EPICS.md: every task ID (NN.M.K), name, size, and dependency
  (orchestrator extracts this as a clean list to make it easy to verify completeness)
- Epic dependency structure summary (which tracks are parallel, which are sequential)
- OUTPUT FILE STATUS for FOCUS_CHAIN.md (seed or fresh)
- Absolute output path: `<repo>/docs/features/<slug>/impl/FOCUS_CHAIN.md`
- The complete FOCUS_CHAIN.md format (paste the template below verbatim)
- Parallel track assignment rules (paste the rules section above verbatim)
- `[✦ parallel-safe]` tagging rules (paste the rules section above verbatim)
- Default commit strategy rules (paste the rules section above verbatim unless the user
  explicitly provided a different strategy)

**Task instructions (paste inline):**
> Generate FOCUS_CHAIN.md for this feature's implementation.
>
> Rules:
> 1. Every task from the provided task list must appear exactly once
> 2. Organize tasks into Track sections based on their epic's track assignment
> 3. Within each track, order tasks by their dependency chain
> 4. Tag parallel-safe tasks using the rules provided
> 5. Use the Focus Chain item format for every executable item:
>    `- [ ] N. EPIC-NN TASK-NN.M.K [S | 2f | ~80 LOC] <Task name>`
> 6. Include size inline with each item in the format `[S | 2f | ~80 LOC]`
> 7. Use status symbol [ ] for all tasks (starting fresh)
> 8. Number executable task items sequentially across the whole file
> 9. Do not create standalone items for commit checkpoints or other metadata
> 10. Emit commit checkpoints as indented `↳ Note: Commit checkpoint ...` annotations
>     beneath the task where the checkpoint should land
> 11. Include the parallel execution summary at the top
> 12. If the user did not provide a different strategy, include the default commit strategy
>     callout near the top
> 13. Ensure each epic ends with a commit checkpoint note, but do not add a redundant second
>     note when an earlier checkpoint already lands on the epic's final task
> 14. The footer reference line must point to `EPICS.md` and the actual Stage 2 plan artifact
>     used for this feature (`IMPL_PLANS.md` or `EPIC-NN-*.md`)
>
> OUTPUT FILE STATUS: <status>
> Write to: <absolute path>
>
> [paste full FOCUS_CHAIN.md format inline]
>
> ACCEPTANCE GATE before finishing:
> - Every task ID from the provided list appears exactly once
> - Every executable task item uses the format `- [ ] N. EPIC-NN TASK-NN.M.K ...`
> - All dependencies reference real task IDs from the provided list
> - All parallel tracks are explicitly labeled with their dependency relationship
> - `[✦ parallel-safe]` tags are present where applicable
> - Size tags are present on every item in format [XS|S|M|L|XL | Nf | ~NNN LOC]
> - Commit checkpoints are emitted only as indented `↳ Note:` annotations under task items
> - Default commit strategy callout is present when the user did not provide a different
>   strategy
> - Commit checkpoints appear at every epic boundary and at earlier natural checkpoints
>   when a feature block exceeds ~350 LOC or a cohesive slice reaches roughly 700-900 LOC
> - Execution detail is sufficient to complete the feature without re-deriving task coverage:
>   no task, dependency, checkpoint rationale, or plan reference from the inputs is omitted

**Output:** Written directly to `docs/features/<slug>/impl/FOCUS_CHAIN.md`

---

## FOCUS_CHAIN.md Format (Full Template)

```markdown
## FOCUS CHAIN
*feature-implement — <slug> — started <date>*

> **Parallel execution:** Track A and Track B can begin simultaneously.
> Track C requires Track A and Track B to complete first.
> Tasks marked [✦ parallel-safe] within a track can be worked concurrently by separate agents.
> **Default commit strategy:** If the user did not provide a different strategy, commit at
> cohesive checkpoints around 700-900 LOC, when a self-contained feature block over ~350 LOC
> completes, and at the end of every epic.

---

### Track A: <Epic Name> (repo: <path>)

- [ ] 1. EPIC-01 TASK-01.1.1 [XS | 1f | ~30 LOC] <Task name>
- [ ] 2. EPIC-01 TASK-01.1.2 [S | 2f | ~80 LOC] <Task name> — depends: TASK-01.1.1
- [ ] 3. EPIC-01 TASK-01.2.1 [M | 4f | ~200 LOC] <Task name> [✦ parallel-safe with TASK-01.1.2]
- [ ] 4. EPIC-01 TASK-01.2.2 [S | 2f | ~60 LOC] <Task name> — depends: TASK-01.2.1
  ↳ Note: Commit checkpoint after TASK-01.2.2 (end of Epic 01)

### Track B: <Epic Name> (repo: <path>, parallel with Track A)

- [ ] 5. EPIC-02 TASK-02.1.1 [S | 2f | ~60 LOC] <Task name>
- [ ] 6. EPIC-02 TASK-02.1.2 [M | 3f | ~120 LOC] <Task name> — depends: TASK-02.1.1
- [ ] 7. EPIC-02 TASK-02.2.1 [S | 1f | ~40 LOC] <Task name> [✦ parallel-safe with TASK-02.1.1]

### Track C: <Epic Name> (repo: <path>, sequential — depends: Track A + Track B complete)

- [ ] 8. EPIC-03 TASK-03.1.1 [S | 3f | ~90 LOC] <Task name>
- [ ] 9. EPIC-03 TASK-03.1.2 [M | 4f | ~150 LOC] <Task name> — depends: TASK-03.1.1
  ↳ Note: Commit checkpoint after TASK-03.1.2 (cohesive slice ~780 LOC since prior checkpoint; end of Epic 03)

---

*To resume: find the first [ ] or [~] item and continue from there.*
*To work in parallel: assign each Track to a separate agent or developer.*
*Reference: docs/features/<slug>/impl/EPICS.md | docs/features/<slug>/impl/<stage-2-plan-file(s)>*
```

---

## Validation Markers

After FOCUS_CHAIN.md is written, the orchestrator reads the file and verifies:

- [ ] `## FOCUS CHAIN` header present
- [ ] Parallel execution summary block present (the `> **Parallel execution:**` callout)
- [ ] Default commit strategy callout present unless the user explicitly provided a different strategy
- [ ] Every `### Track` heading includes repo path and dependency relationship description
- [ ] Every executable task item is a top-level numbered Focus Chain item in the format `- [ ] N. EPIC-NN TASK-NN.M.K ...`
- [ ] **Task completeness:** orchestrator counts all `NN.M.K` task IDs extracted from EPICS.md
  and confirms each appears exactly once in FOCUS_CHAIN.md — if any task is missing or
  duplicated, re-run the subagent with the specific discrepancy listed
- [ ] Size tags present on every item in format `[XS|S|M|L|XL | Nf | ~NNN LOC]`
- [ ] All `depends:` references use real task IDs from the extracted task list (not invented)
- [ ] `[✦ parallel-safe]` tags present for tasks that have no intra-track ordering dependency
- [ ] Commit checkpoints are present only as indented `↳ Note:` annotations beneath task items
- [ ] Commit checkpoint notes are present at every epic boundary and at earlier natural
  checkpoints required by the default strategy
- [ ] Footer reference line present pointing to EPICS.md and the actual Stage 2 plan artifact(s)
- [ ] Final coverage review confirms FOCUS_CHAIN.md preserves all executable tasks,
  dependencies, plan references, and commit guidance needed to carry out the implementation
