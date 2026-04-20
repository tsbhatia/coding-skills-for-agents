# Verify The Resolution

Re-run the narrowest Maven validation that proves the targeted failure is gone.

Before any Maven execution, load and use `mvn-build-help`. Never invoke `mvn`
directly from this skill.

## Inputs

- analyzer
- module path
- list of targeted errors

## Steps

1. Choose the narrowest relevant Maven command.
   - Prefer the analyzer-specific goal if the repo uses it.
   - Otherwise use the narrowest module-scoped verification command that
     re-runs the analyzer.
   - Any command in this skill is an example; confirm it matches the repo's plugin setup.

2. Delegate the command to `mvn-build-help`.
   - Prefer a writable temporary local Maven repo if repeated builds are likely.

3. Validate the result.
   - Confirm the original error is absent.
   - Confirm the build did not introduce a replacement error from the same edit.
   - If the build surfaces one immediately adjacent issue caused by the same
     change, you may make one corrective pass and verify again.

4. Stop conditions.
   - `SUCCESS`: original error is gone and no new relevant issues were introduced
   - `PARTIAL`: original error changed shape or one corrective pass surfaced a new blocker
   - `FAILED`: original error remains or verification could not run

## Example Commands

Examples only:

```text
pmd:check
checkstyle:check
spotbugs:check
verify -pl <module>
```

## Output

```text
VERIFICATION_RESULT:
  status: <SUCCESS | PARTIAL | FAILED>
  build_command_used: <command>
  errors_resolved: [<items>]
  new_errors_introduced: [<items>]
```
