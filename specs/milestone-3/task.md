# Milestone 3 Tasks

**Branch:** `milestone-3`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Verification
- [x] **T3.1** Sync `main` with `origin/main` and create `milestone-3` branch.
- [x] **T3.2** Author `specs/milestone-3/spec.md`, `specs/milestone-3/plan.md`, and `specs/milestone-3/task.md`.
- [x] **T3.3** Create supplementary menu contract tests in `tests/test_3_menu_spec.py` (preserving `tests/test_3_menu.py` unmodified).
- [x] **T3.4** Run `uv run pytest tests/test_3_menu.py tests/test_3_menu_spec.py -v` before implementation and confirm tests are RED.

## Phase 2 — Menu Router Implementation (`app/routers/menu.py`)
- [x] **T3.5** Implement `GET /menu` (`read_menu`) with `MenuFilter` query model, SQL-level filtering (`available`, `max_price`, `spicy`, case-insensitive `search`), and `Dish.name` ordering.
- [x] **T3.6** Implement `GET /menu/{dish_id}` (`read_dish`) with `Path(ge=1)` validation, `404` for missing or unavailable dishes, and `DishPublic` serialization.

## Phase 3 — Verification & GitHub Delivery
- [x] **T3.7** Run `uv run pytest tests/test_3_menu.py tests/test_3_menu_spec.py -v` and confirm all Milestone 3 tests pass (GREEN).
- [x] **T3.8** Run regression suite across Milestones 1–3 (`test_1_setup.py`, `test_2_schemas*.py`, `test_3_menu*.py`) and verify `/openapi.json` + `/docs`.
- [x] **T3.9** Inspect `git status` / `git diff`, commit Milestone 3 docs, tests, and implementation on `milestone-3`, and push `milestone-3` to `origin`.
