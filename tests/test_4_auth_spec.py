"""Supplementary Milestone 4 auth & security contract tests (supplements tests/test_4_auth.py)."""

from helpers import signup


def test_login_normalizes_whitespace_and_case(client):
    signup(client, "sara", "chai-lover-99")
    r = client.post("/auth/token", data={"username": "  SaRa ", "password": "chai-lover-99"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_register_case_insensitive_duplicate_returns_409(client):
    signup(client, "sara", "chai-lover-99")
    r = client.post("/auth/register", json={"username": "  SARA  ", "password": "another-pass-1"})
    assert r.status_code == 409
    assert r.json() == {"detail": "Username already taken"}


def test_token_for_deleted_or_unknown_user_returns_401(client):
    from app.security import create_access_token

    token = create_access_token("ghost_user")
    r = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_ensure_staff_account_is_idempotent(client):
    from sqlmodel import Session, select

    from app.database import engine
    from app.models import User
    from app.security import ensure_staff_account

    ensure_staff_account(None)
    with Session(engine) as session:
        staff_users = session.exec(select(User).where(User.role == "staff")).all()
    assert len(staff_users) == 1
    assert staff_users[0].username == "owner"


def test_authenticate_verifies_dummy_hash_for_unknown_user(client, monkeypatch):
    from sqlmodel import Session

    from app import security
    from app.database import engine

    seen = []
    real_verify = security.verify_password

    def spy_verify(password: str, hashed: str) -> bool:
        seen.append(hashed)
        return real_verify(password, hashed)

    monkeypatch.setattr(security, "verify_password", spy_verify)
    with Session(engine) as session:
        assert security.authenticate(session, "nobody", "wrong-pass-1") is None
    assert seen == [security.DUMMY_HASH]


def test_openapi_has_oauth2_bearer_and_auth_tags(client):
    schema = client.get("/openapi.json").json()
    assert schema["paths"]["/auth/register"]["post"]["tags"] == ["auth"]
    assert schema["paths"]["/auth/token"]["post"]["tags"] == ["auth"]
    assert schema["paths"]["/auth/me"]["get"]["tags"] == ["auth"]
    schemes = schema["components"]["securitySchemes"]
    assert any(s.get("type") == "oauth2" for s in schemes.values())
