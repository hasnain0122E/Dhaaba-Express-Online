# Milestone 7 Specification — Live Order Status (SSE) & Sales Report

**Branch:** `milestone-7`  
**Milestone:** 7 of 7  
**Reference:** `product.md` (Section 8 — Milestone 7), `app/routers/orders.py`, `app/routers/reports.py`, `tests/test_7_live.py`

---

## 1. Objective

Complete the customer and staff experience with a Server-Sent Events (SSE) live order-status endpoint (`GET /orders/{order_id}/events`) and a staff-only sales report endpoint (`GET /reports/sales`) counting revenue and best-selling items exclusively from `delivered` orders.

---

## 2. Scope

### In Scope
1. **`app/routers/orders.py`**
   - `GET /orders/{order_id}/events` (`response_class=EventSourceResponse`):
     - Protected by `OwnedOrder` (owner or staff; `404` for unauthorized/missing).
     - Polls `current_status(order_id)` (fresh short-lived DB session per check) at `settings.poll_seconds` intervals up to `settings.events_max_seconds`.
     - Emits `ServerSentEvent(data=event, event="status")` whenever `event != last`.
     - Terminates the stream immediately once `event.status in FINAL_STATUSES` (`"delivered"`, `"failed"`, `"cancelled"`).
2. **`app/routers/reports.py`**
   - `GET /reports/sales` (`StaffUser` -> `SalesReport`):
     - Counts total `orders`.
     - Builds `by_status` sorted alphabetically by status name via `Counter`.
     - Sums `revenue` solely from orders with `status == "delivered"`.
     - Aggregates sold quantities per `dish_name` across delivered order items via `Counter` and sets `best_seller` (or `None` if no delivered items).

### Out of Scope
- WebSocket chat or optional post-core extensions (Section 14 of `product.md`).
- Modifying `tests/test_7_live.py` or `app/static/`.

---

## 3. Acceptance Criteria

1. `tests/test_7_live.py` (6 tests) and `tests/test_7_live_spec.py` (5 tests) are **RED** before implementation and **GREEN (11/11)** after implementation.
2. Full test suite (`uv run pytest`) passes **all 67 provided tests** plus all supplementary spec contract tests with zero failures.
3. OpenAPI (`/openapi.json`) exposes all 13 required API endpoints across `health`, `menu`, `auth`, `orders`, `kitchen`, and `reports`.
