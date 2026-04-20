# Example Audit Report

This is a reference example of a completed audit report. Use this format for your output.

---

# AI Readiness Audit Report

## Overall: B (82/100)

**Project**: acme-api
**Languages**: TypeScript, Python
**Frameworks**: Express, React
**Scanned**: 47 files (15 sampled in detail)

## Minimum Viable Checks

| Rule | Name | Result |
|------|------|--------|
| 7.1.1 | no_hardcoded_secrets | PASS |
| 4.2.1 | no_circular_dependencies | PASS |
| 5.1.1 | minimum_test_coverage | WARN (68%) |
| 6.1.1 | context_file_exists | FAIL |
| 8.1.1 | type_annotations_on_public_apis | PASS (92%) |
| 10.1.1 | linter_configured_and_enforced | PASS |

## Dimension Scores

| Dimension | Score | Pass | Warn | Fail | Skip |
|-----------|-------|------|------|------|------|
| File Size | 71 | 4 | 2 | 1 | 0 |
| Naming | 90 | 4 | 1 | 0 | 0 |
| Comments | 60 | 2 | 2 | 1 | 0 |
| Structure | 85 | 4 | 0 | 1 | 0 |
| Tests | 72 | 2 | 2 | 1 | 0 |
| Context Files | 33 | 1 | 1 | 4 | 0 |
| Safety | 90 | 8 | 1 | 0 | 0 |
| Types | 100 | 3 | 0 | 0 | 0 |
| Language | 85 | 5 | 1 | 0 | 0 |
| Tooling | 100 | 3 | 0 | 0 | 0 |
| Hygiene | 80 | 2 | 1 | 0 | 0 |

## Critical Issues

### FAIL: 6.1.1 context_file_exists (critical, weight: 10)
- **Finding**: No CLAUDE.md, AGENTS.md, GEMINI.md, or .cursorrules found at project root
- **Impact**: AI agents operate without project-specific context — guessing at conventions, build commands, architecture
- **Fix**: Generate a CLAUDE.md using the template in [fixes/context-file.md](fixes/context-file.md). Based on discovery, it should include: `npm run build`, `npm test`, `pytest`, and the src/ directory structure.

### FAIL: 1.1.2 no_god_files (critical, weight: 10)
- **Finding**: `src/api/routes.ts` is 1,247 lines
- **Impact**: Exceeds 1,000-line threshold. Causes severe context consumption, hallucinations, and missed logic across all models.
- **Fix**: Split into domain-specific route files:
  - `src/api/auth-routes.ts` (lines 1-180: login, register, token refresh)
  - `src/api/user-routes.ts` (lines 181-450: CRUD, profile, preferences)
  - `src/api/order-routes.ts` (lines 451-890: cart, checkout, history)
  - `src/api/admin-routes.ts` (lines 891-1247: admin dashboard, reports)
  - `src/api/index.ts` (re-export and mount all route modules)

## High Priority

### WARN: 5.1.1 minimum_test_coverage (critical, weight: 10)
- **Finding**: 68% line coverage (threshold: PASS >=80%, WARN 60-79%)
- **Impact**: Below 80% safe-modification threshold. Agents lack verification signal for 32% of the codebase.
- **Fix**: Add tests for uncovered modules. Highest impact: `src/services/payment.ts` (0% covered, 12 public functions), `src/utils/validation.ts` (34% covered).

### FAIL: 3.2.1 no_stale_comments (high, weight: 5)
- **Finding**: `src/services/auth.ts:45` — comment says "Uses bcrypt for password hashing" but code uses argon2. Confidence: **high**
- **Impact**: Stale comments cause models to follow the comment instead of the code, producing semantically incorrect output.
- **Fix**: Update comment to: "Uses argon2id for password hashing (migrated from bcrypt in v2.1)"

### WARN: 1.1.1 max_file_lines (high, weight: 5)
- **Finding**: 3 files exceed 300 lines: `src/api/routes.ts` (1,247), `src/components/Dashboard.tsx` (412), `src/services/payment.ts` (387)
- **Fix**: Split routes.ts (see above). Dashboard.tsx: extract chart widgets into separate components. payment.ts: split into payment-processing.ts and payment-history.ts.

## Medium Priority

### WARN: 3.1.1 no_obvious_comments (medium, weight: 2)
- **Finding**: 4 obvious comments found. Example: `src/utils/format.ts:12` — `// Format the date`. Confidence: **high**
- **Fix**: Remove obvious comments. Replace with WHY-comments only where business logic needs explanation.

### WARN: 2.1.2 no_generic_names (medium, weight: 2)
- **Finding**: `src/utils/helpers.ts` — standalone generic filename
- **Fix**: Rename to specific purpose: `src/utils/string-formatting.ts` or split into domain-specific utility files.

## Low Priority

### WARN: 11.2.1 gitignore_comprehensive (medium, weight: 2)
- **Finding**: `.gitignore` missing `.env.local` and `coverage/` patterns
- **Fix**: Append missing patterns. See [fixes/gitignore.md](fixes/gitignore.md).

## Passing Rules (38 rules)

1.2.1 max_function_lines, 1.2.2 max_cyclomatic_complexity, 1.3.1 max_nesting_depth, 1.4.1 max_class_lines, 1.5.1 max_module_exports, 2.1.1 no_single_char_variables, 2.1.3 minimum_name_length, 2.2.1 consistent_naming_convention, 2.3.1 no_ambiguous_abbreviations, 3.1.2 comments_explain_why, 3.3.1 appropriate_comment_density, 3.4.1 public_api_docstrings, 4.1.1 single_responsibility_per_file, 4.2.1 no_circular_dependencies, 4.3.1 clean_dependency_direction, 4.4.1 explicit_interfaces_at_boundaries, 4.5.1 no_premature_abstractions, 5.2.1 every_module_has_tests, 5.3.1 descriptive_test_names, 5.4.1 test_commands_documented, 5.5.1 tests_are_isolated, 7.1.1 no_hardcoded_secrets, 7.1.2 env_file_gitignored, 7.2.1 no_broad_exception_catching, 7.2.2 consistent_error_patterns, 7.3.1 dependencies_version_pinned, 7.3.2 no_wildcard_dependencies, 7.4.1 no_dead_code, 7.4.2 no_commented_out_code, 7.5.1 no_unsafe_ai_patterns, 8.1.1 type_annotations_on_public_apis, 8.1.2 typescript_strict_mode, 8.1.3 no_any_casts, 9.2.1 typescript_over_javascript, 9.2.2 esm_over_commonjs, 10.1.1 linter_configured_and_enforced, 10.2.1 formatter_configured, 10.3.1 precommit_or_ci_checks

---

I found 9 issues (2 critical, 3 high, 3 medium, 1 low). Would you like me to fix any of these? I can:
1. Fix all critical issues (generate context file, split god file)
2. Fix all critical + high issues
3. Let you pick specific issues to fix
4. Save report as baseline (`audit-report.json`)
5. Skip fixes for now
