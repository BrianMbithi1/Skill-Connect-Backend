from app.models import ProviderProfile, UserRole

API = "/api/v1"
PROFILE = {"business_name": "Mbithi Fixes", "town": "Kileleshwa", "years_experience": 2}


def test_become_a_provider(client, make_user, db):
    headers = make_user("brian")
    assert client.get(f"{API}/providers/me", headers=headers).status_code == 404
    res = client.put(f"{API}/providers/me", json=PROFILE, headers=headers)
    assert res.status_code == 201
    assert res.json()["is_verified"] is False  # waits for an admin
    assert db.get(ProviderProfile, res.json()["id"]).user.role == UserRole.provider
    again = client.put(f"{API}/providers/me", json={**PROFILE, "town": "Lavington"}, headers=headers)
    assert again.status_code == 200 and again.json()["town"] == "Lavington"


def test_admin_stays_admin(client, make_user, db):
    res = client.put(f"{API}/providers/me", json=PROFILE, headers=make_user("boss", role=UserRole.admin))
    assert db.get(ProviderProfile, res.json()["id"]).user.role == UserRole.admin


def test_profile_validation(client, make_user):
    assert client.put(f"{API}/providers/me", json=PROFILE).status_code == 401
    bad = {**PROFILE, "years_experience": -1}
    assert client.put(f"{API}/providers/me", json=bad, headers=make_user("amina")).status_code == 422


def test_public_page(client, make_provider):
    headers, juma = make_provider("juma")
    _, kamau = make_provider("kamau", verified=False)
    on = client.post(f"{API}/services", json={"category_id": 2, "name": "Unclog drain", "price": 1500}, headers=headers).json()
    off = client.post(f"{API}/services", json={"category_id": 2, "name": "Pipe install", "price": 3000}, headers=headers).json()
    client.patch(f"{API}/services/{off['id']}", json={"is_active": False}, headers=headers)

    page = client.get(f"{API}/providers/{juma}").json()
    assert page["full_name"] == "Juma"
    assert [s["id"] for s in page["services"]] == [on["id"]]  # switched-off service hidden
    mine = client.get(f"{API}/providers/me", headers=headers).json()
    assert len(mine["services"]) == 2  # the owner still sees both
    assert client.get(f"{API}/providers/{kamau}").status_code == 404  # not approved yet
    assert client.get(f"{API}/providers/999").status_code == 404


def test_top_rated(client, make_provider, db):
    juma_h, juma = make_provider("juma", town="Westlands")
    otieno_h, otieno = make_provider("otieno", town="Thika Road")
    make_provider("kamau", verified=False)
    db.get(ProviderProfile, juma).rating_avg = 4.8
    db.get(ProviderProfile, otieno).rating_avg = 4.9
    db.commit()
    client.post(f"{API}/services", json={"category_id": 2, "name": "Unclog drain", "price": 1500}, headers=juma_h)
    client.post(f"{API}/services", json={"category_id": 1, "name": "Jump start", "price": 1000}, headers=otieno_h)

    ids = lambda q="": [p["id"] for p in client.get(f"{API}/providers{q}").json()]  # noqa: E731
    assert ids() == [otieno, juma]
    assert ids("?town=westlands") == [juma]
    assert ids("?category=plumbing") == [juma]
    assert ids("?limit=1") == [otieno]
    db.get(ProviderProfile, otieno).is_available = False
    db.commit()
    assert ids() == [juma]