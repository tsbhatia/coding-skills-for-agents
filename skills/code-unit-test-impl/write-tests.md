# Step 7 - Write Behavior-Focused Tests

Add the next smallest batch of tests that meaningfully improves coverage.

## Before You Write

Load:

- the unit inventory
- the coverage map
- the `PATTERN_PROFILE`
- the `RUN_PROFILE`
- the priority list
- `references/test-quality.md`
- the relevant language reference when available, such as `references/java.md`

## Writing Batch Size

Per loop, prefer one of:

- one method with all missing branches
- one file's highest-value uncovered behavior
- one small cluster of closely related edge cases

Do not dump dozens of speculative tests in one pass.

## Test Structure

Every test should:

1. arrange only the needed inputs and boundary mocks
2. act through one public interface
3. assert on returned value, thrown error, emitted event, persisted state, or
   other observable behavior

Follow the repo's local style for naming, imports, fixtures, and AAA formatting.
Use `references/test-quality.md` as the tie-breaker when local tests conflict
with behavior-focused testing.

A coverage-only test is a failed design even if it passes:

- do not count interaction-only verification as a full test unless the
  interaction itself is the externally visible behavior
- do not assert private helper calls, internal sequencing, or mock plumbing in
  place of a business outcome
- if the only available assertion is "dependency X was called," explain the
  limitation in the summary rather than pretending the behavior is well-covered

## What To Cover First

For each selected unit:

1. happy path
2. explicit error / exception paths
3. uncovered branches
4. boundary values
5. multi-condition combinations only when they open a distinct code path

## Mock Discipline

Mock only:

- HTTP / RPC clients
- databases and repositories
- filesystem
- clock / time
- randomness
- queues and external side effects

Do not mock:

- your own pure functions
- same-repo collaborators that are cheap to run
- value objects and data classes

When in doubt, prefer a more integrated unit test over a mock-heavy one.

Apply any language-specific rules from the matching reference file before
inventing your own style.

If a hard-coded dependency prevents a clean unit test, note the gap in the final
summary and write the cleanest feasible test without changing production code.

## Bug Protocol

If a correct assertion fails because the production behavior is wrong:

1. keep the correct assertion
2. add a short note in the test pointing to `BUG_REPORT.md`
3. write `BUG_REPORT.md` adjacent to the source file
4. continue covering other reachable behavior in scope

Never change the expected result to match buggy behavior just to get green tests.

## File Rules

- append to the existing test file when that is how the repo organizes tests
- create a new test file only in the local convention
- never rewrite unrelated existing tests
- never touch production files to improve testability
- skip trivial boilerplate when it adds no confidence and record the exclusion
