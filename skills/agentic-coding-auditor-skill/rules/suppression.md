# Suppression

Rules can be suppressed at the project or file level. Suppressed rules are reported as **SKIP (suppressed)** and excluded from scoring.

## .auditignore

Create a `.auditignore` file at the project root. Each line is a rule ID or pattern to suppress:

```
# Suppress specific rules
1.1.1
3.1.1

# Suppress an entire dimension (all rules starting with prefix)
6.*

# Suppress a rule for specific files only
1.1.1:src/generated/**
7.4.2:src/legacy/**

# Suppress with reason (comment on same line)
3.3.1  # Team decided comment density threshold doesn't apply to our API layer
```

### Format

```
RULE_ID                     # suppress everywhere
RULE_ID:GLOB_PATTERN        # suppress only for matching files
DIMENSION_PREFIX.*          # suppress entire dimension
```

Lines starting with `#` are comments.

## Inline Suppression

Suppress a rule for a specific file by adding a comment at the top of the file (first 5 lines):

```typescript
// audit-ignore 1.1.1, 1.2.1
```

```python
# audit-ignore 1.1.1, 1.2.1
```

Multiple rule IDs can be comma-separated.

## Evaluation Behavior

1. Before evaluating a rule, check if it is suppressed by `.auditignore` or inline comment
2. If suppressed, record as `SKIP (suppressed)` with no further evaluation
3. Suppressed rules do NOT count toward `TOTAL_POSSIBLE` in the scoring formula
4. Suppressed rules are listed in a separate "Suppressed Rules" section of the report
5. If all rules in a dimension are suppressed, the dimension is omitted from the dimension scores table

## Example Report Section

```
## Suppressed Rules (4 rules)

| Rule | Reason |
|------|--------|
| 1.1.1 | .auditignore |
| 3.1.1 | .auditignore |
| 6.* (6 rules) | .auditignore — entire dimension |
| 1.2.1 | inline: src/legacy/parser.ts |
```
