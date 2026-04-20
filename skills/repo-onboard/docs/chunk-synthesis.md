# Sub-guide: Shared chunk synthesis for Phases 2-5

## Goal

Read a chunk's code **once**, extract a reusable fact set **once**, and use that fact set to
write all chunk-scoped onboarding artifacts needed by Phases 2-5.

This guide is internal orchestration support for `repo-onboard`. It does **not** change any
final user-facing file formats. It defines:
- the shared reading strategy
- the reusable context-pack artifact
- the bundled outputs written from one analysis pass
- when a targeted source re-read is allowed

---

## Repo-relative path rule

Every path emitted by this workflow MUST be **relative to the repository root**.

Applies to:
- source file lists
- evidence paths
- canonical references
- code locations
- output file paths mentioned in receipts
- context-pack contents
- validation reports

Never emit:
- absolute filesystem paths such as `/Users/...`
- `file://` URIs
- paths relative only to the current subdirectory when a repo-root-relative path is available

If the orchestrator supplies a repo root for execution, use it only to read/write files. Do
not copy that absolute path into generated markdown.

---

## One-read rule

For Phases 2-5, the default unit of source analysis is **one chunk synthesis pass**:

- **Single-chunk module:** one module synthesis pass reads the module's source once and writes
  final `ARCHITECTURE.md`, `PATTERNS.md`, `DATAFLOW.md`, `DECISIONS.md`, ADRs, and
  `GLOSSARY.md`, plus one context pack.
- **Multi-chunk module:** one chunk synthesis pass per chunk reads that chunk's source once and
  writes:
  - one context pack
  - `docs/tmp/chunk-2-<module-slug>-<N>.md`
  - `docs/tmp/chunk-3a-<module-slug>-<N>.md`
  - `docs/tmp/chunk-3b-<module-slug>-<N>.md`
  - `docs/tmp/chunk-4-<module-slug>-<N>.md`
  - `docs/tmp/chunk-5-<module-slug>-<N>.md`

After the bundled synthesis pass completes, later phases should reuse those outputs rather than
re-reading the same source files.

---

## Reading strategy

Use a **structure-first, sample-first, expand-on-trigger** workflow.

### 1. Structure pass over the assigned file set

Do a lightweight scan over the full assigned file list to map:
- manifests and config files
- package/module/directory names
- entry points and routers
- exported/public types
- tests
- integration boundaries
- obvious domain terms, enums, events, and configuration keys

The purpose is to build the map of what exists, not to deeply read every file body.

### 2. Deep-read a stratified sample

Select a representative sample from the assigned chunk:
- 2-3 entry-point or handler files
- 2-3 service/use-case files
- 2-3 repository or persistence files
- 1-2 domain model/entity files
- 1-2 test files
- 1-2 config or error-handling files

If a category does not exist, note that explicitly and sample the next most informative files.

### 3. Expand only on evidence triggers

Read additional source files only when one of these triggers fires:
- a pattern candidate lacks enough repeated evidence
- a flow crosses a boundary and the next hop is unclear
- an ADR candidate has fewer than 2 independent evidence items
- a glossary alias or enum/state transition is ambiguous
- a sampled file references an unseen type or component that appears architecturally significant
- validation or remediation cannot be completed from the current context pack

Do not expand just because more files exist. Expand only to resolve a concrete evidence gap.

---

## Context pack

Write one reusable context pack for every chunk or single-chunk module.

Path:
- Single-chunk module: `docs/tmp/context-<module-slug>.md`
- Multi-chunk module: `docs/tmp/context-<module-slug>-<N>.md`

The context pack is an internal artifact. It is not a user-facing deliverable, but it is the
primary evidence source for aggregation, validation, and remediation.

### Context-pack requirements

- Every section uses repo-root-relative paths only.
- Record only evidence-backed facts.
- Include enough detail that later workers can render or fix downstream docs without re-reading
  the same source files in the normal path.
- If confidence is low, mark the item `[unverified — verify with team]`.

### Context-pack format

