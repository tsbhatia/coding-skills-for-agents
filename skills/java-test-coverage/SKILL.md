---
name: java-test-coverage
description: >
  Analyze JaCoCo coverage reports to identify undertested Java classes and
  implement unit tests one class at a time. This skill owns JaCoCo-driven target
  selection, Maven validation, and coverage-plan bookkeeping. When available,
  it should use `code-unit-test-impl` as the source of truth for the actual
  craft of writing good tests.
  Trigger on: "add unit tests", "improve coverage", "jacoco coverage gaps", "which classes need tests",
  "write tests for X", "implement coverage for X module", "coverage plan", "analyze coverage".
---

# Java Test Coverage

## Goal

Help an agent systematically identify Java classes that lack adequate unit test
coverage and implement tests for them one class at a time.

This skill owns Java + JaCoCo orchestration:

- choosing the next Java class from JaCoCo results
- verifying coverage with Maven and JaCoCo
- maintaining `docs/unit-test-coverage-plan.md`

This skill does **not** own generic test craft. The canonical guidance for test
quality, mocking, behavior-focused assertions, and Java-specific test-writing
rules lives in `code-unit-test-impl` when that skill is available. If it is not
available, use the abbreviated fallback quality bar in `implement-coverage.md`.

Coverage targets: **90% line coverage, 80% branch coverage**.

Exemptions (not required to meet targets):
- Simple data objects: records, classes with only getters/setters/constructors/equals/hashCode/toString
- Test classes (name ends with Test, Tests, IT, Spec, or located in a `test` source root)
- Generated code

## Single-operation rule (important)

When you use this skill, you must do **exactly one** of the operations below (plan or implement), following the corresponding doc **as written**.

Do **not** chain operations in a single run.

After completing the chosen operation, **stop** and report results to the user.

## What's in this skill folder

- **Coverage planning prompt:** `plan-coverage.md`
- **Test implementation prompt:** `implement-coverage.md`
- **JaCoCo XML parser:** `scripts/parse-jacoco.py`
- **Required Maven helper skill:** `mvn-build-help` (must be used for all Maven build execution)
- **Preferred shared test-writing skill for Operation B:** `code-unit-test-impl`
- **External entry-point prompts:** `docs/prompt-plan-coverage.md`, `docs/prompt-implement-coverage.md` — thin wrapper prompts for invoking this skill from external agent tools. These are not the skill implementation itself.

## Routing

Determine which operation to run from the user's intent:

| User says | Operation |
|-----------|-----------|
| "plan", "analyze", "which classes", "coverage gaps", "generate plan" | `plan-coverage.md` |
| "implement", "write tests", "add tests", specific class or module name | `implement-coverage.md` |

If intent is ambiguous, ask one question: _"Should I (A) analyze coverage and build a plan, or (B) implement tests for the next class in the plan?"_

## Pre-flight (always)

1. Confirm this is a Maven repo (`pom.xml` exists).
2. Load and use `mvn-build-help` for all Maven build execution.
3. For Operation B, load `code-unit-test-impl` before writing any tests if it is available.

If `mvn-build-help` is unavailable, **stop immediately** and report that this skill cannot proceed without it.

## Operation A — Plan coverage

Follow **`plan-coverage.md`**.

Builds the project, parses JaCoCo XML reports, and writes a prioritized focus list to `docs/unit-test-coverage-plan.md`.

Stop after the plan file is written.

## Operation B — Implement coverage (one class per run)

Follow **`implement-coverage.md`**.

Targets the first unchecked class in the Focus Chain (or a user-specified class),
uses `code-unit-test-impl` for shared test-writing guidance when available,
otherwise follows the fallback quality bar in `implement-coverage.md`,
verifies coverage targets are met, and marks the class `[x]`.

Stop after one class is handled (success, partial, or documented failure).

## Conventions / defaults

- Testing framework: prefer **JUnit 5** unless the repo uses another.
- Mocking: prefer **Mockito** unless the repo uses another.
- Maven: always use `-B` (batch mode).
- Build execution must be delegated to **`mvn-build-help`**.
- Temporary build logs stay in `/tmp/*.tmp` — do not commit them.
