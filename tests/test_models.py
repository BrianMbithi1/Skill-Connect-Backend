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
