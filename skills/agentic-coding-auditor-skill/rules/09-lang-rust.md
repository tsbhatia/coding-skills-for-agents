# Rust-Specific Rules

**Dimension:** Type System / Language-Specific

---

## 8.3.1 rust_no_unnecessary_unsafe

```
RULE: 8.3.1
NAME: rust_no_unnecessary_unsafe
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: usage of unsafe blocks
THRESHOLD:
  PASS: 0 unsafe blocks, or all unsafe blocks have SAFETY comments
  WARN: unsafe blocks without SAFETY comments
  FAIL: unsafe blocks that could be replaced with safe alternatives
EVALUATION: ast_analysis
  TOOL: clippy, cargo-geiger
  REQUIRED: each unsafe block must have a preceding // SAFETY: comment explaining why unsafe is needed
RATIONALE: >
  Rust's compiler is an automatic expert reviewer. Explicitly restrict AI
  from generating unsafe code unless absolutely necessary. Models frequently
  reach for unsafe to bypass borrow checker errors rather than fixing the
  underlying ownership issue.
```

---

## 8.3.2 rust_error_handling_crate_specified

```
RULE: 8.3.2
NAME: rust_error_handling_crate_specified
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: consistent use of specified error handling crate
THRESHOLD:
  PASS: context file specifies error handling approach AND codebase is consistent
  FAIL: mixed anyhow/thiserror/custom without clear convention
EVALUATION: file_analysis
  TOOL: cargo dependency check + usage analysis
  CHECK: either anyhow (for applications) or thiserror (for libraries) used consistently
RATIONALE: >
  Models mix error handling crates when no convention is specified. Specifying
  error handling crate preference in CLAUDE.md/AGENTS.md prevents confusion.
```

---

## 9.4.1 rust_clippy_clean

```
RULE: 9.4.1
NAME: rust_clippy_clean
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: zero clippy warnings on default lint level
THRESHOLD:
  PASS: cargo clippy produces 0 warnings
  WARN: 1–5 warnings
  FAIL: > 5 warnings
EVALUATION: tool_output
  TOOL: cargo clippy -- -D warnings
RATIONALE: >
  Clippy provides immediate, localized signals that AI agents use for
  self-correction. A clean clippy baseline means agent-introduced issues
  are immediately visible. Rust's quality training distribution (uniform
  due to Cargo, rustfmt, Clippy culture) is a key reason models produce
  better Rust when the codebase itself is clean.
```

---

## 9.4.2 rust_cargo_workspace_structure

```
RULE: 9.4.2
NAME: rust_cargo_workspace_structure
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: rust
METRIC: proper Cargo workspace structure for multi-crate projects
THRESHOLD:
  PASS: Cargo.toml workspace with clear crate separation
  FAIL: monolithic single-crate project over 10,000 lines
EVALUATION: file_analysis
  TOOL: Cargo.toml parser
RATIONALE: >
  Rust's public corpus is more uniform due to Cargo layout conventions.
  Workspace structure enables agents to reason about crate boundaries
  and reduces the amount of code loaded per task.
```
