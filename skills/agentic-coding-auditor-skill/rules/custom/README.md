# Custom Rules

Place your own rule files here. The auditor will automatically discover and evaluate any `.md` files in this directory alongside the built-in rules.

## Rule Schema

Each custom rule must follow this format inside a fenced code block:

```
RULE: [DIMENSION].[CATEGORY].[NUMBER]
NAME: [snake_case_identifier]
SEVERITY: critical | high | medium | low
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all | [comma-separated list]
METRIC: [what to measure]
THRESHOLD:
  PASS: [condition]
  WARN: [condition]  (optional)
  FAIL: [condition]
EVALUATION: [static_analysis | ast_analysis | pattern_match | llm_analysis | file_analysis | filesystem_analysis | content_analysis | tool_output]
  TOOL: [how to check]
RATIONALE: [why this matters for AI agent performance]
```

## Example

Create a file `my-team-rules.md`:

```markdown
# Team-Specific Rules

## Max API Endpoints Per File

RULE: 12.1.1
NAME: max_endpoints_per_file
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: typescript, python
METRIC: number of route/endpoint handlers per file
THRESHOLD:
  PASS: <= 5
  WARN: 6-10
  FAIL: > 10
EVALUATION: ast_analysis
  TOOL: count @Get, @Post, @Put, @Delete decorators or router.get/post/put/delete calls per file
RATIONALE: >
  Files with many endpoints become too large for agents to reason about effectively.
  Each endpoint should be in a focused controller file.
```

## Guidelines

- Use rule IDs starting at 12.x.x to avoid conflicts with built-in rules (1.x.x - 11.x.x)
- Keep each file under 150 lines
- Include RATIONALE explaining why the rule matters for AI agents
- Severity determines score weight: critical=10, high=5, medium=2, low=1
