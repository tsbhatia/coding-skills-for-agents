# Naming Convention Rules

Rules for the **Naming Conventions** dimension. Schema: RULE, NAME, SEVERITY, APPLIES_TO_MODELS, APPLIES_TO_LANGUAGES, METRIC, THRESHOLD, EVALUATION, RATIONALE.
## 2.1.1 no_single_char_variables

```
RULE: 2.1.1
NAME: no_single_char_variables
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: variable names that are single characters
THRESHOLD:
  PASS: 0 occurrences outside of loop counters (i, j, k, x, y, z in for/while)
  FAIL: any single-character variable name outside loop context
EVALUATION: ast_analysis
  TOOL: AST parser with scope analysis
  EXCEPTION: loop iterators (i, j, k), mathematical contexts (x, y, z), lambda parameters in trivial expressions
RATIONALE: >
  Anthropic's official Claude 4 best practices explicitly state: "Use descriptive
  variable names (no single letters except loop counters)." Single-character names
  provide zero semantic signal to models, forcing them to infer meaning from usage
  patterns — a process that frequently produces errors.
```

## 2.1.2 no_generic_names

```
RULE: 2.1.2
NAME: no_generic_names
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: usage of banned generic identifiers
THRESHOLD:
  PASS: 0 occurrences
  FAIL: any occurrence
EVALUATION: pattern_match
  TOOL: grep or AST search
  BANNED_NAMES: ["data","info","item","thing","obj","val","tmp","temp","result","res","ret","output","input","value","helper","utils","misc","common","shared","base","manager","handler","processor","service (without qualifier)","doStuff","handleIt","processData"]
  EXCEPTION: >
    Qualified forms are acceptable (e.g., "userDataService", "paymentHandler",
    "configUtils"). The ban is on standalone generic names used as primary identifiers
    for files, classes, or top-level functions.
RATIONALE: >
  Nick Tune's empirical approach: banning generic names via lint rules forces the
  agent to "think of a better name, and it always finds something more appropriate."
  Generic names provide no semantic context and cause models to generate equally
  vague implementations.
```

## 2.1.3 minimum_name_length

```
RULE: 2.1.3
NAME: minimum_name_length
SEVERITY: low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: average identifier length across the codebase
THRESHOLD:
  PASS: average >= 8 characters (for non-loop variables)
  WARN: average 5–7 characters
  FAIL: average < 5 characters
EVALUATION: ast_analysis
  TOOL: AST parser collecting all identifier names
  EXCLUDE: loop counters, standard abbreviations (id, ok, err, ctx, req, res, db, io, fs)
RATIONALE: >
  Short names correlate with abbreviated thinking. Models mirror naming patterns —
  a codebase of short names produces short-named AI output,   compounding ambiguity.
```

## 2.2.1 consistent_naming_convention

```
RULE: 2.2.1
NAME: consistent_naming_convention
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: adherence to a single naming convention per identifier type
THRESHOLD:
  PASS: >= 95% consistency within each identifier type
  WARN: 90–94% consistency
  FAIL: < 90% consistency
EVALUATION: ast_analysis
  TOOL: AST parser categorizing identifiers by type and checking convention
  EXPECTED_CONVENTIONS:
    python:
      variables: snake_case
      functions: snake_case
      classes: PascalCase
      constants: UPPER_SNAKE_CASE
    typescript:
      variables: camelCase
      functions: camelCase
      classes: PascalCase
      interfaces: PascalCase (no I-prefix)
      constants: UPPER_SNAKE_CASE or camelCase
      filenames: kebab-case or PascalCase (for components)
    go:
      exported: PascalCase
      unexported: camelCase
      packages: lowercase_single_word
    rust:
      variables: snake_case
      functions: snake_case
      types: PascalCase
      constants: UPPER_SNAKE_CASE
      modules: snake_case
    java:
      variables: camelCase
      methods: camelCase
      classes: PascalCase
      constants: UPPER_SNAKE_CASE
      packages: lowercase.dotted
    react:
      components: PascalCase
      hooks: camelCase (use-prefix)
      props_interfaces: PascalCase + Props suffix
RATIONALE: >
  OpenAI's Codex prompting guide requires: "follow existing patterns, helpers,
  naming, formatting." Mixed conventions confuse models and produce inconsistent
  output. Specify conventions explicitly   in context files.
```

## 2.3.1 no_ambiguous_abbreviations

```
RULE: 2.3.1
NAME: no_ambiguous_abbreviations
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: use of non-standard abbreviations in identifiers
THRESHOLD:
  PASS: 0 ambiguous abbreviations
  FAIL: any ambiguous abbreviation detected
EVALUATION: pattern_match
  TOOL: custom dictionary check against identifier names
  ALLOWED_ABBREVIATIONS: ["id","url","uri","api","http","html","css","js","ts","db","sql","io","os","fs","ui","ux","tcp","udp","ip","dns","ssh","ssl","tls","jwt","oauth","json","xml","yaml","csv","pdf","svg","png","jpg","err","ctx","req","res","msg","pkg","cmd","env","src","dst","min","max","len","idx","num","str","int","bool","fn","arg","param","config","init"]
  BANNED_PATTERNS: >
    Any abbreviation not in the allowed list that is 2-4 characters
    and could have multiple interpretations (e.g., "calc", "proc", "mgr",
    "svc", "hdlr", "impl", "util", "gen", "exec", "desc")
RATIONALE: >
  Google's prompting strategy warns against "domain-specific terms, acronyms,
  or initialisms" without explicit definition. An LLM encountering calcTRV()
  cannot reliably determine whether TRV means total revenue, traversal, or travel.
```
