# ISSUE B1 · Godwin · The app starts, answers, and plugs in whatever code exists so far.
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import main
from app.database import get_db


def test_health():
    assert TestClient(main.app).get("/health").json() == {"status": "ok"}


def test_docs_are_served():
    assert TestClient(main.app).get("/openapi.json").status_code == 200


def test_startup_creates_tables_on_a_fresh_database(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path}/fresh.db")
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "SessionLocal", sessionmaker(bind=engine))
    with TestClient(main.app) as client:  # `with` runs the startup code
        assert client.get("/health").status_code == 200


def test_optional_modules():
    assert main._optional_module("app.not_written_yet") is None  # missing file → skipped
    with pytest.raises(ModuleNotFoundError):
        main._optional_module("no_such_package.module")  # a broken import is still reported
    assert all(hasattr(m, "router") for m in main._router_modules())


def test_empty_placeholder_seed_is_skipped(tmp_path, monkeypatch):
    import types

    empty = types.ModuleType("app.seed")  # what an empty app/seed.py looks like
    monkeypatch.setattr(main, "_optional_module", lambda name: empty if name == "app.seed" else None)
    engine = create_engine(f"sqlite:///{tmp_path}/empty.db")
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "SessionLocal", sessionmaker(bind=engine))
    with TestClient(main.app) as client:
        assert client.get("/health").status_code == 200


def test_get_db_gives_and_closes_a_session():
    sessions = get_db()
    assert next(sessions) is not None
    sessions.close()


def test_postgres_url_is_converted(monkeypatch):
    from app import config

    monkeypatch.setenv("DATABASE_URL", "postgres://u:p@host/db")
    assert config._database_url() == "postgresql+psycopg://u:p@host/db"
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./x.db")
    assert config._database_url() == "sqlite:///./x.db"
