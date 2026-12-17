from app.routers import auth_google

API = "/api/v1/auth"
GOOGLE_USER = {"email": "google@example.com", "full_name": "Google User", "avatar_url": None}


def test_google_login_creates_user(client, monkeypatch):
    monkeypatch.setattr(auth_google, "verify_google_token", lambda token: GOOGLE_USER)
    res = client.post(f"{API}/google", json={"id_token": "fake-token"})
    assert res.status_code == 200 and "access_token" in res.json()
