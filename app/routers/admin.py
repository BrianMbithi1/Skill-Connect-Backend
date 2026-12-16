from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.deps import DbSession
from app.models import ProviderProfile
from app.permissions import AdminUser

router = APIRouter(prefix="/admin", tags=["admin"])


class ProviderVerificationUpdate(BaseModel):
    is_verified: bool


class ProviderAdminOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    business_name: str
    bio: str | None
    town: str
    years_experience: int
    is_verified: bool
    is_available: bool
    rating_avg: float
    rating_count: int
    avatar_url: str | None
    created_at: datetime


def provider_response(provider: ProviderProfile):
    return {
        "id": provider.id,
        "user_id": provider.user_id,
        "full_name": provider.user.full_name,
        "email": provider.user.email,
        "business_name": provider.business_name,
        "bio": provider.bio,
        "town": provider.town,
        "years_experience": provider.years_experience,
        "is_verified": provider.is_verified,
        "is_available": provider.is_available,
        "rating_avg": provider.rating_avg,
        "rating_count": provider.rating_count,
        "avatar_url": provider.user.avatar_url,
        "created_at": provider.created_at,
    }


@router.get("/providers", response_model=list[ProviderAdminOut])
def list_providers(admin: AdminUser, db: DbSession):
    providers = db.query(ProviderProfile).order_by(ProviderProfile.id).all()
    return [provider_response(provider) for provider in providers]


@router.patch(
    "/providers/{provider_id}/verification",
    response_model=ProviderAdminOut,
)
def verify_provider(
    provider_id: int,
    payload: ProviderVerificationUpdate,
    admin: AdminUser,
    db: DbSession,
):
    provider = db.get(ProviderProfile, provider_id)

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Provider not found",
        )

    provider.is_verified = payload.is_verified
    db.commit()
    db.refresh(provider)

    return provider_response(provider)