from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.models import AuthProvider, UserRole
from app.schemas.common import example


class UserCreate(BaseModel):
    model_config = example(
        {"full_name": "Brian Mbithi", "email": "brian@example.com", "password": "s3cure-pass", "role": "customer"}
    )

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: Literal["customer", "provider"] = "customer"  # admins are made with scripts/make_admin.py


class GoogleLogin(BaseModel):
    model_config = example({"id_token": "eyJhbGciOiJSUzI1NiIs..."})

    id_token: str = Field(min_length=1)


class Token(BaseModel):
    model_config = example({"access_token": "eyJhbGciOiJIUzI1NiIs...", "token_type": "bearer"})

    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = example(
        {
            "id": 1,
            "full_name": "Brian Mbithi",
            "email": "brian@example.com",
            "phone": "+254 712 345 678",
            "role": "customer",
            "auth_provider": "local",
            "avatar_url": None,
            "has_provider_profile": False,
            "created_at": "2026-12-15T09:00:00Z",
        }
    )

    id: int
    full_name: str
    email: EmailStr
    phone: str | None = None
    role: UserRole
    auth_provider: AuthProvider
    avatar_url: str | None = None
    has_provider_profile: bool = False
    created_at: datetime

    @classmethod
    def of(cls, user) -> "UserOut":
        out = cls.model_validate(user)
        out.has_provider_profile = user.provider_profile is not None
        return out
