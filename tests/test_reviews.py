from app.models import Booking, BookingStatus, Service

API = "/api/v1"


def test_review_a_finished_job(client, make_user, make_provider, db):
    _, juma = make_provider("juma")
    amina = make_user("amina")
    service = Service(provider_id=juma, category_id=2, name="Unclog drain", price=1500)
    db.add(service)
    db.commit()
    booking = client.post(f"{API}/bookings", json={"service_id": service.id, "address": "Othaya Rd"}, headers=amina).json()
    db.get(Booking, booking["id"]).status = BookingStatus.completed
    db.commit()

    res = client.post(f"{API}/bookings/{booking['id']}/review", json={"rating": 4}, headers=amina)
    assert res.status_code == 201
    assert res.json()["service_name"] == "Unclog drain"
