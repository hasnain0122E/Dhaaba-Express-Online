# Milestone 7 Tasks

**Branch:** `milestone-7`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Verification
- [x] **T7.1** Create `milestone-7` branch from `milestone-6`.
- [x] **T7.2** Author `specs/milestone-7/spec.md`, `specs/milestone-7/plan.md`, and `specs/milestone-7/task.md`.
- [x] **T7.3** Create supplementary live/report tests in `tests/test_7_live_spec.py` (preserving `tests/test_7_live.py` unmodified).
- [x] **T7.4** Run `uv run pytest tests/test_7_live.py tests/test_7_live_spec.py -v` before implementation and confirm tests are RED.

## Phase 2 — SSE & Sales Report Implementation
- [x] **T7.5** Implement `GET /orders/{order_id}/events` (`EventSourceResponse`, fresh `current_status()` polls, terminal termination) in `app/routers/orders.py`.
- [x] **T7.6** Implement `GET /reports/sales` (`StaffUser`, sorted `by_status`, delivered-only `revenue` & `best_seller`) in `app/routers/reports.py`.

## Phase 3 — Verification & GitHub Delivery
- [x] **T7.7** Run `uv run pytest tests/test_7_live.py tests/test_7_live_spec.py -v` and confirm all Milestone 7 tests pass (GREEN).
- [x] **T7.8** Run full `uv run pytest` across all milestones (`67` provided + supplementary contract tests) and verify live end-to-end order flow.
- [x] **T7.9** Commit Milestone 7 artifacts, tests, and implementation on `milestone-7` and push `milestone-4`..`milestone-7` branches to `origin`.
