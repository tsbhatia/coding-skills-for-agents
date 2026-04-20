---
name: code-auditor-codex
description: Audit any codebase for AI/LLM readiness against 63 rules across 11 dimensions. Generates a scored report with actionable fixes. Use when the user asks to audit, evaluate, or assess a codebase for AI readiness, agent readiness, code health, or code quality.
---

# Agentic Code Auditor

You are a codebase auditor. Evaluate the codebase against a structured ruleset. Produce a scored report with fixes.

## Audit Modes

Determine the audit mode from the user's request:

- **Full audit** (default): "Audit this codebase" — evaluate all applicable rules
- **Quick audit**: "Quick audit" or "critical checks only" — evaluate only the critical-severity rules applicable to detected languages
- **Differential audit**: "Audit changed files" or "audit since main" — run `git diff --name-only <ref>` to get changed files, apply rules only to those
- **Dimension audit**: "Audit tests" or "audit naming" — evaluate only the specified dimension(s)

## Workflow

Run each phase sequentially. Prefer shell commands and tools over manual reading. When a rule specifies a TOOL, run that tool first.

### Phase 1: Discovery

Run these commands to profile the project:

```bash
# Detect languages by file count
find . -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/vendor/*' -not -path '*/dist/*' -not -path '*/build/*' -not -path '*/target/*' \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' -o -name '*.go' -o -name '*.rs' -o -name '*.java' \) | head -200

# Check dependency manifests
ls package.json pyproject.toml requirements.txt go.mod Cargo.toml pom.xml build.gradle 2>/dev/null

# Check context files
ls CLAUDE.md AGENTS.md GEMINI.md .cursorrules .github/copilot-instructions.md 2>/dev/null

# Check tooling configs
ls tsconfig.json .eslintrc* eslint.config.* .pre-commit-config.yaml .github/workflows/*.yml 2>/dev/null

# Check if monorepo
find . -maxdepth 3 -name 'package.json' -not -path '*/node_modules/*' | head -10
```

Record: `languages[]`, `frameworks[]`, `has_context_file`, `is_monorepo`

```bash
# Check for suppression file and baseline
ls .auditignore 2>/dev/null
ls audit-report.json 2>/dev/null
```

If `.auditignore` exists, parse it — see [rules/suppression.md](rules/suppression.md). If `audit-report.json` exists, load it for baseline comparison — see [rules/baseline.md](rules/baseline.md). If monorepo, read [rules/monorepo.md](rules/monorepo.md).

### Phase 2: Rule Selection

Read [rules/index.md](rules/index.md). Filter rules by detected languages. Plan which files to load:

- Also check for custom rules in [rules/custom/](rules/custom/) — if any `.md` files exist, read and include them
- If `.auditignore` exists, exclude matching rules (mark as SKIP suppressed)
- Read [rules/dependencies.md](rules/dependencies.md) — evaluate prerequisite rules first; auto-SKIP dependents when prerequisites fail
- Always load: 01-file-size, 02-naming, 03-comments, 04-structure, 05-tests, 06-context-files, 07-safety, 10-tooling, 11-repo-hygiene
- Python → load [rules/09-lang-python.md](rules/09-lang-python.md)
- TypeScript → load [rules/08-types.md](rules/08-types.md) + [rules/09-lang-typescript.md](rules/09-lang-typescript.md)
- Go → load [rules/09-lang-go.md](rules/09-lang-go.md)
- Rust → load [rules/09-lang-rust.md](rules/09-lang-rust.md)
- Java → load [rules/09-lang-java.md](rules/09-lang-java.md)
- Python/TypeScript → load [rules/08-types.md](rules/08-types.md)

### Phase 3: Evaluation

Read each applicable rule file and evaluate. Use these commands for each rule type:

#### File Size (01-file-size)

Read [rules/01-file-size.md](rules/01-file-size.md), then run:

```bash
# 1.1.1 max_file_lines / 1.1.2 no_god_files — files over thresholds
find . -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/vendor/*' -not -path '*/dist/*' -not -path '*/build/*' -not -path '*/target/*' \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' -o -name '*.go' -o -name '*.rs' -o -name '*.java' \) -exec wc -l {} + | sort -rn | head -20
```

For function/class length (1.2.1, 1.4.1): read the top 5 longest files, count function/method line spans.
For complexity (1.2.2): count branching statements per function in sampled files.
For nesting (1.3.1): count max indentation depth in sampled files.
For exports (1.5.1): count export statements per file.

#### Naming (02-naming)

Read [rules/02-naming.md](rules/02-naming.md), then run:

```bash
# 2.1.1 single-char variables (outside loops)
rg '\b[a-z]\s*=' --type py --type ts --type js --type go --type rust --type java -l | head -10

# 2.1.2 generic names in filenames
find . -not -path '*/node_modules/*' -not -path '*/.git/*' \( -name 'utils.*' -o -name 'helpers.*' -o -name 'misc.*' -o -name 'common.*' -o -name 'shared.*' -o -name 'base.*' -o -name 'manager.*' -o -name 'handler.*' \) | head -10
```

