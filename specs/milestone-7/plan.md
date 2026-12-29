# Milestone 7 Implementation Plan

**Branch:** `milestone-7`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

1. **`app/routers/orders.py`**
   - Implement `@router.get("/{order_id}/events", response_class=EventSourceResponse)` `async def order_events(order: OwnedOrder) -> AsyncIterable[ServerSentEvent]`:
     - Read `settings = get_settings()`, compute `deadline = time.monotonic() + settings.events_max_seconds`, track `last: StatusEvent | None = None`.
     - Loop while `time.monotonic() < deadline`:
       - Fetch `event = current_status(order.id)` (uses its own fresh `Session(engine)`).
       - If `event != last`, `yield ServerSentEvent(data=event, event="status")` and update `last = event`.
       - If `event.status in FINAL_STATUSES`, `return` to close stream.
       - `await asyncio.sleep(settings.poll_seconds)`.

2. **`app/routers/reports.py`**
   - Implement `@router.get("/sales")` `def sales_report(staff: StaffUser, session: SessionDep) -> SalesReport`:
     - Query `orders = session.exec(select(Order)).all()`.
     - Build `by_status` using `Counter` sorted by status key.
     - Filter `delivered = [o for o in orders if o.status == "delivered"]`.
     - Calculate `revenue = sum(o.total for o in delivered)`.
     - Aggregate `sold[item.dish_name] += item.quantity` using `Counter`, derive `best_seller = sold.most_common(1)[0][0] if sold else None`.

---

## 2. Test-First & Full-Suite Strategy

1. Preserve `tests/test_7_live.py` (6 tests) unmodified.
2. Add `tests/test_7_live_spec.py` (5 tests) covering empty/no-delivered sales reports, staff SSE access, `"failed"` terminal SSE stream closure, unauthenticated `/reports/sales` `401`, and complete 13-endpoint OpenAPI verification.
3. Verify Milestone 7 tests fail (**RED**) prior to implementation, implement `orders.py` SSE + `reports.py`, verify Milestone 7 tests pass (**GREEN**), and run full `uv run pytest` across the entire repository plus a live `fastapi run` end-to-end check!
