from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import Select, or_, select

from app.deps import CurrentUser, DbSession, get_or_404
from app.models import Category, ProviderProfile, Service, User
from app.permissions import ProviderUser
from app.schemas.catalogue import ServiceCreate, ServiceOut, ServiceUpdate
from app.schemas.common import Message

router = APIRouter(prefix="/services", tags=["services"])

SortOption = Literal["rating", "price_low", "price_high", "newest"]

# How each `sort` value orders the results. Ties fall back to the cheaper service.
SORTS = {
    "rating": (ProviderProfile.rating_avg.desc(), ProviderProfile.rating_count.desc(), Service.price),
    "price_low": (Service.price.asc(), ProviderProfile.rating_avg.desc()),
    "price_high": (Service.price.desc(), ProviderProfile.rating_avg.desc()),
    "newest": (Service.created_at.desc(),),
}


def visible_services() -> Select:
    """SELECT for services a customer is allowed to see (see RULE at the top)."""
    return (
        select(Service)
        .join(Service.provider)
        .join(Service.category)
        .where(
            Service.is_active.is_(True),
            ProviderProfile.is_verified.is_(True),
            ProviderProfile.is_available.is_(True),
        )
    )


def _my_profile(user: User) -> ProviderProfile:
    """The logged-in provider's profile, or a clear error if onboarding isn't done."""
    if user.provider_profile is None:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Set up your provider profile before adding services"
        )
    return user.provider_profile


@router.get("", response_model=list[ServiceOut], summary="Browse and search services")
def search_services(
    db: DbSession,
    category: Annotated[str | None, Query(description="Category slug, e.g. plumbing")] = None,
    q: Annotated[str | None, Query(max_length=100, description="Keyword, e.g. 'drain'")] = None,
    town: Annotated[str | None, Query(max_length=80)] = None,
    max_price: Annotated[int | None, Query(ge=0, description="KES")] = None,
    provider_id: int | None = None,
    sort: SortOption = "rating",
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    stmt = visible_services()
    if category:
        stmt = stmt.where(Category.slug == category)
    if q:
        # Match the keyword in the service name, its description or the category name.
        like = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(Service.name.ilike(like), Service.description.ilike(like), Category.name.ilike(like))
        )
    if town:
        stmt = stmt.where(ProviderProfile.town.ilike(f"%{town.strip()}%"))
    if max_price is not None:
        stmt = stmt.where(Service.price <= max_price)
    if provider_id is not None:
        stmt = stmt.where(Service.provider_id == provider_id)
    return db.scalars(stmt.order_by(*SORTS[sort]).limit(limit)).all()


@router.get(
    "/{service_id}",
    response_model=ServiceOut,
    responses={404: {"model": Message}},
    summary="Get one service",
)
def get_service(service_id: int, db: DbSession):
    service = db.scalar(visible_services().where(Service.id == service_id))
    if service is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Service not found")
    return service


@router.post(
    "",
    response_model=ServiceOut,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": Message}, 403: {"model": Message}, 404: {"model": Message}},
    summary="Add a service to your list (providers)",
)
def create_service(payload: ServiceCreate, user: ProviderUser, db: DbSession):
    profile = _my_profile(user)
    get_or_404(db, Category, payload.category_id)  # 404 if the category doesn't exist
    service = Service(**payload.model_dump(), provider_id=profile.id)
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@router.patch(
    "/{service_id}",
    response_model=ServiceOut,
    responses={403: {"model": Message}, 404: {"model": Message}},
    summary="Edit your service, or switch it on/off with is_active",
)
def update_service(service_id: int, payload: ServiceUpdate, user: CurrentUser, db: DbSession):
    service = get_or_404(db, Service, service_id)
    if user.provider_profile is None or service.provider_id != user.provider_profile.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only edit your own services")
    changes = payload.model_dump(exclude_unset=True)  # only fields the client actually sent
    if "category_id" in changes:
        get_or_404(db, Category, changes["category_id"])
    for field, value in changes.items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service