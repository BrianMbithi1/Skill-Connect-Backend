import pytest

from app.models import ProviderProfile, UserRole

API = "/api/v1"
MECHANIC, PLUMBING, ELECTRICAL = 1, 2, 3


def add(client, headers, name, price, category_id=PLUMBING, **extra):
    res = client.post(f"{API}/services", json={"category_id": category_id, "name": name, "price": price, **extra}, headers=headers)
    assert res.status_code == 201, res.text
    return res.json()


@pytest.fixture()
def catalogue(client, make_provider, db):
    juma_h, juma = make_provider("juma", town="Westlands")
    otieno_h, otieno = make_provider("otieno", town="Thika Road")
    db.get(ProviderProfile, juma).rating_avg = 4.8
    db.get(ProviderProfile, otieno).rating_avg = 4.5
    db.commit()
    return {
        "drain": add(client, juma_h, "Unclog drain or toilet", 1500, description="Blocked sinks"),
        "heater": add(client, juma_h, "Water heater repair", 800, price_unit="hourly"),
        "jump": add(client, otieno_h, "Jump start", 1000, category_id=MECHANIC),
        "juma": juma,
        "juma_headers": juma_h,
    }


def names(client, query=""):
    res = client.get(f"{API}/services{query}")
    assert res.status_code == 200, res.text
    return [s["name"] for s in res.json()]


def test_service_details(client, catalogue):
    s = client.get(f"{API}/services/{catalogue['drain']['id']}").json()
    assert s["category"]["slug"] == "plumbing"
    assert s["provider"]["business_name"] == "Juma Works"


def test_filters(client, catalogue):
    assert set(names(client, "?category=plumbing")) == {"Unclog drain or toilet", "Water heater repair"}
    assert names(client, "?q=drain") == ["Unclog drain or toilet"]
    assert names(client, "?q=sinks") == ["Unclog drain or toilet"]  # matches the description
    assert len(names(client, "?q=plumbing")) == 2  # matches the category name
    assert names(client, "?town=thika") == ["Jump start"]
    assert set(names(client, "?max_price=1000")) == {"Water heater repair", "Jump start"}
    assert len(names(client, f"?provider_id={catalogue['juma']}")) == 2


def test_sorting(client, catalogue):
    assert names(client, "?sort=price_low") == ["Water heater repair", "Jump start", "Unclog drain or toilet"]
    assert names(client, "?sort=price_high")[0] == "Unclog drain or toilet"
    assert names(client, "?sort=rating") == ["Water heater repair", "Unclog drain or toilet", "Jump start"]
    assert len(names(client, "?sort=newest")) == 3
    assert client.get(f"{API}/services?sort=cheapest").status_code == 422


def test_hidden_services(client, catalogue, make_provider, db):
    kamau_h, _ = make_provider("kamau", verified=False)
    hidden = add(client, kamau_h, "Secret job", 500)
    assert "Secret job" not in names(client)
    assert client.get(f"{API}/services/{hidden['id']}").status_code == 404
    db.get(ProviderProfile, catalogue["juma"]).is_available = False
    db.commit()
    assert names(client) == ["Jump start"]


def test_who_can_add(client, make_user):
    body = {"category_id": PLUMBING, "name": "Unclog drain", "price": 1500}
    assert client.post(f"{API}/services", json=body).status_code == 401
    assert client.post(f"{API}/services", json=body, headers=make_user("amina")).status_code == 403
    no_profile = make_user("newbie", role=UserRole.provider)
    res = client.post(f"{API}/services", json=body, headers=no_profile)
    assert res.status_code == 400 and "provider profile" in res.json()["detail"]


def test_add_validation(client, make_provider):
    headers, _ = make_provider("juma")
    assert client.post(f"{API}/services", json={"category_id": PLUMBING, "name": "Fix", "price": 0}, headers=headers).status_code == 422
    assert client.post(f"{API}/services", json={"category_id": 99, "name": "Fix it", "price": 100}, headers=headers).status_code == 404


def test_edit_and_switch_off(client, catalogue, make_provider, make_user):
    owner, _ = make_provider("wanjiku")
    svc = add(client, owner, "Socket installation", 700, category_id=ELECTRICAL)
    res = client.patch(f"{API}/services/{svc['id']}", json={"price": 900, "category_id": ELECTRICAL}, headers=owner)
    assert res.json()["price"] == 900
    client.patch(f"{API}/services/{svc['id']}", json={"is_active": False}, headers=owner)
    assert client.get(f"{API}/services/{svc['id']}").status_code == 404

    drain = catalogue["drain"]["id"]
    assert client.patch(f"{API}/services/{drain}", json={"price": 1}, headers=owner).status_code == 403
    assert client.patch(f"{API}/services/{drain}", json={"price": 1}, headers=make_user("amina")).status_code == 403
    assert client.patch(f"{API}/services/999", json={"price": 1}, headers=owner).status_code == 404
    assert client.patch(f"{API}/services/{svc['id']}", json={"category_id": 99}, headers=owner).status_code == 404