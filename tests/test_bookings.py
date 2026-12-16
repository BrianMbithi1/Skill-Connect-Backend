from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException

from app.booking_flow import check_move, next_steps
from app.models import BookingStatus as S
from app.models import ProviderProfile, Service

API = "/api/v1"


@pytest.fixture()
def setup(client, make_user, make_provider, db):
    juma, juma_id = make_provider("juma")
    service = Service(provider_id=juma_id, category_id=2, name="Unclog drain", price=1500)
    db.add(service)
    db.commit()
    return {"juma": juma, "juma_id": juma_id, "amina": make_user("amina"), "service_id": service.id}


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


def test_booking_rules(client, setup, make_provider, db):
    assert book(client, {**setup, "amina": setup["juma"]}).status_code == 403  # providers can't book
    assert book(client, setup, urgency="scheduled").status_code == 422  # needs a time
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    assert book(client, setup, urgency="scheduled", scheduled_for=past).status_code == 422
    later = (datetime.now(timezone.utc) + timedelta(days=1)).replace(tzinfo=None).isoformat()
    assert book(client, setup, urgency="scheduled", scheduled_for=later).status_code == 201
    assert book(client, {**setup, "service_id": 999}).status_code == 404
    db.get(ProviderProfile, setup["juma_id"]).is_available = False
    db.commit()
    assert book(client, setup).status_code == 404  # provider switched off


def test_full_journey(client, setup):
    bid = book(client, setup).json()["id"]
    assert move(client, setup["juma"], bid, "accepted").json()["next_steps"] == ["in_progress"]
    assert move(client, setup["juma"], bid, "in_progress").status_code == 200
    done = move(client, setup["juma"], bid, "completed").json()
    assert done["status"] == "completed" and done["next_steps"] == []
    mine = client.get(f"{API}/bookings/{bid}", headers=setup["amina"]).json()
    assert mine["status"] == "completed" and mine["reviewed"] is False


def test_wrong_moves(client, setup):
    bid = book(client, setup).json()["id"]
    res = move(client, setup["juma"], bid, "completed")
    assert res.status_code == 400 and "Allowed: accepted, declined" in res.json()["detail"]
    assert move(client, setup["amina"], bid, "accepted").status_code == 400  # customers can't accept
    assert move(client, setup["juma"], bid, "declined").json()["status"] == "declined"
    assert "closed" in move(client, setup["amina"], bid, "cancelled").json()["detail"]


def test_customer_cancels(client, setup):
    bid = book(client, setup).json()["id"]
    assert move(client, setup["amina"], bid, "cancelled").json()["status"] == "cancelled"


def test_lists_and_privacy(client, setup, make_user):
    first = book(client, setup).json()["id"]
    urgent = book(client, setup, urgency="emergency").json()["id"]
    move(client, setup["amina"], first, "cancelled")
    ids = lambda h, q="": [b["id"] for b in client.get(f"{API}/bookings{q}", headers=h).json()]  # noqa: E731
    assert ids(setup["amina"], "?scope=active") == [urgent]
    assert ids(setup["amina"], "?scope=past") == [first]
    assert ids(setup["juma"]) == [urgent, first]  # emergency first
    stranger = make_user("otieno")
    assert ids(stranger) == []
    assert client.get(f"{API}/bookings/{first}", headers=stranger).status_code == 404
    assert move(client, stranger, first, "cancelled").status_code == 404
    assert client.get(f"{API}/bookings/999", headers=stranger).status_code == 404


def test_availability(client, setup, make_user, db):
    url = f"{API}/providers/me/availability"
    assert client.patch(url, json={"is_available": False}, headers=setup["juma"]).json() == {"is_available": False}
    db.expire_all()  # re-read from the database instead of the test's cached copy
    assert db.get(ProviderProfile, setup["juma_id"]).is_available is False
    assert client.patch(url, json={"is_available": True}, headers=setup["amina"]).status_code == 403
    from app.models import UserRole

    no_profile = make_user("newbie", role=UserRole.provider)
    assert client.patch(url, json={"is_available": True}, headers=no_profile).status_code == 400


def test_flow_rules_directly():
    assert next_steps(S.pending, "provider") == [S.accepted, S.declined]
    assert next_steps(S.completed, "customer") == []
    check_move(S.accepted, S.cancelled, "customer")
    with pytest.raises(HTTPException):
        check_move(S.in_progress, S.cancelled, "customer")