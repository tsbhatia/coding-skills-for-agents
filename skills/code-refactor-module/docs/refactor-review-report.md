# Refactor Review Report

Use this exact structure when running `review only` mode. Write the file to the
working repo as `docs/refactor-review-report.md`.

This report is a handoff artifact for another agent. It must contain enough
evidence and batch detail that the next agent can execute the work without
re-doing the full review.

Record the code state reviewed so later agents can decide whether the report is
still fresh enough to follow directly.

---

# Refactor Review Report

## Scope

- **Requested scope**: <module / package / directories / files>
- **Trigger(s)**: <why this skill was the right fit for this scope>
- **Code state reviewed**: <branch / HEAD / dirty working tree summary if known>
- **Languages**: <languages in scope>
- **Build / verification context**: <maven / gradle / npm / unknown>
- **Architecture / module context**: <module-info / architecture tests / scan roots / none>
- **Baseline verification**: <green / red / unavailable and what was checked>
- **Operation**: review only

## Contract Inventory

- **Published API surface**: <public types, packages, endpoints, contracts, or none>
- **Package-private or local coupling**: <same-package access and local collaborators>
- **Config / resource / string lookups**: <keys, names, resource paths, or none>
- **Serialization / persistence / wire-format surface**: <JSON, DB, serialization, or none>

## Structural Summary

- <1 short bullet per major structural problem>

## Local Pattern Inventory

### ESTABLISHED

- <pattern and evidence>

### LEGACY

- <pattern and why it should not be extended>

### ONE-OFF

- <isolated example that should not be generalized>

## Findings

### Finding R1: <short title>

- **Kind**: <package regrouping / cycle or tangle / class move / method move / helper consolidation / wrong-abstraction rollback / inline utility usage / middle-man removal / local parameter-object extraction / same-package extraction / boundary leakage / data clump / no change>
- **Priority**: <high / medium / low>
- **Paths**: <files or packages involved>
- **Problem**: <what is structurally wrong>
- **Local evidence**: <existing package or utility pattern to follow>
- **Precedent strength**: <ESTABLISHED / LEGACY / ONE-OFF and why>
- **Recommended pattern**: <target structure>
- **Behavior-preservation notes**: <what must stay unchanged>
- **Boundary / framework notes**: <scan roots / package-private / JPMS / serialization / codegen concerns>
- **Why now**: <why this is worth changing>

Repeat one section per finding.

## Refactor Batches

### Batch B1: <one rationale only>

- **Depends on**: <none or batch ids>
- **Goal**: <one-sentence batch outcome>
- **Files in scope**: <paths>
- **Allowed edits**:
  - <move class>
  - <rename package>
  - <replace duplicated helper with established utility>
- **Do not change**:
  - <public behavior>
  - <exception behavior>
  - <framework wiring>
- **Boundary checks**: <package-private / scan roots / module-info / serialization / codegen>
- **Verification**: <narrowest command or test scope>
- **Stop conditions**:
  - <semantic uncertainty>
  - <module-boundary conflict>
  - <visibility widening without precedent>

Repeat one section per batch.

## Deferred Or Rejected Changes

- <candidate intentionally not recommended and why>

## Risks And Blockers

- <uncertainty, missing verification path, generated code, framework coupling, etc.>

## Implementation Notes For Next Agent

- Execute batches in dependency order.
- Re-verify behavior after each batch.
- Do not mix unrelated cleanup into the refactor.
- Stop and update this report if local evidence changes.
- Refresh the affected findings first if the code changed materially after this
  report was written.
