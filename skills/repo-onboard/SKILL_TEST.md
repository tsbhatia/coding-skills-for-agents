---
name: repo-onboard-test
description: >
  Test harness for the repo-onboard skill. Runs the skill against a single module
  copied to a temp workspace, validates all output files and the focus chain, then
  cleans up. Invoke when the user says "run the testing of repo-onboard skill using <path>".
---

# repo-onboard Skill Test

Validates that the repo-onboard skill produces correct output without polluting real repos.

---

## Step 1 — Setup

### 1a. Accept inputs

Read the repo path from the user's message (e.g., `../example-service`). Resolve it to an
absolute path.

### 1b. Select the test module

Spawn a subagent to scan the repo and auto-select the smallest/simplest testable module:

```bash
# Count source files per top-level directory (excluding .git, build artifacts)
find <repo-path> -mindepth 1 -maxdepth 2 -type d \
  ! -path '*/.git*' ! -path '*/target*' ! -path '*/node_modules*' \
  ! -path '*/build*' ! -path '*/.gradle*' | \
  while read d; do echo "$(find "$d" -type f | wc -l) $d"; done | sort -n | head -20
```

Pick the directory with the fewest files that:
- Contains at least one source file
- Is not a test-only directory (skip dirs named `test`, `tests`, `__tests__`, `spec`)
- Has no nested submodules (no `pom.xml`, `go.mod`, `package.json`, or `Cargo.toml` inside)

If the repo is single-module (no subdirectories with build files), use the repo root as the
module. Record the selected module path and name.

### 1c. Create the temp workspace

```bash
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
TMPDIR="/tmp/repo-onboard-test-${TIMESTAMP}"
mkdir -p "${TMPDIR}/module"
```

Copy the selected module into the temp workspace, excluding large build artifacts:

```bash
rsync -a \
  --exclude='.git' \
  --exclude='target/' \
  --exclude='node_modules/' \
  --exclude='build/' \
  --exclude='.gradle/' \
  --exclude='dist/' \
  --exclude='__pycache__/' \
  "<selected-module-path>/" "${TMPDIR}/module/"
```

Record `TMPDIR` and the module name for use in the report.

---

## Step 2 — Run the Skill

Run the repo-onboard skill on `${TMPDIR}/module/` as the repo root.

- The skill writes all generated docs into `${TMPDIR}/module/` (relative to the repo root it
  receives)
- The focus chain is written to `${TMPDIR}/module/docs/.repo-onboard-progress.md`
- The progress file should appear early, before the final document family is complete
- The orchestrator must keep dispatching subagents until the focus chain reaches a terminal
  state. A partial checkpoint with pending `[ ]` items is a failed run for this test.
- Do NOT change the skill or its output paths

When invoking the skill, pass `${TMPDIR}/module` as the repository path.

While the skill is running:

1. As soon as `${TMPDIR}/module/docs/.repo-onboard-progress.md` first appears, copy it to:
   - `${TMPDIR}/progress-snapshots/01-initial-progress.md`
2. After at least one module plan has been merged or a later phase item appears in the chain,
   copy the current progress file to:
   - `${TMPDIR}/progress-snapshots/02-midrun-progress.md`
3. If the runtime exposes user-visible heartbeat/progress messages, capture at least one sample in
   the test notes. The message should mention the active phase or batch and the progress-file path.
4. Optional interruption probe:
   - Only perform this if the client/runtime can actually stop and rerun the thread
   - Stop the run after `02-midrun-progress.md` exists
   - Re-run the skill against the same `${TMPDIR}/module`
   - After rerun, verify the final progress file contains no stale `[~]` items
   - If the runtime cannot interrupt safely, record `N-A` rather than failing the test

---

## Step 3 — Validate Outputs

After the skill completes, perform all checks below. Collect every result for the final report.

### 3a. File existence checks

Check that each required file exists in `${TMPDIR}/module/`:

| File | Required |
|------|----------|
| `AGENTS.md` | yes |
| `CLAUDE.md` | yes |
| `docs/ARCHITECTURE.md` | yes |
| `docs/PATTERNS.md` | yes |
| `docs/PATTERNS-*.md` | optional — required only when patterns are split |
| `docs/DATAFLOW.md` | yes |
| `docs/DATAFLOW-*.md` | optional — required only when data flows are split |
| `docs/DECISIONS.md` | yes |
| `docs/adr/` | conditional — required only when verified ADRs are present |
| `docs/GLOSSARY.md` | yes |

### 3b. Content quality checks

Read each file and verify the following. Record PASS/FAIL and a brief note for each check.

