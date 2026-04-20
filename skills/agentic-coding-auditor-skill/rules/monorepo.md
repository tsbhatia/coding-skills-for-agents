# Monorepo Workflow

When a project is detected as a monorepo, adjust the audit scope and reporting.

## Detection

A project is a monorepo if any of:
- Multiple `package.json` files at different directory levels (excluding `node_modules`)
- A `packages/`, `apps/`, or `services/` directory with independent subdirectories
- A root-level workspace config: `pnpm-workspace.yaml`, `lerna.json`, or `workspaces` in `package.json`
- Multiple independent `go.mod`, `Cargo.toml`, or `pyproject.toml` files

## Audit Modes for Monorepos

### Full Monorepo Audit (default)

Audit each package separately, then aggregate:

1. Identify all packages (directories with their own manifest)
2. Run the full audit workflow (Phases 1-5) per package
3. Produce a per-package score table
4. Calculate an aggregate score (weighted by package size in lines of code)

### Single Package Audit

When the user specifies a path:
```
Audit the packages/api directory
```

Scope the entire audit to that subdirectory. Apply rules only to files within it.

### Root-Only Audit

Audit only root-level concerns: repo hygiene, root context file, CI config, gitignore.

## Reporting

### Per-Package Scores

```
## Monorepo Summary

| Package | Lines | Grade | Score | Critical Issues |
|---------|-------|-------|-------|-----------------|
| packages/api | 4,200 | B+ | 87 | 0 |
| packages/web | 8,100 | C+ | 76 | 1 (god file) |
| packages/shared | 1,300 | A | 93 | 0 |
| **Aggregate** | **13,600** | **B** | **83** | **1** |
```

### Cross-Package Rules

Some rules apply across the monorepo as a whole:
- **4.2.1 no_circular_dependencies**: check for circular imports between packages (not just within)
- **4.3.1 clean_dependency_direction**: verify packages depend in one direction (shared→api→web, not web→api)
- **6.6.1 monorepo_nested_context**: each package should have its own context file
- **11.2.1 gitignore_comprehensive**: root `.gitignore` should cover all packages

### Context Files (Rule 6.6.1)

In a monorepo, check:
1. Root context file exists with overall project overview and shared conventions
2. Each package has its own context file with package-specific build/test commands
3. Root file uses progressive disclosure to reference package-level files

```
project/
├── CLAUDE.md              ← root: overall architecture, shared conventions
├── packages/
│   ├── api/
│   │   └── CLAUDE.md      ← package: api-specific build/test/lint commands
│   ├── web/
│   │   └── CLAUDE.md      ← package: web-specific commands, framework notes
│   └── shared/
│       └── CLAUDE.md      ← package: shared library API, usage patterns
```

## Fix Offer

For monorepo audits, the fix offer should clarify scope:

> Found 12 issues across 3 packages (2 critical, 4 high, 5 medium, 1 low). Options:
> 1. Fix all critical issues across all packages
> 2. Fix all issues in packages/web (worst scoring package)
> 3. Fix cross-package issues (circular deps, missing nested context files)
> 4. Pick specific issues
> 5. Skip
