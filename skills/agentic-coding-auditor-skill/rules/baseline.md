# Baseline & Progress Tracking

Save audit results to track improvement over time.

## Saving a Baseline

After an audit, the agent can save the report as JSON:

```
Save this audit report as a baseline
```

This writes `audit-report.json` (see [fixes/json-report-schema.md](../fixes/json-report-schema.md) for schema) to the project root.

Add to `.gitignore` if you don't want to commit it, or commit it to track progress in version control.

## Comparing Against Baseline

When a baseline file exists, the agent should detect it during Phase 1 (Discovery) and automatically compare:

```
Audit this codebase and compare against baseline
```

### Comparison Output

After the standard report, append a **Progress** section:

```
## Progress (vs. baseline from 2026-02-15)

Overall: C (74) → B (82) [+8 points]

### Improvements (5 rules)
- 6.1.1 context_file_exists: FAIL → PASS
- 1.1.1 max_file_lines: FAIL → WARN (split routes.ts)
- 5.1.1 minimum_test_coverage: WARN (68%) → PASS (84%)
- 3.1.1 no_obvious_comments: WARN → PASS
- 10.2.1 formatter_configured: FAIL → PASS

### Regressions (1 rule)
- 1.2.2 max_cyclomatic_complexity: PASS → WARN (new payment module)

### Unchanged failures (2 rules)
- 3.2.1 no_stale_comments: WARN
- 2.1.2 no_generic_names: WARN
```

### Comparison Logic

For each rule present in both current and baseline:
- **Improved**: result went from FAIL→WARN, FAIL→PASS, or WARN→PASS
- **Regressed**: result went from PASS→WARN, PASS→FAIL, or WARN→FAIL
- **Unchanged**: same result

New rules (not in baseline) are reported normally. Rules in baseline but not current (removed or no longer applicable) are noted as "N/A — rule no longer applicable."

## Workflow

1. First audit: run full audit, save baseline
2. Fix issues
3. Re-audit: compare against baseline, celebrate improvements, investigate regressions
4. Update baseline: save new baseline when satisfied with current state
