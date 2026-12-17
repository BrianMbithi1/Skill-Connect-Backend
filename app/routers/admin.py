from fastapi import APIRouter
from sqlalchemy import select

from app.deps import DbSession, get_or_404
from app.models import ProviderProfile
from app.permissions import AdminUser
from app.schemas.provider import ProviderAdminOut, Verification

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/providers", response_model=list[ProviderAdminOut], summary="All providers, verified or not")
def list_providers(admin: AdminUser, db: DbSession):
    return db.scalars(select(ProviderProfile).order_by(ProviderProfile.id)).all()


@router.patch(
    "/providers/{provider_id}/verification",
    response_model=ProviderAdminOut,
    summary="Approve or un-approve a provider",
)
def verify_provider(provider_id: int, payload: Verification, admin: AdminUser, db: DbSession):
    provider = get_or_404(db, ProviderProfile, provider_id, "Provider")
    provider.is_verified = payload.is_verified
    db.commit()
    return provider
