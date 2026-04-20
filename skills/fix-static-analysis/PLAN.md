# Skill Plan: `fix-static-analysis`

## Overview

This document is the design plan for a skill that investigates and resolves Java static analysis
build failures from PMD, Checkstyle, SpotBugs, and CMD. The skill is designed to be used by an
agent that has encountered a failing build and needs to determine the correct resolution by
following the conventions already established in the codebase — rather than inventing fixes from
scratch.

**Research basis:**
- CodeCureAgent (arXiv 2509.11787): Fix-vs-suppress classification loop with build verification
- RepairAgent (arXiv 2403.17134): Active codebase pattern search before committing to a fix
- SkipAnalyzer (arXiv 2310.18532): Three-stage pipeline — classify → filter false positives → patch
- Production SonarQube AI CodeFix / Aikido Security: Integrate real suppression file context
- Gap identified in all existing tools: none consult project-level exclusion files *first* to
  decide whether suppression is the accepted project norm for a given (rule, file-type) combination

---

## Design Goals

1. **Follow the project, not the rulebook.** The skill's primary job is to discover what *this*
   project already does and replicate that behavior — not to enforce a theoretically correct fix.
2. **Suppress when the project suppresses, fix when the project fixes.** Establish suppress-vs-fix
   policy from exclusion files and adjacent code, not from LLM prior knowledge.
3. **Never guess without evidence.** Every decision must cite concrete evidence (file, line, pattern
   count) from the codebase. If evidence is absent, escalate to the user.
4. **Verify every resolution.** Run the build after applying a fix; report the outcome.
5. **Batch similar errors.** Group errors by (tool, rule) so the same policy decision is applied
   consistently across a file or module.

---

## Supported Tools

| Tool | Primary Config | Suppression File(s) | Inline Suppression |
|------|---------------|--------------------|--------------------|
| PMD | `pmd.xml`, `pmd-ruleset.xml` | `<excludeClasses>`, `<exclude>` entries in ruleset | `// NOPMD` (end-of-line), `@SuppressWarnings("PMD.RuleName")` |
| SpotBugs | `spotbugs-exclude.xml`, `findbugs-exclude.xml` | XML `<Match>` filter file | `@SuppressFBWarnings("RULE_CODE", justification="...")` |
| Checkstyle | `checkstyle.xml`, `checkstyle-suppressions.xml` | `<suppress>` in suppressions file | `// CHECKSTYLE:OFF RuleName` / `// CHECKSTYLE:ON RuleName` |
| CMD | Project-specific (treat as Checkstyle variant unless config discovered) | As above | As above |

New tools can be added by providing their config discovery paths and suppression syntax in
`references/tool-suppression-syntax.md`.

---

## Skill File Structure

```
skills/fix-static-analysis/
├── SKILL.md                        # YAML frontmatter + orchestration prompt (to be written)
├── PLAN.md                         # This document
├── parse-errors.md                 # Phase 1: Extract & normalise errors from build output
├── analyze-exclusions.md           # Phase 2: Read suppression/exclusion files; classify error
├── find-adjacent-patterns.md       # Phase 3: Search similar files for fix-vs-suppress convention
├── apply-resolution.md             # Phase 4: Write the suppression or code fix
├── verify-resolution.md            # Phase 5: Run build; confirm error gone, no new errors
├── report-blocker.md               # Phase 6: Escalate with ranked options when evidence is thin
└── references/
    ├── tool-suppression-syntax.md  # Per-tool suppression annotation & comment formats
    ├── common-pmd-rules.md         # PMD rule → canonical fix + common suppress rationale
    ├── common-checkstyle-rules.md  # Checkstyle rule → canonical fix + common suppress rationale
    ├── common-spotbugs-rules.md    # SpotBugs rule → canonical fix + common suppress rationale
    └── exclusion-file-discovery.md # Where to find suppression files per tool & build system
```

---

## SKILL.md Frontmatter (draft)

