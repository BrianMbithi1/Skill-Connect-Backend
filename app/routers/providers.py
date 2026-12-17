from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.models import Category, ProviderProfile, Service, UserRole
from app.schemas.common import Message
from app.schemas.provider import ProviderDetail, ProviderOut, ProviderProfileIn

router = APIRouter(prefix="/providers", tags=["providers"])


def _detail(profile: ProviderProfile, public: bool) -> ProviderDetail:
    detail = ProviderDetail.model_validate(profile)
    if public:
        detail.services = [s for s in detail.services if s.is_active]
    return detail


@router.get("", response_model=list[ProviderOut], summary="Top-rated providers")
def list_providers(
    db: DbSession,
    category: Annotated[str | None, Query(description="Only providers with services in this category")] = None,
    town: Annotated[str | None, Query(max_length=80)] = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
):
    stmt = select(ProviderProfile).where(ProviderProfile.is_verified.is_(True), ProviderProfile.is_available.is_(True))
    if category:
        offers = (
            select(Service.provider_id)
            .join(Service.category)
            .where(Category.slug == category, Service.is_active.is_(True))
        )
        stmt = stmt.where(ProviderProfile.id.in_(offers))
    if town:
        stmt = stmt.where(ProviderProfile.town.ilike(f"%{town.strip()}%"))
    stmt = stmt.order_by(ProviderProfile.rating_avg.desc(), ProviderProfile.rating_count.desc(), ProviderProfile.id)
    return db.scalars(stmt.limit(limit)).all()


@router.get("/me", response_model=ProviderDetail, responses={404: {"model": Message}}, summary="Your own provider profile")
def get_my_profile(user: CurrentUser):
    if user.provider_profile is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "You have not set up a provider profile yet")
    return _detail(user.provider_profile, public=False)


@router.put(
    "/me",
    response_model=ProviderDetail,
    responses={201: {"model": ProviderDetail, "description": "Profile created"}},
    summary="Create or update your provider profile",
    description="The first call creates the profile (201) and makes you a provider. "
    "New profiles start unverified until an admin approves them.",
)
def save_my_profile(payload: ProviderProfileIn, user: CurrentUser, db: DbSession, response: Response):
    profile = user.provider_profile
    if profile is None:
        profile = ProviderProfile(user=user, **payload.model_dump())
        db.add(profile)
        if user.role == UserRole.customer:  # an admin stays an admin
            user.role = UserRole.provider
        response.status_code = status.HTTP_201_CREATED
    else:
        for field, value in payload.model_dump().items():
            setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return _detail(profile, public=False)


@router.get("/{provider_id}", response_model=ProviderDetail, responses={404: {"model": Message}}, summary="Public provider profile")
def get_provider(provider_id: int, db: DbSession):
    profile = db.get(ProviderProfile, provider_id)
    if profile is None or not profile.is_verified:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Provider not found")
    return _detail(profile, public=True)
