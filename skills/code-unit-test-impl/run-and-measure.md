# Step 8 - Run, Measure, And Iterate

After each test-writing pass, validate and decide whether to continue.

## Validation Loop

1. Run the narrowest trustworthy command from `RUN_PROFILE`
2. If Maven is involved, use `mvn-build-help` and never invoke `mvn` directly
3. Read the test failures or coverage output
4. Run the quality checklist below on the tests you just added
5. Decide whether the next action is:
   - fix a bad test
   - keep the test and file a bug report
   - add more tests for uncovered behavior
   - stop because the target is met

A green narrow-scope test run is not enough if the real repo command still fails
on coverage. Keep iterating until the authoritative gate passes or you document a blocker.

## Coverage Feedback Sources

Use the best available evidence:

- explicit threshold failure output
- coverage XML / LCOV / HTML / text summary
- per-file or per-class report entries
- source-plus-test inference when no report exists

## Continue Writing When

- the build fails only because coverage is below threshold
- the report shows uncovered lines or branches in the requested scope
- the scope is below the requested target even if the repo gate passed
- the remaining uncovered code is still high-value behavior

## Stop When

- requested target is met for the requested scope
- repo gate passes and only low-value or blocked paths remain
- the remaining paths can only be covered by low-signal tests that would not
  increase confidence
- remaining uncovered behavior requires production changes or an integration
  harness outside the skill's guardrails
- 5 total write-run-measure passes have completed
- 3 consecutive passes produced no meaningful increase in covered behavior

If a caller skill set a stricter pass limit, use the stricter limit.

## Quality Checklist Per Pass

Each pass only counts as progress if the new tests:

- exercise a public interface or externally visible behavior
- assert an output, error, state change, emitted event, or other observable
  result
- avoid mocking same-repo logic just to force line execution
- would still be worth keeping even if the repo stopped measuring coverage

## Progress Discipline

After every pass, note:

- achieved coverage or the best available approximation
- what new tests were added
- what uncovered behavior remains
- what low-value or low-signal tests were intentionally rejected
- whether progress is still being made

If progress stalls, stop with a precise residual gap report rather than thrashing.

## Final Output

Report:

- tests added
- validation command used
- target coverage and achieved coverage
- whether the repo gate passed
- bugs found
- blockers or remaining gaps
- low-value exclusions or rejected low-signal tests
