---
name: fix-static-analysis
description: >
  Investigate and resolve Java static analysis build failures by following the
  conventions already established in the repo. Use this skill when Maven fails
  due to PMD, Checkstyle, SpotBugs, FindBugs-era config, or another project
  static-analysis plugin and you need to decide whether to fix the code or add
  a narrowly scoped suppression. The skill first reads build output and project
  config, then checks existing exclusion and suppression patterns, then searches
  adjacent code for established fix-vs-suppress conventions, applies the
  smallest matching resolution, and verifies the result. Trigger on: "fix PMD
  failure", "checkstyle violation", "spotbugs error", "static analysis failed",
  "suppress or fix this warning", "resolve lint build failure".
---

# Fix Static Analysis

## Goal

Resolve Java static-analysis failures by matching the repo's existing behavior.
Prefer evidence from this codebase over generic style advice.

This skill owns:

- parsing build output or user-supplied error details
- discovering analyzer config, exclusion files, and inline suppressions
- choosing the preferred suppression target before editing code
- deciding suppress-vs-fix from local evidence first
- using a compact common-rule catalog only when repo evidence is thin
- applying the smallest targeted change
- verifying the resolution with Maven

This skill does **not** own:

- Maven execution details: load and use `mvn-build-help`
- unrelated cleanup or refactors
- broad config weakening such as disabling a rule globally

## Core Policy

1. Follow the project, not the textbook.
2. Never assume the example syntax in this skill is the active syntax in the repo.
3. Treat every hard-coded rule name, log line, annotation, XML element, and
   comment marker in this skill as an **example**, unless the repo proves it is
   actually in use.
4. Every fix or suppression must cite concrete evidence:
   file path, line, config entry, or adjacent example.
5. If a wired suppression file exists, prefer adding the exception there rather
   than adding an inline annotation or comment, unless inline suppression is the
   demonstrated project norm for that analyzer and file type.
6. Verify the result before reporting success.

## What Is In This Skill

- `parse-errors.md` - normalize build output or a user-specified rule into an `ERROR_BATCH`
- `analyze-exclusions.md` - inspect suppression files, plugin config, and inline suppressions
- `find-adjacent-patterns.md` - determine whether nearby code fixes or suppresses the same issue
- `apply-resolution.md` - apply the smallest matching fix or suppression
- `verify-resolution.md` - rerun the narrowest relevant Maven validation
- `report-blocker.md` - produce a structured blocker report when evidence is insufficient
- `references/tool-suppression-syntax.md` - examples of analyzer suppression mechanisms
- `references/exclusion-file-discovery.md` - where to look for config and suppression files
- `references/common-pmd-rules.md` - fallback catalog for common PMD rules
- `references/common-checkstyle-rules.md` - fallback catalog for common Checkstyle rules
- `references/common-spotbugs-rules.md` - fallback catalog for common SpotBugs rules
- `agents/openai.yaml` - UI metadata

## Supported Analyzers

Primary support:

- PMD
- Checkstyle
- SpotBugs
- FindBugs-era naming and config when the project still uses it

Fallback support:

- Any project-specific analyzer or analyzer alias discovered from the build log
  or `pom.xml`

Do not special-case `CMD` as a guaranteed tool. If the build log uses `CMD` or
another unfamiliar name, treat it as a project-specific analyzer label and
discover its real config and suppression mechanism from the repo.

## Routing

Choose one entry mode:

| Situation | Entry |
|---|---|
| Build log or failure report is available | `parse-errors.md` from build output |
| User names a rule, file, or analyzer directly | `parse-errors.md` in targeted mode |
| User only says "fix static analysis" with no details | ask for the failing log or locate the latest build output before proceeding |

## Pre-Flight

1. Confirm the repo is Maven-based.
2. Load `mvn-build-help`. If unavailable, stop.
3. Gather one of:
   - raw build output
   - a build report file
   - analyzer name + rule + file path
4. Locate the repo root and the relevant module.
5. If multiple errors exist, group them by `(tool, rule, file_type, module)`.

## Workflow

Run these docs in order:

1. `parse-errors.md`
2. `analyze-exclusions.md`
3. `find-adjacent-patterns.md`
4. Load the matching `references/common-*.md` file only if local evidence is mixed or thin
5. `apply-resolution.md`
6. `verify-resolution.md`
7. `report-blocker.md` only if the result is still uncertain or verification fails

## Decision Order

Use this priority order for each error group:

1. Existing exclusion-file or inline suppression pattern for the same analyzer,
   rule, and file type
2. Adjacent-code evidence showing the repo usually fixes the issue
3. Adjacent-code evidence showing the repo usually suppresses the issue
4. Common-rule catalog guidance
5. Blocker report to the user

Local repo evidence outranks the common-rule catalog.

## Batch Handling

When multiple failures are present:

- apply one policy per `(tool, rule, file_type, module)` group
- resolve high-confidence groups first
- prefer one verification run after a coherent batch of high-confidence edits
- stop and escalate when a low-confidence group would require guessing

Use `focus-chain` only when the batch is large enough that resumable tracking is
materially useful.

## Guardrails

- Never edit generated code. Escalate to generator config instead.
- Never suppress more than the specific rule unless the repo already does that.
- Never add an inline suppression just because the analyzer supports one. If a
  wired suppression file exists, use it by default unless the codebase clearly
  prefers inline suppression for that analyzer and file type.
- Never assume Checkstyle comment markers such as `CHECKSTYLE:OFF` are active.
  Discover the configured markers first.
- Never assume a PMD or SpotBugs exclusion file path from this skill's examples.
  Discover the actual files from `pom.xml`, parent POMs, and module config.
- Never change test behavior merely to satisfy a static-analysis rule. If the
  behavior is intentional and the repo suppresses similar cases in tests, follow
  that pattern.
- Never remove or weaken a rule globally unless the user explicitly asks.
- Keep the change minimal and local.

## Output Summary

Report:

- analyzer, rule, file, and module
- whether you fixed or suppressed
- if suppressed, whether it went into a shared suppression file or inline and where
- the concrete evidence you followed
- the verification command used
- whether verification passed
- any remaining blockers or follow-up items
