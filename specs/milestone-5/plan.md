# Milestone 5 Implementation Plan

**Branch:** `milestone-5`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

1. **`app/routers/orders.py`**
   - Update FastAPI import to include `status`.
   - Implement `get_owned_order(order_id: Annotated[int, Path(ge=1)], user: CurrentUser, session: SessionDep) -> Order`:
     - `order = session.get(Order, order_id)`; raise `OrderNotFound()` when `order is None` or `(order.user_id != user.id and user.role != "staff")`.
   - Implement `POST /orders` (`status_code=status.HTTP_201_CREATED`, `-> OrderPublic`):
     - Fetch all requested `Dish` rows in one query (`select(Dish).where(col(Dish.id).in_(ids))`), map by `dish.id`.
     - Validate each item (`BadOrder` if unknown or unavailable), append `OrderItem` snapshot using DB `dish.price`, compute `order.total`, persist, commit, refresh, return `OrderPublic.model_validate(order)`.
   - Implement `GET /orders` (`-> list[OrderPublic]`):
     - Filter `Order.user_id == user.id`, optional `Order.status == status`, order newest first by `col(Order.id).desc()`, apply `.offset(offset).limit(limit)`.
   - Implement `GET /orders/{order_id}` (`-> OrderPublic`): return `OrderPublic.model_validate(order)`.
   - Implement `POST /orders/{order_id}/cancel` (`-> OrderPublic`):
     - Execute atomic `update(Order).where(Order.id == order.id, Order.status == "placed").values(status="cancelled")`, commit, raise `CannotCancel()` if `result.rowcount != 1`, refresh and return `OrderPublic.model_validate(order)`.

---

## 2. Test-First Strategy

1. Preserve `tests/test_5_orders.py` (9 tests) unmodified.
2. Add `tests/test_5_orders_spec.py` (4 tests) verifying single-query dish fetch, invalid path ID `422`, staff/non-placed `409` cancellation, and caller-only list scoping.
3. Verify Milestone 5 tests fail (**RED**) prior to implementation, then implement `app/routers/orders.py`, verify **GREEN**, and run Milestone 1–5 regression tests.
