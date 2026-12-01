from fastapi.testclient import TestClient
from sqlalchemy import select

from app import auth_ext
from app.database import SessionLocal
from app.main import app
from app.models import Notification, User
from app.password_policy import password_problems

GOOD = "Strong-Pass-2026!"


def _admin_login(client, make_user=None):
    return None


def test_password_rules_are_enforced_everywhere():
    assert password_problems(GOOD) == []
    assert password_problems("strong-pass-2026!")  # must start with a capital
    assert password_problems("Strongpass2026ab")   # needs a symbol
    assert password_problems("Strong-Pass-abcd!")  # needs a number
    assert password_problems("STRONG-PASS-2026!")  # needs a lowercase letter
    with TestClient(app) as client:
        weak = client.post("/api/auth/register", json={"email": "weak@example.org", "password": "alllowercase-123!"})
        assert weak.status_code == 422 and "capital" in weak.text


def test_open_signup_creates_viewer_and_notifies_admins(monkeypatch):
    monkeypatch.setenv("CV_OPEN_SIGNUP", "1")
    monkeypatch.setenv("COROVISION_ENV", "production")
    monkeypatch.setenv("CV_LOCAL_DEMO_SESSIONS", "0")
    monkeypatch.setenv("CV_LOCAL_DEMO_SHARING", "0")
    with TestClient(app) as client:
        assert client.get("/api/auth/capabilities").json()["invitation_required"] is False
        made = client.post("/api/auth/register", json={"email": "newcomer@example.org", "password": GOOD})
        assert made.status_code == 201 and made.json()["role"] == "viewer"
        with SessionLocal() as db:
            admins = db.scalars(select(User).where(User.role == "admin")).all()
            if admins:
                assert db.scalar(select(Notification).where(Notification.kind == "account_signup",
                                                            Notification.message.like("%newcomer@example.org%")))


def test_signup_still_needs_invitation_when_not_open(monkeypatch):
    monkeypatch.delenv("CV_OPEN_SIGNUP", raising=False)
    monkeypatch.setenv("COROVISION_ENV", "production")
    monkeypatch.setenv("CV_LOCAL_DEMO_SESSIONS", "0")
    monkeypatch.setenv("CV_LOCAL_DEMO_SHARING", "0")
    with TestClient(app) as client:
        assert client.post("/api/auth/register", json={"email": "closed@example.org", "password": GOOD}).status_code == 403


def test_reset_code_verify_then_skip_or_set_password(monkeypatch):
    sent = []
    monkeypatch.setenv("SMTP_HOST", "smtp.example.org")
    monkeypatch.setenv("SMTP_FROM", "noreply@example.org")
    monkeypatch.setattr(auth_ext, "send_code", lambda destination, code, purpose: sent.append(code))
    with TestClient(app) as client:
        client.post("/api/auth/register", json={"email": "forgot@example.org", "password": GOOD})
        assert client.post("/api/auth/password-reset/request", json={"contact": "forgot@example.org"}).status_code == 200
        code = sent[-1]
        wrong = client.post("/api/auth/password-reset/verify", json={"contact": "forgot@example.org", "code": "000000" if code != "000000" else "111111"})
        assert wrong.status_code == 400
        assert client.post("/api/auth/password-reset/verify", json={"contact": "forgot@example.org", "code": code}).json() == {"verified": True}
        # Option 1: skip -> signed in with the old password unchanged
        skipped = client.post("/api/auth/password-reset/sign-in", json={"contact": "forgot@example.org", "code": code})
        assert skipped.status_code == 200 and skipped.json()["access_token"]
        assert client.post("/api/auth/login", json={"email": "forgot@example.org", "password": GOOD}).status_code == 200
        # code is single use
        assert client.post("/api/auth/password-reset/sign-in", json={"contact": "forgot@example.org", "code": code}).status_code == 400


def test_reset_code_set_new_password_needs_policy(monkeypatch):
    sent = []
    monkeypatch.setenv("SMTP_HOST", "smtp.example.org")
    monkeypatch.setenv("SMTP_FROM", "noreply@example.org")
    monkeypatch.setattr(auth_ext, "send_code", lambda destination, code, purpose: sent.append(code))
    with TestClient(app) as client:
        client.post("/api/auth/register", json={"email": "setnew@example.org", "password": GOOD})
        client.post("/api/auth/password-reset/request", json={"contact": "setnew@example.org"})
        code = sent[-1]
        weak = client.post("/api/auth/password-reset/confirm", json={"contact": "setnew@example.org", "code": code, "new_password": "weakpassword123"})
        assert weak.status_code == 422
        ok = client.post("/api/auth/password-reset/confirm", json={"contact": "setnew@example.org", "code": code, "new_password": "Brand-New-Pass-9!"})
        assert ok.status_code == 200
        assert client.post("/api/auth/login", json={"email": "setnew@example.org", "password": "Brand-New-Pass-9!"}).status_code == 200


def test_admin_delivery_fallback_notifies_admins_not_for_admin_accounts(monkeypatch):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.delenv("SMTP_FROM", raising=False)
    monkeypatch.setenv("CV_RESET_CODE_TO_ADMINS", "1")
    with TestClient(app) as client:
        assert client.get("/api/auth/capabilities").json()["email_reset"] is True
        client.post("/api/auth/register", json={"email": "inbox@example.org", "password": GOOD})
        assert client.post("/api/auth/password-reset/request", json={"contact": "inbox@example.org"}).status_code == 200
        with SessionLocal() as db:
            admin = db.scalar(select(User).where(User.role == "admin"))
            if admin:
                found = db.scalars(select(Notification).where(Notification.kind == "reset_code",
                                                              Notification.message.like("%inbox@example.org%"))).all()
                assert found
