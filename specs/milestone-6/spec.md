# Milestone 6 Specification — Payment, Weather & Kitchen Processing

**Branch:** `milestone-6`  
**Milestone:** 6 of 7  
**Reference:** `product.md` (Section 8 — Milestone 6), `app/services.py`, `app/kitchen.py`, `app/routers/kitchen.py`, `tests/test_6_kitchen.py`

---

## 1. Objective

Build the asynchronous background kitchen pipeline: lifespan-managed Open-Meteo weather client with graceful fallback (`50` min rain / `30` min clear or error), timeout-bounded retried payment processing (`3` attempts max), isolated per-order payment failures inside `asyncio.TaskGroup`, two-stove concurrency enforcement via `asyncio.Semaphore`, and staff-only `POST /kitchen/cook` returning `202 Accepted`.

---

## 2. Scope

### In Scope
1. **`app/services.py`**
   - `weather_client()`: async generator opening `httpx2.AsyncClient(timeout=5)` via `async with` and yielding it for lifespan sharing (`WeatherClient`).
   - `delivery_minutes(client)`: calls `settings.weather_url` with `latitude`, `longitude`, `current="rain"`; returns `50` if `rain > 0`, `30` otherwise or on any `httpx2.HTTPError`, `KeyError`, `TypeError`, or `ValueError` (logging `WARNING`).
   - `take_payment(order_id, amount)`: decorated with `@retry(times=3, on=PaymentFailed)`, wraps `payment_company.charge(order_id, amount)` in `asyncio.timeout(settings.payment_timeout)`, converting `TimeoutError` / `ConnectionError` to `PaymentFailed`.
2. **`app/kitchen.py`**
   - Preserve ready `claim_waiting_orders()`, `set_status()`, and `cook_dish()`.
   - `process_order(order_id, total, stoves, minutes)`: awaits `take_payment`; catches `PaymentFailed` locally (`set_status(order_id, "failed")` + `return`); on success sets `"paid"`, acquires `stoves` semaphore, sets `"cooking"`, awaits `cook_dish(order_id)`, releases semaphore, and sets `"delivered"` with `minutes`.
   - `process_all(claimed, client)`: computes `delivery_minutes(client)` once, creates `asyncio.Semaphore(get_settings().stoves)`, runs all orders concurrently in one `asyncio.TaskGroup`, and logs an `INFO` completion line.
3. **`app/routers/kitchen.py`**
   - `POST /kitchen/cook` (`202 Accepted`, `StaffUser`, `WeatherClient`, `BackgroundTasks` -> `CookStarted`): atomically claims waiting orders (`claim_waiting_orders()`), schedules `process_all` if non-empty, and immediately returns `CookStarted(waiting=len(claimed))`.

### Out of Scope
- Real payment gateways.
- SSE live stream & sales report (Milestone 7).
- Modifying `tests/test_6_kitchen.py`.

---

## 3. Acceptance Criteria

1. `tests/test_6_kitchen.py` (11 tests) and `tests/test_6_kitchen_spec.py` (4 tests) are **RED** before implementation and **GREEN (15/15)** after implementation.
2. One order's `PaymentFailed` never cancels sibling orders in `TaskGroup`.
3. Concurrent cooking orders never exceed `settings.stoves` (`2`).
4. `POST /kitchen/cook` is staff-only (`403` customer, `401` unauthenticated) and idempotent against double-clicks.
