# Sub-guide: Orchestration runtime

## Goal

Run `repo-onboard` as a visible, resumable, bounded workflow instead of a silent monolith.

This guide is the source of truth for:
- mode detection and interrupted-run recovery
- heartbeat cadence
- canonical chain-item slugs
- per-item lifecycle and retry policy
- inline helper-script gates
- verification and failure handling

## Contents

- Heartbeats and progress persistence
- Canonical item slug rule
- Phase completion loop
- Main run loop
- Item-type gates
- Failure handling
- Verification

## Heartbeats and progress persistence

Rules:
- Create `docs/.repo-onboard-progress.md` immediately after Phase 0a.
- Rewrite the progress file after every state change:
  - item `[ ] -> [~]`
  - item `[~] -> [x]`
  - item `[~] -> [?]`
  - module-plan merge during Phase 0b
  - topology-refresh invalidation
- Emit a short heartbeat after each completed batch and whenever more than about 30 seconds pass
  without visible output.
- A heartbeat must include:
  - active phase or batch
  - module(s) or item(s) in flight
  - the path `docs/.repo-onboard-progress.md`
  - whether the run is continuing automatically or is blocked
- On resume, stale `[~]` items become `[ ]` unless the output file and matching gate artifact
  show the item completed successfully.
- Phase 1 recovery rule: if a stale `Phase 1 (Foundation)` item has both
  `<module-dir>/AGENTS.md` and `<module-dir>/CLAUDE.md` on disk and
  `docs/tmp/gates/<module-slug>-phase1-foundation-format.md` contains `RESULT: PASS`,
  reconcile it directly to `[x]` instead of resetting it to `[ ]`.

### Receipt-to-disk confirmation

Worker receipts are advisory. The orchestrator may use them to know what to inspect next, but
the authoritative state is always the files on disk.

Rules:
- After any worker reports success, confirm every expected output file exists on disk before
  accepting the receipt.
- Confirm the deterministic gate report exists on disk and is readable before treating the gate
  as complete. A helper command exiting `0` is not sufficient by itself.
- If the receipt and disk disagree, trust disk:
  - receipt says success but outputs are missing: treat as interrupted delivery
  - only some outputs landed: salvage the landed files and repair the missing deterministic file
    inline when safe (for example `CLAUDE.md` containing only `@AGENTS.md`)
  - gate command succeeded but the report file is not yet readable: re-check the expected path
    before advancing state
- Do not mark `[~] -> [x]` until both the output family and its gate report are present.

### Transport disconnects and killed sessions

Treat transport errors such as `stream disconnected before completion: stream closed before
response.completed`, unsupported Ctrl+C paths, or an unresponsive client as runtime
interruptions.

Rules:
- Assume the orchestrator or any in-flight subagent may have stopped mid-item when the session
  drops.
- Do not assume a subagent can self-revive after its transport/session dies. Recovery comes from
  persisted state plus a later rerun, not from the dead worker reconnecting itself.
- The orchestrator's recovery contract is:
  - persist the authoritative chain state on disk before and after every item transition
  - on rerun, reset stale `[~]` items to `[ ]` unless completion artifacts prove success
  - reuse already-written outputs and gate artifacts instead of restarting the whole repo
    blindly
- If a disconnect happens after a worker wrote outputs but before it returned a receipt, treat
  the written files and gate artifacts on disk as the source of truth during recovery.
- If a disconnect happens after only part of an output family lands, keep the landed files and
  continue from that partial state. Do not delete or blindly overwrite them unless evidence shows
  they are corrupt or stale.
- If the runtime supports explicit rerun/resume, continue from the next runnable item.
- If the runtime does not support resume for that thread type, the human/operator must start a
  new run against the same repo so the orchestrator can recover from `docs/.repo-onboard-progress.md`.

### Fresh-run bootstrap boundary

The fresh-run bootstrap must stay narrow. Before `docs/.repo-onboard-progress.md` exists, the
orchestrator may read only:
- `skills/repo-onboard/SKILL.md`
- `skills/repo-onboard/docs/orchestration-runtime.md`
- `skills/repo-onboard/docs/phase0-bootstrap.md`
- the minimal repository topology inputs needed to complete Phase 0a

Before the progress file exists, do NOT:
- read secondary sub-guides such as packaging, validation, patterns, dataflow, decisions, or
  glossary guides
