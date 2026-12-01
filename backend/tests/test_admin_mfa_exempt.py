from app import admin_mfa


def test_admin_code_required_unless_account_is_explicitly_exempt(monkeypatch):
    monkeypatch.setenv("COROVISION_ENV", "production")
    monkeypatch.delenv("CV_MFA_EXEMPT_EMAILS", raising=False)
    assert admin_mfa.required("admin", "a@example.org") is True
    monkeypatch.setenv("CV_MFA_EXEMPT_EMAILS", "demo@example.org")
    assert admin_mfa.required("admin", "DEMO@example.org") is False
    assert admin_mfa.required("admin", "real@example.org") is True
    assert admin_mfa.required("doctor", "demo@example.org") is False
