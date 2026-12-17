from app.security import create_access_token, decode_access_token

API = "/api/v1/auth"
BRIAN = {"full_name": "Brian Mbithi", "email": "Brian@Example.com", "password": "s3cure-pass"}


def login(client, email, password):
    return client.post(f"{API}/token", data={"username": email, "password": password})


def test_register_then_see_myself(client):
    res = client.post(f"{API}/register", json=BRIAN)
    assert res.status_code == 201
    me = client.get(f"{API}/me", headers={"Authorization": f"Bearer {res.json()['access_token']}"}).json()
    assert me["email"] == "brian@example.com"  # stored in lower case
    assert me["role"] == "customer"
    assert me["has_provider_profile"] is False
    assert "hashed_password" not in me


def test_register_as_provider(client):
    res = client.post(f"{API}/register", json={**BRIAN, "role": "provider"})
    token = res.json()["access_token"]
    assert client.get(f"{API}/me", headers={"Authorization": f"Bearer {token}"}).json()["role"] == "provider"


def test_cannot_register_as_admin_or_twice(client):
    assert client.post(f"{API}/register", json={**BRIAN, "role": "admin"}).status_code == 422
    client.post(f"{API}/register", json=BRIAN)
    assert client.post(f"{API}/register", json={**BRIAN, "email": "brian@example.com"}).status_code == 409


def test_register_validation(client):
    res = client.post(f"{API}/register", json={"full_name": "B", "email": "nope", "password": "short"})
    assert res.status_code == 422


def test_login(client):
    client.post(f"{API}/register", json=BRIAN)
    assert login(client, "brian@example.com", "s3cure-pass").status_code == 200
    assert login(client, "BRIAN@example.com", "s3cure-pass").status_code == 200
    wrong = login(client, "brian@example.com", "wrong-pass")
    assert wrong.status_code == 401
    assert wrong.json()["detail"] == "Wrong email or password"
    assert login(client, "nobody@example.com", "s3cure-pass").status_code == 401


def test_protected_route_needs_a_valid_token(client):
    assert client.get(f"{API}/me").status_code == 401
    assert client.get(f"{API}/me", headers={"Authorization": "Bearer fake"}).status_code == 401
    ghost = create_access_token(999)  # valid token, but that user doesn't exist
    assert client.get(f"{API}/me", headers={"Authorization": f"Bearer {ghost}"}).status_code == 401


def test_token_helpers():
    assert decode_access_token(create_access_token(7)) == 7
    assert decode_access_token("not-a-token") is None