# Milestone 4 Tasks

**Branch:** `milestone-4`  
**Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)

## Phase 1 — Spec & Red Verification
- [x] **T4.1** Sync `main` with `origin/main` and create `milestone-4` branch.
- [x] **T4.2** Author `specs/milestone-4/spec.md`, `specs/milestone-4/plan.md`, and `specs/milestone-4/task.md`.
- [x] **T4.3** Create supplementary auth tests in `tests/test_4_auth_spec.py` (preserving `tests/test_4_auth.py` unmodified).
- [x] **T4.4** Run `uv run pytest tests/test_4_auth.py tests/test_4_auth_spec.py -v` before implementation and confirm tests are RED.

## Phase 2 — Security & Auth Implementation
- [x] **T4.5** Implement `hash_password`, `verify_password`, `authenticate`, `create_access_token`, `get_current_user`, `require_staff`, and `ensure_staff_account` in `app/security.py`.
- [x] **T4.6** Implement `POST /auth/register`, `POST /auth/token`, and `GET /auth/me` in `app/routers/auth.py`.

## Phase 3 — Verification & GitHub Delivery
- [x] **T4.7** Run `uv run pytest tests/test_4_auth.py tests/test_4_auth_spec.py -v` and confirm all Milestone 4 tests pass (GREEN).
- [x] **T4.8** Run regression suite across Milestones 1–4 and verify OpenAPI OAuth2 scheme.
- [x] **T4.9** Commit Milestone 4 artifacts, tests, and implementation on `milestone-4` and push to `origin`.
