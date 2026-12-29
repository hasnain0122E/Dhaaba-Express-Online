# Milestone 6 Implementation Plan

**Branch:** `milestone-6`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

1. **`app/services.py`**
   - `weather_client()`: `async with httpx2.AsyncClient(timeout=5) as client: yield client`.
   - `delivery_minutes(client)`: query `settings.weather_url`, check `response.raise_for_status()`, parse `float(response.json()["current"]["rain"])`, catch `(httpx2.HTTPError, KeyError, TypeError, ValueError)` with `log.warning(...)` returning `30`.
   - `@retry(times=3, on=PaymentFailed)` on `take_payment(order_id, amount)`: `async with asyncio.timeout(settings.payment_timeout): return await payment_company.charge(order_id, amount)` catching `(TimeoutError, ConnectionError)` -> `raise PaymentFailed(...) from error`.

2. **`app/kitchen.py`**
   - `process_order`: isolate `PaymentFailed` around `take_payment` so sibling tasks in `TaskGroup` keep running; use `async with stoves:` around `"cooking"` + `cook_dish(order_id)`; persist `"delivered"` with `minutes=minutes`.
   - `process_all`: fetch `minutes = await delivery_minutes(client)`, initialize `stoves = asyncio.Semaphore(get_settings().stoves)`, schedule tasks in `async with asyncio.TaskGroup() as tg:`, log completion.

3. **`app/routers/kitchen.py`**
   - `@router.post("/cook", status_code=status.HTTP_202_ACCEPTED)` accepting `staff: StaffUser`, `client: WeatherClient`, `background_tasks: BackgroundTasks`, returning `CookStarted(waiting=len(claimed))`.

---

## 2. Test-First Strategy

1. Preserve `tests/test_6_kitchen.py` (11 tests) unmodified.
2. Add `tests/test_6_kitchen_spec.py` (4 tests) verifying `weather_client()` lifecycle closure, non-numeric weather fallback, exact status transition order, and no-op background scheduling when `waiting == 0`.
3. Verify Milestone 6 tests fail (**RED**) prior to implementation, then implement `services.py`, `kitchen.py`, and `routers/kitchen.py`, verify **GREEN**, and run Milestones 1–6 regression.