- read helper scripts other than the minimum directly required to finish Phase 0a
- broad-scan the repository for Phase 1+ content
- inspect output-family gates for phases that have not started

Fresh-mode sequence:
1. Read `SKILL.md` and `orchestration-runtime.md`.
2. Read `phase0-bootstrap.md`.
3. Complete the smallest possible Phase 0a discovery pass.
4. Write `docs/MODULE_ORDER.md`.
5. Immediately write `docs/.repo-onboard-progress.md`.
6. Emit a heartbeat naming Phase 0a completion and the progress-file path.
7. Only then continue to Phase 0b planning and any later guide/script reads.

## Canonical item slug rule

Every gate, validation, cleanup, packaging, and verification artifact name MUST use one
canonical item slug per chain item. Legacy aliases such as `phase1`, `phase2`,
`phase3a`, `phase-3a-patterns`, `phase5`, and `phase-5-glossary` for the same item are
forbidden.

Canonical item slugs:
- `phase0a-discovery`
- `phase0b-planning`
- `phase1-foundation`
- `phase2-architecture`
- `phase2-architecture-chunk-<N>`
- `phase2-architecture-aggregate`
- `phase3a-patterns`
- `phase3a-patterns-chunk-<N>`
- `phase3a-patterns-aggregate`
- `phase3b-dataflow`
- `phase3b-dataflow-chunk-<N>`
- `phase3b-dataflow-aggregate`
- `phase4-decisions`
- `phase4-decisions-chunk-<N>`
- `phase4-decisions-aggregate`
- `phase5-glossary`
- `phase5-glossary-chunk-<N>`
- `phase5-glossary-aggregate`
- `phase5-architecture-cleanup`
- `phase5b-packaging`
- `phase6-bundle-validation`
- `verification-all-modules`

Rules:
- The orchestrator MUST derive one canonical slug before spawning any gate or validation worker.
- All reports for that chain item MUST reuse the same slug.
- If stale legacy gate files already exist, ignore or delete them during cleanup; do NOT run
  duplicate checks just because multiple legacy names are present on disk.

## Phase completion loop

Every chain item (`Phase N`, chunk item, aggregate item, or verification item) follows the same
lifecycle:

1. Mark the focus-chain item `[~]` and persist the progress file.
2. Run the worker only when the item requires source-heavy analysis, synthesis, remediation, or
   Phase 6 bundle validation.
3. Derive the canonical item slug for that chain item.
4. Run the deterministic preflight inline:
   - `0b. Planning`: run
     `python3 "$REPO_ONBOARD_SKILL_DIR/scripts/chunk_plan_check.py"`
   - artifact families, cleanup checks, and module-local verification: run
   `python3 "$REPO_ONBOARD_SKILL_DIR/scripts/structural_gate.py"`
   The script writes its report to
   `docs/tmp/gates/<module-slug>-<item-slug>-format.md`.
5. Confirm the expected report file now exists and is readable on disk. If it does not, re-check
   the same path before continuing. Do not advance state based only on the command exit code.
6. If the deterministic preflight fails, rerun the worker once with the failing criteria pasted
   in, then rerun the same script.
7. Preview semantic checks are selective:
   - `low`: skip preview semantic checks by default and rely on Phase 6 unless the item enhanced
     an existing output file or the deterministic report leaves an ambiguity the orchestrator
     cannot resolve safely
   - `medium`: use a lightweight semantic check only for merge-heavy items, split families, or
     items with evidence-path ambiguity
   - `high`: run a lightweight semantic check for every artifact-bearing item
8. Preview semantic checks may run inline when the question is narrow and answerable from the
   written artifact, context pack, and cited evidence. Use a subagent only when the check needs
   broader cross-doc reasoning.
9. If the item still fails after retry and the required preview-semantic/remediation path, mark
   it `[?]`, persist the progress file, and stop downstream work for that module.
10. Mark the item `[x]` only when required checks pass, persist the progress file, and emit a
   heartbeat.

No downstream phase for a module may begin while an upstream phase item for that module is
`[ ]`, `[~]`, or `[?]`. Independent modules may continue in parallel.

### Phase 0b inline fallback

`0b. Planning` normally uses a planner worker, but it must not remain stuck in `[~]` when the
worker never produces its draft.

Use the inline fallback when either condition is true:
- the repo has only one module, or
- a planner worker was started but no `docs/tmp/focus-chunk-<slug>.md` file appeared within one
  heartbeat window, or
- transport/session instability makes planner delegation unreliable

