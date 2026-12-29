# Milestone 5 Tasks

**Branch:** `milestone-5`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Verification
- [x] **T5.1** Create `milestone-5` branch from `milestone-4`.
- [x] **T5.2** Author `specs/milestone-5/spec.md`, `specs/milestone-5/plan.md`, and `specs/milestone-5/task.md`.
- [x] **T5.3** Create supplementary order contract tests in `tests/test_5_orders_spec.py` (preserving `tests/test_5_orders.py` unmodified).
- [x] **T5.4** Run `uv run pytest tests/test_5_orders.py tests/test_5_orders_spec.py -v` before implementation and confirm tests are RED.

## Phase 2 — Orders Implementation (`app/routers/orders.py`)
- [x] **T5.5** Implement `get_owned_order` (`OwnedOrder`) dependency returning `404` for missing or non-owned orders (allowing staff).
- [x] **T5.6** Implement `POST /orders` with single-query dish loading, availability checks (`400`), and DB-calculated totals.
- [x] **T5.7** Implement `GET /orders` (caller-only, newest first, `status`, `limit`, `offset`) and `GET /orders/{order_id}`.
- [x] **T5.8** Implement `POST /orders/{order_id}/cancel` using a single conditional SQL `UPDATE` (`409` if `rowcount != 1`).

## Phase 3 — Verification & GitHub Delivery
- [x] **T5.9** Run `uv run pytest tests/test_5_orders.py tests/test_5_orders_spec.py -v` and confirm all Milestone 5 tests pass (GREEN).
- [x] **T5.10** Run Milestones 1–5 regression suite and commit Milestone 5 artifacts, tests, and implementation on `milestone-5`.
