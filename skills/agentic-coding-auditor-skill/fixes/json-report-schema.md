# JSON Report Schema

When the user requests a machine-readable report (e.g., "audit with JSON output", "generate JSON report"), output this JSON structure in addition to or instead of the markdown report.

```json
{
  "version": "1.0.0",
  "timestamp": "2026-03-03T12:00:00Z",
  "project": {
    "name": "project-name",
    "languages": ["typescript", "python"],
    "frameworks": ["react", "fastapi"],
    "is_monorepo": false
  },
  "summary": {
    "grade": "B",
    "score": 82,
    "total_rules": 52,
    "passed": 38,
    "warned": 8,
    "failed": 4,
    "skipped": 2,
    "minimum_viable_passed": false
  },
  "minimum_viable": {
    "7.1.1": { "name": "no_hardcoded_secrets", "result": "PASS" },
    "4.2.1": { "name": "no_circular_dependencies", "result": "PASS" },
    "5.1.1": { "name": "minimum_test_coverage", "result": "WARN", "value": "68%" },
    "6.1.1": { "name": "context_file_exists", "result": "FAIL" },
    "8.1.1": { "name": "type_annotations_on_public_apis", "result": "PASS", "value": "92%" },
    "10.1.1": { "name": "linter_configured_and_enforced", "result": "PASS" }
  },
  "dimensions": {
    "file_size": { "score": 71, "pass": 4, "warn": 2, "fail": 1, "skip": 0 },
    "naming": { "score": 90, "pass": 4, "warn": 1, "fail": 0, "skip": 0 },
    "comments": { "score": 60, "pass": 2, "warn": 2, "fail": 1, "skip": 0 },
    "structure": { "score": 85, "pass": 4, "warn": 0, "fail": 1, "skip": 0 },
    "tests": { "score": 72, "pass": 2, "warn": 2, "fail": 1, "skip": 0 },
    "context_files": { "score": 33, "pass": 1, "warn": 1, "fail": 4, "skip": 0 },
    "safety": { "score": 90, "pass": 8, "warn": 1, "fail": 0, "skip": 0 },
    "types": { "score": 100, "pass": 3, "warn": 0, "fail": 0, "skip": 0 },
    "language_specific": { "score": 85, "pass": 5, "warn": 1, "fail": 0, "skip": 0 },
    "tooling": { "score": 100, "pass": 3, "warn": 0, "fail": 0, "skip": 0 },
    "repo_hygiene": { "score": 80, "pass": 2, "warn": 1, "fail": 0, "skip": 0 }
  },
  "rules": [
    {
      "id": "6.1.1",
      "name": "context_file_exists",
      "severity": "critical",
      "dimension": "context_files",
      "result": "FAIL",
      "evidence": "No CLAUDE.md, AGENTS.md, or similar found at project root",
      "confidence": null,
      "fix": "Generate a CLAUDE.md with build/test commands and project structure"
    },
    {
      "id": "3.2.1",
      "name": "no_stale_comments",
      "severity": "high",
      "dimension": "comments",
      "result": "FAIL",
      "evidence": "src/services/auth.ts:45 — comment says bcrypt, code uses argon2",
      "confidence": "high",
      "fix": "Update comment to match actual implementation"
    }
  ]
}
```

## Notes

- `confidence` is null for non-llm_analysis rules, and "high"/"medium"/"low" for llm_analysis rules
- `rules` array includes ALL evaluated rules (pass, warn, fail, skip)
- `value` field in minimum_viable is optional, included when a percentage/count is relevant
- The `timestamp` should be ISO 8601 format
- Write the JSON to a file when requested: `audit-report.json`