Fallback rules:
- the orchestrator may execute `0b. Planning` inline exactly once for that module
- it must still write the same planner artifact:
  - `docs/tmp/focus-chunk-<slug>.md`
- it must still run the same deterministic gate:
  - `python3 "$REPO_ONBOARD_SKILL_DIR/scripts/chunk_plan_check.py" --input ... --report ...`
- it must merge the successful plan into `docs/.repo-onboard-progress.md` immediately
- it must mark the `0b. Planning` item `[x]` only after the gate passes
- if the inline fallback also fails, mark the item `[?]`; do not leave it `[~]`

### Phase 0b merge-first recovery

`0b. Planning` has an intermediate artifact boundary:
- planner draft: `docs/tmp/focus-chunk-<slug>.md`
- deterministic gate: `docs/tmp/gates/<slug>-phase0b-planning-format.md`

On rerun, before spawning a planner or using the inline fallback, the orchestrator must check
whether both artifacts already exist for that module and the gate report contains `RESULT: PASS`.

If they do:
- treat the planner draft as the source of truth for that module's plan
- merge it immediately into `docs/.repo-onboard-progress.md`
- mark `0b. Planning` `[x]`
- emit a heartbeat naming `0b. Planning`, the module, and `docs/.repo-onboard-progress.md`
- continue to the next runnable item

Do not re-run planning for that module when a valid draft plus PASS gate already exists and only
the merge/persist step was interrupted.

### Artifact-first recovery for bundled outputs

On rerun, before selecting the next runnable `[ ]` item, the orchestrator must check whether any
artifact-bearing phase item is already complete on disk even though the focus chain still shows
`[ ]`.

Rules:
- This applies to artifact-bearing items such as:
  - `phase1-foundation`
  - `phase2-architecture`
  - `phase3a-patterns`
  - `phase3b-dataflow`
  - `phase4-decisions`
  - `phase5-glossary`
  - `phase5-architecture-cleanup`
  - `phase5b-packaging`
- If the phase's expected published outputs already exist on disk and the canonical gate report
  at `docs/tmp/gates/<module-slug>-<item-slug>-format.md` contains `RESULT: PASS`, reconcile that
  chain item directly to `[x]`.
- Persist `docs/.repo-onboard-progress.md` immediately after each such promotion.
- This rule is especially important for single-chunk bundled modules where one Phase 2 synthesis
  worker may already have written later Phase 3-5 outputs before the chain was updated.
- Do not rerun the source-analysis worker for an item that already has the published artifact
  family plus a PASS gate on disk; continue from the next unresolved dependency instead.
- Missing temp artifacts alone do not reopen a completed phase. If the published artifact family
  and its canonical PASS gate exist, treat missing historical chunk intermediates or context packs
  as recoverable cache loss, not as proof the phase is incomplete.

### Phase-family backfill reconciliation for multi-chunk modules

Repeated runs may find a module where the final published artifact family is already valid on disk
but the progress ledger still shows many chunk-level `[ ]` items because the thread was interrupted
before the ledger caught up.

Rules:
- For any multi-chunk module, if the module-level published artifact family for a phase exists on
  disk and the canonical module-level gate report contains `RESULT: PASS`, the orchestrator must
  promote the whole same-phase chain slice for that module in one sweep:
  - every `chunk-<N>` item for that phase
  - the phase `aggregate` item for that phase
- Apply this reconciliation to:
  - `phase2-architecture`
  - `phase3a-patterns`
  - `phase3b-dataflow`
  - `phase4-decisions`
  - `phase5-glossary`
- The promotion source of truth is the published family plus the canonical module-level gate, not
  the presence of every historical `docs/tmp/chunk-*` file.
- Persist `docs/.repo-onboard-progress.md` immediately after each family-wide promotion.

### Validation-first reconciliation

Phase 6 can also be completed on disk before the progress ledger is updated.

Rules:
- If `/tmp/validate-<module-slug>.md` already exists and is readable, and:
  - it contains all required report sections, and
  - `ISSUES: 0`, and
  - `FILES NEEDING REMEDIATION: none`
  then reconcile `Phase 6 (Semantic validation)` for that module directly to `[x]`.
- Do not rerun validation just because the ledger is stale when a zero-issue report already exists
  and the published docs have not changed since it was written.

## Main run loop

The orchestrator's control flow is:

