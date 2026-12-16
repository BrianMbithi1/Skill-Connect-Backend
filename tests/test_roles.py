
import pytest
from fastapi import HTTPException

from app.models import User, UserRole
from app.permissions import require_roles


@pytest.mark.parametrize("role", list(UserRole))
def test_allowed_roles(role):
    user = User(role=role)

    checker = require_roles(role)

    assert checker(user) == user


def test_rejects_unauthorized_role():
    user = User(role=UserRole.customer)

    checker = require_roles(UserRole.admin)

    with pytest.raises(HTTPException) as exc:
        checker(user)

    assert exc.value.status_code == 403
