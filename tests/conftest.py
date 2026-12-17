import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-that-is-long-enough-for-hs256")
os.environ["SEED_DEMO_DATA"] = "false"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import main  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.models import ProviderProfile, User, UserRole  # noqa: E402
from app.security import create_access_token  # noqa: E402


@pytest.fixture()
def session_factory(monkeypatch):
    # Every test gets its own empty in-memory database.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "SessionLocal", factory)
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
    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()


def login_headers(user_id: int) -> dict:
    return {"Authorization": f"Bearer {create_access_token(user_id)}"}


@pytest.fixture()
def make_user(db):
    def make(name: str, role: UserRole = UserRole.customer) -> dict:
        user = User(email=f"{name}@test.ke", full_name=name.title(), role=role)
        db.add(user)
        db.commit()
        return login_headers(user.id)

    return make


@pytest.fixture()
def make_provider(db):
    def make(name: str, town: str = "Westlands", verified: bool = True) -> tuple[dict, int]:
        user = User(email=f"{name}@test.ke", full_name=name.title(), role=UserRole.provider)
        profile = ProviderProfile(
            user=user, business_name=f"{name.title()} Works", town=town, years_experience=3, is_verified=verified
        )
        db.add(profile)
        db.commit()
        return login_headers(user.id), profile.id

    return make
