# Fix: Generate AI Context File (6.1.1)

When the project has no CLAUDE.md, AGENTS.md, or similar context file, generate one using the discovered project metadata.

## Template

Use the project's detected languages, build tool, test framework, and structure to fill this template. Prefer CLAUDE.md for Claude-based tools, AGENTS.md for Codex, or README additions for others.

```markdown
# [Project Name]

## Build

[Build command based on detected build tool]
- npm/pnpm/yarn: `npm run build`
- Python: `python -m build` or `poetry build`
- Go: `go build ./...`
- Rust: `cargo build`
- Java: `./gradlew build` or `mvn package`

## Test

[Test commands — full suite and individual]
- npm/pnpm/yarn: `npm test` / `npm test -- path/to/file.test.ts`
- Python: `pytest` / `pytest path/to/test_file.py -k test_name`
- Go: `go test ./...` / `go test ./pkg/... -run TestName`
- Rust: `cargo test` / `cargo test test_name`
- Java: `./gradlew test` / `./gradlew test --tests ClassName.testMethod`

## Lint

[Lint/format commands]

## Project Structure

[Key directories and their purposes — 3-5 lines max]

## Key Conventions

[Only conventions a linter cannot enforce — 2-3 bullet points max]
```

## Guidelines

- Keep under 100 lines (rule 6.2.1 recommends <=150)
- Do NOT include code snippets (rule 6.4.1)
- Use progressive disclosure for details: reference docs/ files instead of inlining
- Focus on WHAT/WHY/HOW: what the project does, why key decisions were made, how to build/test/lint
- Only include information an agent cannot discover by reading the codebase
