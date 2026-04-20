# Go-Specific Rules

**Dimension:** Language-Specific

---

## 9.3.1 go_idiomatic_patterns

```
RULE: 9.3.1
NAME: go_idiomatic_patterns
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: go
METRIC: adherence to Go idioms that AI handles well
THRESHOLD:
  PASS: >= 90% compliance
  FAIL: < 70% compliance
EVALUATION: static_analysis
  TOOL: staticcheck, go vet, golangci-lint
  REQUIRED_PATTERNS: [
    "explicit error checking (if err != nil)",
    "small interfaces (1-3 methods) for dependency injection",
    "table-driven tests with t.Run()",
    "context.Context as first parameter where applicable",
    "gofmt-formatted code (zero tolerance for non-formatted code)"
  ]
  VERSION_FEATURES_TO_DOCUMENT: [
    "1.18: generics",
    "1.21: log/slog structured logging",
    "1.22: range over integers",
    "1.24: generic type aliases"
  ]
RATIONALE: >
  53% of Go developers use AI tools daily, but only 13% are "very satisfied"
  due to quality concerns. Common AI anti-patterns in Go: goroutine leaks,
  channel misuse, and generics avoidance. Specify Go version in context files
  so agents use appropriate features.
```

---

## 9.3.2 go_test_file_colocation

```
RULE: 9.3.2
NAME: go_test_file_colocation
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: go
METRIC: test files in same package as source
THRESHOLD:
  PASS: 100% of test files are in the same directory as source (Go convention)
  FAIL: test files in separate directories
EVALUATION: filesystem_analysis
  TOOL: directory scanner checking *_test.go placement
RATIONALE: >
  Go convention requires test files alongside source. This also helps AI
  agents — co-located tests provide immediate context about expected behavior.
```
