# Report A Blocker

Use this when local evidence is too weak or mixed to justify a fix or
suppression without guessing.

## Include

- analyzer, rule, file, line, and message
- config and suppression files searched
- adjacent files searched
- what evidence was found
- what evidence was missing
- the safest recommended next action

## Format

```markdown
## Static Analysis Blocker: <Analyzer> - <Rule>

**File:** `<path>`
**Line:** <N or unknown>
**Message:** `<message>`

**Investigation Summary**
- Config and suppression files checked: <list>
- Adjacent files checked: <list>
- Strongest evidence found: <summary>
- Why that evidence is insufficient: <summary>

**Options**
1. Recommended: <action> because <reason>
2. Alternative: <action> because <reason>
3. Manual review: stop without changing the code
```

## Recommendation Rules

- Recommend the option with the lowest chance of introducing incorrect behavior.
- If one option matches some local evidence and the other is purely speculative,
  recommend the evidence-backed option even if confidence is only moderate.
- If both options are speculative, recommend manual review.
