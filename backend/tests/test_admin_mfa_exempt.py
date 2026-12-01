from app import admin_mfa


def test_admin_code_required_unless_account_is_explicitly_exempt(monkeypatch):
    monkeypatch.setenv("COROVISION_ENV", "production")
    monkeypatch.delenv("CV_MFA_EXEMPT_EMAILS", raising=False)
    assert admin_mfa.required("admin", "a@example.org") is True
    monkeypatch.setenv("CV_MFA_EXEMPT_EMAILS", "demo@example.org")
    assert admin_mfa.required("admin", "DEMO@example.org") is False
    assert admin_mfa.required("admin", "real@example.org") is True
    assert admin_mfa.required("doctor", "demo@example.org") is False


def test_exempt_admin_can_use_the_api_after_signing_in(monkeypatch):
    """The exemption must work end to end, not only at the sign-in step."""
    from fastapi.testclient import TestClient
    from app.database import SessionLocal
    from app.main import app
    from app.models import User
    from app.security import hash_password

    monkeypatch.setenv("COROVISION_ENV", "production")
    monkeypatch.setenv("CV_LOCAL_DEMO_SESSIONS", "0")
    monkeypatch.setenv("CV_LOCAL_DEMO_SHARING", "0")
    monkeypatch.setenv("CV_MFA_EXEMPT_EMAILS", "exempt.admin@example.org")
    with TestClient(app) as client:
        with SessionLocal() as db:
            for email in ("exempt.admin@example.org", "other.admin@example.org"):
                if not db.query(User).filter(User.email == email).first():
                    db.add(User(email=email, password_hash=hash_password("Admin-Pass-2026!"), role="admin", status="active"))
            db.commit()
        ok = client.post("/api/auth/login", json={"email": "exempt.admin@example.org", "password": "Admin-Pass-2026!"}).json()
        assert ok["access_token"]
        assert client.get("/api/notifications", headers={"Authorization": f"Bearer {ok['access_token']}"}).status_code == 200
        other = client.post("/api/auth/login", json={"email": "other.admin@example.org", "password": "Admin-Pass-2026!"}).json()
        assert other.get("mfa_required") is True
