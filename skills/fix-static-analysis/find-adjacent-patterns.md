# Find Adjacent Patterns

Use nearby code to decide whether the project usually fixes or suppresses this
kind of issue when exclusion-file evidence is missing or weak.

Load only the reference file for the active analyzer if you need rule-specific
search cues:

- `references/common-pmd-rules.md`
- `references/common-checkstyle-rules.md`
- `references/common-spotbugs-rules.md`

## Inputs

- `ERROR_BATCH`
- `EXCLUSION_VERDICT` where recommendation is `PROCEED_TO_PHASE_3`

## Output

```text
PATTERN_VERDICT:
  tool: <tool>
  rule: <rule>
  fix_count: <N>
  suppress_count: <M>
  fix_examples:
    - <file>:<line> <pattern summary>
  suppress_examples:
    - <file>:<line> <pattern summary>
  confidence: <high | medium | low>
  recommendation: <FIX_FOLLOW_PATTERN | SUPPRESS_FOLLOW_PATTERN | CHECK_CATALOG>
```

## Steps

1. Choose comparable files.
   - Start with the same package.
   - Expand one level up or to sibling packages if needed.
   - Prefer the same file type and similar role: production with production,
     tests with tests, configuration with configuration.
   - Limit the search to a manageable sample. Ten to fifteen candidates is usually enough.

2. Inspect how peers handle the same issue family.
   - Search for the same rule id and aliases in annotations, comments, and XML config.
   - Search for the code shape that usually triggers the rule.
   - Determine whether peers avoid the issue by code structure or keep the code
     shape and suppress it.

3. Treat rule examples as examples only.
   - Common cases like unused imports, duplicate literals, magic numbers, null
     handling, or exposure-of-internal-representation can guide search terms.
   - Do not assume the active rule is one of those examples.

4. Tally the local norm.
   - `FIX_FOLLOW_PATTERN`: at least 2 clear fix examples and a dominant share
     of the evidence
   - `SUPPRESS_FOLLOW_PATTERN`: at least 2 clear suppress examples and a dominant share
   - otherwise: `CHECK_CATALOG`

5. Preserve the strongest examples.
   - Capture the exact file, line, and pattern you intend to copy.

## Guardrails

- Do not use distant or stylistically unrelated modules as your primary evidence
  when the local package has enough examples.
- Do not treat the absence of the triggering construct as proof of a fix unless
  the surrounding code is genuinely comparable.
- If evidence is mixed or thin, fall back to the common-rule catalog rather than guessing.
