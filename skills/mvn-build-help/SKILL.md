---
name: mvn-build-help
description: >
  Shared Maven build helper skill that other skills must use for all Maven
  build execution. Provides a polling wrapper around mvn that emits stable
  status lines and pre-filtered artifact files (errors, summary, warnings).
  Caller skills must not invoke mvn directly — always delegate to this skill.
  Use this skill whenever any Maven build needs to be run, whether for
  compilation, testing, verification, or any other Maven lifecycle goal.
---

# Maven Build Help

## Goal
Provide a dedicated, reusable Maven build helper that other skills delegate to for all build execution. This keeps build polling, output filtering, and status reporting consistent across skills.

## Current operation support

This skill currently supports one operation:

- **Wait/poll Maven build execution** via `scripts/mvn-build-wait.sh`

Additional helper operations can be added here later without changing caller skills.

## Required usage policy for caller skills

- If a caller skill requires Maven build execution, it **must** delegate to `mvn-build-help`.
- If this skill cannot be found or invoked, caller skills must **stop** and report that they cannot continue.
- Caller skills must not invoke `mvn` directly.

## Toolchain and sandbox policy

- First inspect the current shell toolchain with `java -version` and `JAVA_HOME`.
- If the JDK version required by the current project is already available on `PATH` or through the existing `JAVA_HOME`, use it as-is.
- Do **not** hardcode versioned SDKMAN paths or other home-directory JDK paths when the current shell already resolves the required project JDK.
- If an absolute `JAVA_HOME` is required for stability, prefer the existing `JAVA_HOME` value or a stable symlink such as `.../java/current`, not a version-pinned home-directory path discovered ad hoc.
- Prefer `-Dmaven.repo.local` pointing at `/tmp/...` or another writable in-sandbox path when repeated Maven commands are expected. This avoids unnecessary permission prompts for writes to `~/.m2`.
- Prefer commands that stay inside the workspace or writable temporary roots before requesting escalation.
- If escalation is still unavoidable, front-load the recurring approval with the exact command family you expect to reuse, rather than discovering it one failing task at a time.

## Locating the script

The script is at `<skill-base-dir>/scripts/mvn-build-wait.sh`, where `<skill-base-dir>` is the directory containing this SKILL.md file. When Claude reads this skill, it knows the base directory and can construct the full path.

## Script contract

Usage:

```bash
<skill-base-dir>/scripts/mvn-build-wait.sh <output_file> <poll_interval_seconds> -- <mvn args...>
```

Example:

```bash
/path/to/mvn-build-help/scripts/mvn-build-wait.sh /tmp/build.tmp 30 -- clean install
```

**Notes:**
- The script always appends `-B` (batch mode) — do not include it in `<mvn args>`.
- Maven runs in the **current working directory** at the time the script is called. To build a specific module or subproject, either `cd` to that directory first or pass `-f <path/to/pom.xml>` in the mvn args.
- Prefer `-f <module>/pom.xml` plus `-Dmaven.repo.local=/tmp/<repo-name>-m2` when the root reactor is incomplete or when local-repo writes would otherwise trigger approvals.

Stdout status lines:

- `RUNNING   <elapsed>s`
- `DONE      exit=<code> elapsed=<seconds>s lines=<n> output=<file> errors=<file> summary=<file> warnings=<file>`

Generated artifacts (sibling files to `<output_file>`):

- `<output_file>.status` — current status; safe to poll from another process
- `<output_file>.errors` — actionable errors (capped at 400 lines)
- `<output_file>.summary` — reactor summary and build outcome (typically 15–40 lines)
- `<output_file>.warnings` — warning lines (capped at 400 lines)

## Guardrails

- Only treat a build as complete when `DONE` appears (stdout or status file).
- Use `exit=` from `DONE` as the source of truth for success/failure.
- Do not inspect the main output log before `DONE` is available.
