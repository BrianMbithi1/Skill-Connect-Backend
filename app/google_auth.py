from google.auth.transport import requests
from google.oauth2 import id_token

from app.config import settings


def verify_google_token(token: str) -> dict:
    if not settings.google_client_id:
        raise ValueError("Google login is not configured")
    try:
        info = id_token.verify_oauth2_token(token, requests.Request(), settings.google_client_id)
    except Exception as exc:
        raise ValueError("Invalid Google ID token") from exc

    if not info.get("email_verified"):
        raise ValueError("Google email has not been verified")
    if not info.get("email") or not info.get("name"):
        raise ValueError("Google account information is incomplete")
    return {"email": info["email"].lower(), "full_name": info["name"], "avatar_url": info.get("picture")}
