# Safety and Predictability Rules

> **Dimension**: Safety and Predictability | **Source**: AI/LLM Codebase Evaluation Rules v1.0.0

## 7.1 Secrets Hygiene

```
RULE: 7.1.1
NAME: no_hardcoded_secrets
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of hardcoded secrets, API keys, or credentials in source code
THRESHOLD:
  PASS: 0 hardcoded secrets
  FAIL: any hardcoded secret detected
EVALUATION: static_analysis
  TOOL: trufflehog, gitleaks, detect-secrets, or custom regex
  PATTERNS: ["API keys (sk-*, AKIA*, ghp_*, xox[bsp]-*)", "private keys (-----BEGIN.*PRIVATE KEY-----)", "connection strings with credentials", "JWT tokens", "password assignments in non-test code", "bearer tokens"]
  EXCEPTION: test fixtures with clearly fake values (e.g., "test-api-key-123")
RATIONALE: Agents put API keys in files to fix deps; they remove safety checks. Hardcoded secrets are a security risk and a pattern agents replicate.
```

```
RULE: 7.1.2
NAME: env_file_gitignored
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: .env files are in .gitignore
THRESHOLD:
  PASS: .gitignore contains .env patterns AND no .env files are tracked
  FAIL: .env files are tracked in git OR .gitignore missing .env patterns
EVALUATION: filesystem_analysis
  TOOL: git ls-files + .gitignore parser
  CHECK_PATTERNS: [".env", ".env.*", "*.env", ".env.local", ".env.production"]
RATIONALE: Agents create/modify .env files; without gitignore, secrets can be committed. Claude supports permission deny for .env.
```
## 7.2 Error Handling
```
RULE: 7.2.1
NAME: no_broad_exception_catching
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: python, typescript, java
METRIC: usage of broad exception catching without re-raising or specific handling
THRESHOLD:
  PASS: 0 bare except/catch blocks that silently swallow errors
  FAIL: any broad catch that doesn't log, re-raise, or handle specifically
EVALUATION: ast_analysis
  TOOL: AST parser searching for exception handlers
  BANNED_PATTERNS: python: ["except: pass", "except Exception: pass", "except Exception as e: pass", "except: return None", "except: return False"] | typescript: ["catch (e) {}", "catch (e) { /* empty */ }", "catch { }", ".catch(() => {})", ".catch(() => null)"] | java: ["catch (Exception e) {}", "catch (Throwable t) {}"]
RATIONALE: Codex: no broad catches or silent defaults; propagate errors explicitly. Anthropic: validate at boundaries. LLMs produce silent failures via broad catch.
```
```
RULE: 7.2.2
NAME: consistent_error_patterns
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: consistency of error handling approach within the codebase
THRESHOLD:
  PASS: >= 90% of error handling follows the same pattern
  WARN: 75–89%
  FAIL: < 75%
EVALUATION: ast_analysis
  TOOL: pattern classifier across error handling sites
  EXPECTED_CONSISTENCY: go: if err != nil | rust: Result<T,E> + ? | python: specific exceptions + logging | typescript: typed errors/Result | java: checked exceptions
RATIONALE: Mixed patterns (exceptions vs Result) confuse agents; they create hybrid error handling that breaks at integration.
```
## 7.3 Dependency Management
```
RULE: 7.3.1
NAME: dependencies_version_pinned
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: percentage of dependencies with pinned versions (exact or lockfile)
THRESHOLD:
  PASS: 100% of dependencies have exact versions OR a lockfile exists and is committed
  WARN: lockfile exists but some deps use ranges without lockfile
  FAIL: no lockfile AND dependencies use unpinned ranges
EVALUATION: file_analysis
  TOOL: dependency file parser
  CHECKS: python: requirements.txt == or poetry.lock | typescript: package-lock/yarn/pnpm committed | go: go.sum | rust: Cargo.lock | java: explicit versions or lock
RATIONALE: 68.3% of AI-generated projects execute out-of-box; 13.5x dep expansion. Agents suggest outdated versions. Pinned versions prevent failures.
```
```
RULE: 7.3.2
NAME: no_wildcard_dependencies
SEVERITY: high
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: dependencies using wildcard or latest version specifiers
THRESHOLD:
  PASS: 0 wildcard dependencies
  FAIL: any dependency using *, latest, or unbounded ranges
EVALUATION: file_analysis
  TOOL: dependency file parser
  BANNED_PATTERNS: ["*", "latest", ">=X.Y without <Z", "^X (without lockfile)"]
RATIONALE: Wildcard deps cause non-deterministic builds. Agents add deps without constraints; builds break when upstream changes.
```
## 7.4 Dead Code
```
RULE: 7.4.1
NAME: no_dead_code
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: unused exports, functions, variables, imports, and unreachable code
THRESHOLD:
  PASS: 0 dead code items detected
  WARN: 1–5 items
  FAIL: > 5 items
EVALUATION: static_analysis
  TOOL: typescript: knip/ts-prune/eslint | python: vulture/pylint | go: go vet/staticcheck | rust: dead_code | java: IntelliJ/SpotBugs
RATIONALE: Dead code wastes tokens and misleads AI. Agents copy-paste dead patterns. OpenAI uses Codex to remove deprecated patterns.
```
```
RULE: 7.4.2
NAME: no_commented_out_code
SEVERITY: medium
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: blocks of commented-out code
THRESHOLD:
  PASS: 0 blocks of commented-out code (>= 3 consecutive commented lines that appear to be code)
  WARN: 1–2 blocks
  FAIL: > 2 blocks
EVALUATION: pattern_match
  TOOL: regex or LLM-based detection of commented code blocks
  EXCEPTION: code examples in documentation comments
RATIONALE: Commented-out code confuses AI about intent. Models may uncomment it or replicate the pattern.
```
## 7.5 Security Patterns
```
RULE: 7.5.1
NAME: no_unsafe_ai_patterns
SEVERITY: critical
APPLIES_TO_MODELS: all
APPLIES_TO_LANGUAGES: all
METRIC: presence of common AI-introduced security anti-patterns
THRESHOLD:
  PASS: 0 unsafe patterns
  FAIL: any unsafe pattern detected
EVALUATION: static_analysis
  TOOL: semgrep, bandit, eslint-plugin-security, clippy
  PATTERNS: ["eval/exec with dynamic input", "SQL string concatenation", "subprocess.shell=True + user input", "CORS allow-all in prod", "SSL verify=False", "hardcoded JWT secrets", "innerHTML unsanitized", "command injection", "path traversal", "pickle.loads/yaml.unsafe_load"]
RATIONALE: 29.5% of AI-generated Python has security weaknesses. AI removes safety checks to compile. Agents don't self-audit; scanning is essential.
```
