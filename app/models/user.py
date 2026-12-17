import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import utcnow

if TYPE_CHECKING:  # only for type hints; avoids circular imports at runtime
    from app.models.provider import ProviderProfile


class UserRole(str, enum.Enum):
    customer = "customer"  # books services
    provider = "provider"  # offers services (has a ProviderProfile)
    admin = "admin"  # verifies providers


class AuthProvider(str, enum.Enum):
    local = "local"  # email + password
    google = "google"  # signed in with Google, no password stored


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str | None] = mapped_column(String(30))
    hashed_password: Mapped[str | None] = mapped_column(String(255))  # NULL for Google users
    auth_provider: Mapped[AuthProvider] = mapped_column(
        Enum(AuthProvider), default=AuthProvider.local
    )
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.customer)
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # One user has at most one provider profile (see provider.py).
    provider_profile: Mapped["ProviderProfile | None"] = relationship(
        back_populates="user", uselist=False
    )