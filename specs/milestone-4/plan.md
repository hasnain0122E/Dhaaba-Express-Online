# Milestone 4 Implementation Plan

**Branch:** `milestone-4`  
**Spec:** [spec.md](spec.md)

---

## 1. Architecture & File Changes

1. **`app/security.py`**
   - `hash_password` / `verify_password`: delegate directly to module-level `password_hash`.
   - `authenticate`: normalize `username.strip().lower()`, query `User`, call `verify_password(password, DUMMY_HASH)` and return `None` when missing, otherwise verify against `user.password_hash`.
   - `create_access_token`: compute `expire = datetime.now(UTC) + timedelta(minutes=settings.token_minutes if minutes is None else minutes)` and `jwt.encode({"sub": username, "exp": expire}, settings.secret_key, algorithm=settings.algorithm)`.
   - `get_current_user`: catch `InvalidTokenError`, validate `sub` string, query `User`, raise `401` `"Could not validate credentials"` (`WWW-Authenticate: Bearer`) if invalid or missing.
   - `require_staff`: raise `HTTPException(403, detail="Staff only")` when `user.role != "staff"`.
   - `ensure_staff_account`: open `Session(engine)`, check `staff_username.strip().lower()`, insert `User(..., role="staff")` once if absent.

2. **`app/routers/auth.py`**
   - `POST /auth/register` (`status_code=201`): check existing `User` by normalized `body.username`, raise `UsernameTaken()` if present, persist `User` with `hash_password(body.password)`, return `UserPublic`.
   - `POST /auth/token`: accept `OAuth2PasswordRequestForm`, call `authenticate`, raise `401` `"Incorrect username or password"` on `None`, return `Token`.
   - `GET /auth/me`: return `CurrentUser` serialized as `UserPublic`.

---

## 2. Test-First Strategy

1. Preserve `tests/test_4_auth.py` (10 tests) unmodified.
2. Add `tests/test_4_auth_spec.py` (6 tests) covering whitespace/case login normalization, case-insensitive duplicate `409`, unknown JWT `sub` `401`, idempotent `ensure_staff_account`, `DUMMY_HASH` timing check, and OpenAPI `OAuth2PasswordBearer` metadata.
3. Run Milestone 4 tests before implementation to verify **RED**.
4. Implement `app/security.py` and `app/routers/auth.py`, verify **GREEN**, run Milestones 1–4 regression, commit, and push `milestone-4`.
