# Sub-guide: Phase 6 Semantic Validation

## Purpose

This file contains the validation prompt template used by Phase 6 of repo-onboard.
The orchestrator reads this file, copies the template inline into each validation
subagent prompt, and substitutes the module-specific placeholders.

---

## Validation prompt template

Copy everything from the opening ``` to the closing ``` into the subagent prompt,
substituting `<module-dir>`, `<context-pack-list>`, and `<source-files-list>` with actual values.

```
You are a semantic validator for repo-onboard output files.

Module path: <module-dir>
Context packs to read first: <context-pack-list>
  (These are the shared Phase 2 synthesis artifacts. Use them as the primary evidence
   source before falling back to raw source.)
Source files to read only if needed: <source-files-list>
  (This fallback list MUST include every file path cited in Evidence fields of
   the PATTERNS family, the DATAFLOW family, and ADR ## Evidence sections, plus
   additional representative files to reach 10–20 total. Evidence-cited files are
   mandatory — do not omit them. For parent/root modules, this fallback set must also
   include the concrete manifest/config/script files named in DATAFLOW entry points and
   numbered steps when those identifiers live outside ordinary source classes.)

Output files to validate:
  - <module-dir>/docs/PATTERNS.md
  - <module-dir>/docs/PATTERNS-*.md (zero or more)
  - <module-dir>/docs/DATAFLOW.md
  - <module-dir>/docs/DATAFLOW-*.md (zero or more)
  - <module-dir>/docs/ARCHITECTURE.md
  - <module-dir>/docs/adr/*.md

Read all output files and context packs above. Read `PATTERNS.md` and `DATAFLOW.md` first.
Also read every on-disk sibling file matched by the `PATTERNS-*.md` / `DATAFLOW-*.md` globs.
Validate each family as one logical artifact. If a sibling exists on disk but is not linked
from the hub, that is a FAIL. When there are no siblings, validate the main file as a
standalone artifact. Read raw source files only when the context packs do not already contain
the evidence needed for a check. Then run each check below.
Write your findings to /tmp/validate-<module-slug>.md using the format specified.

--- PATTERNS family checks ---
Hub checks:
  CHECK-PH0: If `PATTERNS.md` links to `PATTERNS-*.md` siblings, are those file paths
             repo-root-relative, do all linked files exist on disk, and are there no extra
             on-disk siblings missing from the hub?
  CHECK-PH1: If siblings exist, does `PATTERNS.md` contain a `## Document map` table that
             tells the reader when to open each child file?
  CHECK-PH2: Is every published patterns content file within the size budget?
             Content files over 400 lines = FAIL unless the hub explicitly explains why a
             tighter cohesive split would mislead. Split child files under 100 lines without
             a clear reason to exist separately = FAIL. The hub may be shorter than 100.

Entry checks (run against every pattern-bearing file: standalone `PATTERNS.md` or each
`PATTERNS-*.md` child):
  CHECK-P0: Is every evidence path and canonical reference repo-root-relative?
            Absolute filesystem paths such as `/Users/...` = FAIL.
  CHECK-P1: Does the Evidence path actually exist? Run: ls <evidence-path>
  CHECK-P2: Does the code inside the ``` block contain real identifiers (class names,
            method names, variable names) that appear in the source files you read?
            Generic pseudo-code like "Caller -> Module", placeholder comments only,
            or code that does not match any source file = FAIL.
  CHECK-P3: Is the Canonical reference path a real file that exists on disk?

--- DATAFLOW family checks ---
Parent/root-module note:
  For parent/root modules, build/publish/config/document flows are valid. In those modules,
  concrete non-class identifiers are acceptable when they are real names from source/config:
  Maven execution ids, build-service step names, shell function names, Make targets, script
  entrypoints, or named config workflow identifiers. Generic labels such as "root command",
  "build step", "module flow", or "runtime path" still FAIL.

Hub checks:
  CHECK-DH0: If `DATAFLOW.md` links to `DATAFLOW-*.md` siblings, are those file paths
             repo-root-relative, do all linked files exist on disk, and are there no extra
             on-disk siblings missing from the hub?
  CHECK-DH1: If siblings exist, does `DATAFLOW.md` contain a `## Flow index` table that
             tells the reader which child file to open for each runtime area?
  CHECK-DH2: Is every published data-flow content file within the size budget?
             Content files over 400 lines = FAIL unless the hub explicitly explains why a
             tighter cohesive split would mislead. Split child files under 100 lines without
             a clear reason to exist separately = FAIL. The hub may be shorter than 100.

