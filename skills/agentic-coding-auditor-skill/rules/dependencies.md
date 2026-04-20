# Rule Dependencies

Some rules depend on others. When a prerequisite rule fails or is skipped, dependent rules should auto-SKIP rather than producing misleading results.

## Dependency Graph

```
10.1.1 linter_configured
  └─► tool_output rules that run the linter

10.2.1 formatter_configured
  └─► tool_output rules that run the formatter

5.4.1 test_commands_documented
  └─► 5.1.1 minimum_test_coverage (can't run coverage without knowing the command)

8.1.2 typescript_strict_mode (requires tsconfig.json)
  └─► 8.1.3 no_any_casts (less meaningful without strict mode)

6.1.1 context_file_exists
  └─► 6.2.1 context_file_length
  └─► 6.3.1 context_file_required_sections
  └─► 6.4.1 context_file_no_stale_code
  └─► 6.5.1 context_file_progressive_disclosure
```

## Cascading Rules

| If this FAILs or SKIPs... | Auto-SKIP these | Reason |
|---------------------------|-----------------|--------|
| 6.1.1 context_file_exists | 6.2.1, 6.3.1, 6.4.1, 6.5.1 | No file to evaluate |
| 5.4.1 test_commands_documented | 5.1.1 (tool_output mode) | Can't run coverage without command |
| 10.1.1 linter_configured | Any rule using linter tool_output | No linter to run |
| 10.2.1 formatter_configured | Any rule using formatter tool_output | No formatter to run |

## Behavior

1. Evaluate prerequisite rules first (they appear earlier in the dimension files by convention)
2. If a prerequisite FAILs: mark dependents as `SKIP (dependency: [prereq_id] failed)`
3. If a prerequisite is SKIPped: mark dependents as `SKIP (dependency: [prereq_id] skipped)`
4. SKIPped-by-dependency rules do NOT count toward `TOTAL_POSSIBLE` in scoring (same as regular SKIP)
5. Report dependent SKIPs in a collapsed section to avoid noise

## Example Report Section

```
### Skipped (dependency cascade)

- 6.2.1 context_file_length — SKIP (6.1.1 context_file_exists failed)
- 6.3.1 context_file_required_sections — SKIP (6.1.1 context_file_exists failed)
- 6.4.1 context_file_no_stale_code — SKIP (6.1.1 context_file_exists failed)
- 6.5.1 context_file_progressive_disclosure — SKIP (6.1.1 context_file_exists failed)
```