**AGENTS.md**
- Contains a section heading `Overview` (or `# Overview`)
- Contains a section heading `Tech stack` (or `## Tech stack`, case-insensitive)
- Contains a section heading `Commands` (case-insensitive)
- Contains a section heading `Conventions` (case-insensitive)
- Contains a section heading `Known landmines` (or `Known gotchas`, case-insensitive)
- If `CONTRIBUTING.md`, `CODEOWNERS`, or a PR template exists in the module: contains `## Contribution conventions`
- If ARCHITECTURE.md and the published PATTERNS docs contain sufficient task navigation content: contains `## Agent task guide`
- File is ≤300 lines
- Contains no absolute filesystem paths such as `/Users/...`

**CLAUDE.md**
- Contains the string `@AGENTS.md` (the import reference)
- Contains no absolute filesystem paths such as `/Users/...`

**docs/ARCHITECTURE.md**
- Contains a table with `Entry point` or `Entrypoint` in the header row
- Contains a table with `Module` or `Package` in the header row
- Contains a table with `Tech` or `Technology` or `Stack` in the header row
- Contains a Mermaid or ASCII component diagram (look for ` ```mermaid` or a block of `+---`/`┌─` box-drawing characters, or `-->` / `->` arrows in a code block)
- Contains no absolute filesystem paths such as `/Users/...`

**docs/PATTERNS.md family**
- If unsplit: `docs/PATTERNS.md` contains at least one pattern entry with `Status:` field
- If unsplit: `docs/PATTERNS.md` contains at least one `Evidence:` field
- If unsplit: `docs/PATTERNS.md` contains at least one fenced code block (` ``` `)
- If split: `docs/PATTERNS.md` contains `## Document map` and links to existing
  `docs/PATTERNS-*.md` files using repo-relative paths
- If split: the child files collectively contain at least one pattern entry with `Status:`,
  at least one `Evidence:`, and at least one fenced code block
- Every published patterns content file is ≤400 lines; split child files should normally be
  100-400 lines, while the hub may be shorter. If a content file exceeds 400, the hub must
  explain why a tighter cohesive split would mislead.
- Contains no absolute filesystem paths such as `/Users/...`

**docs/DATAFLOW.md family**
- If unsplit: `docs/DATAFLOW.md` contains a table acting as a flow index (look for a Markdown
  table with a `Flow` or `Name` column)
- If unsplit: `docs/DATAFLOW.md` contains at least one flow section with `Steps` or `Step`
  heading
