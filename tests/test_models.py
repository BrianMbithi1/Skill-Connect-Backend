import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Category, Favourite, ProviderProfile, Service, User


@pytest.fixture()
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_all_seven_tables_exist(session):
    tables = set(inspect(session.get_bind()).get_table_names())
    assert tables == {
        "users", "provider_profiles", "categories", "services",
        "bookings", "reviews", "favourites",
    }


def test_a_favourite_needs_exactly_one_target(session):
    user = User(email="a@b.ke", full_name="A")
    owner = User(email="p@b.ke", full_name="P")
    profile = ProviderProfile(user=owner, business_name="P Works", town="CBD")
    service = Service(provider=profile, category=Category(name="Plumbing", slug="plumbing", icon="pipe"), name="Fix", price=100)
    session.add_all([user, profile, service])
    session.commit()

    session.add(Favourite(user_id=user.id))  # neither provider nor service
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()

    session.add(Favourite(user_id=user.id, provider_id=profile.id, service_id=service.id))  # both
    with pytest.raises(IntegrityError):
        session.commit()