# Installation Guide

Detailed installation instructions for each supported IDE and CLI tool.

## Prerequisites

- Git (to clone the repo)
- The target IDE or CLI tool installed

```bash
git clone <internal-repo-url>/agentic-code-auditor-skill.git
cd agentic-code-auditor-skill
```

---

## Cursor

Cursor supports skills as directories with a `SKILL.md` file. Choose a model-optimized variant.

### Available Models

| Model | File | Best For |
|-------|------|----------|
| Claude Opus 4.6 | `adapters/cursor/opus/SKILL.md` | Deep reasoning, nuanced analysis, parallel evaluation |
| Codex 5.3 | `adapters/cursor/codex/SKILL.md` | Tool-first, command-driven, fast static analysis |
| Gemini 3.1 Pro | `adapters/cursor/gemini/SKILL.md` | Structured output, template-driven, tabular reports |

### Personal Install (available in all projects)

```bash
# Replace MODEL with: opus, codex, or gemini
mkdir -p ~/.cursor/skills/code-auditor && \
  cp -r adapters/cursor/MODEL/* ~/.cursor/skills/code-auditor/ && \
  cp -r rules ~/.cursor/skills/code-auditor/rules && \
  cp -r fixes ~/.cursor/skills/code-auditor/fixes
```

### Project Install (scoped to one repository)

```bash
# Run from the target project root
mkdir -p .cursor/skills/code-auditor && \
  cp /path/to/agentic-code-auditor-skill/adapters/cursor/MODEL/SKILL.md .cursor/skills/code-auditor/ && \
  cp -r /path/to/agentic-code-auditor-skill/rules .cursor/skills/code-auditor/rules && \
  cp -r /path/to/agentic-code-auditor-skill/fixes .cursor/skills/code-auditor/fixes
```

### Verify

Open Cursor in the target project, start a new chat, and type:

> "Audit this codebase for AI readiness"

The agent should begin with a discovery phase scanning for languages and config files.

### Uninstall

```bash
# Personal
rm -rf ~/.cursor/skills/code-auditor

# Project
rm -rf .cursor/skills/code-auditor
```

---

## Claude CLI

Claude CLI reads `CLAUDE.md` files and supports `@` imports for referencing additional files.

### Project Install

```bash
# Run from the target project root
cp /path/to/agentic-code-auditor-skill/adapters/claude-cli/CLAUDE.md ./CLAUDE.md
cp -r /path/to/agentic-code-auditor-skill/rules .audit-rules
cp -r /path/to/agentic-code-auditor-skill/fixes .audit-fixes
```

If you already have a `CLAUDE.md`, append instead:

```bash
echo "" >> CLAUDE.md
cat /path/to/agentic-code-auditor-skill/adapters/claude-cli/CLAUDE.md >> CLAUDE.md
cp -r /path/to/agentic-code-auditor-skill/rules .audit-rules
cp -r /path/to/agentic-code-auditor-skill/fixes .audit-fixes
```

Optionally add `.audit-rules/` to `.gitignore` if you don't want to commit the rules:

```bash
echo '.audit-rules/' >> .gitignore
```

### Global Install

```bash
cat /path/to/agentic-code-auditor-skill/adapters/claude-cli/CLAUDE.md >> ~/.claude/CLAUDE.md
cp -r /path/to/agentic-code-auditor-skill/rules ~/.claude/audit-rules
```

For global install, update the `@` import paths in `~/.claude/CLAUDE.md` to reference `~/. claude/audit-rules/` instead of `.audit-rules/`.

### Verify

```bash
cd /path/to/your/project
claude
# Then type: "Audit this codebase for AI readiness"
```

### Uninstall

```bash
# Project
rm CLAUDE.md  # or remove the appended section
rm -rf .audit-rules

# Global
# Remove the auditor section from ~/.claude/CLAUDE.md
rm -rf ~/.claude/audit-rules
```

---

## Claude UI (claude.ai)

Claude UI uses Projects with uploaded knowledge files.

### Install

