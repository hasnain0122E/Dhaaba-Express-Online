# Milestone 5 Specification — Customer Orders

**Branch:** `milestone-5`  
**Milestone:** 5 of 7  
**Reference:** `product.md` (Section 8 — Milestone 5), `app/routers/orders.py`, `app/models.py`, `tests/test_5_orders.py`

---

## 1. Objective

Implement customer order creation, listing, individual retrieval, and race-safe conditional cancellation in `app/routers/orders.py` with server-calculated pricing, single-query dish loading, strict ownership isolation (`404` for unauthorized orders), and `OrderPublic` response serialization.

---

## 2. Scope

### In Scope (`app/routers/orders.py`)
- `get_owned_order` / `OwnedOrder`: loads `Order` by `order_id >= 1`, permits owner (`order.user_id == user.id`) or staff (`user.role == "staff"`), raises `OrderNotFound()` (`404`) otherwise.
- `POST /orders` (`201`, `OrderCreate` -> `OrderPublic`): single-query dish fetch, validates all dishes exist & are available (`BadOrder` `400`), computes `unit_price`, `line_total`, and `total` strictly from DB prices, persists `Order` (`placed`) + `OrderItem` snapshots.
- `GET /orders` (`list[OrderPublic]`): caller's orders only, newest first, supports `status`, `limit` (`1..50`, default `20`), `offset` (`>= 0`, default `0`).
- `GET /orders/{order_id}` (`OrderPublic`): via `OwnedOrder`.
- `POST /orders/{order_id}/cancel` (`OrderPublic`): conditional `UPDATE ... WHERE id == order.id AND status == 'placed'`; raises `CannotCancel()` (`409`) if `rowcount != 1`.

### Out of Scope
- SSE order status stream (`GET /orders/{order_id}/events` — Milestone 7).
- Payment & background kitchen execution (Milestone 6).
- Modifying `tests/test_5_orders.py`.

---

## 3. Acceptance Criteria

1. `tests/test_5_orders.py` (9 tests) and `tests/test_5_orders_spec.py` (4 tests) are **RED** before implementation and **GREEN (13/13)** after implementation.
2. Client-supplied price/total values never alter server-calculated totals.
3. Requested dishes are fetched in one SQL query.
4. Non-owned and missing orders both return `404` (`"Order not found"`).
5. Cancellation uses one conditional SQL `UPDATE` and returns `409` if already claimed or cancelled.
