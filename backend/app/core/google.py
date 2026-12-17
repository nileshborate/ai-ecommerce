"""Check a Google ID token (Episode 035).
The browser shows Google's login button. After login, Google gives the
browser an "ID token": a JWT signed with GOOGLE's private key. The browser
sends it to us, and we check it here with Google's PUBLIC keys:

• signature  → really made by Google, not changed on the way
• aud        → made for OUR app (our Client ID), not for another website
• iss        → issued by accounts.google.com
• exp        → not expired (Google ID tokens live about 1 hour)

google-auth does all four checks in verify_oauth2_token().
"""
from dataclasses import dataclass

from google.auth.exceptions import TransportError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from .config import settings

class GoogleNotConfigured(Exception):
    """GOOGLE_CLIENT_ID is empty: Google login is switched off."""

class GoogleTokenError(Exception):
    """The token is fake, expired, or made for another app."""

class GoogleUnavailable(Exception):
    """We could not download Google's public keys (no internet, Google down)."""

@dataclass(frozen=True)
class GoogleIdentity:
    sub: str                 # Google's stable user id: never changes, even if the email does
    email: str
    email_verified: bool     # True = Google checked that this person owns the inbox
    name: str

def verify_google_id_token(token: str) -> GoogleIdentity:
    if not settings.google_client_id:
        raise GoogleNotConfigured()
    try:
        # Downloads Google's public keys (cached) and checks signature, aud, iss and exp.
        info = id_token.verify_oauth2_token(token, google_requests.Request(), settings.google_client_id)
    except TransportError as exc:        # Google's keys could not be downloaded
        raise GoogleUnavailable(str(exc)) from exc
    except ValueError as exc:            # bad signature, wrong audience, expired, broken token
        raise GoogleTokenError(str(exc)) from exc
    return GoogleIdentity(
        sub=info["sub"],
        email=info.get("email", ""),
        email_verified=bool(info.get("email_verified")),
        name=info.get("name") or "",
    )

def get_google_verifier():
    """A dependency, so tests can swap in a fake verifier (no internet, no Google)."""
    return verify_google_id_token