1. Go to [claude.ai](https://claude.ai)
2. Click **Projects** in the sidebar, then **Create Project**
3. Name it "Code Auditor" (or your preference)
4. In the project settings, click **Add knowledge**
5. Upload all files from the `rules/` directory:
   - `index.md`, `scoring.md`
   - `01-file-size.md`, `02-naming.md`, `03-comments.md`, `04-structure.md`
   - `05-tests.md`, `06-context-files.md`, `07-safety.md`, `08-types.md`
   - `10-tooling.md`, `11-repo-hygiene.md`
   - Upload only the language files for your stack: `09-lang-python.md`, `09-lang-typescript.md`, `09-lang-go.md`, `09-lang-rust.md`, `09-lang-java.md`
6. Open `adapters/claude-ui/project-prompt.md` and copy the **Project Instructions** section
7. Paste it into the project's **Custom Instructions** field

### Usage

1. Open the Code Auditor project
2. Start a new conversation
3. Upload your source files (or paste them) and ask: "Audit this codebase for AI readiness"

### Limitations

- Claude UI cannot run shell commands — evaluations requiring tool output (test coverage, linter runs) will be marked SKIP
- File count is limited by upload size — for large codebases, upload the most representative files

### Uninstall

Delete the project from claude.ai.

---

## Codex CLI

Codex CLI reads `AGENTS.md` files. The adapter is self-contained (no additional files needed).

### Install

```bash
cp /path/to/agentic-code-auditor-skill/adapters/codex-cli/AGENTS.md /path/to/your/project/AGENTS.md
```

If you already have an `AGENTS.md`, you can:
- Rename the existing file and use the auditor's version
- Or manually merge the content

### Verify

```bash
cd /path/to/your/project
codex
# Then type: "Audit this codebase for AI readiness"
```

### Notes

- The Codex CLI adapter is fully self-contained (all rules inlined) — no additional files needed
- File size: ~12KB (well under the 32KiB combined limit)
- Optimized for Codex's strengths: explicit shell commands for static analysis

### Uninstall

```bash
rm AGENTS.md  # or restore your original
```

---

## VS Code (GitHub Copilot)

VS Code uses `.github/copilot-instructions.md` for repository-wide instructions and `.github/instructions/` for scoped instruction files.

### Install

```bash
cd /path/to/your/project
mkdir -p .github/instructions

# Copy instruction files
cp /path/to/agentic-code-auditor-skill/adapters/vscode/copilot-instructions.md .github/
cp /path/to/agentic-code-auditor-skill/adapters/vscode/instructions/code-audit.instructions.md .github/instructions/

# Copy rule files
cp -r /path/to/agentic-code-auditor-skill/rules .audit-rules
```

If you already have a `.github/copilot-instructions.md`, append the auditor content:

```bash
echo "" >> .github/copilot-instructions.md
cat /path/to/agentic-code-auditor-skill/adapters/vscode/copilot-instructions.md >> .github/copilot-instructions.md
```

### Verify

Open VS Code in the project, open Copilot Chat, and ask:

> "Audit this codebase for AI readiness"

### Notes

- Works with Copilot Chat and Copilot agent mode
- The `#file:` references in the instruction files point to `.audit-rules/` for rule details
- Commit `.github/copilot-instructions.md`, `.github/instructions/`, and `.audit-rules/` to share with your team

### Uninstall

```bash
rm .github/copilot-instructions.md  # or remove the auditor section
rm .github/instructions/code-audit.instructions.md
rm -rf .audit-rules
```

---

## Troubleshooting

### Agent doesn't recognize the audit command
- Verify files are in the correct location for your IDE
- For Cursor: check that `~/.cursor/skills/code-auditor/SKILL.md` exists
- For Claude CLI: check that `CLAUDE.md` exists at project root
- Restart the IDE or start a new conversation

### Agent reads rules but doesn't evaluate
- The agent may need explicit prompting: "Run the full audit against all applicable rules"
- For Codex CLI: all rules are inlined, so this should not happen

### Rules directory not found
- Check relative paths in the adapter file match where you placed `rules/`
- For Cursor: `rules/` should be inside the skill directory
- For Claude CLI: `.audit-rules/` should be at the project root
- For VS Code: `.audit-rules/` should be at the project root