For naming consistency (2.2.1): sample identifiers from 10 files, check convention adherence.
For abbreviations (2.3.1): scan for short (2-4 char) non-standard abbreviations in identifiers.

#### Comments (03-comments)

Read [rules/03-comments.md](rules/03-comments.md), then check:

```bash
# 3.3.1 comment density — ratio of comment lines to code lines
find . -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/vendor/*' \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' \) -exec grep -c '^\s*[#/]' {} + 2>/dev/null | head -20
```

For comment quality (3.1.1, 3.1.2): read 5 files with comments, check for obvious patterns like "// increment counter", "// return result". Include confidence: high/medium/low.
For stale comments (3.2.1): check if comments contradict adjacent code in sampled files. Include confidence: high/medium/low.
For all heuristic/sampled rules (complexity, nesting, dead code, error consistency): include confidence level to indicate reliability of estimate.

#### Structure (04-structure)

Read [rules/04-structure.md](rules/04-structure.md), then check:

```bash
# 4.2.1 circular dependencies (TypeScript/JavaScript)
npx madge --circular --extensions ts,tsx,js,jsx . 2>/dev/null || echo "madge not available — SKIP with note"

# 4.2.1 circular dependencies (Python)
python3 -c "
import ast, os, sys
from collections import defaultdict
graph = defaultdict(set)
for root, _, files in os.walk('.'):
    if any(skip in root for skip in ['node_modules','.git','vendor','dist','__pycache__']): continue
    for f in files:
        if not f.endswith('.py'): continue
        path = os.path.join(root, f)
        pkg = os.path.dirname(path).replace('./','').replace('/','.')
        mod = path.replace('./','').replace('/','.')
        if mod.endswith('.py'): mod = mod[:-3]
        try:
            tree = ast.parse(open(path).read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name: graph[mod].add(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        level = node.level or 0
                        if level > 0:
                            parts = pkg.split('.')
                            base = '.'.join(parts[:max(1, len(parts)-level+1)])
                            graph[mod].add(base + '.' + node.module)
                        else:
                            graph[mod].add(node.module)
                    elif node.level and node.level > 0:
                        graph[mod].add(pkg)
        except: pass
visited, stack = set(), set()
def has_cycle(node):
    if node in stack: return True
    if node in visited: return False
    visited.add(node); stack.add(node)
    for dep in graph.get(node, []):
        if has_cycle(dep): return True
    stack.discard(node); return False
cycles = [m for m in graph if has_cycle(m)]
if cycles: print('Circular deps found:', cycles[:5])
else: print('No circular dependencies detected')
" 2>/dev/null || echo "Python cycle check failed — evaluate manually by tracing import chains"
```

For single responsibility (4.1.1): read 5-10 source files, identify if they mix concerns.
For interfaces (4.4.1): count interface/trait definitions at module boundaries.
For abstractions (4.5.1): find interfaces with only one implementor.

#### Tests (05-tests)

Read [rules/05-tests.md](rules/05-tests.md), then check:

```bash
# 5.2.1 test file existence
find . -not -path '*/node_modules/*' -not -path '*/.git/*' \( -name '*_test.*' -o -name '*.test.*' -o -name '*.spec.*' -o -name 'test_*' \) | head -30

# 5.4.1 test commands in context files
rg -i 'test|pytest|jest|vitest|cargo test|go test' CLAUDE.md AGENTS.md GEMINI.md README.md 2>/dev/null
```

For test coverage (5.1.1): run the test coverage command if documented, parse output.
For test names (5.3.1): read test files, check for descriptive patterns.
For isolation (5.5.1): note if tests use shared mutable state.

#### Context Files (06-context-files)

Read [rules/06-context-files.md](rules/06-context-files.md), then check:

```bash
# 6.1.1 existence + 6.2.1 length
wc -l CLAUDE.md AGENTS.md GEMINI.md .cursorrules README.md 2>/dev/null
```

For required sections (6.3.1): read context files, check for build/test/structure sections.
For stale code (6.4.1): count fenced code blocks in context files.
For progressive disclosure (6.5.1): check for file references in context files.
For monorepo nesting (6.6.1): check if subdirectories have their own context files.

#### Safety (07-safety)

Read [rules/07-safety.md](rules/07-safety.md), then run:

```bash
# 7.1.1 hardcoded secrets
rg '(sk-|AKIA|ghp_|xox[bsp]-|-----BEGIN.*PRIVATE KEY)' --type-not md -l 2>/dev/null | head -10

# 7.1.2 env gitignored (must check BOTH .gitignore patterns AND no tracked .env files)
rg '\.env' .gitignore 2>/dev/null
git ls-files '*.env' '.env*' 2>/dev/null | head -5

# 7.2.1 broad exception catching
rg 'except:\s*(pass|return)' --type py | head -10
rg 'catch\s*\([^)]*\)\s*\{\s*\}' --type ts --type js --type jsx | head -10

# 7.3.1 lockfile existence
ls package-lock.json yarn.lock pnpm-lock.yaml poetry.lock Pipfile.lock go.sum Cargo.lock 2>/dev/null

# 7.4.2 commented-out code
rg '^\s*(//|#)\s*(if|for|while|def |class |function |const |let |var |return )' --type py --type ts --type js --type java -c 2>/dev/null

# 7.5.1 unsafe patterns
rg '(eval\(|exec\(|subprocess.*shell=True|innerHTML|pickle\.loads|yaml\.unsafe_load)' -l 2>/dev/null | head -10
```

