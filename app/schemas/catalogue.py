from pydantic import BaseModel, Field

from app.models import PriceUnit
from app.schemas.common import example


class CategoryRef(BaseModel):
    """Small version of a category, nested inside a service."""

    model_config = example({"id": 2, "name": "Plumbing", "slug": "plumbing"})

    id: int
    name: str
    slug: str


class CategoryOut(CategoryRef):
    model_config = example(
        {"id": 2, "name": "Plumbing", "slug": "plumbing", "icon": "pipe", "service_count": 12}
    )

    icon: str
    service_count: int = 0  # how many services customers can currently book


class ProviderSummary(BaseModel):
    model_config = example(
        {
            "id": 1,
            "business_name": "Juma Plumbing Works",
            "town": "Westlands",
            "is_verified": True,
            "rating_avg": 4.8,
            "rating_count": 63,
        }
    )

    id: int
    business_name: str
    town: str
    is_verified: bool
    rating_avg: float
    rating_count: int


_SERVICE_EXAMPLE = {
    "name": "Unclog drain or toilet",
    "description": "Clearing blocked sinks, showers and toilets. Includes a basic pipe check.",
    "price": 1500,
    "price_unit": "fixed",
}


class ServiceCreate(BaseModel):
    """Body for POST /services: a provider adds a service to their own list."""

    model_config = example({**_SERVICE_EXAMPLE, "category_id": 2})

    category_id: int
    name: str = Field(min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    price: int = Field(gt=0, le=1_000_000, description="Price in KES")
    price_unit: PriceUnit = PriceUnit.fixed


class ServiceUpdate(BaseModel):
    """Body for PATCH /services/{id}: send only the fields that change."""

    model_config = example({"price": 1800, "is_active": False})

    category_id: int | None = None
    name: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=2000)
    price: int | None = Field(default=None, gt=0, le=1_000_000)
    price_unit: PriceUnit | None = None
    is_active: bool | None = None


class ServiceOut(BaseModel):
    model_config = example(
        {
            "id": 1,
            **_SERVICE_EXAMPLE,
            "is_active": True,
            "category": {"id": 2, "name": "Plumbing", "slug": "plumbing"},
            "provider": ProviderSummary.model_config["json_schema_extra"]["example"],
        }
    )

    id: int
    name: str
    description: str | None = None
    price: int
    price_unit: PriceUnit
    is_active: bool
    category: CategoryRef
    provider: ProviderSummary