```yaml
---
name: fix-static-analysis
description: >
  Investigates and resolves Java static analysis build failures from PMD,
  Checkstyle, SpotBugs, and CMD by following the conventions already established
  in the codebase. Reads existing exclusion and suppression files to determine
  whether the correct resolution is to suppress (following the project's existing
  pattern) or to fix the code (following the pattern used by similar adjacent
  files). Consults a known-fix catalog for common rules when codebase evidence is
  inconclusive. If no confident resolution can be found, reports a structured
  blocker with ranked options and a recommendation. Use this skill when a Maven
  build fails due to static analysis violations, when you need to decide whether
  to suppress or fix a PMD/Checkstyle/SpotBugs/CMD error, or when you want the
  agent to resolve static analysis failures autonomously following established
  project conventions. Trigger on: "PMD error", "Checkstyle failure",
  "SpotBugs violation", "CMD failure", "static analysis failed", "fix lint
  errors", "resolve build failures", "suppress or fix".
---
```

---

## Core Decision Algorithm

For each error (or batch of errors sharing the same rule):

```
Phase 1 — Parse
  Extract: tool, rule name, fully-qualified class name, file path, line number, message
  Classify: production class / test class / generated code / configuration file

Phase 2 — Exclusion File Analysis
  Locate all suppression/exclusion files for this tool in the project
  Search for the rule name (and any aliases) in those files
  Check whether existing entries match this file type (e.g., **/*Test.java, specific packages)
  Verdict A — SUPPRESS (existing pattern):
    The rule is already suppressed for this file type with N existing instances.
    Add a new entry following the exact same format/location as existing entries.
    → Go to Phase 4 (apply) with action = SUPPRESS_FOLLOW_PATTERN
  Verdict B — NOT SUPPRESSED (or suppressed only for a different file type):
    Proceed to Phase 3

Phase 3 — Adjacent Code Pattern Analysis
  Find files in the same package and adjacent packages that are the same class type
  (production/test/config) and would plausibly trigger the same rule
  For each candidate file, determine whether it:
    (a) avoids triggering the rule through a code-level fix, and what that fix looks like
    (b) suppresses the rule inline or via annotation
  Tally: fix_count vs suppress_count, with examples of each pattern
  If fix_count >= 2 and dominant (>= 60% of evidence):
    → Verdict C — FIX (adjacent code pattern)
    Extract the canonical fix pattern from the highest-confidence example
    → Go to Phase 4 with action = FIX_FOLLOW_PATTERN
  If suppress_count >= 2 and dominant:
    → Verdict D — SUPPRESS (adjacent code pattern)
    Extract the suppression style (annotation vs inline comment, justification format)
    → Go to Phase 4 with action = SUPPRESS_FOLLOW_PATTERN
  If evidence is mixed or thin (< 2 examples of either):
    → Proceed to known-fix catalog check

Phase 3b — Known-Fix Catalog Check
  Look up (tool, rule) in references/common-{tool}-rules.md
  If a canonical fix exists with HIGH confidence:
    → Verdict E — FIX (known canonical fix)
    → Go to Phase 4 with action = FIX_CANONICAL
  If the canonical guidance says "commonly suppressed in tests" and file is a test:
    → Verdict F — SUPPRESS (catalog recommendation)
    → Go to Phase 4 with action = SUPPRESS_CATALOG
  If catalog entry is absent or confidence is LOW:
    → Verdict G — BLOCKER
    → Go to Phase 6 (report blocker)

Phase 4 — Apply Resolution
  For SUPPRESS_FOLLOW_PATTERN:
    Add suppression entry in the same location (exclusion file or inline) and format as
    the strongest matching existing pattern. Include justification if existing entries do.
    For PMD: prefer exclusion file entry over inline // NOPMD if that is the project style
    For SpotBugs: prefer @SuppressFBWarnings with justification= if present in adjacent code
    For Checkstyle: prefer suppressions.xml entry if project has one; inline comment otherwise
  For FIX_FOLLOW_PATTERN or FIX_CANONICAL:
    Apply the minimal code change that eliminates the rule violation
    Do not introduce unrelated changes or refactoring
    Prefer the narrowest fix (e.g., add @NonNull to the one parameter, not the whole class)

Phase 5 — Verify
  Run the Maven build targeting only static analysis for the affected module
  (e.g., mvn checkstyle:check, mvn pmd:check, mvn spotbugs:check, or mvn verify -pl <module>)
  Delegate to mvn-build-help if Maven is the build system
  Confirm: the specific error no longer appears
  Confirm: no new errors were introduced by the fix
  If verification passes → report SUCCESS with evidence (rule, file, action taken, pattern cited)
  If new errors introduced → attempt one corrective pass, then escalate if still failing

Phase 6 — Report Blocker
  Report: error details, what was searched, why no confident resolution was found
  Present ranked options:
    Option 1: [Recommended] <action> — because <reason based on available evidence>
    Option 2: <alternative action> — because <reason>
    Option 3: Manual review — if neither option can be evaluated safely
  State clearly which option the agent recommends and why
  Ask the user to choose an option before proceeding
```

