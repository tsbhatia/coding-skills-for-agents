# Fix: Comprehensive .gitignore (11.2.1, 7.1.2)

When `.gitignore` is missing or incomplete, generate or append patterns based on detected languages.

## Universal Patterns (always include)

```gitignore
# Environment and secrets
.env
.env.*
*.env
.env.local
.env.production

# OS files
.DS_Store
Thumbs.db

# Editor/IDE
.idea/
.vscode/settings.json
*.swp
*.swo

# Logs
*.log
logs/

# Coverage
coverage/
htmlcov/
.coverage
```

## Language-Specific Patterns

### TypeScript / JavaScript
```gitignore
node_modules/
dist/
build/
.next/
.nuxt/
*.tsbuildinfo
```

### Python
```gitignore
__pycache__/
*.pyc
*.pyo
*.egg-info/
.eggs/
.mypy_cache/
.ruff_cache/
.pytest_cache/
venv/
.venv/
```

### Go
```gitignore
# Go binaries (named after module)
/main
*.exe
```

### Rust
```gitignore
target/
```

### Java
```gitignore
target/
build/
.gradle/
*.class
*.jar
```

## How to Apply

1. If no `.gitignore` exists: create one with universal + language-specific patterns
2. If `.gitignore` exists: check which patterns are missing and append only those
3. After updating, verify no tracked files match new patterns: `git status`
4. If `.env` files are already tracked: `git rm --cached .env` (removes from git without deleting the file)
