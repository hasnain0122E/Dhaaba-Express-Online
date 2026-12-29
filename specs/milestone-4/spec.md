# Milestone 4 Specification — Accounts & Authentication

**Branch:** `milestone-4`  
**Milestone:** 4 of 7  
**Reference:** `product.md` (Section 8 — Milestone 4), `app/security.py`, `app/routers/auth.py`, `tests/test_4_auth.py`

---

## 1. Objective

Implement secure customer registration, Argon2 password hashing (`pwdlib`), constant-time-style unknown-user authentication (`DUMMY_HASH`), JWT access token issuance/verification (`PyJWT`), FastAPI user/staff dependencies (`CurrentUser`, `StaffUser`), and startup staff account seeding.

---

## 2. Scope

### In Scope
1. **`app/security.py`**
   - `hash_password(password)` and `verify_password(password, hashed)` via `pwdlib` (`password_hash`).
   - `authenticate(session, username, password)` normalizing username (`strip().lower()`), verifying `DUMMY_HASH` when user is missing, verifying hash when user exists.
   - `create_access_token(username, minutes=None)` encoding `{"sub": username, "exp": ...}` with `settings.secret_key` and `settings.algorithm`.
   - `get_current_user(token, session)` decoding JWT, validating `"sub"`, loading `User`, and raising `401` (`WWW-Authenticate: Bearer`) on any failure.
   - `require_staff(user)` raising `403` (`"Staff only"`) unless `user.role == "staff"`.
   - `ensure_staff_account(_)` lifespan dependency creating the staff account from `STAFF_USERNAME` / `STAFF_PASSWORD` once if missing.
2. **`app/routers/auth.py`**
   - `POST /auth/register` (`201`, `UserCreate` -> `UserPublic`, raises `UsernameTaken` -> `409` on duplicate).
   - `POST /auth/token` (`OAuth2PasswordRequestForm` -> `Token`, `401` `"Incorrect username or password"` on failure).
   - `GET /auth/me` (`CurrentUser` -> `UserPublic`).

### Out of Scope
- Refresh tokens or login lockouts (optional post-core extensions).
- Orders, kitchen, SSE, and sales report logic (Milestones 5–7).
- Modifying `tests/test_4_auth.py`.

---

## 3. Acceptance Criteria

1. `tests/test_4_auth.py` (10 tests) and `tests/test_4_auth_spec.py` (6 tests) are **RED** before implementation and **GREEN (16/16)** after implementation.
2. Passwords are stored exclusively as Argon2 hashes; public endpoints never expose `password` or `password_hash`.
3. `POST /auth/token` and `GET /auth/me` enforce JWT signature & expiration; customers get `403` on staff dependencies.
4. OpenAPI schema includes `OAuth2PasswordBearer` (`/docs` Authorize button) and `auth` tags.
5. All Milestone 1–4 tests pass without regressions.
