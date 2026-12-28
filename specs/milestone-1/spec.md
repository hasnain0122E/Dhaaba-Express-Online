# Milestone 1 Specification — Settings, Database & Application Startup

**Branch:** `milestone-1`  
**Milestone:** 1 of 7  
**Reference:** `product.md` (Section 8 — Milestone 1), `README.md`, `tests/test_1_setup.py`

---

## 1. Objective

Make the Dhaba Express Online FastAPI application start reliably, load and validate environment configuration from `.env` / environment variables, initialize SQLite/SQLModel tables once with idempotent starter menu seeding, expose a public health check, attach request-timing middleware, and convert `DhabaError` exceptions into structured JSON responses.

---

## 2. Scope

### In Scope
1. **Configuration (`app/config.py`)**
   - Complete `Settings(BaseSettings)` reading from `.env` (`extra="ignore"`) and process environment.
   - Cache via `@lru_cache` in `get_settings()`, exposed via `SettingsDep`.
2. **Database (`app/database.py`)**
   - Use the single module-level `engine`.
   - Implement `init_db()` to create SQLite parent directory (if applicable), create all SQLModel tables, and seed `MENU` only when the `Dish` table is empty.
   - Implement `get_session()` as a generator dependency using `with Session(engine) as session: yield session`.
3. **Application Wiring (`app/main.py`)**
   - HTTP middleware `add_process_time` adding `X-Process-Time` (milliseconds) header and logging one `INFO` line (`method`, `path`, `status_code`, `ms`).
   - Exception handler `dhaba_error_handler` registered for `DhabaError` returning `JSONResponse(status_code=exc.status_code, content={"detail": exc.message})`.
   - Public `GET /health` endpoint (`tags=["health"]`) returning `{"status": "ok", "app": settings.app_name}`.
   - Preserve lifespan dependencies (`init_db`, `ensure_staff_account`), router registrations, and trailing `/` static mount.

### Out of Scope
- Pydantic API request/response schemas (Milestone 2).
- Menu, auth, orders, kitchen, SSE, and sales report business logic (Milestones 3–7).
- Modifying any provided test file in `tests/` or ready helper modules.

---

## 3. Functional Requirements

### FR-1: Settings Schema & Validation (`app/config.py`)
`Settings` must define all fields matching `.env.example` and starter specification:

| Field | Type | Default | Constraint |
|---|---|---|---|
| `app_name` | `str` | `"Dhaba Express Online"` | — |
| `database_url` | `str` | `"sqlite:///./db/dhaba.db"` | — |
| `secret_key` | `str` | *Required (no default)* | `min_length=32` |
| `algorithm` | `str` | `"HS256"` | — |
| `token_minutes` | `int` | `30` | `1 <= x <= 1440` |
| `staff_username` | `str` | `"owner"` | — |
| `staff_password` | `str` | *Required (no default)* | `min_length=8` |
| `stoves` | `int` | `2` | `1 <= x <= 10` |
| `cook_seconds` | `float` | `2.0` | `>= 0` |
| `payment_timeout` | `float` | `2.0` | `> 0` |
| `payment_fail_rate` | `float` | `0.2` | `0 <= x <= 1` |
| `payment_max_delay` | `float` | `3.0` | `>= 0` |
| `weather_url` | `str` | `"https://api.open-meteo.com/v1/forecast"` | — |
| `city_lat` | `float` | `24.86` | — |
| `city_lon` | `float` | `67.01` | — |
| `poll_seconds` | `float` | `0.5` | `> 0` |
| `events_max_seconds` | `float` | `300.0` | `> 0` |

### FR-2: Database Initialization & Seeding (`app/database.py`)
- `init_db()` ensures the parent folder exists for `sqlite:///` file URLs (excluding `:memory:`).
- Calls `SQLModel.metadata.create_all(engine)`.
- Opens `Session(engine)` and checks whether any `Dish` row exists (`select(Dish)`).
- Only when empty, inserts `Dish(**row)` for all 8 entries in `MENU`, commits, and logs an `INFO` message (e.g., `"Saved the menu: %d dishes"`).
- Repeated calls to `init_db()` must be safe and must not insert duplicate dishes.

### FR-3: Session Lifecycle (`app/database.py`)
- `get_session()` must be a generator function (`inspect.isgeneratorfunction(get_session) == True`) that yields a `Session(engine)` inside a `with` context manager so every request session closes automatically.

### FR-4: Request Timing Middleware (`app/main.py`)
- `@app.middleware("http")` wraps every request, measures duration with `time.perf_counter()`, sets response header `X-Process-Time` in milliseconds (numeric string parseable as `float >= 0`), logs one `INFO` line with method, path, status code, and elapsed ms, and returns the response.

### FR-5: Domain Exception Handler (`app/main.py`)
- `@app.exception_handler(DhabaError)` maps any `DhabaError` subclass to `JSONResponse(status_code=exc.status_code, content={"detail": exc.message})`.
- Callable directly in unit tests as `await dhaba_error_handler(None, exc)`.

### FR-6: Health Endpoint (`app/main.py`)
- `GET /health` with `tags=["health"]`, unauthenticated, injecting `settings: SettingsDep`, returning `200 OK` and `{"status": "ok", "app": settings.app_name}`.

---

## 4. Acceptance Criteria

1. `uv run pytest tests/test_1_setup.py -x` is **RED** before implementation and **GREEN (7/7 passed)** after implementation.
2. Calling `init_db()` multiple times does not duplicate menu rows.
3. `uv run fastapi dev` (and uvicorn / ASGI startup) boots without errors and serves `GET /health` (`200`) and `GET /docs` (`200`).
4. `.env` remains untracked/ignored by Git and no secrets are hardcoded in Python source.
