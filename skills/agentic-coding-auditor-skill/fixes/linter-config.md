# Fix: Configure Linter (10.1.1)

When no linter is configured, generate a language-appropriate linter config that enforces the auditor's own thresholds.

## TypeScript / JavaScript

Create `eslint.config.js` (flat config):

```javascript
import js from "@eslint/js";
import tsPlugin from "@typescript-eslint/eslint-plugin";
import tsParser from "@typescript-eslint/parser";

export default [
  js.configs.recommended,
  {
    files: ["**/*.ts", "**/*.tsx"],
    languageOptions: { parser: tsParser },
    plugins: { "@typescript-eslint": tsPlugin },
    rules: {
      "max-lines": ["warn", { max: 300, skipBlankLines: true, skipComments: true }],
      "max-lines-per-function": ["warn", { max: 50, skipBlankLines: true, skipComments: true }],
      "complexity": ["warn", 10],
      "max-depth": ["warn", 3],
      "@typescript-eslint/no-explicit-any": "error",
      "no-unused-vars": "off",
      "@typescript-eslint/no-unused-vars": "error",
    },
  },
];
```

Install: `npm install -D eslint @eslint/js @typescript-eslint/eslint-plugin @typescript-eslint/parser`

## Python

Add to `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = [
    "E", "W",     # pycodestyle
    "F",           # pyflakes
    "I",           # isort
    "UP",          # pyupgrade
    "B",           # flake8-bugbear
    "C4",          # flake8-comprehensions
    "SIM",         # flake8-simplify
    "TCH",         # flake8-type-checking
    "RUF",         # ruff-specific
]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]

[tool.mypy]
strict = true
```

Install: `pip install ruff mypy`

## Go

Create `.golangci.yml`:

```yaml
linters:
  enable:
    - errcheck
    - govet
    - staticcheck
    - unused
    - ineffassign
    - typecheck
    - gocyclo
    - bodyclose
    - noctx

linters-settings:
  gocyclo:
    min-complexity: 10
```

Install: `go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest`

## Rust

Clippy is built-in. Add to CI or `.cargo/config.toml`:

```toml
[target.'cfg(all())']
rustflags = ["-D", "warnings"]
```

Run: `cargo clippy -- -D warnings`
