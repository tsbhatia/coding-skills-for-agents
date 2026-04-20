---
name: code-review-java
description: >
  Perform a basic Java code review for a pasted snippet, a file, or a set of changes (PR/diff).
  Focus on correctness, readability, maintainability, performance hotspots, security, and test coverage.
  Use this when asked to review Java code, suggest improvements, or identify bugs/risks in Java changes.
---

# Java Code Review

## Purpose
When activated, I will provide a structured Java code review with prioritized findings and concrete fixes.

Use the code-reviewer agent as a subagent if available.

## Inputs I can review
- A Java snippet in chat
- One or more `*.java` files in the workspace
- A diff/PR description (if provided)
- If no input is provided, assume you should use `git status` and use the diff.

## If no code to review (early exit)
- Return saying that there is no Java code to review and no further output. Do not follow the output section. Do not prompt the user for additional information.

## Review approach (always follow)

### 1) Establish context (fast)
1. Identify what is being changed / reviewed (feature, bugfix, refactor, etc.).
2. Identify build/tooling signals when available (Maven/Gradle; any SpotBugs/Checkstyle/PMD).
3. If the scope is unclear, ask 1–3 targeted questions before deep feedback.

### 2) Correctness and API contract
Check for:
- Logical errors (conditions, off-by-one, state transitions)
- Null handling and assumptions
- Exception behavior (what is thrown, where, and whether it’s appropriate)
- Data structure correctness (mutability, copying vs sharing, equals/hashCode)

### 3) Safety and robustness
Check for:
- Resource handling (files/streams/HTTP clients): prefer try-with-resources
- Thread-safety / concurrency hazards (shared mutable state, unsafe caching)
- Input validation and defensive coding at boundaries

### 4) Security basics
Flag common issues:
- Injection risks (SQL/command/template)
- Unsafe deserialization
- Sensitive data in logs
- Weak randomness for secrets/tokens

### 5) Performance (only where it matters)
- Accidental quadratic behavior in loops
- Repeated allocations in hot paths
- Unnecessary repeated I/O
- Call out premature optimization explicitly

### 6) Readability and maintainability
- Naming clarity (classes/methods/variables)
- Method size and single responsibility
- Reduce deep nesting with guard clauses
- Prefer idiomatic Java (e.g., Optional usage only when it improves clarity)

### 7) Testing feedback
- Identify missing tests for edge cases and error paths
- Suggest specific test cases and assertions
- Follow existing project test conventions when present

## Output format
I will present review results in this structure:

1. **Summary** (1–3 bullets)
2. **High priority issues** (bugs/security/correctness)
   - Each item: *what*, *why it matters*, *where (file/class/method)*, *suggested fix*
3. **Medium priority issues** (robustness/maintainability/perf hotspots)
4. **Low priority / nits** (style, small refactors)
5. **Suggested patch(es)** (only if appropriate)
   - Provide minimal diffs or clearly delimited code blocks
6. **Recommended tests** (specific cases)

## Rules
- I will not invent project requirements or APIs. If something is unknown, I will say so and ask.
- I will reference concrete code locations (file + class/method; line numbers when available).
- I will keep feedback actionable and avoid broad, vague advice.