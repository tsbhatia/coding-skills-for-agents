# Parse Static Analysis Errors

Normalize the failure into one or more `ERROR_BATCH` entries before deciding how
to resolve it.

## Inputs

One of:

- raw build output
- a saved build report
- analyzer + rule + file path supplied by the user

## Output

```text
ERROR_BATCH:
  - tool: <PMD | Checkstyle | SpotBugs | project-specific label>
    rule: <rule id or best-known rule name>
    file: <absolute path>
    line: <line number or unknown>
    message: <full message or normalized message>
    module: <module dir or root module>
    file_type: <production | test | generated | config>
    class_fqn: <best effort>
```

## Steps

1. Identify the source of truth.
   - If a build log exists, parse it first.
   - If the user supplied only a rule and file, use those as seed inputs and
     search the repo for matching config, suppressions, and code occurrences.

2. Detect the analyzer from concrete evidence.
   - Prefer plugin names in the Maven log or `pom.xml`.
   - Use message structure only as a fallback.
   - Example prefixes such as `[pmd]`, `[checkstyle]`, or `[spotbugs]` are only
     examples. Do not assume the repo prints those exact prefixes.

3. Extract the most specific rule identifier available.
   - Keep the literal identifier from the log first.
   - Also record obvious aliases you discover later from analyzer config or the
     common-rule catalogs.

4. Resolve the file path and module.
   - Prefer the exact path from the log.
   - If the log gives only a relative path, resolve it from the module or repo root.

5. Classify `file_type`.
   - `src/test/` or common test naming patterns -> `test`
   - generated-source roots -> `generated`
   - obvious build/config classes or config resource files -> `config`
   - otherwise -> `production`

6. Group related failures.
   - Group by `(tool, rule, file_type, module)`.
   - Keep each file/line occurrence inside the batch so the later phases can
     apply one policy consistently.

7. Stop early when no parseable analyzer failure exists.
   - Report that no static-analysis errors were found and do not continue.

## Notes

- If the log uses an unfamiliar analyzer label such as `CMD`, do not invent a
  mapping. Record the label, then discover the backing plugin in later phases.
- If the rule is missing but the analyzer and file are known, keep going. Later
  phases may still infer the resolution style from config and adjacent code.
