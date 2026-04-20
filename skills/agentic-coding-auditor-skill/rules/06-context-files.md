# Context and Orientation File Rules

> **Dimension**: Context and Orientation Files | **Source**: AI/LLM Codebase Evaluation Rules v1.0.0

## 6.1 Context File Existence

```
RULE: 6.1.1
NAME: context_file_exists
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of at least one AI context file at project root
THRESHOLD:
  PASS: at least one of [CLAUDE.md, AGENTS.md, GEMINI.md, .cursorrules,
        .github/copilot-instructions.md, .windsurfrules] exists at root
  FAIL: no context file found
EVALUATION: filesystem_check
  TOOL: file existence check at project root
RATIONALE: >
  Context files are the primary mechanism for teaching AI agents about a
  codebase. Without them, agents operate blind — guessing at conventions,
  build commands, architecture, and constraints. OpenAI's own repo contains
  88 AGENTS.md files.
```
## 6.2 Context File Length

```
RULE: 6.2.1
NAME: context_file_not_too_long
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: line count of root-level context files
THRESHOLD:
  PASS: <= 150 lines
  WARN: 151–300 lines
  FAIL: > 300 lines
EVALUATION: static_analysis
  TOOL: wc -l on context files
RATIONALE: >
  Frontier thinking LLMs can follow roughly 150–200 instructions with
  reasonable consistency. Claude Code's system prompt alone consumes ~50
  instructions. Smaller models show exponential decay in instruction-following
  as count increases. Every unnecessary instruction degrades adherence to
  critical instructions. HumanLayer keeps root CLAUDE.md to <60 lines.
```
## 6.3 Context File Structure

```
RULE: 6.3.1
NAME: context_file_has_required_sections
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of essential sections in context files
THRESHOLD:
  PASS: all REQUIRED sections present; >= 2 RECOMMENDED sections present
  WARN: all REQUIRED sections present; < 2 RECOMMENDED sections
  FAIL: any REQUIRED section missing
EVALUATION: content_analysis
  TOOL: section header detection in markdown files
  REQUIRED_SECTIONS: [
    "build/compile commands (how to build the project)",
    "test commands (how to run tests — full suite and individual)",
    "project structure overview (key directories and their purposes)"
  ]
  RECOMMENDED_SECTIONS: [
    "tech stack and key dependencies",
    "naming and style conventions (only what linters can't enforce)",
    "known gotchas/constraints/warnings",
    "architecture decisions or pointers to ADRs",
    "verification/lint commands"
  ]
RATIONALE: >
  The WHAT/WHY/HOW framework: WHAT (stack, structure), WHY (purpose, decisions),
  HOW (build, test, deploy, verify). If the agent can discover it by reading
  the codebase, including it in context files "actually makes performance worse."
```
## 6.4 No Code Snippets in Context Files

```
RULE: 6.4.1
NAME: no_stale_code_in_context_files
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of code blocks in context files
THRESHOLD:
  PASS: 0 code blocks, or code blocks that are commands only (build/test/lint)
  WARN: 1–3 code blocks containing example implementation code
  FAIL: > 3 code blocks containing implementation examples
EVALUATION: content_analysis
  TOOL: markdown parser counting fenced code blocks
  EXCEPTION: command-line invocations, configuration snippets, file path references
RATIONALE: >
  HumanLayer warns: "Don't include code snippets in these files if possible;
  they will become out-of-date quickly. Instead, include file:line references."
  Stale code examples in context files are actively harmful — models may follow
  the outdated example rather than the actual codebase patterns.
```
## 6.5 Progressive Disclosure

```
RULE: 6.5.1
NAME: context_uses_progressive_disclosure
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: whether detailed guidance is in separate files referenced from root context
THRESHOLD:
  PASS: root context file references separate detail files OR root file is < 100 lines
  WARN: root context file is 100–200 lines with no references to detail files
  FAIL: root context file is > 200 lines with all information inline
EVALUATION: content_analysis
  TOOL: check for file references (e.g., "See docs/architecture.md", "Read agent_docs/conventions.md")
  RECOMMENDED_STRUCTURE: >
    agent_docs/ (or docs/)
      ├── building_the_project.md
      ├── running_tests.md
      ├── code_conventions.md
      └── service_architecture.md
RATIONALE: >
  Progressive disclosure preserves the instruction budget. The root file
  provides essential commands and pointers; detail files are read on-demand
  when relevant. This saves 40-60% of context tokens on typical interactions.
```
## 6.6 Hierarchical Context in Monorepos

```
RULE: 6.6.1
NAME: monorepo_has_nested_context
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of context files in subdirectories of monorepos
THRESHOLD:
  PASS: each package/service directory (>10 files) has its own context file
        OR a single well-organized root file with per-package sections
  WARN: some packages have context files, others don't
  FAIL: only root-level context file in a monorepo with 3+ packages
EVALUATION: filesystem_analysis
  TOOL: directory scanner checking for context files in package directories
  APPLIES_WHEN: project has >1 package directory or >3 service directories
RATIONALE: >
  Claude supports nested CLAUDE.md files per directory. OpenAI's own repo
  contains 88 AGENTS.md files. Gemini CLI auto-discovers GEMINI.md per directory.
  Nested context files scope instructions to relevant code, reducing noise.
```
