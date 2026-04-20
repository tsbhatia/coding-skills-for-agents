# Fix: Pre-commit Hooks and CI (10.3.1)

When no pre-commit hooks or CI quality checks exist, set them up.

## Option A: Pre-commit Hooks (recommended for local development)

Create `.pre-commit-config.yaml`:

### TypeScript
```yaml
repos:
  - repo: local
    hooks:
      - id: lint
        name: lint
        entry: npx eslint --max-warnings 0
        language: system
        types: [typescript]
      - id: typecheck
        name: typecheck
        entry: npx tsc --noEmit
        language: system
        pass_filenames: false
      - id: format-check
        name: format-check
        entry: npx prettier --check
        language: system
        types: [typescript]
```

### Python
```yaml
repos:
  - repo: local
    hooks:
      - id: ruff-lint
        name: ruff lint
        entry: ruff check --fix
        language: system
        types: [python]
      - id: ruff-format
        name: ruff format
        entry: ruff format --check
        language: system
        types: [python]
      - id: mypy
        name: mypy
        entry: mypy
        language: system
        types: [python]
        pass_filenames: false
```

Install: `pip install pre-commit && pre-commit install`

## Option B: GitHub Actions CI

Create `.github/workflows/ci.yml`:

### TypeScript
```yaml
name: CI
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20 }
      - run: npm ci
      - run: npx eslint --max-warnings 0 .
      - run: npx tsc --noEmit
      - run: npm test -- --coverage
```

### Python
```yaml
name: CI
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -e ".[dev]"
      - run: ruff check .
      - run: ruff format --check .
      - run: mypy .
      - run: pytest --cov --cov-fail-under=80
```

### Go
```yaml
name: CI
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with: { go-version: "1.22" }
      - run: go vet ./...
      - run: golangci-lint run
      - run: go test -race -cover ./...
```

### Rust
```yaml
name: CI
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
        with: { components: "clippy, rustfmt" }
      - run: cargo fmt --check
      - run: cargo clippy -- -D warnings
      - run: cargo test
```

## Required Checks

A complete CI pipeline should run all three:
1. **Lint** (language-appropriate linter)
2. **Type check** (mypy, tsc, go vet, cargo check)
3. **Tests** (with coverage threshold)
