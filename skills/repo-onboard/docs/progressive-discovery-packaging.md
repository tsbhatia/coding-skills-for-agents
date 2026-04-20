# Sub-guide: Progressive Discovery Packaging for PATTERNS / DATAFLOW

## Goal

Package oversized `docs/PATTERNS.md` and `docs/DATAFLOW.md` outputs into smaller published
document families that support progressive discovery.

This phase exists because the synthesis phases optimize for completeness first. The packaging
phase optimizes the published result for navigation:
- keep most published docs in the **100-400 line** range
- split only when size or navigability requires it
- group split docs by information a developer would discover together while editing the same
  area of the codebase
- preserve all evidence-bearing content from the working draft

The published result may therefore be:
- a single `docs/PATTERNS.md` or `docs/DATAFLOW.md` file when it already fits the budget, or
- a hub file plus area-specific siblings such as `docs/PATTERNS-testing.md` or
  `docs/DATAFLOW-orders-write-paths.md`

---

## Existing-family behaviour — MANDATORY

If a `PATTERNS` or `DATAFLOW` family already exists, treat the whole family as the existing
published output:

1. Read the hub file and all existing siblings before changing anything.
2. Reconstruct the full content mentally before deciding on a new split.
3. Merge, split, rename, or delete siblings as needed so the published family reflects the
   current codebase and current size budget.
4. Do not leave stale sibling files on disk after rewriting the hub.
5. No content from the prior family may be silently dropped. Remove content only when it is
   stale, duplicated, or moved into another file in the rewritten family.

---

## When to split

- Leave a doc unsplit when it is already within **100-400 lines** and reads cleanly.
- Split a doc when it exceeds **400 lines**.
- Rebalance an existing split family when any content-bearing child file drifts far outside the
  target range or when the grouping no longer matches the code layout.
- Do not create tiny split docs just for symmetry. A hub may be short; child docs should exist
  only when they carry a meaningful area of content.

---

## Grouping heuristic — CRITICAL

Split by **edit-cohesive area**, not by arbitrary document structure.

Good grouping signals:
- a bounded context or feature slice (`orders`, `billing`, `catalog`)
- an integration surface (`stripe-webhooks`, `kafka-consumers`, `external-auth`)
- an entry-point family (`admin-api`, `public-api`, `batch-jobs`)
- a persistence area (`orm-mappings`, `warehouse-pipelines`)
- a testing area when the tests for that part of the system are edited together

Bad grouping signals:
- alphabetic buckets (`A-M`, `N-Z`)
- numeric overflow buckets (`part-1`, `part-2`) with no semantic meaning
- splitting solely by markdown heading count
- mixing unrelated areas just to hit a line budget

If one pattern or flow touches multiple areas, place it in the file a developer would most
likely open first when changing that code and add a cross-reference from the hub when helpful.

Use stable lowercase kebab-case slugs derived from real repo terminology.

---

## Output format

### `docs/PATTERNS.md` hub

If the patterns output is split, the hub MUST use this structure:

```markdown
# Patterns

> This patterns catalogue is split for progressive discovery. Start here, then open the
> area-specific document that matches the code you are changing.

## Pattern status legend
- **ESTABLISHED** — <brief meaning>
- **LEGACY** — <brief meaning>
- **CONFLICT** — <brief meaning>

## Document map

| Area | Read this when | Primary code locations | File |
|------|----------------|------------------------|------|
| <area name> | <what kinds of edits land here> | `<repo-root-relative paths>` | `docs/PATTERNS-<area>.md` |

## Cross-cutting notes
- <optional, only for truly global navigation notes or caveats>
```

Rules:
- Keep the hub compact.
- `File` paths MUST be repo-root-relative.
- Every linked sibling file MUST exist.
- Do not duplicate full pattern entries in the hub when the doc is split.

### `docs/PATTERNS-<area>.md` child

Each child file MUST:
- start with `# Patterns — <Area>`
- include a short note pointing back to `docs/PATTERNS.md`
- keep the original pattern-entry structure from `docs/patterns.md`
- group entries into the most relevant category sections for that area

### `docs/DATAFLOW.md` hub

If the data-flow output is split, the hub MUST use this structure:

```markdown
# Data flows

> This data-flow catalogue is split for progressive discovery. Start here, then open the
> flow pack that matches the runtime path you need to trace.

## Flow index

| Area | Flows covered | Primary entry points | File |
|------|---------------|----------------------|------|
| <area name> | <short list of flows> | `<Class.method()>`, `<topic>`, `<route>` | `docs/DATAFLOW-<area>.md` |

## Cross-pack notes
- <optional, only for truly global routing notes or caveats>
```

Rules:
- Keep the hub compact.
- `File` paths MUST be repo-root-relative.
- Every linked sibling file MUST exist.
- Do not duplicate full flow sections in the hub when the doc is split.

### `docs/DATAFLOW-<area>.md` child

Each child file MUST:
- start with `# Data flows — <Area>`
- include a short note pointing back to `docs/DATAFLOW.md`
- keep the original flow-section structure from `docs/dataflow.md`
- include a local `## Flow index` for the flows in that file

### Unsplit case

If the document remains unsplit, keep the original full format:
- `docs/PATTERNS.md` stays in the format from `docs/patterns.md`
- `docs/DATAFLOW.md` stays in the format from `docs/dataflow.md`
- no sibling files should remain on disk for that family

---

## Final checks

Before finishing, verify:

1. Every published content file is within the target budget or has a brief hub note explaining
   why a tighter cohesive split would be misleading.
2. The hub tells the reader which child file to open first for a given editing area.
3. All sibling references are repo-root-relative and point to real files.
4. No stale sibling file remains on disk without a matching hub entry.
5. Every detailed pattern entry / flow section from the working draft still appears somewhere in
   the published family.
