# Milestone 3 Specification — Public Menu

**Branch:** `milestone-3`  
**Milestone:** 3 of 7  
**Reference:** `product.md` (Section 8 — Milestone 3), `app/routers/menu.py`, `app/models.py`, `app/schemas.py`, `tests/test_3_menu.py`

---

## 1. Objective

Implement the public menu-browsing API (`GET /menu` and `GET /menu/{dish_id}`) in `app/routers/menu.py` using SQL-level filtering, path/query validation via Milestone 2 schemas (`MenuFilter`, `DishPublic`), and response filtering so unavailable dishes and the internal `available` field are never exposed.

---

## 2. Scope

### In Scope (`app/routers/menu.py`)
- Router setup: `prefix="/menu"`, `tags=["menu"]` (already configured).
- `GET /menu`: Public endpoint listing available dishes sorted alphabetically by `Dish.name`, supporting optional `MenuFilter` query parameters (`max_price`, `spicy`, `search`).
- `GET /menu/{dish_id}`: Public endpoint returning a single available dish by `dish_id >= 1`, or `404` (`{"detail": "Dish not found"}`) if missing or unavailable.

### Out of Scope
- Menu mutation endpoints (`POST /menu`, `PATCH /menu/{dish_id}` — optional post-core extension).
- Authentication or role checks (menu reading is public).
- Modifying `tests/test_3_menu.py` (7 provided tests).

---

## 3. Functional Requirements

### FR-1: List Menu (`GET /menu`)
- **Access:** Public (no token required).
- **Query Parameters:** `filters: Annotated[MenuFilter, Query()]`.
  - Rejects invalid values (`max_price < 1`, `search > 30` chars) and unknown query params (e.g., `colour=red`) with HTTP `422`.
- **Database Query (SQL-level):**
  - Base query: `select(Dish).where(Dish.available == True)` — unavailable dishes (e.g. `Nihari`) are never returned.
  - Conditional filters applied only when not `None`:
    - `filters.max_price is not None` → `Dish.price <= filters.max_price`
    - `filters.spicy is not None` → `Dish.spicy == filters.spicy`
    - `filters.search is not None` → `col(Dish.name).icontains(filters.search)` (case-insensitive substring match)
  - Ordering: `order_by(Dish.name)` ascending.
- **Response:** `200 OK`, `list[DishPublic]` (fields `id`, `name`, `price`, `spicy`; excludes `available`).

### FR-2: Read Single Dish (`GET /menu/{dish_id}`)
- **Access:** Public (no token required).
- **Path Parameter:** `dish_id: Annotated[int, Path(ge=1)]` (`< 1` returns HTTP `422`).
- **Behavior:**
  - Look up `Dish` via `session.get(Dish, dish_id)`.
  - If `dish is None` or `not dish.available`, raise `HTTPException(status_code=404, detail="Dish not found")`.
- **Response:** `200 OK`, `DishPublic` (fields `id`, `name`, `price`, `spicy`; excludes `available`).

---

## 4. Acceptance Criteria

1. Both `tests/test_3_menu.py` (7 provided tests) and `tests/test_3_menu_spec.py` (supplementary contract tests) are **RED** before implementation and **GREEN** after implementation.
2. `GET /menu` and `GET /menu/{dish_id}` appear under the `menu` tag in OpenAPI (`/openapi.json` / `/docs`).
3. Milestones 1 and 2 tests continue passing with zero regressions.
4. No provided test file is modified.
