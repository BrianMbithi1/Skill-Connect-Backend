from fastapi import APIRouter, HTTPException, status

from app.deps import DbSession
from app.google_auth import verify_google_token
from app.models import AuthProvider, User
from app.routers.auth import find_user
from app.schemas.common import Message
from app.schemas.user import GoogleLogin, Token
from app.security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/google",
    response_model=Token,
    responses={401: {"model": Message}, 409: {"model": Message}},
    summary="Log in or sign up with Google",
)
def google_login(payload: GoogleLogin, db: DbSession):
    try:
        google_user = verify_google_token(payload.id_token)
    except ValueError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc

    user = find_user(db, google_user["email"])
    if user is None:
        user = User(**google_user, auth_provider=AuthProvider.google)
        db.add(user)
        db.commit()
    elif user.auth_provider != AuthProvider.google:
        raise HTTPException(status.HTTP_409_CONFLICT, "Please log in using your email and password.")
    return Token(access_token=create_access_token(user.id))
