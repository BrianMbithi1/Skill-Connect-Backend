from sqlalchemy import func, select

from app.models import Category, ProviderProfile, Service
from app.seed import seed_categories, seed_demo_providers

API = "/api/v1"


def test_three_categories_on_startup(client):
    cats = client.get(f"{API}/categories").json()
    assert [(c["slug"], c["icon"]) for c in cats] == [("mechanic", "tyre"), ("plumbing", "pipe"), ("electrical", "plug")]
    assert client.get(f"{API}/categories/plumbing").json()["name"] == "Plumbing"
    assert client.get(f"{API}/categories/gardening").status_code == 404