```markdown
# Context Pack — <module-path> — <chunk-id or single>

## Source manifest
- Module path: <module-path>
- Chunk id: <chunk-N | single>
- Files assigned: <semicolon-separated repo-relative paths>
- Files deeply read: <semicolon-separated repo-relative paths>
- Additional files expanded via evidence trigger: <semicolon-separated repo-relative paths or `none`>

## Entry points
| Type | File | Function / Class | Trigger | Evidence |
|------|------|------------------|---------|----------|
| ... | ... | ... | ... | ... |

## Components and boundaries
| Component | Path | Responsibility | Public interface | Depends on | Evidence |
|-----------|------|----------------|------------------|------------|----------|
| ... | ... | ... | ... | ... | ... |

## Runtime flows
| Flow | Entry point | Key participants | Persistence/output | Evidence |
|------|-------------|------------------|--------------------|----------|
| ... | ... | ... | ... | ... |

## Patterns
| Pattern | Status | Pattern type | Canonical reference | Supporting evidence |
|---------|--------|--------------|---------------------|--------------------|
| ... | ... | ... | ... | ... |

## Decision candidates
| Candidate | Evidence count | Evidence | Alternatives seen | Confidence |
|-----------|----------------|----------|-------------------|------------|
| ... | ... | ... | ... | ... |

## Glossary terms
| Term | Kind | Canonical name | Aliases | Code location | Evidence |
|------|------|----------------|---------|--------------|----------|
| ... | ... | ... | ... | ... | ... |

## Enums and states
| Enum | Value | Meaning | Entered from | Exits to | Evidence |
|------|-------|---------|-------------|---------|----------|
| ... | ... | ... | ... | ... | ... |

## Events and integrations
| Name | Topic / endpoint / queue | Producer | Consumer | Evidence |
|------|----------------------------|----------|----------|----------|
| ... | ... | ... | ... | ... |

## Validation-ready evidence
- Evidence paths: <semicolon-separated repo-relative file paths and config keys>
- Canonical identifiers: <semicolon-separated class names / methods / topics / tables / enums>
- Unresolved items:
  - <item>
```

---

## Bundled outputs

After the context pack is written, render all required outputs from it in the same worker run.

### Single-chunk module

Write:
- `docs/tmp/context-<module-slug>.md`
- `<module-dir>/docs/ARCHITECTURE.md`
- `<module-dir>/docs/PATTERNS.md`
- `<module-dir>/docs/DATAFLOW.md`
- `<module-dir>/docs/DECISIONS.md`
- `<module-dir>/docs/adr/NNNN-*.md` when verified decisions exist
- `<module-dir>/docs/GLOSSARY.md`

### Multi-chunk module

Write:
- `docs/tmp/context-<module-slug>-<N>.md`
- `docs/tmp/chunk-2-<module-slug>-<N>.md`
- `docs/tmp/chunk-3a-<module-slug>-<N>.md`
- `docs/tmp/chunk-3b-<module-slug>-<N>.md`
- `docs/tmp/chunk-4-<module-slug>-<N>.md`
- `docs/tmp/chunk-5-<module-slug>-<N>.md`

Every artifact written here must still obey the final guide for that artifact exactly.

---

## Rendering rules

- `ARCHITECTURE.md`: render from entry points, components, tech stack, config, and communication
  facts in the context pack.
- `PATTERNS.md`: render only patterns with evidence-backed classification.
- `DATAFLOW.md`: render only flows that can be traced from evidence in the context pack; if a
  flow termination is unclear, flag it explicitly rather than guessing.
- `DECISIONS.md` and ADRs: create ADRs only for candidates with 2+ independent evidence items.
- `GLOSSARY.md`: seed from context-pack terms, enums, events, integrations, and aliases.

Do not let one document invent facts for another. The context pack is the shared fact base.

---

## Self-audit before returning

Before reporting success:
- verify the context pack exists and all paths inside it are repo-root-relative
- verify every output file required by this bundled pass was written
- verify every evidence path cited in the written outputs appears in the context pack
- verify every class/method/topic/table name cited in outputs appears in the context pack
- fix any missing or inconsistent item while the source is still in context

Return only a short receipt with repo-relative output paths.

---

## Source re-read policy

After a context pack exists, later workers MUST prefer:
1. final generated docs
2. chunk intermediates
3. the context pack

Only re-read raw source when:
- the context pack is missing
- the context pack does not contain the evidence needed for validation or remediation
- a file changed after the context pack was written
- a failing issue points to a path or identifier absent from the context pack

Raw source re-read is the exception path, not the normal path.
