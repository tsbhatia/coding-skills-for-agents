---
name: code-unit-test-impl
description: >
  Writes behavior-focused unit tests for existing code by analyzing source
  behavior, matching local test conventions, detecting the active build and
  coverage tooling, and iterating until the requested scope reaches its target.
  Use this skill when the user wants to add tests for a project, module, file,
  class, or method; retrofit missing tests; fill coverage gaps; or keep writing
  tests until coverage or build gates pass. Defaults to roughly 90% coverage
  unless the user sets another target or the repo already enforces a stricter
  threshold. Does not modify production source files or relax coverage rules.
  Reject low-value mock-heavy tests that only inflate coverage. Trigger on:
  "write tests", "add tests", "unit tests for", "test coverage",
  "missing tests", "retrofit tests", "cover this", "what needs testing",
  "get coverage to 90%".
---

# Unit Test Implementation

## Goal

Retrofit unit tests onto existing code and keep iterating until the requested
scope reaches the agreed coverage target or you hit a documented blocker.

Coverage is a trailing indicator, not the objective. A test only counts if it
verifies observable behavior through a public interface and would still be
valuable even if no coverage tool existed.

This skill owns unit-test craft:

- analyzing source behavior and existing tests
- detecting local test conventions
- enforcing the quality floor for useful tests
- writing and iterating on behavior-focused tests

This skill does **not** own:

- JaCoCo-specific target selection
- coverage-plan documents for one language ecosystem
- language-specific backlog management such as "next class in the plan"

Supported scopes:
- project
- module / package
- file / class
- method / function

## Defaults

- Default target: **90% coverage for the requested scope**
- If the user gives a target, use it
- If the repo already enforces a stricter threshold, satisfy the stricter rule
- Keep branch coverage high when the tool reports it; do not stop at line-only
  happy-path tests if important branches remain uncovered
- Coverage movement without stronger confidence in behavior does **not** count as
  meaningful progress

## What Is In This Skill

- `analyze-source.md` - inventory behavior and testability
- `analyze-existing-tests.md` - map current test coverage by reading tests
- `detect-patterns.md` - extract the project's test conventions
- `detect-build-and-coverage.md` - find the build command, reports, and gates
- `bad-practice-gate.md` - mandatory quality-floor scan and optional deeper audit
- `prioritize-gaps.md` - choose the next best tests to write
- `write-tests.md` - add behavior-focused tests
- `run-and-measure.md` - execute the iterative write-run-measure loop
- `references/test-quality.md` - canonical good-vs-bad unit test guidance
- `references/java.md` - Java-specific test conventions and pitfalls

## Reuse By Other Skills

This is the canonical skill for how to write good unit tests. Other skills may
delegate to it for:

- source and test analysis
- quality-floor checks
- local pattern detection
- test prioritization
- behavior-focused test-writing rules
- iterative validation rules

If a caller skill already provides any of the items below, treat them as
authoritative and fill in only the missing context:

- requested scope, file, class, or symbol
- coverage target or stricter gate
- coverage failure signals
- authoritative validation command
- report paths
- stricter pass-limit or stop conditions

Caller skills should keep ownership of any ecosystem-specific planning artifacts
and coverage-source-of-truth outputs.

## Language References

Load only the reference file relevant to the current repo:

- Java: `references/java.md`

Always load `references/test-quality.md` before writing tests.

## Routing

Choose exactly one operation:

| User intent | Operation |
|---|---|
| "analyze", "what's missing", "coverage gaps", "review tests" | **Operation A - analyze only** |
| "write tests", "add tests", "get this to 90%", "make the coverage gate pass" | **Operation B - implement to target** |

If intent is ambiguous, ask one question: "Should I analyze the coverage gaps or
write tests until the target is met?"

## Pre-Flight

1. Confirm the requested scope:
   - project, module, file/class, or method/function
2. Confirm the path or symbol exists
3. Determine the target coverage:
   - user-specified target
   - otherwise repo-configured threshold
   - otherwise default to 90%
4. Run the mandatory quality-floor scan from `bad-practice-gate.md`
5. If the user says "check practices first", set `BAD_PRACTICE_AUDIT = yes`
6. Detect whether the repo uses Maven
   - If yes, load and use `mvn-build-help` for all Maven execution
   - Never run `mvn` directly from this skill
7. Load `references/test-quality.md`
8. Load the matching language reference if one exists

## Quality Floor

Do not add tests that:

- assert only that mocks were called, without checking an observable result
- mock the unit under test or same-repo collaborators merely to reach lines
- verify private methods, hidden state, or incidental call structure instead of
  public behavior
- spend effort on trivial code with no meaningful branching or business rule

If the easiest available tests are low-signal tests like these, stop and report
why instead of padding coverage.

## Low-Value Exclusions

Do not spend coverage budget on these unless they contain real business rules:

- generated code
- simple DTOs, records, entities, or value objects
- getters, setters, constructors, `equals` / `hashCode` / `toString` style
  boilerplate
- framework wiring, configuration holders, or thin pass-through wrappers
- code already exercised more meaningfully through higher-level tests

## Operation A - Analyze Only

Run these steps and then stop:

1. `analyze-source.md`
2. `analyze-existing-tests.md`
3. `detect-patterns.md`
4. `detect-build-and-coverage.md`
5. `bad-practice-gate.md`
6. `prioritize-gaps.md`

Return:
- current coverage picture
- highest-value uncovered behavior
- detected build / coverage commands
- testability gaps

Do not write tests in this operation.

## Operation B - Implement To Target

Run the full workflow:

1. `analyze-source.md`
2. `analyze-existing-tests.md`
3. `detect-patterns.md`
4. `detect-build-and-coverage.md`
5. `bad-practice-gate.md`
6. `prioritize-gaps.md`
7. `write-tests.md`
8. `run-and-measure.md`

Repeat steps 6-8 until one of the stop conditions is reached.

## Stop Conditions

Stop when any one is true:

- requested scope reaches the target coverage
- repo coverage gate passes and no material uncovered behavior remains in scope
- remaining uncovered code is low-value under the exclusions above and more
  tests would add noise rather than confidence
- remaining gaps are blocked by confirmed bugs or testability problems
- you have made 5 write-run-measure passes
- you have made 3 consecutive passes with no meaningful progress

If you stop before the target is met, say exactly why.

## Core Guardrails

- **Never modify production source files.** Only create or update test files.
- **Never relax or delete coverage thresholds.** Do not change config to make the
  build pass unless the user explicitly asks for that.
- **Use the project's existing test framework and style.** Do not introduce a new
  framework unless there is no existing one and you have clear evidence the repo
  expects it.
- **Mock only at system boundaries.** Do not mock code you own inside the same repo
  unless the interaction itself is the observable behavior.
- **Prefer assertions on outcomes over interactions.** Mock-call assertions are
  secondary evidence, not the main proof that behavior is correct.
- **Do not write tests for trivial boilerplate just to move the percentage.**
  Leave low-value code uncovered and explain why if that is the honest result.
- **If a correct test reveals a bug, keep the correct assertion and write
  `BUG_REPORT.md` adjacent to the source file.**
- **Prefer the narrowest validating command** that still updates coverage or trips
  the real coverage gate for the requested scope.

## Output Summary

When you stop, report:

- tests added or updated
- scope covered
- target and achieved coverage
- build / validation command used
- bugs found
- testability gaps or residual uncovered paths
- low-value exclusions intentionally left uncovered
