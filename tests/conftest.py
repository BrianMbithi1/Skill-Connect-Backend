# ─────────────────────────────────────────────────────────────────────────────
# ISSUE B3 · Agree what the API sends and receives · OWNER Rodha
# Shared test helpers. pytest gives these to any test that names them:
#   client         → calls the API (fresh empty database for every test)
#   db             → talk to that same database directly
#   make_user      → make_user("amina") gives login headers for a new customer
#   make_provider  → make_provider("juma") gives (headers, profile_id) for a provider
# The real database is never touched: get_db is swapped for an in-memory one.
# ─────────────────────────────────────────────────────────────────────────────
import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-for-hs256")
os.environ["SEED_DEMO_DATA"] = "false"  # tests create exactly the data they need

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import main  # noqa: E402
from app.database import Base, get_db  # noqa: E402


@pytest.fixture()
def session_factory(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    # The app's startup (create tables + seed) must use the test database too.
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "SessionLocal", factory)
    main._optional_module("app.models")
    Base.metadata.create_all(engine)
    return factory


@pytest.fixture()
def db(session_factory):
    with session_factory() as session:
        yield session


@pytest.fixture()
def client(session_factory):
    def test_db():
        with session_factory() as session:
            yield session

    main.app.dependency_overrides[get_db] = test_db
    with TestClient(main.app) as c:  # `with` runs startup, which seeds the categories
        yield c
    main.app.dependency_overrides.clear()


def _headers(user_id: int) -> dict:
    from app.security import create_access_token  # Stephen's B4

    return {"Authorization": f"Bearer {create_access_token(user_id)}"}


@pytest.fixture()
def make_user(db):
    from app.models import User, UserRole

    def _make(name: str, role: UserRole = UserRole.customer) -> dict:
        user = User(email=f"{name}@test.ke", full_name=name.title(), role=role)
        db.add(user)
        db.commit()
        return _headers(user.id)

    return _make


@pytest.fixture()
def make_provider(db):
    from app.models import ProviderProfile, User, UserRole

    def _make(name: str, town: str = "Westlands", verified: bool = True) -> tuple[dict, int]:
        user = User(email=f"{name}@test.ke", full_name=name.title(), role=UserRole.provider)
        profile = ProviderProfile(user=user, business_name=f"{name.title()} Works", town=town,
                                  years_experience=3, is_verified=verified)
        db.add(profile)
        db.commit()
        return _headers(user.id), profile.id

    return _make
