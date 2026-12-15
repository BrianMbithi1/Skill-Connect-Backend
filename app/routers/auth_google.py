
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from app.deps import DbSession
from app.models import AuthProvider, User, UserRole
from app.schemas.user import Token
from app.security import create_access_token
from app.google_auth import verify_google_token

router = APIRouter(prefix="/auth", tags=["auth"])


class GoogleLoginRequest(BaseModel):
    id_token: str = Field(min_length=1)


@router.post("/google", response_model=Token)
def google_login(payload: GoogleLoginRequest, db: DbSession):
    try:
        google_user = verify_google_token(payload.id_token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    email = google_user["email"]

    user = db.scalar(
        select(User).where(func.lower(User.email) == email)
    )

    if user is None:
        user = User(
            email=email,
            full_name=google_user["full_name"],
            avatar_url=google_user["avatar_url"],
            auth_provider=AuthProvider.google,
            role=UserRole.customer,
            hashed_password=None,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    elif user.auth_provider != AuthProvider.google:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Please log in using your email and password.",
        )

    return Token(access_token=create_access_token(user.id))