---

## Routing

The skill supports two entry modes:

| Mode | Trigger | Behaviour |
|------|---------|-----------|
| **Auto** (agent-driven) | Agent encounters a build failure | Agent reads build output, extracts errors, runs full decision loop autonomously |
| **Interactive** (user-driven) | User pastes error message or names a rule | Skill asks for build output / error details if not provided, then runs decision loop |

If the user supplies raw build log output, Phase 1 parses it automatically.
If the user names a specific rule (e.g., "fix AvoidDuplicateLiterals"), Phase 1 is seeded with
that rule and the skill searches the repository for occurrences rather than reading build output.

---

## Detailed Phase Specifications

### Phase 1 — `parse-errors.md`

**Inputs:** Build output (from file, piped stdin, or user paste), or explicit rule name + file

**Outputs:**
```
ERROR_BATCH:
  - tool: PMD | Checkstyle | SpotBugs | CMD
    rule: <rule name, e.g. "AvoidDuplicateLiterals">
    file: <absolute path>
    line: <number>
    message: <full error text>
    file_type: production | test | generated | config
    class_fqn: <fully qualified class name if determinable>
```

**Processing:**
- Detect tool from error message prefix/format:
  - PMD: `[pmd]`, `PMD Failure:`, `[ERROR] ... PMD`
  - Checkstyle: `[checkstyle]`, `Checkstyle violations:`, `[ERROR] ... checkstyle`
  - SpotBugs: `[spotbugs]`, `SpotBugs Failure:`, `[ERROR] ... spotbugs`
  - CMD: `[cmd]`, or project-specific prefix; fall back to Checkstyle-style parsing
- Determine `file_type` from path:
  - Contains `src/test/` → test
  - Contains `target/generated-sources/` → generated
  - Ends in `Config.java`, `Configuration.java`, `Properties.java` → config
  - Otherwise → production
- Group errors by `(tool, rule)` so the same policy decision applies to all instances of that rule
  in the same build run

**Stop condition:** If no parseable errors are found, report "No static analysis errors detected
in build output" and exit.

---

### Phase 2 — `analyze-exclusions.md`

**Inputs:** ERROR_BATCH from Phase 1

**Outputs:** EXCLUSION_VERDICT per (tool, rule, file_type) group

**Processing:**

1. Locate exclusion/suppression files for each tool:
   - PMD: search for `pmd*.xml`, `ruleset*.xml` in `src/`, root, and Maven plugin config in `pom.xml`
   - SpotBugs: search for `spotbugs-exclude*.xml`, `findbugs-exclude*.xml`, `spotbugs-filter*.xml`
   - Checkstyle: search for `checkstyle*.xml`, `checkstyle-suppressions*.xml`, `suppressions.xml`
   - CMD: search for `cmd*.xml`, `cmd-suppressions*.xml`, or infer from `pom.xml` plugin config
   - Also search pom.xml for `<suppressions>` or `<excludeRoots>` entries in plugin config

2. For each found suppression file, extract all suppression entries:
   - Record: rule name, file glob pattern (if any), class name pattern (if any)

