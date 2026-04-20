# Language supplement: Rust

> Read this file before analyzing any Rust source files. It supplements the generic
> sub-guides with Rust-specific detection signals and canonical examples.

---

## Runtime version detection

Check in order, stop at first match:

1. `channel` in `rust-toolchain.toml` at the repo root:

```toml
[toolchain]
channel = "1.78"   # or "stable", "nightly"
```

2. `rust-version` in `Cargo.toml`
3. Only if the repo declares no Rust version: `rustup show active-toolchain`, and mark the
   result `[inferred from local environment]`

---

## Entry points

| Signal | What it means |
|--------|---------------|
| `src/main.rs` with `#[tokio::main]` | Async HTTP server or worker entry point |
| `src/main.rs` with `fn main()` | Synchronous CLI or simple binary |
| `src/lib.rs` | Library crate — no runnable entry point |
| `axum::Router::new().route(...)` | axum HTTP server |
| `actix_web::HttpServer::new(...).bind(addr)` | actix-web HTTP server |
| `tokio::spawn(async { ... })` | Background async task |
| `Cargo.toml` with `[[bin]]` entries | Multiple binary targets in one crate |

```rust
// PATTERN: axum entry point
#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/api/orders", post(create_order))
        .route("/api/orders/:id", get(get_order))
        .with_state(AppState { db_pool });

    let listener = TcpListener::bind("0.0.0.0:3000").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
```

---

## Persistence / layer model

Rust projects use a **flat struct model** — there is no separate "domain object" vs.
"entity" with a mapper between them:

```
HTTP Request
    │  #[derive(Deserialize)] struct — deserialized by serde
    ▼
Handler function — validates, calls service
    │
    ▼
Service layer (optional) — business logic
    │
    ▼
sqlx query → scanned directly into result struct
    │  #[derive(Serialize)] struct — serialized by serde for response
    ▼
Database
```

**serde for serialization (no mapper library):**
```rust
// PATTERN: serde derive macros — the standard for all serialization/deserialization
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]   // JSON field naming convention
pub struct CreateOrderRequest {
    pub customer_id: Uuid,
    pub items: Vec<OrderItem>,
}

// Response type — may be the same struct or a distinct one
#[derive(Serialize)]
pub struct OrderResponse {
    pub id: Uuid,
    pub status: OrderStatus,
    #[serde(skip)]          // excluded from serialization
    pub internal_cost: Decimal,
}
```

There is no MapStruct, ModelMapper, or equivalent — mapping between types is done by
implementing `From<T>` / `Into<T>` traits or by manual field assignment.

---

## sqlx — compile-time SQL

**sqlx** is the most common database library in Rust — it checks SQL queries at compile time:

```rust
// PATTERN: sqlx macro query (compile-time checked)
let order = sqlx::query_as!(
    OrderRow,
    "SELECT id, status, customer_id FROM orders WHERE id = $1",
    order_id
)
.fetch_one(&pool)
.await?;

// PATTERN: sqlx transaction
let mut tx = pool.begin().await?;
sqlx::query!("INSERT INTO orders (id, status) VALUES ($1, $2)", id, status)
    .execute(&mut *tx)
    .await?;
tx.commit().await?;
```

- `sqlx::Pool<Postgres>` is injected via `axum::State` or passed through function parameters
- `sqlx::FromRow` derive macro maps query results to structs
- No ORM — all queries are written in SQL; look in `src/repository/` or `src/db/`

**GORM equivalent in Rust:** Diesel is the ORM alternative to sqlx. Detection signals:
- `diesel` in `Cargo.toml`; `diesel.toml` config; `#[derive(Queryable, Insertable)]`

---

## Async patterns

Rust async uses **Tokio** as the async runtime:

```rust
// PATTERN: tokio::spawn for background tasks
let handle = tokio::spawn(async move {
    event_consumer.run(ctx).await
});

// PATTERN: context propagation via function parameter (no thread-local magic)
async fn process_order(ctx: Arc<AppContext>, order_id: Uuid) -> Result<Order, AppError> { ... }
```

- There is no implicit context propagation — `ctx`, `pool`, and other shared state are
  passed explicitly through function parameters or `axum::State`
- `tokio::time::sleep(Duration::from_secs(1))` for delays (not `std::thread::sleep`)
- Channels: `tokio::sync::mpsc`, `tokio::sync::broadcast` for inter-task communication

---

## Trait-based abstraction (no DI framework)

Rust uses traits for polymorphism and testability — there is no dependency injection framework:

```rust
// PATTERN: trait-based repository for testability
#[async_trait]
pub trait OrderRepository: Send + Sync {
    async fn find_by_id(&self, id: Uuid) -> Result<Option<Order>, DbError>;
    async fn save(&self, order: &Order) -> Result<(), DbError>;
}

// Production implementation
pub struct PostgresOrderRepository { pool: Pool<Postgres> }

// Test implementation (in-memory)
pub struct InMemoryOrderRepository { orders: Mutex<HashMap<Uuid, Order>> }

// Wiring in main.rs — manual, no framework
let repo: Arc<dyn OrderRepository> = Arc::new(PostgresOrderRepository::new(pool));
```

Dependencies are wired manually in `main.rs` or an `AppState` struct. Look for `Arc<dyn Trait>`
patterns to identify the abstraction points.

---

## Database migrations

| Tool | Detection signal | Convention |
|------|-----------------|-----------|
| **sqlx migrations** | `sqlx migrate run` + `migrations/` directory | Files: `migrations/{timestamp}_{description}.sql`; `sqlx migrate add <name>` |
| **Diesel migrations** | `diesel migration run` + `diesel.toml` | Files: `migrations/{timestamp}_{name}/up.sql` + `down.sql` |
| **Refinery** | `refinery` in `Cargo.toml` | SQL or Rust-based migration modules |

---

## Testing conventions

```rust
// PATTERN: unit tests co-located with source (most common)
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_order_total() {
        let order = Order::new(vec![item(10), item(20)]);
        assert_eq!(order.total(), 30);
    }

    #[tokio::test]
    async fn test_async_handler() {
        // async test — requires tokio::test attribute
    }
}

// PATTERN: integration tests in tests/ directory
// tests/integration_test.rs
#[tokio::test]
async fn test_create_order_endpoint() { ... }
```

- `#[cfg(test)]` module in the same file — for unit tests with access to private items
- `tests/` directory at crate root — for integration tests (only public API accessible)
- `cargo test` runs both; `cargo test --test integration_test` runs specific integration test file
- `mockall` crate for mock generation from traits (`#[automock]` attribute)

---

## Key detection signals summary

| Signal | What to look for |
|--------|-----------------|
| Async runtime | `tokio = { features = ["full"] }` in `Cargo.toml`; `#[tokio::main]` |
| HTTP framework | `axum` or `actix-web` in `Cargo.toml` |
| Serialization | `serde` + `serde_json` in `Cargo.toml`; `#[derive(Serialize, Deserialize)]` |
| Database | `sqlx` in `Cargo.toml`; `sqlx::query!` macros — or `diesel` |
| sqlx migrations | `migrations/` directory with `.sql` files |
| Diesel ORM | `diesel` in `Cargo.toml`; `#[derive(Queryable)]`; `diesel.toml` |
| Trait DI | `Arc<dyn TraitName>` patterns in `AppState` or handler parameters |
| Error handling | `thiserror` in `Cargo.toml` (`#[derive(Error)]`) or `anyhow` |
| Config | `config` crate or `envy` in `Cargo.toml`; `serde_env` |
