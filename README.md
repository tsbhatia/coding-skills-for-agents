# coding-skills-for-agents

A curated collection of reusable AI agent skills for Claude Code, Codex CLI, and Cline — covering the full software development lifecycle: code review, TDD, refactoring, documentation, feature planning, and more.

Works with any skill-compatible AI coding agent. Install once, use everywhere.

---

## Quick Install

```bash
git clone https://github.com/taranjeetsinghbhatia/coding-skills-for-agents.git
cd coding-skills-for-agents

# Install for all agents (Claude, Codex, Cline)
./global_install.sh --all

# Or install for a specific agent
./global_install.sh --claude
./global_install.sh --codex
./global_install.sh --cline

# Preview what will be installed
./global_install.sh --list
```

Skills are copied to `~/.claude/skills`, `~/.codex/skills`, and `~/.cline/skills` respectively.

---

## Skills

### Code Quality

| Skill | Description |
|-------|-------------|
| `code-review-skill` | Structured code review with severity labels (blocking / important / nit / suggestion) |
| `code-review-java` | Java-specific code review covering correctness, readability, performance, and security |
| `code-simplify` | Simplifies over-abstracted, verbose, or repetitive code from AI first-pass output |
| `code-refactor-module` | Refactors at package/module/class level — responsibility ownership and duplicate abstraction |
| `agentic-coding-auditor-skill` | Audits codebases for AI/LLM readiness across 63 rules and 11 dimensions, scored A+–F |
| `fix-static-analysis` | Investigates and resolves static analysis build failures following repo conventions |

### Testing

| Skill | Description |
|-------|-------------|
| `code-tdd-impl` | Test-driven development with red-green-refactor loop |
| `code-unit-test-impl` | Writes behavior-focused unit tests matched to local conventions and build tooling |
| `java-test-coverage` | Analyzes JaCoCo coverage reports and implements tests for undertested classes |
| `test-java-onboard` | Ensures a project is correctly configured for Java unit testing |

### Feature Development

| Skill | Description |
|-------|-------------|
| `feature-create` | Takes a feature idea through brainstorm → research → proposal, producing persistent design artifacts |
| `feature-implement` | Converts feature-create outputs into EPICS, tasks, and execution-ready delivery artifacts |
| `plans-implement` | Executes dependency-ordered EPIC tasks with a continuous implement-review-remediate loop |
| `plans-task-gap-plan-create` | Turns a behavior change request into dependency-ordered planning artifacts for `plans-implement` |

### Documentation

| Skill | Description |
|-------|-------------|
| `docs-arch-summary-create` | Generates an architecture summary covering codebase patterns, conventions, and technologies |
| `docs-impl-guide-create` | Documents project-specific implementation guidance for a given type (Service, Repository, etc.) |
| `docs-writing-clearly-and-concisely` | Applies Strunk's writing rules to docs, commit messages, error messages, and UI text |

### Onboarding & Context

| Skill | Description |
|-------|-------------|
| `repo-onboard` | Produces a full suite of AI context documents: AGENTS.md, CLAUDE.md, ARCHITECTURE.md, PATTERNS.md, DATAFLOW.md, DECISIONS.md, GLOSSARY.md, and ADRs |
| `memory-bank` | Creates and maintains a persistent AI agent memory bank for long-running sessions |
| `focus-chain` | Focus Chain protocol — a persistent, resumable task queue for multi-step agent operations |

### Integrations & Tools

| Skill | Description |
|-------|-------------|
| `github` | GitHub and PR workflows via `gh` CLI — browse, create, review, and post PR comments |
| `slack-messaging` | Search, send, and read Slack messages and threads via the Slack Web API |
| `mvn-build-help` | Shared Maven build helper with a polling wrapper for stable, readable build output |
| `openai-docs` | Fetches up-to-date OpenAI API documentation with citations and model selection guidance |
| `imagegen` | Generates and edits raster images (photos, illustrations, mockups, sprites) |

### Meta / Agent Infrastructure

| Skill | Description |
|-------|-------------|
| `skill-creator` | Creates, modifies, and benchmarks skills — includes eval and description optimization |
| `skill-installer` | Installs skills from a curated list or any GitHub repo path |
| `plugin-creator` | Scaffolds Codex plugin directories with required manifests and marketplace metadata |

---

## Compatibility

| Agent | Supported |
|-------|-----------|
| [Claude Code](https://claude.ai/code) | Yes — `~/.claude/skills/` |
| [Codex CLI](https://github.com/openai/codex) | Yes — `~/.codex/skills/` |
| [Cline](https://github.com/cline/cline) | Yes — `~/.cline/skills/` |

---

## Adding Your Own Skills

Each skill is a folder with a `SKILL.md` file at minimum:

```
skills/
└── my-skill/
    └── SKILL.md       # Required — name, description, instructions
    └── reference.md   # Optional — supporting context
    └── scripts/       # Optional — helper scripts the agent can run
```

`SKILL.md` frontmatter:

```yaml
---
name: my-skill
description: One-line description the agent uses to decide when to invoke this skill.
---

# Instructions
...
```

Run `./global_install.sh --force` after adding new skills to sync them.

---

## License

MIT
