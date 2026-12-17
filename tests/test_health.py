from fastapi.testclient import TestClient

from app import main


def test_health():
    assert TestClient(main.app).get("/health").json() == {"status": "ok"}
