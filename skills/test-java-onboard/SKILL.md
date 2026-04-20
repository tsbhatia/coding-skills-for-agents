---
name: test-java-onboard
description: >
  Ensure the project is correctly configured for Java unit testing
---

# Java Test Onboarding (Maven)

## Goal
Help an agent quickly get a Maven-based Java repo into a state where:

- Maven test lifecycle goals (`test`, `verify`, and/or `clean install`) run reliably in CI/batch mode
- unit tests execute (typically via Surefire + JUnit)
- (optional) JaCoCo code coverage is configured and reporting

## Single-operation rule (important)

When you use this skill, you must do **exactly one** of the operations below (diagnose build issues, fix build issues, or configure JaCoCo), following the corresponding doc **as written**.

Do **not** chain operations in a single run.

After completing the chosen operation, **stop** and ask the user whether to proceed with another operation.

## What’s in this skill folder

- **Build diagnostics prompt:** `find-build-issues.md`
- **Build remediation prompt:** `fix-build-issues.md`
- **JaCoCo configuration prompt:** `fix-jacoco.md`
- **Required Maven helper skill:** `mvn-build-help` (must be used for all Maven build execution)
- **External entry-point prompts:** `docs/prompt-find-build-errors.md`, `docs/prompt-fix-build-issues.md`, `docs/prompt-fix-jacoco.md` — thin wrapper prompts for invoking this skill from external agent tools (e.g. Cursor, Cline). These instruct an external agent to invoke the skill and summarize results; they are not the skill implementation itself.

`mvn-build-help` provides polling/status build helpers and writes poll-friendly status/artifact files alongside build output logs.

## When to use

Use this skill when you need to onboard a Java/Maven repo for testing, for example:

- the build fails before/while running tests
- tests are not being discovered/executed
- JaCoCo is missing/misconfigured
- Surefire/JDK module access flags (`argLine`) are breaking coverage or tests

## Inputs an agent should gather (ask if missing)

1. **Repo root** (assume current workspace if not provided)
2. **Which operation to run** (pick one):
   - A) Diagnose build issues
   - B) Fix build issues
   - C) Configure JaCoCo coverage
3. **Expected Maven goals / phases** (if known): `test`, `verify`, `clean install`, plus any required profile flags, etc.
4. **Java version** target (if known)

If the user didn’t specify the operation, ask one question: _“Which one should I do next: (A) diagnose build issues, (B) fix build issues, or (C) configure JaCoCo?”_

## Outputs / artifacts (what the agent should produce)

Depends on the operation you chose:

- **A) Diagnose build issues** → write a diagnostic report to `docs/build-report.md` (includes Focus Chain)
- **B) Fix build issues** → update `docs/build-report.md` (check off exactly one Focus Chain item) + include what changed + how it was validated
- **C) Configure JaCoCo** → describe what POM(s) changed + how coverage was verified (paths under `target/`)

Temporary build logs should stay in `/tmp/*.tmp` and should **not** be committed.

## How an AI agent should use this skill (pick exactly one operation)

### Pre-flight (always)

1. Confirm this is a Maven repo (`pom.xml` exists).
2. Prefer batch mode (`-B`).
3. Load and use `mvn-build-help` for build execution.

If `mvn-build-help` is unavailable, **stop immediately** and report that this skill cannot proceed without it.

If it’s not Maven-based, stop and report that this skill assumes Maven.

### Operation A — Diagnose build issues (no fixes)

Follow **`find-build-issues.md`**.

Hard requirements from that doc:

- Run builds via **`mvn-build-help`** (wait/poll operation).
- If you can’t reliably stream stdout, poll the `*.status` file written by the helper.
- **Do not read/grep the build output file until the `DONE` line appears.**
- Output the report to `docs/build-report.md`.
- **Do not fix anything** in this operation.

Stop after the report is written.

### Operation B — Fix build issues (exactly one Focus Chain item)

Follow **`fix-build-issues.md`**, but **stop after completing the first unchecked Focus Chain item**.

Guardrails:

- `docs/build-report.md` is the source of truth; keep the Focus Chain at the top.
- Fix **one** item, validate with a rebuild, then mark it `[x]`.
- **A green build (exit=0) does not mean the Focus Chain is complete.** If `[WARN]` or `[SOFT]` items remain unchecked, treat the first one as the active target and fix it. Do not declare the work done just because the build passes.
- When the active item is a `[WARN]` (e.g., duplicate plugin declaration, legacy static analysis warning), success means the warning no longer appears in the build output — not just that the build exits 0.
- Retry up to **3–5 times** per item: use 3 attempts when you are making no progress, up to 5 when you are making measurable progress (warning count decreasing, error changing, partial success).

If there is no `docs/build-report.md` yet, stop and ask the user to run Operation A first (or run it yourself, but that would be a separate operation).

Stop after the single item is validated and checked off.

### Operation C — Configure JaCoCo coverage

Follow **`fix-jacoco.md`**.

If the JaCoCo verification build fails for reasons that appear unrelated to coverage configuration (i.e., pre-existing compilation/dependency failures), stop and recommend Operation A (diagnose) next.

Stop after:

- POM updates are made
- a verification build has been run
- you’ve confirmed JaCoCo report output under relevant `target/` directories

## Conventions / defaults

- Tests: prefer **JUnit 5** unless the repo clearly uses another version.
- Maven: always use `-B` (batch mode).
- Build execution must be delegated to **`mvn-build-help`**.
- Be explicit about what you changed and why; keep changes minimal and localized.


