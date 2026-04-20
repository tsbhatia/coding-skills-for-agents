---
name: code-review-skill
description: >
  Reviews Skill (SKILL.md) files for correctness, readability, best-practice alignment,
  progressive disclosure, and suggested changes. Use when asked to review a Skill markdown,
  check progressive disclosure, suggest improvements, or identify issues in skill changes.
  Produces a Summary Report with a Suggested Changes section and priority-bucketed findings.
---

# Skill Code Review

## Inputs I can review
- A Skill snippet in chat
- One or more `*.md` files in the workspace
- A diff/PR description (if provided)
- If no input is provided, use `git status` and review the diff. Skills are typically in the `skills` directory.

## If no code to review (early exit)
Return: "There is no Skill code to review." Do not follow the output section. Do not prompt for more information.

## Review approach (always follow)

### Step 0 — Fetch best practices
Before reviewing, always fetch:
`https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices`

Use the "Checklist for effective Skills" section as the authoritative source for best-practices checks.

### Step 1 — skill-creator availability check
Check if `skill-creator` is listed in available skills.

**If available:** Locate and read its SKILL.md. Apply the "Skill Writing Guide" section's checks as additional review criteria alongside the fetched best practices.

**If NOT available:** Apply the fallback checks from the "Skill-creator fallback checks" section below.

### Step 2 — Correctness
Check for:
- Spelling mistakes
- Grammar mistakes
- Long or complex sentences and paragraphs
- Skill cannot start with whitespace

### Step 3 — Best Practices
Using the checklist fetched in Step 0, flag any failing item. Key areas:

- **Name**: lowercase/hyphens only, ≤64 chars, no reserved words
- **Description**: third-person, specific, "what" + "when", ≤1024 chars, no XML tags
- **Content**: no time-sensitive dates, consistent terminology, concrete examples, clear workflows
- **Code/scripts** (if present): error handling, no magic numbers, packages listed

### Step 4 — Progressive Disclosure
Progressive disclosure means large detail content must NOT be inlined into SKILL.md — it must live in separate files. SKILL.md may reference those files in any valid way: explicit markdown links, file paths passed to subagents as context, `@file` imports, or prose references like "see `docs/foo.md`".

Verify:
1. SKILL.md body ≤500 lines?
2. Are any large blocks of content (>50 lines of reference material, docs, or data) inlined directly in SKILL.md instead of living in a separate file?
3. For any referenced detail file: is the reference from SKILL.md direct (not chained through another file)?
4. Do detail files ≥100 lines have their own internal table of contents or section headers?

## Skill-creator fallback checks
When skill-creator is not available, apply these checks:

- **Voice**: imperative form ("Use X", not "You should use X")
- **Explain the why**: reasoning behind rules, not just rules; avoid unexplained ALL-CAPS directives (MUST/NEVER without context)
- **Description third-person**: "Processes X…" not "I can help you…"
- **Examples**: complex output formats should include input/output examples
- **Output templates**: skills with fixed output structure should provide a template
- **Consistent terminology**: one term per concept throughout
- **No time-sensitive info**: no year-specific conditions; use `<details>` "old patterns" blocks for deprecated content
- **Lean prompt**: every instruction earns its place; cut content that doesn't help

## Output format

```
### Summary Report

**Overall:** PASS / NEEDS WORK / MAJOR ISSUES

**Checklist**
| Check                    | Result |
|--------------------------|--------|
| Name conventions         | ✓/✗   |
| Description quality      | ✓/✗   |
| SKILL.md size            | ✓/✗   |
| Progressive disclosure   | ✓/✗   |
| Spelling/grammar         | ✓/✗   |
| Best-practices alignment | ✓/✗   |

**Suggested Changes** — in priority order:
1. [section/line] — what to change and why
2. ...

### High priority issues
### Medium priority issues
### Low priority / nits
### Suggested patch(es) (only if appropriate)
```

## Rules
- Do not invent project requirements or commands. If something is unknown, say so and ask.
- Reference concrete Skill locations (file + section; line numbers when available).
- Keep feedback actionable and avoid broad, vague advice.
