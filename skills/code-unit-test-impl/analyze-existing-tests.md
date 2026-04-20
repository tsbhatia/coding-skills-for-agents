# Step 2 - Analyze Existing Tests

Find the tests that already exercise the requested scope and infer what is missing.

## Find Candidate Test Files

Search by language convention first, then by symbol name, then by nearby folders.

Common patterns:

- JavaScript / TypeScript:
  - `<name>.test.ts`
  - `<name>.spec.ts`
  - `__tests__/`
  - `test/`
- Python:
  - `test_<name>.py`
  - `<name>_test.py`
  - `tests/`
- Java:
  - mirror under `src/test/java/`
  - `<ClassName>Test.java`
  - `<ClassName>Tests.java`
- Go:
  - `<name>_test.go`
- Ruby:
  - `spec/<name>_spec.rb`
  - `test/<name>_test.rb`
- C#:
  - sibling test project such as `<Project>.Tests`
  - `<ClassName>Tests.cs`

If no test file exists, determine the conventional location from nearby tests. If
the repo has no tests at all, create the minimal conventional test file only after
you have detected the framework in step 3.

## Build A Coverage Map By Reading Tests

For each unit from step 1, label it:

- `covered`
- `partial`
- `happy-path-only`
- `absent`

Infer covered behavior from:

- inputs used in test setup
- asserted outputs and thrown errors
- named scenarios in test titles
- parameterized cases

Also note:

- duplicate tests covering the same path
- tests that assert implementation detail instead of behavior
- tests that only assert mock interactions and never verify an observable result
- files already close to the target and files with the largest obvious gaps

If a real coverage report already exists, use it to refine the map. Do not trust
report percentages alone; still read the tests so new code matches local style.