3. For the error being analysed, check for matching entries:
   - Exact rule name match
   - Rule name alias match (e.g., `DuplicateStringLiteralCheck` ↔ `AvoidDuplicateLiterals`)
   - File type match (does the glob pattern match `*Test.java`, `*IT.java`, etc.)

4. Count matches by file_type to determine if suppression is a project-wide pattern:
   - If `N_existing >= 3` entries exist suppressing this rule for this file_type → strong pattern
   - If `N_existing 1-2` → weak pattern (note the count)
   - If `N_existing = 0` → no suppression pattern found

5. Also scan the affected file and 5 nearest sibling files for inline suppression comments
   matching this rule (e.g., `// NOPMD AvoidDuplicateLiterals`, `@SuppressWarnings("PMD....")`).
   Record if inline suppression is the predominant project style for this tool.

**Output format:**
```
EXCLUSION_VERDICT:
  rule: AvoidDuplicateLiterals
  tool: PMD
  file_type: test
  found_in_exclusion_files: true | false
  suppression_count: N
  suppression_confidence: strong | weak | none
  suppression_location: exclusion_file | inline | both
  suppression_format: <exact format string of nearest matching entry>
  recommendation: SUPPRESS_FOLLOW_PATTERN | PROCEED_TO_PHASE_3
```

---

### Phase 3 — `find-adjacent-patterns.md`

**Inputs:** ERROR_BATCH, EXCLUSION_VERDICT (where recommendation = PROCEED_TO_PHASE_3)

**Outputs:** PATTERN_VERDICT per error group

**Processing:**

1. Identify candidate files for comparison:
   - Same package directory as the failing file
   - Sibling packages (one level up, then immediate children)
   - Same class type (production service ↔ production service, test ↔ test)
   - Limit to 10-15 candidate files to control search time

2. For each candidate file, check whether the same rule would apply and how it was handled:
   - Search for inline suppression of this rule name
   - Search for the code construct that triggers the rule (see `references/common-{tool}-rules.md`
     for the search pattern for each common rule)
   - Determine: is the construct present (meaning the file implicitly "accepts" the pattern) or
     absent (meaning the file avoids it through a fix)?

3. Specific pattern checks for common rules:
   - **NullAway / NonNull annotations**: Do adjacent methods annotate parameters as `@NonNull` and
     throw on null, or accept `@Nullable` and handle null gracefully? Tally both approaches.
   - **AvoidDuplicateLiterals**: Do adjacent test classes suppress or extract to constants?
   - **CyclomaticComplexity**: Do adjacent classes extract sub-methods or suppress?
   - **UnusedImports**: Always fix (no evidence needed; safe to remove unconditionally).
   - **MagicNumber**: Do adjacent classes define named constants or suppress?
   - **ThrowsRuntimeException**: Do adjacent methods throw specific subtypes or use
     `@SuppressWarnings`?

4. Tally results:
   - `fix_examples`: list of (file, line, pattern) for files that fix the issue
   - `suppress_examples`: list of (file, line, suppression_format) for files that suppress

5. Determine verdict:
   - `fix_count / total >= 0.60` AND `fix_count >= 2` → FIX_FOLLOW_PATTERN
   - `suppress_count / total >= 0.60` AND `suppress_count >= 2` → SUPPRESS_FOLLOW_PATTERN
   - Tied or insufficient evidence → check known-fix catalog (Phase 3b)

**Output format:**
```
PATTERN_VERDICT:
  rule: <rule>
  fix_count: N
  suppress_count: M
  dominant_fix_pattern: <code snippet from example>
  dominant_suppress_pattern: <suppress annotation/comment from example>
  confidence: high | medium | low
  recommendation: FIX_FOLLOW_PATTERN | SUPPRESS_FOLLOW_PATTERN | CHECK_CATALOG
  evidence_files: [list of files cited]
```

---

### Phase 3b — Known-Fix Catalog Check

Consult `references/common-{tool}-rules.md` for the (tool, rule) pair.

Each catalog entry records:
- `fix_confidence`: high | medium | low
- `canonical_fix`: description + code template of the standard fix
- `suppress_rationale`: when it is acceptable project practice to suppress
- `test_class_norm`: whether suppression in test classes is universally accepted

