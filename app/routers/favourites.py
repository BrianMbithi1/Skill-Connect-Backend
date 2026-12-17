
from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import select

from app.deps import CurrentUser, DbSession, get_or_404
from app.models import Favourite, ProviderProfile, Service
from app.schemas.common import Message
from app.schemas.review import FavouriteCreate, FavouriteOut, SavedProvider, SavedService

router = APIRouter(prefix="/favourites", tags=["favourites"])


def _out(fav: Favourite, db: DbSession) -> FavouriteOut:
    if fav.provider_id is not None:
        return FavouriteOut(id=fav.id, kind="provider", created_at=fav.created_at,
                            provider=SavedProvider.model_validate(db.get(ProviderProfile, fav.provider_id)))
    service = db.get(Service, fav.service_id)
    return FavouriteOut(
        id=fav.id, kind="service", created_at=fav.created_at,
        service=SavedService(id=service.id, name=service.name, price=service.price, price_unit=service.price_unit,
                             provider_id=service.provider_id, provider_name=service.provider.business_name),
    )


@router.get("", response_model=list[FavouriteOut], summary="My saved providers and services")
def list_favourites(user: CurrentUser, db: DbSession):
    stmt = select(Favourite).where(Favourite.user_id == user.id).order_by(Favourite.created_at.desc(), Favourite.id.desc())
    return [_out(f, db) for f in db.scalars(stmt)]


@router.post(
    "",
    response_model=FavouriteOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"model": FavouriteOut, "description": "Already saved"}, 404: {"model": Message}},
    summary="Save a provider or service",
)
def add_favourite(payload: FavouriteCreate, user: CurrentUser, db: DbSession, response: Response):
    if payload.provider_id is not None:
        get_or_404(db, ProviderProfile, payload.provider_id)
    else:
        get_or_404(db, Service, payload.service_id)
    existing = db.scalar(
        select(Favourite).where(
            Favourite.user_id == user.id,
            Favourite.provider_id.is_(payload.provider_id) if payload.provider_id is None else Favourite.provider_id == payload.provider_id,
            Favourite.service_id.is_(payload.service_id) if payload.service_id is None else Favourite.service_id == payload.service_id,
        )
    )
    if existing is not None:
        response.status_code = status.HTTP_200_OK
        return _out(existing, db)
    fav = Favourite(user_id=user.id, **payload.model_dump())
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return _out(fav, db)


@router.delete("/{favourite_id}", status_code=status.HTTP_204_NO_CONTENT, responses={404: {"model": Message}}, summary="Remove a favourite")
def remove_favourite(favourite_id: int, user: CurrentUser, db: DbSession):
    fav = db.get(Favourite, favourite_id)
    if fav is None or fav.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Favourite not found")
    db.delete(fav)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
