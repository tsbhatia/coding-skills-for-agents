# Language supplement: Go

> Read this file before analyzing any Go source files. It supplements the generic
> sub-guides with Go-specific detection signals and canonical examples.

---

## Runtime version detection

`go` directive in `go.mod` is the authoritative version declaration:

```
module github.com/org/service

go 1.22
```

If a `go.work` file is present, this is a Go workspace (multi-module project).

---

## Entry points

| Signal | What it means |
|--------|---------------|
| `cmd/*/main.go` | Each `cmd/` subdirectory is a deployable binary |
| `func main()` + `http.ListenAndServe(...)` | stdlib HTTP server |
| `func main()` + `r.Run(...)` | Gin HTTP server |
| `func main()` + `e.Start(...)` | Echo HTTP server |
| `func main()` + `chi.NewRouter()` | chi HTTP server |
| `cobra.Command{RunE: ...}` in `cmd/*/` | CLI entry point |
| `go consumer.Run()` or goroutine starting a poll loop | Async message consumer |

**`cmd/` layout convention:**
```
cmd/
  api/        # HTTP server binary
    main.go
  worker/     # Background worker binary
    main.go
internal/     # Private packages (not importable by external modules)
pkg/          # Public reusable packages (importable)
```

---

## Persistence / layer model

Go projects typically use a **2-layer model** (no ORM mapper step):

```
HTTP Request (parsed into request struct)
    │
    ▼
Handler function — validates, calls service
    │
    ▼
Service / repository layer — business logic + DB access
    │
    ▼
DB query → scanned directly into result struct
```

There is no separate "domain object" vs. "entity" distinction in most Go codebases —
the same struct is used for business logic and DB scanning unless explicitly separated.

**Persistence libraries to detect:**

| Library | Detection signal | Pattern |
|---------|-----------------|---------|
| **sqlc** | `sqlc.yaml` config + `db/query/*.sql` files + generated `db/*.go` files | Compile-time SQL; flat struct mapping; no ORM |
| **GORM** | `gorm.io/gorm` in `go.mod`; `gorm:"column:..."` struct tags | Full ORM; `db.Create(&entity)`, `db.Where(...).Find(&results)` |
| **sqlx** | `github.com/jmoiron/sqlx` in `go.mod`; `db.Get(&dest, query, args...)` | Thin wrapper over `database/sql`; named query support |
| **raw `database/sql`** | `database/sql` import only | Manual scanning; `rows.Scan(...)` |

With sqlc: look for a `db/` package with generated query functions. Queries live in
`db/query/*.sql`. Never edit generated `db/*.go` files — regenerate with `sqlc generate`.

---

## Async patterns

Go uses goroutines and channels for concurrency — no async/await:

```go
// PATTERN: goroutine-based consumer
go func() {
    for msg := range messageChannel {
        if err := handler.Process(ctx, msg); err != nil {
            log.Error("process failed", "err", err)
        }
    }
}()

// PATTERN: context cancellation for graceful shutdown
ctx, cancel := context.WithCancel(context.Background())
defer cancel()
```

- Worker pools are often implemented with a fixed number of goroutines reading from a channel
- `context.Context` is threaded through every function call for cancellation and tracing
- Timeouts use `context.WithTimeout(ctx, 5*time.Second)` — not a per-client setting

---

## Database migrations

| Tool | Detection signal | Convention |
|------|-----------------|-----------|
| **golang-migrate** | `migrate` CLI or `golang-migrate/migrate` in `go.mod` | Files: `migrations/NNNNNNNNNNNNNNNN_{description}.{up,down}.sql` |
| **Goose** | `pressly/goose` in `go.mod` | Files: `db/migrations/NNNN_{description}.sql` with `-- +goose Up` / `-- +goose Down` |
| **Atlas** | `ariga.io/atlas` in `go.mod` or `atlas.hcl` config | Schema-as-code; `atlas schema apply` |
| **GORM AutoMigrate** | `db.AutoMigrate(&Model{})` calls | Development-only; not for production |

---

## Testing conventions

- Test files: `*_test.go` co-located with the source file they test
- Package: `package foo_test` (black-box) or `package foo` (white-box, same package)
- Table-driven tests are the dominant pattern:

```go
func TestCalculateTax(t *testing.T) {
    tests := []struct {
        name     string
        amount   float64
        expected float64
    }{
        {"zero amount", 0, 0},
        {"standard rate", 100, 20},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            got := CalculateTax(tt.amount)
            assert.Equal(t, tt.expected, got)
        })
    }
}
```

- **testify** (`github.com/stretchr/testify`) — `assert.Equal`, `require.NoError`, `mock.Mock`
- Integration tests: either in `*_integration_test.go` files with a build tag
  (`//go:build integration`) or in a separate `tests/integration/` directory
- `testcontainers-go` for spinning up real DB instances in integration tests

---

## Module boundary enforcement

- `internal/` package: packages inside `internal/` are only importable by code in the
  parent tree. This is enforced by the Go toolchain — not a convention.
  ```
  service/
    internal/     # only importable by service/ subtree
      auth/
      repository/
    pkg/          # importable by external modules
      client/
  ```
- `go.work` multi-module workspaces: `go work use ./module-a ./module-b` declares members.
  Agents should not assume module-level isolation unless `go.work` is present.

---

## Key detection signals summary

| Signal | What to look for |
|--------|-----------------|
| HTTP framework | `gin-gonic/gin`, `go-chi/chi`, `labstack/echo`, or `net/http` in `go.mod` |
| ORM | `gorm.io/gorm` in `go.mod` + `gorm:"..."` struct tags |
| sqlc | `sqlc.yaml` config file + `db/query/*.sql` directory |
| Migrations | `golang-migrate/migrate`, `pressly/goose`, or `ariga.io/atlas` in `go.mod` |
| CLI | `cobra` or `urfave/cli` in `go.mod` |
| Workspace | `go.work` file at repo root |
| Config | `spf13/viper` in `go.mod`; `os.Getenv(...)` calls for simple configs |
| Structured logging | `go.uber.org/zap`, `rs/zerolog`, or `log/slog` (stdlib, Go 1.21+) |
