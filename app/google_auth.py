
from google.auth.transport import requests
from google.oauth2 import id_token

from app.config import settings


def verify_google_token(token: str) -> dict:
    if not settings.google_client_id:
        raise ValueError("Google login is not configured")

    try:
        user_info = id_token.verify_oauth2_token(
            token,
            requests.Request(),
            settings.google_client_id,
        )
    except Exception as exc:
        raise ValueError("Invalid Google ID token") from exc

    if not user_info.get("email_verified"):
        raise ValueError("Google email has not been verified")

    email = user_info.get("email")
    full_name = user_info.get("name")
    if not email or not full_name:
        raise ValueError("Google account information is incomplete")

    return {
        "email": email.lower(),
        "full_name": full_name,
        "avatar_url": user_info.get("picture"),
    }
