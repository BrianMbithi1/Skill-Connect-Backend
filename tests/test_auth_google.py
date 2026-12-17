
def test_google_login_creates_user(client, monkeypatch):
    from app.routers import auth_google

    def fake_verify(token):
        return {
            "email": "google@example.com",
            "full_name": "Google User",
            "avatar_url": "https://example.com/avatar.png",
        }

    monkeypatch.setattr(auth_google, "verify_google_token", fake_verify)

    response = client.post(
        "/api/v1/auth/google",
        json={"id_token": "fake-token"},
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_google_login_rejects_invalid_token(client, monkeypatch):
    from app.routers import auth_google

    def fake_verify(token):
        raise ValueError("Invalid Google ID token")

    monkeypatch.setattr(auth_google, "verify_google_token", fake_verify)

    response = client.post(
        "/api/v1/auth/google",
        json={"id_token": "bad-token"},
    )

    assert response.status_code == 401
def test_google_login_rejects_existing_local_user(client, monkeypatch):
    from app.routers import auth_google

    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Local User",
            "email": "google@example.com",
            "password": "password123",
            "role": "customer",
        },
    )

    monkeypatch.setattr(
        auth_google,
        "verify_google_token",
        lambda token: {
            "email": "google@example.com",
            "full_name": "Google User",
            "avatar_url": None,
        },
    )

    response = client.post(
        "/api/v1/auth/google",
        json={"id_token": "fake-token"},
    )

    assert response.status_code == 409
