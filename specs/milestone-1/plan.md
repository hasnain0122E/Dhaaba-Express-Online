# Milestone 1 Implementation Plan

**Branch:** `milestone-1`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

Only the three Milestone 1 implementation files are modified (plus `specs/milestone-1/*` documentation):

1. **`app/config.py`**
   - Populate all remaining attributes on `Settings(BaseSettings)` using `Field(...)` constraints matching `spec.md` FR-1.
   - Keep `get_settings()` decorated with `@lru_cache` and `SettingsDep`.

2. **`app/database.py`**
   - Keep the existing module-level `engine` creation.
   - Implement `init_db()`:
     - Guard `settings.database_url.startswith("sqlite:///")` and ignore `sqlite:///:memory:`; create parent directory with `Path(...).parent.mkdir(parents=True, exist_ok=True)`.
     - Run `SQLModel.metadata.create_all(engine)`.
     - Open `with Session(engine) as session:`: query `session.exec(select(Dish)).first()`. If `None`, add `[Dish(**row) for row in MENU]`, `session.commit()`, and log `log.info("Saved the menu: %d dishes", len(MENU))`.
   - Implement `get_session()` as `with Session(engine) as session: yield session`.

3. **`app/main.py`**
   - Implement `@app.middleware("http")` `add_process_time(request: Request, call_next)`:
     - Measure `time.perf_counter()` around `await call_next(request)`.
     - Compute `elapsed_ms = (time.perf_counter() - start) * 1000`.
     - Set `response.headers["X-Process-Time"] = f"{elapsed_ms:.1f}"`.
     - Log `log.info("%s %s %d %.1fms", request.method, request.url.path, response.status_code, elapsed_ms)`.
   - Implement `@app.exception_handler(DhabaError)` `dhaba_error_handler(request: Request, exc: DhabaError) -> JSONResponse`.
   - Implement `@app.get("/health", tags=["health"])` `health(settings: SettingsDep)` returning `{"status": "ok", "app": settings.app_name}`.

---

## 2. Test-First (Red → Green) Strategy

1. **Pre-implementation Red Gate (Requirement #2):**
   - Preserve `tests/test_1_setup.py` verbatim (project rule: do not edit provided acceptance tests, keeping the suite at exact 67 tests).
   - Run `uv run pytest tests/test_1_setup.py` prior to editing `app/` and record the exact failing tests (`test_settings_refuse_bad_values`, `test_get_session_is_a_dependency_with_yield`, `test_start_up_makes_tables_and_saves_the_menu`, `test_health`, `test_every_answer_has_a_process_time`, `test_dhaba_errors_become_json`, etc.).
2. **Incremental Implementation & Green Verification:**
   - Complete `app/config.py`, `app/database.py`, and `app/main.py`.
   - Run `uv run pytest tests/test_1_setup.py -x` and `uv run pytest tests/test_1_setup.py -v` until all 7 Milestone 1 tests pass.
3. **Additional Runtime Verification:**
   - Verify `init_db()` idempotency (calling twice keeps 8 dishes), `get_session()` clean generator close, `GET /docs` returns `200`, and live app startup via `uvicorn` / `fastapi dev` serves `/health` and `/`.
   - Ensure `db/` artifacts created during local runtime smoke checks are ignored by `.gitignore` (and clean up any temporary local smoke artifacts if appropriate).
4. **Git & GitHub Maintenance:**
   - Commit SDD specs + red baseline record, then Milestone 1 implementation on `milestone-1` and push to `origin/milestone-1`.
