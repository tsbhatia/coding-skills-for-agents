# Maven-Specific Guidance

Load this file only when the repo uses Maven.

## Module Boundaries

- Treat Maven module boundaries as stronger than package boundaries.
- Prefer refactors within one module.
- Treat one artifact per POM as the default.
- Do not move production code across modules unless the existing dependency
  direction already supports it and the change is clearly behavior-preserving.

## Source Roots

Check the standard roots first:

- `src/main/java`
- `src/test/java`
- `src/main/resources`
- `src/test/resources`

Prefer standard Maven layout unless the repo already establishes a different
structure. Do not move generated sources or generated-source outputs by hand.

## Verification

If Maven execution is required:

1. load `mvn-build-help`
2. run the narrowest relevant clean Maven verification for the touched module
3. prefer targeted test, compile, or architecture-check goals over broad
   full-repo builds

Never invoke `mvn` directly from this skill.

## Refactor Stop Signals

Stop and report when the work is becoming a module redesign instead of a
behavior-preserving refactor. Common signals:

- new module dependencies are needed
- package moves require POM changes outside the active area
- the cleanest target package lives in another module with no current path
- the code is generated or copied from a codegen pipeline
- the refactor starts turning one POM into a multi-artifact or reactor redesign
