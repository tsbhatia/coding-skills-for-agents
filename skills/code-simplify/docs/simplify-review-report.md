# Simplify Review Report

Use this exact structure when running `review only` mode. Write the file to the
working repo as `docs/simplify-review-report.md`.

This report is a handoff artifact for another agent. It must contain enough
evidence and batching detail that the next agent can simplify the code without
re-doing the full review.

---

# Simplify Review Report

## Scope

- **Requested scope**: <module / package / directories / files>
- **Trigger(s)**: <why this code looks overbuilt, AI-sloppy, or hard to modify>
- **Code state reviewed**: <branch / HEAD / dirty working tree summary if known>
- **Languages**: <languages in scope>
- **Build / verification context**: <maven / gradle / npm / pytest / unknown>
- **Baseline verification**: <green / red / unavailable and what was checked>
- **Operation**: review only

## Contract Inventory

- **Public or external surface**: <APIs, commands, routes, exports, or none>
- **Local coupling**: <same-package, same-folder, or file-local collaborators>
- **Config / resource / string lookups**: <keys, paths, names, or none>
- **Persistence / serialization surface**: <JSON, DB, events, or none>

## Local Pattern Inventory

- **Established patterns to follow**: <clear local precedent>
- **Legacy patterns not to extend**: <present but not a good target>
- **One-off patterns not to generalize**: <isolated example>

## Human Usability Summary

- <1 short bullet per major source of confusion or low-value complexity>

## Findings

### Finding S1: <short title>

- **Kind**: <over-abstraction / wrapper sprawl / weak naming / dead indirection / misplaced responsibility / duplicate helper / large method / large class / branch explosion / stale comments / no change>
- **Priority**: <high / medium / low>
- **Paths**: <files or packages involved>
- **Problem**: <what makes the code harder for humans to understand or modify>
- **Evidence**: <specific smell, repeated pattern, or repo mismatch>
- **Recommended simplification**: <rename / inline / extract / move / delete / split / keep>
- **Why this is simpler for a human**: <how the change reduces reading or navigation cost>
- **Keep unchanged**: <behavior, APIs, commands, config names, framework wiring>
- **Invariants to preserve**: <what must stay stable during cleanup>
- **Verification notes**: <existing tests, missing tests, or why verification is weak>
- **Risks**: <boundary, serialization, visibility, or behavior uncertainty>
- **Why now**: <why this is worth simplifying>

Repeat one section per finding.

## Simplification Batches

### Batch B1: <one rationale only>

- **Depends on**: <none or batch ids>
- **Goal**: <one-sentence batch outcome>
- **Files in scope**: <paths>
- **Allowed edits**:
  - <rename helper or type>
  - <inline pass-through wrapper>
  - <extract clearer local function>
- **Do not change**:
  - <public behavior>
  - <external names or wiring>
  - <exception or persistence semantics>
- **Verification**: <narrowest command or test scope>
- **Fallback if verification is weak**: <review only / characterization tests / stop>
- **Stop conditions**:
  - <semantic uncertainty>
  - <visibility widening>
  - <framework lookup risk>

Repeat one section per batch.

## Deferred Or Rejected Changes

- <candidate intentionally not recommended and why>

## Risks And Blockers

- <missing tests, generated code, public API coupling, unclear ownership, etc.>

## Implementation Notes For Next Agent

- Execute batches in dependency order.
- Re-verify behavior after each batch.
- Prefer deletion, renaming, inlining, or local extraction before adding new
  abstractions.
- Stop and update this report if local evidence changes.
