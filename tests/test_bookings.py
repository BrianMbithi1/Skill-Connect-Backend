import pytest

from app.models import Service

API = "/api/v1"


@pytest.fixture()
def setup(client, make_user, make_provider, db):
    juma, juma_id = make_provider("juma")
    service = Service(provider_id=juma_id, category_id=2, name="Unclog drain", price=1500)
    db.add(service)
    db.commit()
    return {"juma": juma, "amina": make_user("amina"), "service_id": service.id}


def book(client, s, **extra):
    body = {"service_id": s["service_id"], "address": "Othaya Rd, Kileleshwa", "notes": "Sink blocked", **extra}
    return client.post(f"{API}/bookings", json=body, headers=s["amina"])


def move(client, headers, booking_id, new):
    return client.patch(f"{API}/bookings/{booking_id}/status", json={"status": new}, headers=headers)


def test_book_a_service(client, setup):
    res = book(client, setup, urgency="emergency")
    assert res.status_code == 201
    b = res.json()
    assert (b["status"], b["urgency"], b["price_at_booking"]) == ("pending", "emergency", 1500)
    assert b["provider"]["business_name"] == "Juma Works"
    assert b["next_steps"] == ["cancelled"]
    # The provider sees it as a job, with accept/decline buttons.
    job = client.get(f"{API}/bookings", headers=setup["juma"]).json()[0]
    assert job["id"] == b["id"] and job["next_steps"] == ["accepted", "declined"]


def test_provider_accepts(client, setup):
    booking_id = book(client, setup).json()["id"]
    res = move(client, setup["juma"], booking_id, "accepted")
    assert res.json()["status"] == "accepted"
    assert res.json()["next_steps"] == ["in_progress"]