Verdict mapping:
- `fix_confidence = high` → FIX_CANONICAL
- `suppress_rationale` mentions "test class" AND file_type = test → SUPPRESS_CATALOG
- `fix_confidence = low` AND no `suppress_rationale` → BLOCKER

---

### Phase 4 — `apply-resolution.md`

**Inputs:** Chosen action (from Phase 2, 3, or 3b verdict), target file, pattern to follow

**Guardrails:**
- Make the **minimal change** that eliminates the error
- Never modify unrelated lines in the same file
- For suppressions: copy the exact format from the cited pattern (same annotation style,
  same justification field, same XML structure)
- For code fixes: apply only to the flagged construct; do not refactor surrounding code
- If adding to an exclusion file: insert the new entry adjacent to the most similar existing entry

**Suppression format reference (from `references/tool-suppression-syntax.md`):**

PMD exclusion file entry:
```xml
<exclude name="com.example.MyClass" />
```

PMD inline:
```java
someMethod(); // NOPMD AvoidDuplicateLiterals
```

SpotBugs annotation:
```java
@SuppressFBWarnings(value = "NP_NULL_ON_SOME_PATH", justification = "Checked upstream")
```

Checkstyle suppressions.xml entry:
```xml
<suppress checks="AvoidDuplicateLiteralsCheck" files=".*Test\.java" />
```

Checkstyle inline:
```java
// CHECKSTYLE:OFF AvoidDuplicateLiterals
...
// CHECKSTYLE:ON AvoidDuplicateLiterals
```

---

### Phase 5 — `verify-resolution.md`

**Inputs:** Module path, tool name, list of fixed errors

**Processing:**
1. Determine the narrowest Maven command that re-runs only the relevant static analysis check:
   - PMD: `mvn pmd:check -pl <module>`
   - Checkstyle: `mvn checkstyle:check -pl <module>`
   - SpotBugs: `mvn spotbugs:check -pl <module>`
   - All tools: `mvn verify -pl <module> -Dmaven.test.skip=true`
   - Delegate execution to `mvn-build-help`

2. Parse build output for:
   - The original error(s): confirm absent
   - Any new errors introduced: confirm absent

3. Outcomes:
   - All original errors gone, no new errors → SUCCESS
   - Original errors gone but new errors introduced → attempt one corrective pass (go back to
     Phase 1 for the new errors); if that introduces yet more errors, escalate
   - Original errors still present → the fix was insufficient; go to Phase 6

**Output:**
```
VERIFICATION_RESULT:
  status: SUCCESS | PARTIAL | FAILED
  errors_resolved: [list]
  new_errors_introduced: [list]
  build_command_used: <command>
```

---

### Phase 6 — `report-blocker.md`

**Inputs:** Error details, search evidence (what was found and what was not found)

**Output format (to be reported to the user):**

```
## Static Analysis Blocker: <Tool> — <Rule>

**File:** `<path>`  **Line:** <N>  **Message:** `<message>`

**Investigation Summary:**
- Exclusion files checked: <N files, listing names>
  - Result: <no matching suppression found | found N suppression(s) for different file types>
- Adjacent files searched: <N files in <package>>
  - Result: <N examples of fix, M examples of suppress — evidence too thin to determine pattern>
- Known-fix catalog: <entry found with low confidence | no entry found>

**Options:**

| # | Action | Rationale | Risk |
|---|--------|-----------|------|
| 1 (Recommended) | <action> | <reason based on evidence found> | <risk level> |
| 2 | <alternative> | <reason> | <risk level> |
| 3 | Skip this error / add TODO comment | Defer decision | Low |

**My Recommendation:** Option 1 — <one sentence justification referencing the specific evidence
found (or lack thereof)>.

Please confirm which option you'd like me to proceed with.
```

---

## Handling Multiple Errors

When the build output contains multiple errors:

