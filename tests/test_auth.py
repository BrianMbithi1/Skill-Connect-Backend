API = "/api/v1/auth"


def test_register_then_see_myself(client):
    res = client.post(f"{API}/register", json={"full_name": "Brian Mbithi", "email": "Brian@Example.com", "password": "s3cure-pass"})
    assert res.status_code == 201

    me = client.get(f"{API}/me", headers={"Authorization": f"Bearer {res.json()['access_token']}"}).json()
    assert me["email"] == "brian@example.com"
    assert me["role"] == "customer"
    assert "hashed_password" not in me
