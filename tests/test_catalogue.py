from sqlalchemy import func, select

from app.models import Category, ProviderProfile, Service
from app.seed import seed_categories, seed_demo_providers

API = "/api/v1"


def test_three_categories_on_startup(client):
    cats = client.get(f"{API}/categories").json()
    assert [(c["slug"], c["icon"]) for c in cats] == [("mechanic", "tyre"), ("plumbing", "pipe"), ("electrical", "plug")]
    assert client.get(f"{API}/categories/plumbing").json()["name"] == "Plumbing"
    assert client.get(f"{API}/categories/gardening").status_code == 404


def test_service_count_only_counts_bookable(client, make_provider):
    juma, _ = make_provider("juma")
    hidden, _ = make_provider("kamau", verified=False)
    for headers, name in ((juma, "Unclog drain"), (juma, "Leak repair"), (hidden, "Not approved yet")):
        client.post(f"{API}/services", json={"category_id": 2, "name": name, "price": 1000}, headers=headers)
    counts = {c["slug"]: c["service_count"] for c in client.get(f"{API}/categories").json()}
    assert counts == {"mechanic": 0, "plumbing": 2, "electrical": 0}


def test_seed_is_safe_to_run_twice(db):
    for _ in range(2):
        seed_categories(db)
        seed_demo_providers(db)
    count = lambda model: db.scalar(select(func.count()).select_from(model))  # noqa: E731
    assert (count(Category), count(ProviderProfile), count(Service)) == (3, 4, 12)