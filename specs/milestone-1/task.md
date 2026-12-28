# Milestone 1 Tasks

**Branch:** `milestone-1`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Verification
- [x] **T1.1** Create `milestone-1` branch from `main`.
- [x] **T1.2** Author `specs/milestone-1/spec.md`, `specs/milestone-1/plan.md`, and `specs/milestone-1/task.md`.
- [x] **T1.3** Run `uv run pytest tests/test_1_setup.py -v` before implementation and confirm tests are RED.

## Phase 2 — Implementation
- [x] **T1.4** Implement remaining `Settings` fields and `Field(...)` validations in `app/config.py`.
- [x] **T1.5** Implement `init_db()` (SQLite directory creation, `create_all`, idempotent `MENU` seed) and `get_session()` generator in `app/database.py`.
- [x] **T1.6** Implement `add_process_time` middleware, `dhaba_error_handler`, and `GET /health` in `app/main.py`.

## Phase 3 — Verification & GitHub Delivery
- [x] **T1.7** Run `uv run pytest tests/test_1_setup.py -v` and verify all 7 Milestone 1 tests pass (GREEN).
- [x] **T1.8** Run supplementary checks: `init_db()` idempotency, `get_session()` closure, `GET /docs` (`200`), and live server `/health` probe.
- [x] **T1.9** Verify `git status` excludes `.env` and `.venv/`, commit Milestone 1 changes on `milestone-1`, and push `milestone-1` to `origin`.
