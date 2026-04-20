# Step 3 - Detect Test Patterns

Extract a `PATTERN_PROFILE` from the repo. New tests must fit it.

## Detection Priority

1. repo docs such as `AGENTS.md`, `CONTRIBUTING.md`, or module README files
2. project config
3. imports and annotations in existing tests
4. structure and naming in existing tests

## Detect The Framework

Check the config that matches the repo:

- JS / TS: `package.json`, `jest.config.*`, `vitest.config.*`, `.nycrc*`
- Python: `pyproject.toml`, `pytest.ini`, `setup.cfg`, `.coveragerc`
- Java: `pom.xml`, `build.gradle*`
- Go: `go.mod`, `*_test.go`
- Ruby: `Gemfile`, `spec_helper.rb`, `test_helper.rb`
- C#: `*.csproj`, test project package references

Then inspect representative tests to confirm the actual framework and helpers in use.

After you know the language, load the matching language reference from this
skill if one exists:

- Java -> `references/java.md`

## Build The Profile

Record:

- `language`
- `framework`
- `naming_style`
- `setup_hook`
- `mock_library`
- `mock_style`
- `fixture_style`
- `aaa_style`
- `assertion_style`
- `parameterized_test_style`

## Pattern Fidelity Rule

Match the repo's:

- describe / class / function nesting
- imports and annotations
- file naming
- fixture placement
- assertion library
- mock reset strategy

If existing tests contain a clearly broken pattern from `bad-practice-gate.md`,
do not copy that broken part. Otherwise prefer local consistency over personal taste.

Pattern fidelity applies to naming and structure, not to low-signal assertions.
Never copy:

- interaction-only tests with no behavioral assertion
- mocking of internal collaborators when a real call is cheap and deterministic
- private-method tests
- boilerplate-only tests whose only purpose is raising coverage