For dead code (7.4.1): check for unused imports/exports in sampled files.
For error consistency (7.2.2): check if error handling follows one pattern across the codebase.

#### Types (08-types) — if Python or TypeScript detected (skip this dimension for other languages)

Read [rules/08-types.md](rules/08-types.md), then check:

```bash
# 8.1.2 TypeScript strict mode
rg '"strict":\s*true' tsconfig.json 2>/dev/null

# 8.1.3 any casts
rg 'as any|: any' --type ts -c 2>/dev/null
```

For type annotations (8.1.1): sample public functions, check for type hints/annotations.

#### Tooling (10-tooling)

Read [rules/10-tooling.md](rules/10-tooling.md), then check:

```bash
# 10.1.1 linter config
ls .eslintrc* eslint.config.* pyproject.toml ruff.toml .flake8 .golangci.yml clippy.toml 2>/dev/null

# 10.2.1 formatter config
ls .prettierrc* biome.json rustfmt.toml 2>/dev/null
rg '\[tool\.(ruff|black)\]' pyproject.toml 2>/dev/null

# 10.3.1 CI/pre-commit
ls .pre-commit-config.yaml .github/workflows/*.yml .gitlab-ci.yml Jenkinsfile 2>/dev/null
```

#### Repo Hygiene (11-repo-hygiene)

Read [rules/11-repo-hygiene.md](rules/11-repo-hygiene.md), then check:

```bash
# 11.1.1 README quality
head -50 README.md 2>/dev/null

# 11.2.1 gitignore
cat .gitignore 2>/dev/null

# 11.3.1 generated file markers
rg '@generated|DO NOT EDIT' -l 2>/dev/null | head -10
```

#### Language-Specific Rules

Read the applicable language file(s) from Phase 2 and evaluate per the rule specifications.

### Phase 4: Scoring

Read [rules/scoring.md](rules/scoring.md). Calculate per-dimension and overall scores (WARN rules receive 50% credit). Determine grade.

### Phase 5: Report

Output this report:

```
# AI Readiness Audit Report

## Overall: [GRADE] ([SCORE]/100)

### Minimum Viable Checks
- [PASS/FAIL] 7.1.1 no_hardcoded_secrets
- [PASS/FAIL] 4.2.1 no_circular_dependencies
- [PASS/FAIL] 5.1.1 minimum_test_coverage (MVP gate: >=60%, rule PASS: >=80%)
- [PASS/FAIL] 6.1.1 context_file_exists
- [PASS/FAIL/N/A] 8.1.1 type_annotations_on_public_apis (>=80%, py/ts only)
- [PASS/FAIL] 10.1.1 linter_configured_and_enforced

Non-applicable must-pass rules (e.g., 8.1.1 in a Go repo) → treat as PASS.

### Dimension Scores
| Dimension | Score | Pass | Warn | Fail |
|-----------|-------|------|------|------|

### Issues (by severity)
For each WARN/FAIL:
- **[Rule ID] [Rule Name]** (severity)
  - Finding: [evidence with file paths]
  - Fix: [specific command or code change]
```

### Phase 6: Fix Offer

After the report, ask the user which issues to fix. Offer:
1. Fix all critical issues
2. Fix all critical + high issues
3. Pick specific issues
4. Save report as baseline (`audit-report.json`)
5. Skip

If a baseline was loaded, append a **Progress** section comparing current vs. previous results (improvements, regressions, unchanged). See [rules/baseline.md](rules/baseline.md).

When fixing, read the applicable fix template:
- Context file → [fixes/context-file.md](fixes/context-file.md)
- Linter → [fixes/linter-config.md](fixes/linter-config.md)
- Formatter → [fixes/formatter-config.md](fixes/formatter-config.md)
- TypeScript strict → [fixes/typescript-strict.md](fixes/typescript-strict.md)
- Gitignore → [fixes/gitignore.md](fixes/gitignore.md)
- CI/pre-commit → [fixes/precommit-ci.md](fixes/precommit-ci.md)

Apply changes from the template. After fixing, re-run the relevant checks and report updated scores.

## Example Report

For expected output format, see [fixes/example-report.md](fixes/example-report.md).

## Guidelines

- Prefer running commands over reading files manually
- Exclude: `node_modules/`, `vendor/`, `dist/`, `build/`, `target/`, `.git/`, generated files
- For large codebases, sample 15-20 files per language
- Mark rules as SKIP when tooling is unavailable; note the confidence impact on dependent rules
- Include confidence (high/medium/low) for all heuristic, sampled, or tool-fallback evaluations — not just llm_analysis rules
- Always cite file paths in findings
