import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_vercel_entry_point_serves_the_app():
    from api.index import app

    assert TestClient(app).get("/health").json() == {"status": "ok"}