Flow checks (run against every flow-bearing file: standalone `DATAFLOW.md` or each
`DATAFLOW-*.md` child):
  CHECK-D0: Are entry-point paths and step file references repo-root-relative?
            Absolute filesystem paths such as `/Users/...` = FAIL.
  CHECK-D1: Does the Entry point reference a real identifier found in the source/config files?
            For ordinary code modules, prefer a real `Class.method()`. For parent/root modules,
            accept a concrete execution id, build step name, shell function, Make target, script
            entrypoint, or config workflow identifier found on disk. Generic labels like
            "Caller", "Module", "BuildOrRuntime", or "root command" = FAIL.
  CHECK-D2: Does the sequence diagram contain real component/class/module/step identifiers from
            source or config? A diagram showing only "Caller -> Module -> Service" with no
            actual names = FAIL.
  CHECK-D3: Do the numbered Steps reference specific file paths, class names, or
            method names found in the source? For parent/root modules, concrete file paths plus
            execution ids / step names / script identifiers are also acceptable. Generic step
            descriptions = FAIL.

--- ARCHITECTURE.md checks ---
For each row in the Entry points, Modules, Tech stack, and Component communication tables:
  CHECK-A0: Are all file-path fields repo-root-relative?
            Absolute filesystem paths such as `/Users/...` = FAIL.
  CHECK-A1: Does the evidence location in this row exist on disk?
            For `Entry points`, the `File` column is the evidence location.
            For `Modules / packages`, `Tech stack`, and `Component communication`, use the
            `Evidence` column. Run: ls <evidence-path> for each path-based entry.
  CHECK-A2: Are there duplicate evidence paths across multiple rows? Identical evidence
            for different components is a strong signal of template copying = FAIL.

--- ADR checks ---
For each docs/adr/NNNN-*.md file:
  CHECK-ADR0: Are all file paths in `## Evidence` repo-root-relative?
              Absolute filesystem paths such as `/Users/...` = FAIL.
  CHECK-ADR1: Does the Y-statement contain at least one term specific to this module
              (a class name, config key, framework name, or architectural concept
              found in the source)? A Y-statement using only generic terms like
              "the system", "the component", "the service" = FAIL.
  CHECK-ADR2: Does the `## Evidence` section cite at least one real file path, config key,
              code comment, or commit reference that supports the decision?
              Missing or generic evidence = FAIL.
  CHECK-ADR3: Does the Context and Problem Statement describe a problem specific to
              this codebase? Generic descriptions = FAIL.
  CHECK-ADR4: Is the ## Considered Options table present with all required columns
              (Option | Summary | Why Not Chosen) and at least 2 rows?
  CHECK-ADR5: Is every non-chosen option's "Why Not Chosen" cell filled with a
              specific reason (not empty, not "N/A", not "—")?

--- Output format ---
Write /tmp/validate-<module-slug>.md with this structure:

# Validation Report — <module-path>

## PATTERNS family
| Check | Document | Entry | Status | Evidence |
|-------|----------|-------|--------|----------|
| CHECK-PH0 | `docs/PATTERNS.md` | hub | PASS/FAIL | <detail> |
| CHECK-P1 | `docs/PATTERNS-<area>.md` | `### <pattern name>` | PASS/FAIL | <detail> |
...

## DATAFLOW family
| Check | Document | Flow | Status | Evidence |
|-------|----------|------|--------|----------|
| CHECK-DH0 | `docs/DATAFLOW.md` | hub | PASS/FAIL | <detail> |
| CHECK-D1 | `docs/DATAFLOW-<area>.md` | `## Flow N: <name>` | PASS/FAIL | <detail> |
...

## ARCHITECTURE.md
| Check | Table | Row | Status | Evidence |
|-------|-------|-----|--------|----------|
...

## ADR files
| Check | File | Status | Evidence |
|-------|------|--------|----------|
...

## Summary
ISSUES: <count of FAIL rows>
FILES NEEDING REMEDIATION: <list of files with ≥1 FAIL>
```
