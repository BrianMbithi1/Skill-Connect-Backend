
import pytest

from app.models import Booking, BookingStatus, ProviderProfile, Service

API = "/api/v1"


@pytest.fixture()
def finished_job(client, make_user, make_provider, db):
    """Amina has a completed booking with Juma."""
    _, juma = make_provider("juma")
    amina = make_user("amina")
    service = Service(provider_id=juma, category_id=2, name="Unclog drain", price=1500)
    db.add(service)
    db.commit()
    res = client.post(f"{API}/bookings", json={"service_id": service.id, "address": "Othaya Rd, Kileleshwa"}, headers=amina)
    booking_id = res.json()["id"]
    db.get(Booking, booking_id).status = BookingStatus.completed
    db.commit()
    return {"amina": amina, "juma": juma, "booking_id": booking_id, "service_id": service.id}


def review(client, job, rating=4, headers=None, booking_id=None):
    return client.post(f"{API}/bookings/{booking_id or job['booking_id']}/review",
                       json={"rating": rating, "comment": "Good work"}, headers=headers or job["amina"])


def test_review_updates_rating(client, finished_job, db):
    res = review(client, finished_job, rating=4)
    assert res.status_code == 201
    assert res.json()["customer_name"] == "Amina" and res.json()["service_name"] == "Unclog drain"
    db.expire_all()
    provider = db.get(ProviderProfile, finished_job["juma"])
    assert (provider.rating_avg, provider.rating_count) == (4.0, 1)
    booking = client.get(f"{API}/bookings/{finished_job['booking_id']}", headers=finished_job["amina"]).json()
    assert booking["reviewed"] is True


def test_average_of_several(client, finished_job, db, make_user):
    review(client, finished_job, rating=5)
    other = make_user("otieno")
    res = client.post(f"{API}/bookings", json={"service_id": finished_job["service_id"], "address": "Ngong Rd, Kilimani"}, headers=other)
    db.get(Booking, res.json()["id"]).status = BookingStatus.completed
    db.commit()
    review(client, finished_job, rating=2, headers=other, booking_id=res.json()["id"])
    db.expire_all()
    assert db.get(ProviderProfile, finished_job["juma"]).rating_avg == 3.5
    listed = client.get(f"{API}/providers/{finished_job['juma']}/reviews").json()
    assert [r["rating"] for r in listed] == [2, 5]  # newest first


def test_review_rules(client, finished_job, make_user, db):
    assert review(client, finished_job, rating=6).status_code == 422
    assert review(client, finished_job, headers=make_user("stranger")).status_code == 404
    assert review(client, finished_job, booking_id=999).status_code == 404
    db.get(Booking, finished_job["booking_id"]).status = BookingStatus.accepted
    db.commit()
    assert review(client, finished_job).status_code == 400  # not finished yet
    db.get(Booking, finished_job["booking_id"]).status = BookingStatus.completed
    db.commit()
    assert review(client, finished_job).status_code == 201
    assert review(client, finished_job).status_code == 409  # only once
    assert client.get(f"{API}/providers/999/reviews").status_code == 404