- If unsplit: `docs/DATAFLOW.md` contains an ASCII diagram or Mermaid block (` ```mermaid`
  or lines with `-->` or `->` in a code block)
- If split: `docs/DATAFLOW.md` contains a `## Flow index` table and links to existing
  `docs/DATAFLOW-*.md` files using repo-relative paths
- If split: the child files collectively contain at least one flow section with a Steps
  heading and at least one ASCII/Mermaid diagram
- Every published data-flow content file is ≤400 lines; split child files should normally be
  100-400 lines, while the hub may be shorter. If a content file exceeds 400, the hub must
  explain why a tighter cohesive split would mislead.
- Contains no absolute filesystem paths such as `/Users/...`

**docs/DECISIONS.md**
- Contains a table (decision timeline or category table — any Markdown table with `|`)
- Contains no absolute filesystem paths such as `/Users/...`

**docs/adr/*.md** — for each ADR file found:
- Contains `Status:` field (YAML front-matter or inline)
- Contains a Y-statement (look for "We decided to" or "In order to" or `y-statement` or `Y-statement`)
- Contains an `Evidence` section
- Contains `## Context` section
- Contains `## Considered Options` section
- Contains `## Decision` section
- Contains `## Consequences` section
- Contains no absolute filesystem paths such as `/Users/...`

If no ADR files are found:
- PASS if `docs/DECISIONS.md` contains `Decision candidates (unverified)` or an explicit note
  that no verified ADRs were supported by code evidence
- FAIL otherwise

**docs/GLOSSARY.md**
- Contains a Markdown table with evidence-backed term entries (3+ rows is preferred, but fewer is acceptable for very small modules if there are no placeholder/example rows)
- Terms appear to be in alphabetical order (first letter of first term ≤ first letter of last term)
- Contains no absolute filesystem paths such as `/Users/...`

### 3c. Focus chain checks

Read `${TMPDIR}/module/docs/.repo-onboard-progress.md`:

| Check | Pass condition |
|-------|---------------|
| Focus chain file created | File exists |
| Module plan includes `VALIDATION_TIER` | String `VALIDATION_TIER:` present in `## MODULE PLANS` |
| Contains `## FOCUS CHAIN` header | String present |
| No phases stuck at `[~]` | No line matches `- [~]` |
| No unresolved failures | No line matches `- [?]` |
| Phase 0a appears | Line contains `0a` |
| Phase 0b appears | Line contains `0b` |
| Phases 1–5b appear | Lines containing `Phase 1`, `Phase 2`, `Phase 3`, `Phase 4`, `Phase 5`, and `Phase 5b` all present |
| All phases complete | Every phase line is marked `[x]` (no `[ ]` or `[~]` remaining) |

If chunk rows appear in `## MODULE PLANS`, every `est. ~<N>k tokens` entry must be `<= 20k`.
Any chunk estimate above `20k` is a FAIL for this test run.

Treat any run that stops with a readable "next item" handoff while these checks are not all PASS
as a failure. A persisted checkpoint is allowed only for interruption recovery, not as the final
outcome of the test run.

### 3d. Runtime visibility checks

Read the snapshot files from Step 2:
- `${TMPDIR}/progress-snapshots/01-initial-progress.md`
- `${TMPDIR}/progress-snapshots/02-midrun-progress.md`

| Check | Pass condition |
|-------|---------------|
| Initial progress snapshot captured | `01-initial-progress.md` exists |
| Mid-run progress snapshot captured | `02-midrun-progress.md` exists |
| Progress file appeared before final docs | `01-initial-progress.md` exists and was captured before all required output docs existed |
| Initial snapshot contains run metadata | `01-initial-progress.md` contains `## RUN METADATA` |
| Initial snapshot contains focus chain skeleton | `01-initial-progress.md` contains `## FOCUS CHAIN` plus `0a` and `0b` lines |
| Mid-run snapshot shows incremental progress | `02-midrun-progress.md` contains either a populated `## MODULE PLANS` block or at least one phase item beyond `0b` |
| No final-only visibility | The only observed progress artifact is not the terminal progress file |
| Heartbeat observed or inferred | PASS if a runtime heartbeat message was captured; otherwise INFERRED-PASS if the two snapshots prove visible intermediate on-disk progress |

If the test runner can record timestamps, include them in the notes for the two snapshots.

### 3e. Interruption recovery checks

This section is conditional.

If the optional interruption probe from Step 2 was performed:

| Check | Pass condition |
|-------|---------------|
| Recovery probe executed | Rerun was attempted against the same temp workspace |
| No stale in-progress items after rerun | Final progress file contains no `- [~]` lines |
| Run resumed to terminal state | Final progress file contains no `- [ ]`, `- [~]`, or `- [?]` lines |

If the runtime cannot interrupt or resume safely:
- Mark this whole section `N-A`
- Record the exact runtime limitation, for example: `Ctrl+C not available in TUI for this thread type`

### 3f. Subagent usage check (inferred)

This cannot be directly observed from files. Mark as INFERRED-PASS if:
- The focus chain completed all phases (all `[x]`)
- Generated files exist in the temp dir (not the original repo)
- No evidence of an early-stop handoff remains in the chain (no pending `[ ]`, in-progress `[~]`,
  or blocking `[?]` items)

Note in the report: "Subagent orchestration inferred from focus chain completion. Direct
observation is not available."

---

## Step 4 — Report

Print the following report to the user:

```markdown
# repo-onboard Skill Test Report
Date: <timestamp>
Repository: <absolute path to source repo>
Module tested: <module name> (<relative path within repo>)
Temp workspace: /tmp/repo-onboard-test-<timestamp>/

## File Existence
| File | Status |
|------|--------|
| AGENTS.md | PASS / FAIL |
| CLAUDE.md | PASS / FAIL |
| docs/ARCHITECTURE.md | PASS / FAIL |
| docs/PATTERNS.md | PASS / FAIL |
| docs/PATTERNS-*.md (when split) | PASS / FAIL / N-A |
| docs/DATAFLOW.md | PASS / FAIL |
| docs/DATAFLOW-*.md (when split) | PASS / FAIL / N-A |
| docs/DECISIONS.md | PASS / FAIL |
| docs/adr/ (when required) | PASS / FAIL |
| docs/GLOSSARY.md | PASS / FAIL |

## Content Quality
| Check | Status | Notes |
|-------|--------|-------|
| AGENTS.md: has Overview section | PASS / FAIL | |
| AGENTS.md: has Tech stack section | PASS / FAIL | |
| AGENTS.md: has Commands section | PASS / FAIL | |
| AGENTS.md: has Conventions section | PASS / FAIL | |
| AGENTS.md: has Known landmines section | PASS / FAIL | |
| AGENTS.md: ≤300 lines | PASS / FAIL | <N> lines |
| AGENTS.md: repo-relative paths only | PASS / FAIL | |
| CLAUDE.md: contains @AGENTS.md reference | PASS / FAIL | |
| CLAUDE.md: repo-relative paths only | PASS / FAIL | |
| ARCHITECTURE.md: entry points table | PASS / FAIL | |
| ARCHITECTURE.md: modules/packages table | PASS / FAIL | |
| ARCHITECTURE.md: tech stack table | PASS / FAIL | |
| ARCHITECTURE.md: component diagram | PASS / FAIL | |
| ARCHITECTURE.md: repo-relative paths only | PASS / FAIL | |
| PATTERNS family: hub or standalone structure valid | PASS / FAIL | |
| PATTERNS family: detailed entries present | PASS / FAIL | |
| PATTERNS family: size budget respected | PASS / FAIL | |
| PATTERNS family: repo-relative paths only | PASS / FAIL | |
| DATAFLOW family: hub or standalone structure valid | PASS / FAIL | |
| DATAFLOW family: detailed flows present | PASS / FAIL | |
| DATAFLOW family: size budget respected | PASS / FAIL | |
| DATAFLOW family: repo-relative paths only | PASS / FAIL | |
| DECISIONS.md: contains table | PASS / FAIL | |
| DECISIONS.md: repo-relative paths only | PASS / FAIL | |
| ADR files: Evidence section | PASS / FAIL | <N> ADRs checked |
| ADR files: Status field | PASS / FAIL | <N> ADRs checked |
| ADR files: Y-statement | PASS / FAIL | |
| ADR files: Context section | PASS / FAIL | |
| ADR files: Considered Options section | PASS / FAIL | |
| ADR files: Decision section | PASS / FAIL | |
| ADR files: Consequences section | PASS / FAIL | |
| ADR files: repo-relative paths only | PASS / FAIL | |
| GLOSSARY.md: table with ≥3 entries | PASS / FAIL | |
| GLOSSARY.md: alphabetical order | PASS / FAIL | |
| GLOSSARY.md: repo-relative paths only | PASS / FAIL | |

## Focus Chain
| Check | Status | Notes |
|-------|--------|-------|
| Focus chain file created | PASS / FAIL | |
| Contains ## FOCUS CHAIN header | PASS / FAIL | |
| No phases stuck at [~] | PASS / FAIL | |
| No unresolved failures [?] | PASS / FAIL | |
| Phase 0a present | PASS / FAIL | |
| Phase 0b present | PASS / FAIL | |
| Phases 1–5b all present | PASS / FAIL | |
| All phases marked [x] | PASS / FAIL | |

## Runtime Visibility
| Check | Status | Notes |
|-------|--------|-------|
| Initial progress snapshot captured | PASS / FAIL | |
| Mid-run progress snapshot captured | PASS / FAIL | |
| Progress file appeared before final docs | PASS / FAIL | |
| Initial snapshot has run metadata | PASS / FAIL | |
| Initial snapshot has focus chain skeleton | PASS / FAIL | |
| Mid-run snapshot shows incremental progress | PASS / FAIL | |
| No final-only visibility | PASS / FAIL | |
| Heartbeat observed or inferred | PASS / FAIL / INFERRED-PASS | |

## Interruption Recovery
| Check | Status | Notes |
|-------|--------|-------|
| Recovery probe executed | PASS / FAIL / N-A | |
| No stale [~] items after rerun | PASS / FAIL / N-A | |
| Run resumed to terminal state | PASS / FAIL / N-A | |

## Subagent Usage
| Check | Status | Notes |
|-------|--------|-------|
| Orchestration inferred from focus chain | INFERRED-PASS / INFERRED-FAIL | Subagent spawning not directly observable |

## Overall Result: PASS / FAIL

## Issues Found
(list only if there are failures)
- Issue: <description>
  Suggested Fix: <recommendation>
```

The overall result is **PASS** only if:
- every File Existence check is PASS
- every Focus Chain check is PASS
- every Runtime Visibility check is PASS or INFERRED-PASS
- Interruption Recovery is PASS or N-A
- no more than 2 Content Quality checks are FAIL

Otherwise the result is **FAIL**.

---

## Step 5 — Cleanup

```bash
# Remove the temp workspace
rm -rf "${TMPDIR}"
```

Report to the user:
- "Temp workspace `${TMPDIR}` deleted."
- "Progress file `${TMPDIR}/module/docs/.repo-onboard-progress.md` was validated before cleanup."
