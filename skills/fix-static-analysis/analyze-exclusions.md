# Analyze Exclusions And Suppressions

Use the repo's existing suppression behavior to decide whether the current
failure should probably be suppressed or moved to code-pattern analysis.

Load `references/exclusion-file-discovery.md` before running this phase. Load
`references/tool-suppression-syntax.md` only when you need help recognizing a
format or annotation family.

## Inputs

- `ERROR_BATCH`

## Output

```text
EXCLUSION_VERDICT:
  tool: <tool>
  rule: <rule>
  file_type: <file_type>
  suppression_count: <N>
  suppression_confidence: <strong | weak | none>
  suppression_location: <config | inline | both | unknown>
  preferred_suppression_target: <config | inline | none>
  authoritative_suppression_file: <path or none>
  matched_examples:
    - <file>:<line> <why it matches>
  recommendation: <SUPPRESS_FOLLOW_PATTERN | PROCEED_TO_PHASE_3>
```

## Steps

1. Discover analyzer config and suppression files.
   - Search the active module, repo root, parent POMs, and shared config dirs.
   - Read plugin configuration in `pom.xml` before assuming file names.
   - Treat `spotbugs` and `findbugs` names as equivalent families when scanning.
   - For unfamiliar analyzer labels, inspect plugin configuration and referenced
     files to infer whether the analyzer supports XML filters, annotations,
     comments, or another mechanism.

2. Search for existing suppression entries.
   - Match the exact rule id first.
   - Also match obvious aliases, long-form names, short names, and analyzer-era
     naming differences discovered from config or the common-rule catalog.

3. Check whether the existing suppressions apply to the same file type.
   - Test, production, generated, and config files may follow different norms.
   - A suppression pattern for tests does not justify suppressing production code.

4. Search for inline suppressions in the affected file and nearby peers.
   - Check the target file, sibling files, and a few adjacent files in the same package.
   - Include class-level annotations, method-level annotations, and comment-based
     suppressions if the analyzer supports them.
   - For Checkstyle-style comment filters, discover the configured comment
     markers first. Do not assume a marker from this skill.

5. Determine the preferred suppression target.
   - If a wired shared suppression file exists, default to `config`.
   - Override that default only when the repo shows a clear inline pattern for
     this analyzer and file type, or when the shared file cannot express the
     needed scope without becoming broader than the current violation.
   - Treat a merely present but unwired suppression file as irrelevant.

6. Classify the evidence strength.
   - `strong`: at least 3 matching suppressions or a very clear shared config pattern
   - `weak`: 1-2 matching suppressions
   - `none`: no relevant suppression pattern found

7. Produce a recommendation.
   - If the repo already suppresses this rule for the same analyzer and file
     type, recommend `SUPPRESS_FOLLOW_PATTERN`.
   - Otherwise recommend `PROCEED_TO_PHASE_3`.

## Guardrails

- Do not treat a broad `@SuppressWarnings("all")` or similar blanket suppression
  as preferred style unless the repo already uses it for this analyzer.
- Do not assume an exclusion file is authoritative just because it exists.
  Confirm it is wired into the build.
- Do not choose an inline suppression when a wired suppression file exists
  unless inline suppression is the demonstrated local norm or the file-based
  mechanism cannot express the needed scope narrowly.
- Do not expand the scope of an existing suppression entry beyond the current rule
  unless the repo already uses that exact broader shape.