1. Read `docs/.repo-onboard-progress.md`.
2. Reconcile stale `[~]` items first by resetting them to `[ ]` unless completion artifacts prove
   they finished.
3. Reconcile clean `[ ]` artifact-bearing items to `[x]` when published outputs plus the
   canonical PASS gate already exist on disk.
4. Reconcile multi-chunk same-phase slices when a module-level published family plus canonical
   PASS gate proves the whole phase family is already complete.
5. Reconcile `Phase 6 (Semantic validation)` items to `[x]` when a zero-issue validation report
   already exists on disk.
6. Then find the next runnable `[ ]` item whose dependencies are all `[x]`.
7. Execute the phase completion loop for one bounded batch.
8. Write the updated progress file and emit a heartbeat.
9. Repeat from step 1 immediately.

Do not stop after a single item or a single module when more runnable work exists. The loop ends
only when:
- all items are terminal and no `[?]` items remain
- a new blocking `[?]` item is created
- the user interrupts or redirects the run

**Bundled synthesis exception:** a single Phase 2 synthesis worker may write additional Phase 3-5
artifacts for the same module or chunk. This is allowed and preferred. The orchestrator must
still run the normal item gates for each later phase item before marking that item `[x]`. When
those later gates pass, it MUST promote those later chain items immediately in the same run
instead of leaving them `[ ]`. It MUST reuse the already-written artifacts instead of respawning
a fresh source-analysis worker unless a gate fails and targeted rerun is needed.

## Item-type gates

Every chain item uses the gate pair for its item type. Do not reuse artifact gates for planning
items or verification items.

### Planning and orchestration item gates

| Item type | Format gate | Semantic gate |
|-----------|-------------|---------------|
| `0a. Discovery` | `docs/MODULE_ORDER.md` contains `TOPOLOGY_FINGERPRINT` plus a modules table with processing order, module path, `TECH_STACK`, and `STACK_SUPPORT` | every module path exists; order is leaf-first; every module has an explicit support classification; unsupported/mixed modules are marked `generic-only` |
| `0b. Planning` | `docs/.repo-onboard-progress.md` contains a `## MODULE PLANS` entry for every completed planner with `TECH_STACK`, `STACK_SUPPORT`, `VALIDATION_TIER`, `FOUNDATION_READ_SET`, and chunk rows; `chunk_plan_check.py` reports `RESULT: PASS` for each merged module plan | every module from Phase 0a gets exactly one plan before Phase 1 begins; every `FOUNDATION_READ_SET` is non-empty and manifest/doc heavy; no chunk exceeds the hard cap; no forbidden collector chunk remains; no source directory is assigned to multiple chunks for the same phase |
| `Phase 6 (Semantic validation)` | `/tmp/validate-<module-slug>.md` contains all required report sections and `ISSUES:` / `FILES NEEDING REMEDIATION:` summary lines | the validation read set reflects the module's `VALIDATION_TIER`, the relevant context pack(s), and the representative fallback sample; every file with a FAIL row appears in the summary |
| `Verification` | `docs/tmp/gates/verification-<scope>.md` contains `RESULT:`, `SCOPE:`, `CHECKS:`, and `FAILURES:` sections with one checklist line per expected artifact for every non-`[?]` module | no missing files remain for non-`[?]` modules; no stale module outputs remain unflagged after topology refresh; cross-document consistency checks have been run where required |

### Artifact format gates

Deterministic format gate rules:
- Use `python3 "$REPO_ONBOARD_SKILL_DIR/scripts/structural_gate.py"` for artifact families,
  cleanup checks, and verification structure checks.
- The script output is the source of truth for the structural checks it explicitly implements.
- Spawn a human-language rewrite helper only when the script fails and the worker needs a precise
  rewrite target, not as the default path.
- The deterministic gate report's `FILES:` list should contain only the files actually checked.
  Do not inflate it with large fallback source sets.

For every artifact gate below, also fail the item if the file contains an absolute filesystem
path where a repo-root-relative path should have been used.

