# Language supplement: Python

> Read this file before analyzing any Python source files. It supplements the generic
> sub-guides with Python-specific detection signals and canonical examples.

---

## Runtime version detection

Check in order, stop at first match:

1. `.python-version` — pyenv-managed version (most common in projects using pyenv)
2. `python` field in `[tool.poetry]` or `requires-python` in `[project]` in `pyproject.toml`
3. `.tool-versions` — asdf-managed version
4. Only if the repo declares no Python version: `python --version` or `python3 --version`,
   and mark the result `[inferred from local environment]`

---

## Entry points

### FastAPI

```python
# PATTERN: FastAPI application bootstrap
app = FastAPI()
app.include_router(orders_router, prefix="/api/v1/orders", tags=["orders"])

# Startup hook (deprecated lifespan approach)
@app.on_event("startup")
async def startup(): ...

# Preferred lifespan approach (FastAPI 0.93+)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    yield
    # shutdown
app = FastAPI(lifespan=lifespan)
```

- Router files: look for `router = APIRouter()` + `@router.get(...)` / `@router.post(...)`
- Main file: typically `main.py`, `app/main.py`, or `src/main.py`
- Server startup: `uvicorn app.main:app --reload` (dev) or via `gunicorn`

### Django

- `manage.py` — CLI entry for all management commands including `runserver`
- `wsgi.py` / `asgi.py` — WSGI/ASGI server entry point
- Root `urls.py` → `urlpatterns` with `include()` chains to app-level `urls.py`
- `views.py` per app, or class-based views inheriting from `APIView` (DRF)

---

## Persistence / layer model

Python projects typically use a **1-2 layer model**:

```
HTTP Request
    │  Pydantic model used for validation + deserialization (acts as DTO)
    ▼
Service / business logic layer
    │
    ▼
SQLAlchemy model (ORM entity) or raw query
    │
    ▼
Database (PostgreSQL, SQLite, MySQL)
    │
    ▼
Pydantic response model — separate class used for serialization (may differ from request)
```

**Pydantic as DTO:** In FastAPI codebases, `BaseModel` subclasses serve both as request
validators and as response serializers. There is typically no separate "domain object" —
the Pydantic model or SQLAlchemy model carries domain logic directly.

**SQLAlchemy patterns:**
- Sync: `Session` from `sqlalchemy.orm`; `db.query(Model).filter(...)` (legacy) or
  `db.execute(select(Model).where(...))` (2.x style)
- Async: `AsyncSession` from `sqlalchemy.ext.asyncio`; always `await db.execute(...)`
- Models: classes inheriting from `Base = declarative_base()` or `DeclarativeBase` (2.x)

```python
# PATTERN: SQLAlchemy 2.x async model
class Order(Base):
    __tablename__ = "orders"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    status: Mapped[OrderStatus] = mapped_column(SQLEnum(OrderStatus))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
```

---

## Database migrations

| Tool | Detection signal | Convention |
|------|-----------------|-----------|
| **Alembic** | `alembic.ini` at repo root + `alembic/` directory | `alembic revision --autogenerate -m "..."` creates migrations; `alembic upgrade head` applies |
| **Django ORM** | `python manage.py makemigrations` / `migrate` | Migration files in `<app>/migrations/` |
| **SQLModel** | `sqlmodel` package; often paired with Alembic | Uses Alembic for migrations |

Alembic `env.py` imports the `Base` metadata — check it to understand which models are
tracked. The `versions/` directory holds migration scripts.

---

## Async patterns

```python
# PATTERN: FastAPI background task (fire-and-forget within request lifecycle)
@router.post("/orders")
async def create_order(background_tasks: BackgroundTasks, ...):
    order = await service.create(...)
    background_tasks.add_task(notify_warehouse, order.id)
    return order

# PATTERN: asyncio task spawning (long-running, outside request lifecycle)
import asyncio
asyncio.create_task(poll_events())
```

- **Celery** (`celery`): background job queue; look for `@app.task` decorators and
  `celery_app = Celery(...)` in a `celery.py` or `tasks.py` file. Beat scheduler for cron jobs.
- **APScheduler**: `AsyncIOScheduler` or `BackgroundScheduler`; look for `scheduler.add_job(...)`

---

## Testing conventions

- Test files: `test_*.py` or `*_test.py` (pytest convention)
- Fixtures: defined in `conftest.py` files at any directory level; scope can be
  `function`, `class`, `module`, or `session`
- Parametrize: `@pytest.mark.parametrize("input,expected", [...])`
- Async tests: `@pytest.mark.asyncio` (with `pytest-asyncio`) or `anyio`

```python
# PATTERN: pytest fixture + parametrize
@pytest.fixture
async def db_session(engine) -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(engine) as session:
        yield session

@pytest.mark.asyncio
@pytest.mark.parametrize("status,expected", [
    (OrderStatus.PENDING, True),
    (OrderStatus.CANCELLED, False),
])
async def test_is_active(status, expected, db_session):
    order = Order(status=status)
    assert order.is_active() == expected
```

- `httpx` with `AsyncClient` for FastAPI integration tests (replaces `TestClient` for async)
- Database isolation: typically each test uses a transaction that is rolled back;
  or `pytest-postgresql` / Testcontainers for real DB

---

## Environment and package management

| Tool | Detection signal | Notes |
|------|-----------------|-------|
| **Poetry** | `pyproject.toml` with `[tool.poetry]` section | `poetry install`, `poetry run`, `poetry shell` |
| **pip-tools** | `requirements.in` + `requirements.txt` | `pip-compile` generates pinned `requirements.txt` |
| **pip + venv** | `requirements.txt` only | `python -m venv .venv && pip install -r requirements.txt` |
| **uv** | `uv.lock` file | Fast pip replacement; `uv sync`, `uv run` |

---

## Key detection signals summary

| Signal | What to look for |
|--------|-----------------|
| FastAPI | `fastapi` in `pyproject.toml` / `requirements.txt`; `FastAPI()` instances |
| Django | `django` dependency; `manage.py` at repo root |
| SQLAlchemy | `sqlalchemy` dependency; `Base`, `mapped_column`, `Session` imports |
| Alembic | `alembic.ini` + `alembic/versions/` directory |
| Pydantic | `pydantic` dependency; `BaseModel` subclasses |
| Celery | `celery` dependency; `@app.task` decorators |
| Async | `asyncio`, `async def` route handlers, `AsyncSession` |
| Poetry | `pyproject.toml` with `[tool.poetry]` |
