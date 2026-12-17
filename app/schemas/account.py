from pydantic import BaseModel, Field

from app.schemas.common import example


class AccountUpdate(BaseModel):
    model_config = example(
        {
            "full_name": "Brian Mbithi",
            "phone": "+254 712 345 678",
            "avatar_url": None,
        }
    )

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=30)
    avatar_url: str | None = Field(default=None, max_length=500)