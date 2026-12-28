# Milestone 2 Tasks

**Branch:** `milestone-2`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Test Verification
- [x] **T2.1** Create `milestone-2` branch from `main`.
- [x] **T2.2** Author `specs/milestone-2/spec.md`, `specs/milestone-2/plan.md`, and `specs/milestone-2/task.md`.
- [x] **T2.3** Create supplementary schema tests in `tests/test_2_schemas_spec.py` (preserving `tests/test_2_schemas.py` unmodified).
- [x] **T2.4** Run `uv run pytest tests/test_2_schemas.py tests/test_2_schemas_spec.py -v` and confirm tests are RED before implementation.

## Phase 2 — Schema Implementation (`app/schemas.py`)
- [x] **T2.5** Implement `UserCreate`, `UserPublic`, and `Token` (username strip/lowercase before regex, password bounds, `from_attributes=True`).
- [x] **T2.6** Implement `DishPublic` (`from_attributes=True`, no `available`) and `MenuFilter` (`extra="forbid"`, optional filters & bounds).
- [x] **T2.7** Implement `OrderItemIn` (`dish_id >= 1`, `quantity 1..20`) and `OrderCreate` (`1..10` items, `"only once"` duplicate check, stripped `address 10..200`, optional `note <= 200`).
- [x] **T2.8** Implement `OrderItemPublic`, `OrderPublic` (`from_attributes=True`, `@computed_field item_count`, no `user_id`), and `StatusEvent`.
- [x] **T2.9** Implement `CookStarted` and `SalesReport`.

## Phase 3 — Verification & GitHub Delivery
- [x] **T2.10** Run `uv run pytest tests/test_2_schemas.py tests/test_2_schemas_spec.py -v` and confirm all Milestone 2 tests pass (GREEN).
- [x] **T2.11** Inspect `git status` / `git diff`, commit Milestone 2 work on `milestone-2`, and push to `origin`.
