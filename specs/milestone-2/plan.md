# Milestone 2 Implementation Plan

**Branch:** `milestone-2`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

Milestone 2 touches only `app/schemas.py` (plus `specs/milestone-2/*` and `tests/test_2_schemas_spec.py`):

1. **`app/schemas.py`**
   - Keep `OrderStatus` and `FINAL_STATUSES` intact.
   - Implement `UserCreate`, `UserPublic`, `Token`:
     - `UserCreate`: `Annotated[str, Field(...)]` constraints + `@field_validator("username", mode="before")` stripping & lowercasing strings prior to regex/length validation.
     - `UserPublic`: `ConfigDict(from_attributes=True)` exposing `id`, `username`, `role`.
     - `Token`: `access_token: str`, `token_type: str = "bearer"`.
   - Implement `DishPublic`, `MenuFilter`:
     - `DishPublic`: `ConfigDict(from_attributes=True)` exposing `id`, `name`, `price`, `spicy`.
     - `MenuFilter`: `ConfigDict(extra="forbid")` with optional `max_price` (`ge=1`), `spicy`, `search` (`max_length=30`).
   - Implement `OrderItemIn`, `OrderCreate`, `OrderItemPublic`, `OrderPublic`, `StatusEvent`:
     - `OrderItemIn`: `dish_id` (`ge=1`), `quantity` (`default=1`, `ge=1`, `le=20`).
     - `OrderCreate`: `items` (`1..10`, uniqueness validator raising `"only once"`), `address` (`mode="before"` strip + `10..200`), optional `note` (`max_length=200`).
     - `OrderItemPublic`: `ConfigDict(from_attributes=True)` exposing snapshot line fields.
     - `OrderPublic`: `ConfigDict(from_attributes=True)`, `OrderStatus`, optional `note`/`delivery_minutes`, `created_at`, `items`, and `@computed_field` `item_count`.
     - `StatusEvent`: `order_id`, `status: OrderStatus`, `delivery_minutes: int | None = None`.
   - Implement `CookStarted`, `SalesReport`:
     - `CookStarted`: `waiting: int = Field(ge=0)`.
     - `SalesReport`: `orders`, `by_status`, `revenue`, `best_seller`.

---

## 2. Test-First (Red → Green) Strategy

1. **Preserve Provided Suite:** Keep `tests/test_2_schemas.py` (17 tests) unmodified per repository rules.
2. **Add Supplementary Spec Tests (`tests/test_2_schemas_spec.py`):**
   - Cover schemas and boundary checks omitted from `tests/test_2_schemas.py` (`Token`, `DishPublic`, `MenuFilter.search`, `OrderItemIn.dish_id`, `OrderCreate` whitespace-only/max address & extra-field tolerance, `OrderItemPublic`, `StatusEvent.delivery_minutes`, `CookStarted`, `SalesReport`).
3. **Verify Red Baseline First:**
   - Run `uv run pytest tests/test_2_schemas.py tests/test_2_schemas_spec.py -v` before implementing `app/schemas.py` and confirm failures.
4. **Implement & Verify Green (after user check):**
   - Complete `app/schemas.py` task-by-task in `task.md`.
   - Re-run `uv run pytest tests/test_2_schemas.py tests/test_2_schemas_spec.py -v` until all tests pass.
