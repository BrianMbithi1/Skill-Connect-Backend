
from app.models import Service

API = "/api/v1/favourites"


def test_save_list_remove(client, make_user, make_provider, db):
    _, juma = make_provider("juma")
    service = Service(provider_id=juma, category_id=2, name="Unclog drain", price=1500)
    db.add(service)
    db.commit()
    amina = make_user("amina")

    first = client.post(API, json={"provider_id": juma}, headers=amina)
    assert first.status_code == 201 and first.json()["provider"]["business_name"] == "Juma Works"
    again = client.post(API, json={"provider_id": juma}, headers=amina)
    assert again.status_code == 200 and again.json()["id"] == first.json()["id"]  # no duplicate
    svc = client.post(API, json={"service_id": service.id}, headers=amina).json()
    assert svc["kind"] == "service" and svc["service"]["provider_name"] == "Juma Works"
    assert client.post(API, json={"service_id": service.id}, headers=amina).status_code == 200

    saved = client.get(API, headers=amina).json()
    assert [f["kind"] for f in saved] == ["service", "provider"]
    assert client.delete(f"{API}/{first.json()['id']}", headers=amina).status_code == 204
    assert len(client.get(API, headers=amina).json()) == 1


def test_favourite_rules(client, make_user, make_provider):
    _, juma = make_provider("juma")
    amina, otieno = make_user("amina"), make_user("otieno")
    assert client.post(API, json={}, headers=amina).status_code == 422
    assert client.post(API, json={"provider_id": juma, "service_id": 1}, headers=amina).status_code == 422
    assert client.post(API, json={"provider_id": 999}, headers=amina).status_code == 404
    assert client.post(API, json={"service_id": 999}, headers=amina).status_code == 404
    fav = client.post(API, json={"provider_id": juma}, headers=amina).json()
    assert client.delete(f"{API}/{fav['id']}", headers=otieno).status_code == 404  # not yours
    assert client.get(API, headers=otieno).json() == []
    assert client.get(API).status_code == 401
