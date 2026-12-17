API = "/api/v1/users"


def test_update_my_account(client, make_user):
    headers = make_user("brian")

    res = client.patch(
        f"{API}/me",
        headers=headers,
        json={
            "full_name": "Brian Mutuku",
            "phone": "+254712345678",
            "avatar_url": None,
        },
    )

    assert res.status_code == 200
    data = res.json()
    assert data["full_name"] == "Brian Mutuku"
    assert data["phone"] == "+254712345678"
    assert data["avatar_url"] is None


def test_update_requires_login(client):
    res = client.patch(
        f"{API}/me",
        json={"full_name": "Brian Mutuku"},
    )

    assert res.status_code == 401


def test_update_rejects_empty_request(client, make_user):
    headers = make_user("brian")

    res = client.patch(
        f"{API}/me",
        headers=headers,
        json={},
    )

    assert res.status_code == 400


def test_update_rejects_invalid_name(client, make_user):
    headers = make_user("brian")

    res = client.patch(
        f"{API}/me",
        headers=headers,
        json={"full_name": " "},
    )

    assert res.status_code == 422