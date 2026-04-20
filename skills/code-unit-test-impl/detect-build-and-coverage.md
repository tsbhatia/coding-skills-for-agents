# Step 4 - Detect Build, Coverage, And Thresholds

Figure out how this repo validates unit tests and how coverage failure surfaces.

## Build A RUN_PROFILE

Capture:

- `unit_test_command`
- `coverage_command_or_phase`
- `report_paths`
- `threshold_source`
- `scope_granularity`
- `failure_signals`

If another skill already supplied any of these values, keep the caller-supplied
value unless local evidence proves it wrong.

## Detection Order

Use the most authoritative signal available:

1. caller-supplied overrides from another skill
2. repo scripts and build config
3. CI config and documented developer commands
4. existing coverage reports
5. ad hoc local conventions

## Common Signals By Ecosystem

- **Jest / Vitest / nyc**
  - look in `package.json` scripts and config files
  - note whether coverage is enforced globally, per directory, per glob, or per file
- **pytest / coverage.py / pytest-cov**
  - check `pyproject.toml`, `pytest.ini`, `setup.cfg`, `.coveragerc`
  - detect `--cov`, `--cov-branch`, `--cov-fail-under`, and `[report] fail_under`
- **Maven / JaCoCo**
  - inspect `pom.xml`
  - if Maven is used, load `mvn-build-help` before any build
  - coverage may fail during `verify`, often through `jacoco:check`
- **Gradle**
  - inspect `build.gradle*` for `test`, `jacocoTestReport`, `jacocoTestCoverageVerification`
- **Go**
  - find `go test` wrappers, `-cover`, or `-coverprofile`
- **Ruby**
  - detect `rspec` or `minitest`, plus any SimpleCov setup

## Determine The Coverage Target

Use this precedence:

1. explicit user target
2. stricter repo threshold
3. default target of 90%

Interpret the target pragmatically:

- if the tool reports line coverage, aim for at least the target on lines
- if the tool also reports branches, keep adding tests until major branches in
  scope are covered or a blocker is documented
- if the repo enforces per-file or per-class thresholds, use those units for stop checks

## Choose The Validation Command

Prefer the narrowest command that still gives trustworthy feedback:

- file-specific or package-specific test command
- module-specific verify / coverage task
- full repo command only when narrower validation cannot update coverage or the
  real gate is repo-wide

Do not invent a new command if the repo already has a standard one.

If a caller skill already chose the authoritative validation command and report
paths for a narrower scope, reuse those choices.

## Failure Signals To Parse

Look for:

- explicit threshold messages
- failing files, classes, or glob patterns
- uncovered line or branch summaries
- coverage report paths such as `coverage.xml`, `lcov.info`, `jacoco.xml`,
  `htmlcov/`, `coverage/`, or `target/site/jacoco/`

Treat repo-owned threshold config as authoritative:

- Jest and Vitest may enforce thresholds globally and on matched paths
- pytest-cov and coverage.py commonly enforce a total fail-under threshold
- JaCoCo can fail `verify` on bundle, package, class, source-file, or method rules

If no coverage tool exists, fall back to source-and-test inference and treat
"roughly 90%" as "all important behavior in scope is covered except documented
low-value or blocked paths."