1. Group by `(tool, rule)` — process each group with a single policy decision
2. Apply the same decision to all instances of the same rule in the same module
3. Process groups in this priority order:
   - First: errors where Phase 2 yields a strong SUPPRESS_FOLLOW_PATTERN verdict (highest
     confidence, lowest risk — just add one more entry to an existing list)
   - Second: errors where Phase 3 yields a FIX_FOLLOW_PATTERN verdict with high confidence
   - Third: errors resolvable by known canonical fix
   - Last: errors that escalate to Phase 6 (blockers)
4. Apply all high-confidence fixes first, run a single verification, then handle any remainders
5. Report a summary at the end:
   ```
   Resolved N of M errors:
   - <N> suppressed following existing exclusion pattern
   - <N> fixed following adjacent code pattern
   - <N> fixed via canonical rule fix
   - <N> blockers requiring user input (see below)
   ```

---

## Integration with Existing Skills

| Dependency | How Used |
|-----------|----------|
| `mvn-build-help` | All Maven build execution in Phase 5 must delegate to this skill |
| `focus-chain` | Use focus chain format to track multi-error batches with resumability |

The skill should check for `mvn-build-help` at startup and stop if it is not available.

---

## Pre-Flight Checks

Before Phase 1, the skill should verify:

1. Build output is available (file path, piped input, or user-supplied text)
2. The repository root can be located (`pom.xml` or equivalent)
3. `mvn-build-help` skill is available
4. At least one static analysis tool config file can be found (if none found, warn the user
   that exclusion-file analysis will be limited)

---

## Core Guardrails

- **Never modify generated code.** If the failing file is under `target/generated-sources/`,
  report it as a blocker — the fix must go in the generator config, not the generated file.
- **Never relax global analysis configuration** (e.g., removing a rule from `pmd.xml` entirely)
  unless the user explicitly requests it and confirms they understand the scope.
- **Never add suppressions to suppress more than the specific rule.** Do not use
  `@SuppressWarnings("all")` or `// NOPMD` without the rule name unless the project already
  uses that blanket style.
- **Prefer exclusion file suppression over inline suppression** when the project's existing
  pattern uses exclusion files (and vice versa).
- **Do not change test logic to make static analysis pass** — if a test uses a pattern that
  triggers a rule, suppress the rule rather than changing the test's behavior.
- **One fix per run.** Do not batch unrelated code changes into the same commit as a suppression.

---

## Open Questions for Implementation

1. **CMD tool specifics**: The exact config file location and suppression format for CMD are
   unknown. Implementation should include a discovery phase that reads `pom.xml` plugin config
   for any unrecognised static analysis plugin and infers suppression format from its
   configuration. Add a section to `references/tool-suppression-syntax.md` once discovered.

2. **Multi-module Maven projects**: Phase 2 should search across all modules for suppression
   files, not just the module containing the failing file. The same rule may be suppressed in
   a parent POM's plugin management section.

3. **Rule name aliases**: PMD and Checkstyle both have long-form and short-form rule names.
   `references/common-{tool}-rules.md` should include an alias map to ensure both forms are
   matched in suppression file searches.

4. **Inherited suppressions via annotations**: Some projects annotate a class or package with
   `@SuppressWarnings` at the class level rather than per-method. Phase 2 should check for
   class-level annotations in adjacent files before concluding that inline suppression is not used.

5. **SpotBugs vs FindBugs naming**: The project may use FindBugs config files even if running
   SpotBugs. Phase 2 should treat `findbugs-exclude.xml` as equivalent to `spotbugs-exclude.xml`
   and recognise both `@FindBugsFilter` and `@SuppressFBWarnings`.

---

## References

- CodeCureAgent: https://arxiv.org/abs/2509.11787
- RepairAgent: https://arxiv.org/html/2403.17134v1
- SkipAnalyzer: https://arxiv.org/abs/2310.18532
- SonarQube AI CodeFix: https://docs.sonarsource.com/sonarqube-server/ai-capabilities/ai-codefix
- PMD rule documentation: https://pmd.github.io/pmd/pmd_rules_java.html
- SpotBugs bug descriptions: https://spotbugs.readthedocs.io/en/latest/bugDescriptions.html
- Checkstyle checks: https://checkstyle.sourceforge.io/checks.html