| Phase | Output file | Required markers |
|-------|------------|-----------------|
| Phase 1 | `AGENTS.md` | `## Overview`, `## Tech stack`, `## Runtime version`, `## Repository structure`, `## Commands`, `## Conventions`, `## Testing conventions`, `## Environment setup`, and `## Documentation index` sections present; `## Contribution conventions` present when CONTRIBUTING.md/CODEOWNERS/PR template found; if `## Agent task guide` is present, it contains repo-specific task rows; for multi-module root: `## Module map` table present |
| Phase 1 | `CLAUDE.md` | contains `@AGENTS.md` |
| Phase 2 | `ARCHITECTURE.md` | `## Entry points` with pipe-delimited table rows; `## Modules / packages` table; `## Tech stack` table; `## Component communication` table; for parent modules with >1 child: `## Cross-module interactions` table present |
| Phase 3a / 5b | `PATTERNS.md` family | Either: (a) standalone `PATTERNS.md` contains `# Patterns`; `## Pattern status legend`; `### ` (H3) pattern headings (not `## 1)`); `**Status:**`; `**Pattern type:**`; `**Evidence:**`; code block containing `// PATTERN:`; or (b) split family where `PATTERNS.md` contains `# Patterns`, `## Pattern status legend`, and a `## Document map` table linking to sibling `PATTERNS-*.md` files, and the sibling files collectively contain the required pattern-entry markers |
| Phase 3b / 5b | `DATAFLOW.md` family | Either: (a) standalone `DATAFLOW.md` contains `# Data flows`; `## Flow index` table; each flow section contains `### Entry point`, `### Steps (happy path)`, a fenced diagram block, and a `### Error paths` table; or (b) split family where `DATAFLOW.md` contains `# Data flows`, a `## Flow index` table that links to sibling `DATAFLOW-*.md` files, and the sibling files collectively contain the required flow-section markers; no flows marked `[INCOMPLETE` without a manual verification note |
| Phase 4 | `docs/DECISIONS.md` | decision index tables present, including `Deliberately Not Adopted`; unverified items separated from verified ADR links |
| Phase 4 | `docs/adr/NNNN-*.md` | `status:` in YAML front-matter; `Y-statement` text; `## Evidence`; `| Option |` table header in Considered Options |
| Phase 5 | `GLOSSARY.md` | `| Term |` table header; alphabetical rows; no placeholder/example rows |

### Preview semantic-check policy

Preview semantic checks are intentionally lighter than Phase 6:
- `low` tier modules should validate from the context pack, published docs, and cited evidence
  first, with only a small fallback sample.
- `medium` tier modules may add targeted glue/boundary checks.
- `high` tier modules may perform deeper cross-doc checks before Phase 6, but must still prefer
  child docs and context packs over raw source.
- If an item writes more than one file, all files for that item must pass their required checks
  before the chain item can be marked `[x]`.

Phase 1 semantic expectations:
- `## Documentation index` must not present future repo-onboard outputs as already existing docs;
  later-phase outputs are either omitted or explicitly labeled planned.
- Module-local `## Repository structure` must stay focused on the module plus only operationally
  relevant siblings; unrelated monorepo areas should not be dumped into a leaf file.
- `## Commands` must use exact supported repo commands. Unsupported command classes must be
  written as `n/a — <reason>` or omitted where the contract explicitly allows omission.
- Phase 1 content should match the module archetype: pom/BOM and report modules usually have no
  runtime; script-wrapper modules should point at the wrapper; live integration harnesses should
  call out heavy/invasive setup instead of presenting them as ordinary safe defaults.

## Failure handling

If a phase item cannot be completed after one retry and the required remediation path for that
item type, mark that chain item `[?]`, record the reason in `docs/.repo-onboard-progress.md`,
and stop downstream work for that module.

Rules:
- Do not leave a failed item as `[~]`.
- Record the failing report path(s) and a one-line reason directly under the blocked chain item.
- Other modules that do not depend on the blocked module may continue.
- A later rerun may clear the `[?]` item by rerunning that exact item after the blocking issue is
  fixed.

## Verification

After Phase 6 completes with `ISSUES = 0` for every non-failed module:
- run module-local structural verification inline with `structural_gate.py`
- run a repo-level semantic verification subagent only for:
  - multi-module consistency
  - split `PATTERNS` / `DATAFLOW` families
  - modules that were `high` tier or had remediation in Phase 6

Verification reports live at `docs/tmp/gates/verification-<scope>.md` and contain `RESULT:`,
`SCOPE:`, `CHECKS:`, and `FAILURES:` sections.

If verification fails:
- spawn targeted remediation only for the failing scope
- rerun only the failing verification scope
- leave the module or repo scope marked `[?]` if the rerun still fails

The run is complete only after all required verification scopes report `RESULT: PASS` and the
focus chain contains no `[ ]`, `[~]`, or `[?]` items.
