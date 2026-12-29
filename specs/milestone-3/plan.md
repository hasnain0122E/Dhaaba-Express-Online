# Milestone 3 Implementation Plan

**Branch:** `milestone-3`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

Milestone 3 modifies only `app/routers/menu.py` (plus `specs/milestone-3/*` and `tests/test_3_menu_spec.py`):

1. **`app/routers/menu.py`**
   - Keep `router = APIRouter(prefix="/menu", tags=["menu"])` (already registered in `app/main.py`).
   - Implement `read_menu(filters: Annotated[MenuFilter, Query()], session: SessionDep) -> list[DishPublic]`:
     - Build `query = select(Dish).where(Dish.available == True)`.
     - Conditionally append `.where(...)` clauses for `max_price`, `spicy`, and `search` (`col(Dish.name).icontains(...)`) when each is `not None`.
     - Return `session.exec(query.order_by(Dish.name)).all()`.
   - Implement `read_dish(dish_id: Annotated[int, Path(ge=1)], session: SessionDep) -> DishPublic`:
     - Load `dish = session.get(Dish, dish_id)`.
     - If `dish is None or not dish.available`, raise `HTTPException(status_code=404, detail="Dish not found")`.
     - Return `dish`.

---

## 2. Test-First (Red → Green) Strategy

1. **Preserve Provided Suite:** Keep `tests/test_3_menu.py` (7 tests) untouched.
2. **Add Supplementary Contract Tests (`tests/test_3_menu_spec.py`):**
   - Combined filters (`max_price` + `spicy`, `search` + `max_price`), `spicy=false`, empty search matches (`[]`), `search` max length `422`, negative `dish_id` `422`, single-dish hidden `available`, and OpenAPI `menu` tag verification.
3. **Red Verification:** Run `uv run pytest tests/test_3_menu.py tests/test_3_menu_spec.py -v` before editing `app/routers/menu.py` and confirm failures.
4. **Implement & Verify Green:** Complete `app/routers/menu.py`, verify Milestone 3 tests and Milestone 1–3 regression tests pass, verify `/openapi.json` & `/docs`, commit, and push `milestone-3` to `origin`.
