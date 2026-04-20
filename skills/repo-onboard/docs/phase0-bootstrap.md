# Sub-guide: Phase 0 Bootstrap

## Goal

Complete the smallest possible fresh-run bootstrap so the repository has persistent state on
disk before any long analysis begins.

This guide is intentionally narrow. Use it only when:
- `docs/.repo-onboard-progress.md` does not exist, or
- the run is explicitly starting fresh

The bootstrap is complete when both files exist:
- `docs/MODULE_ORDER.md`
- `docs/.repo-onboard-progress.md`

After that, return to `skills/repo-onboard/SKILL.md` for normal Phase 0b+ execution.

## Allowed reads before the progress file exists

Before `docs/.repo-onboard-progress.md` exists, read only:
- `skills/repo-onboard/SKILL.md` header and fresh-start shortcut
- `skills/repo-onboard/docs/orchestration-runtime.md`
- this file
- the smallest repository topology inputs needed to discover modules and stack support

Do not read later phase guides, validation guides, packaging guides, or broad Phase 1+ source.

## Bootstrap sequence

1. Determine whether the repo is single-module or multi-module.
2. Detect `TECH_STACK` and `STACK_SUPPORT` for each module.
3. Write `docs/MODULE_ORDER.md`.
4. Immediately write `docs/.repo-onboard-progress.md`.
5. Emit a heartbeat naming completed `0a. Discovery` and `docs/.repo-onboard-progress.md`.
6. Return to `SKILL.md` and continue with Phase 0b planning.

## Phase 0a discovery rules

### Multi-module signals

Check only the common workspace/build signals first:
- Maven: `pom.xml` with `<modules>`
- Gradle: `settings.gradle` or `settings.gradle.kts` with `include(...)`
- npm/pnpm workspaces: `package.json` with `workspaces`, or `pnpm-workspace.yaml`
- Cargo workspace: `Cargo.toml` with `[workspace]`
- Go: `go.work`

If no multi-module signal is found, treat the repository root as the single module.

### Per-module tech-stack detection

For each module, detect the primary stack with these signals:
- `java`: `pom.xml`, `build.gradle`, or `build.gradle.kts`
- `go`: `go.mod`
- `rust`: `Cargo.toml` when no Java/Go signal is present
- `python`: `pyproject.toml`, `setup.py`, `setup.cfg`, or `requirements.txt`
- `ruby`: `.ruby-version`, `Gemfile`, or `Rakefile` when no higher-priority signal is present
- `nodejs`: `package.json` when no higher-priority signal is present
- `mixed`: genuinely polyglot module with no dominant supported stack
- `generic`: no supported stack signal found

Then assign:
- `STACK_SUPPORT: full` for `java|nodejs|python|go|rust|ruby`
- `STACK_SUPPORT: generic-only` for `mixed|generic`

### Module ordering

Order modules leaf-first. For single-module repos, the only module path is `.`.

### Topology fingerprint

Compute a stable fingerprint from:
- ordered module paths
- the workspace/build manifests used to discover them

The exact hashing mechanism may vary, but the same repo state should produce the same
fingerprint within a run.

## `docs/MODULE_ORDER.md` output contract

Write this file directly.

Required structure:

```markdown
# Module order

- TOPOLOGY_FINGERPRINT: <stable fingerprint>
- GENERATED_AT: <ISO timestamp>
- MODULE_COUNT: <N>

| Order | Module path | TECH_STACK | STACK_SUPPORT |
|-------|-------------|------------|---------------|
| 1 | <module-path> | <stack> | <support> |
```

Rules:
- Use repo-root-relative module paths.
- Use `.` for the repo root in single-module repos.
- Include every discovered module exactly once.

## Initial `docs/.repo-onboard-progress.md` output contract

Write this file immediately after `docs/MODULE_ORDER.md`.

Required structure:

```markdown
## RUN METADATA
- Topology fingerprint: <same fingerprint as MODULE_ORDER.md>
- Generated at: <ISO timestamp>
- Module count: <N>

## MODULE PLANS

## FOCUS CHAIN
*repo-onboard — <repo name> — started <ISO timestamp>*

- [x] 0a. Discovery — modules: <leaf-first module list>
- [ ] 0b. Planning — <module-path-1>
```

Rules:
- Include one `0b. Planning` line per discovered module, in leaf-first order.
- Do not wait for Phase 0b content before writing this file.
- Keep `## MODULE PLANS` empty at bootstrap time.
- If the repo has one module, the module path is `.`.

## Heartbeat contract

Immediately after writing the progress file, emit a short heartbeat that includes:
- active phase or batch: `0a. Discovery`
- the module or module list just discovered
- the path `docs/.repo-onboard-progress.md`
- that the run is continuing automatically into Phase 0b
