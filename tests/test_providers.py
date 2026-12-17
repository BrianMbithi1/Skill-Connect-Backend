from app.models import ProviderProfile, UserRole

API = "/api/v1/providers"
PROFILE = {"business_name": "Mbithi Fixes", "town": "Kileleshwa", "years_experience": 2}


def test_become_a_provider(client, make_user, db):
    headers = make_user("brian")
    res = client.put(f"{API}/me", json=PROFILE, headers=headers)
    assert res.status_code == 201
    assert res.json()["is_verified"] is False  # waits for an admin to approve
    assert db.get(ProviderProfile, res.json()["id"]).user.role == UserRole.provider

