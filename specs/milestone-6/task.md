# Milestone 6 Tasks

**Branch:** `milestone-6`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Verification
- [x] **T6.1** Create `milestone-6` branch from `milestone-5`.
- [x] **T6.2** Author `specs/milestone-6/spec.md`, `specs/milestone-6/plan.md`, and `specs/milestone-6/task.md`.
- [x] **T6.3** Create supplementary kitchen/services tests in `tests/test_6_kitchen_spec.py` (preserving `tests/test_6_kitchen.py` unmodified).
- [x] **T6.4** Run `uv run pytest tests/test_6_kitchen.py tests/test_6_kitchen_spec.py -v` before implementation and confirm tests are RED.

## Phase 2 — Services, Kitchen & Router Implementation
- [x] **T6.5** Implement `weather_client()`, `delivery_minutes()`, and `@retry` `take_payment()` in `app/services.py`.
- [x] **T6.6** Implement `process_order()` and `process_all()` (`TaskGroup` + `Semaphore`) in `app/kitchen.py`.
- [x] **T6.7** Implement `POST /kitchen/cook` (`202 Accepted`, `StaffUser`, `BackgroundTasks`) in `app/routers/kitchen.py`.

## Phase 3 — Verification & GitHub Delivery
- [x] **T6.8** Run `uv run pytest tests/test_6_kitchen.py tests/test_6_kitchen_spec.py -v` and confirm all Milestone 6 tests pass (GREEN).
- [x] **T6.9** Run Milestones 1–6 regression suite and commit Milestone 6 artifacts, tests, and implementation on `milestone-6`.
