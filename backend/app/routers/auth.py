from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.deps import get_current_user
from ..core.google import GoogleNotConfigured, GoogleTokenError, GoogleUnavailable, get_google_verifier
from ..db.session import get_db
from ..models import User
from ..schemas.auth import (BackupCodes, ForgotPassword, GoogleLogin, Message, RefreshRequest, ResetPassword, Token,
                            TwoFactorCode, TwoFactorRequired, TwoFactorSetup, TwoFactorVerify, VerifyEmail)
from ..schemas.user import ChangePassword, UserCreate, UserRead, UserUpdate
from ..services import (auth_service, email_verification_service, google_auth_service, password_reset_service,
                        two_factor_service, user_service)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserRead,          # whitelist: the hash never leaves the server
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Email or mobile number already registered"},
               422: {"description": "Invalid email, mobile or weak password"}},
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Create a customer account and email a verification link (Episode 034)."""
    user = user_service.register(db, payload)
    email_verification_service.send_verification(db, user)
    return user


@router.post("/login", response_model=Token | TwoFactorRequired,
             responses={401: {"description": "Invalid email or password"},
                        429: {"description": "Too many failed logins, try again later"}})
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    """Log in with email + password and get an access token.
 
    OAuth2 says the form field is called "username": we put the EMAIL in it.
    It is a form (not JSON) so the Swagger Authorize button can use it.
    """
    # Episode 037: rate limit, input limits and audit log live in the service.
    user = auth_service.password_login(db, form.username, form.password)
    # Episode 036: with two-factor login on, the password is only step one.
    return two_factor_service.tokens_or_challenge(db, user, method="password")


@router.get("/me", response_model=UserRead, responses={401: {"description": "Missing, invalid or expired token"}})
def read_me(current_user: Annotated[User, Depends(get_current_user)]):
    """The logged-in user. Our first protected endpoint."""
    return current_user


@router.post("/refresh", response_model=Token, responses={401: {"description": "Invalid, expired or reused refresh token"}})
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Swap a refresh token for a NEW access token AND a new refresh token.
    The old refresh token cannot be used again (rotation)."""
    return auth_service.refresh(db, payload.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Log out this device: its refresh token stops working.
    The access token still works until it expires (max 15 minutes)."""
    auth_service.logout(db, payload.refresh_token)


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT,
             responses={401: {"description": "Missing, invalid or expired token"}})
def logout_all(current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    """Log out everywhere: every refresh token of this user stops working."""
    auth_service.logout_all(db, current_user)


@router.patch("/me", response_model=UserRead,
              responses={401: {"description": "Missing, invalid or expired token"},
                         409: {"description": "Mobile number already registered"}})
def update_me(payload: UserUpdate, current_user: Annotated[User, Depends(get_current_user)],
              db: Session = Depends(get_db)):
    """Edit my profile: full name and/or mobile. Send only what changes."""
    return user_service.update_profile(db, current_user, payload)


@router.post("/change-password", response_model=Token,
             responses={400: {"description": "Current password is incorrect"},
                        401: {"description": "Missing, invalid or expired token"},
                        422: {"description": "Weak or unchanged new password"}})
def change_password(payload: ChangePassword, current_user: Annotated[User, Depends(get_current_user)],
                    db: Session = Depends(get_db)):
    """Change my password. All other devices are logged out;
    this device gets a new access + refresh token."""
    return auth_service.change_password(db, current_user, payload)


@router.post("/forgot-password", response_model=Message, status_code=status.HTTP_202_ACCEPTED)
def forgot_password(payload: ForgotPassword, db: Session = Depends(get_db)):
    """Email a one-time reset link. The answer is ALWAYS the same,
    so nobody can use this endpoint to check who has an account."""
    password_reset_service.request_reset(db, payload.email)
    return {"message": password_reset_service.FORGOT_MESSAGE}


@router.post("/reset-password", response_model=Message,
             responses={400: {"description": "Invalid or expired reset link"},
                        422: {"description": "Weak new password"}})
def reset_password(payload: ResetPassword, db: Session = Depends(get_db)):
    """Set a new password with the token from the email. Logs out every device."""
    password_reset_service.reset_password(db, payload.token, payload.new_password)
    return {"message": "Password has been reset. Please log in with the new password."}


@router.post("/verify-email", response_model=UserRead,
             responses={400: {"description": "Invalid, used or expired verification link"}})
def verify_email(payload: VerifyEmail, db: Session = Depends(get_db)):
    """Confirm the email with the token from the verification email.
    No login needed: the link itself proves the customer has the inbox."""
    return email_verification_service.verify(db, payload.token)


@router.post("/resend-verification", response_model=Message, status_code=status.HTTP_202_ACCEPTED,
             responses={401: {"description": "Missing, invalid or expired token"}})
def resend_verification(current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    """Send the verification email again (only for the logged-in user, so
    nobody can flood somebody else's inbox)."""
    return {"message": email_verification_service.resend(db, current_user)}


@router.post("/google", response_model=Token | TwoFactorRequired,
             responses={400: {"description": "Invalid Google token or email not verified by Google"},
                        403: {"description": "Account is disabled"},
                        503: {"description": "Google login is not configured or Google cannot be reached"}})
def login_with_google(payload: GoogleLogin, db: Session = Depends(get_db), verify=Depends(get_google_verifier)):
    """Log in with Google (Episode 035). Send the ID token from Google's login
    button. New email → a new customer account; known email → Google is linked
    to that account. The answer is the same token pair as a password login."""
    try:
        identity = verify(payload.id_token)
    except GoogleNotConfigured:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Google login is not configured")
    except GoogleUnavailable:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Google cannot be reached, please try again")
    except GoogleTokenError:
        # The exact reason (expired, wrong audience, ...) goes to nobody: one message.
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid Google token")
    return google_auth_service.login_with_google(db, identity)


# ---------------- Episode 036: two-factor login (TOTP) ----------------

@router.post("/2fa/setup", response_model=TwoFactorSetup,
             responses={401: {"description": "Missing, invalid or expired token"},
                        409: {"description": "Two-factor login is already on"}})
def two_factor_setup(current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    """Step 1: a new secret for your authenticator app. Not active yet:
    scan the QR code (GET /2fa/qr), then confirm with POST /2fa/enable."""
    return two_factor_service.start_setup(db, current_user)


@router.get("/2fa/qr", response_class=Response,
            responses={200: {"content": {"image/png": {}}, "description": "QR code for the authenticator app"},
                       401: {"description": "Missing, invalid or expired token"},
                       404: {"description": "No two-factor setup in progress"}})
def two_factor_qr(current_user: Annotated[User, Depends(get_current_user)]):
    """The QR code of the setup in progress (a PNG image)."""
    png = two_factor_service.pending_qr(current_user)
    # no-store: the QR code contains the secret, browsers must not cache it.
    return Response(content=png, media_type="image/png", headers={"Cache-Control": "no-store"})


@router.post("/2fa/enable", response_model=BackupCodes,
             responses={400: {"description": "Invalid code, or no setup in progress"},
                        401: {"description": "Missing, invalid or expired token"},
                        409: {"description": "Two-factor login is already on"}})
def two_factor_enable(payload: TwoFactorCode, current_user: Annotated[User, Depends(get_current_user)],
                      db: Session = Depends(get_db)):
    """Step 2: type the first code from the app. Two-factor login is ON,
    other devices are logged out, and you get 10 backup codes (shown once)."""
    return two_factor_service.enable(db, current_user, payload.code)


@router.post("/2fa/verify", response_model=Token,
             responses={400: {"description": "Invalid code"},
                        401: {"description": "Invalid or expired challenge token"},
                        429: {"description": "Too many wrong codes, try again later"}})
def two_factor_verify(payload: TwoFactorVerify, db: Session = Depends(get_db)):
    """Login step 2: the challenge token from /login (or /google) plus a
    6-digit code (or one backup code) → the normal access + refresh token."""
    return two_factor_service.verify(db, payload.challenge_token, payload.code)


# r"""...""" (raw string): Python keeps \n as two characters, so JavaScript gets "\n".
GOOGLE_TEST_PAGE = r"""<!doctype html>
<html><head><meta charset="utf-8"><title>ShopSphere - Google login test</title>
</head>
<body style="font-family:sans-serif;max-width:720px;margin:40px auto">
<h2>ShopSphere - Login with Google (test page)</h2>
<p>Development only. The real login button comes with the React storefront.</p>
<div id="google-button"></div>
<pre id="out" style="background:#111;color:#8f8;padding:16px;white-space:pre-wrap;min-height:40px"></pre>
<script>
const out = document.getElementById("out");
function show(text) { out.textContent += text + "\n"; }
window.onerror = (msg) => show("Browser error: " + msg);
show("Page v3 loaded - loading Google's script ...");
setTimeout(() => { if (!window.google) show("Google's script did not load (blocked? check F12 Console)"); }, 5000);

function startGoogle() {
  show("Google's script loaded - drawing the button ...");
  google.accounts.id.initialize({
    client_id: "__CLIENT_ID__",
    callback: onGoogle,            // Google calls this with the ID token
    ux_mode: "popup",
    use_fedcm_for_button: false,   // classic popup, works on localhost
  });
  google.accounts.id.renderButton(document.getElementById("google-button"), {
    theme: "outline", size: "large", text: "signin_with",
    click_listener: () => show("Button clicked - waiting for Google ..."),
  });
  show("Button ready - click it.");
}

async function onGoogle(response) {
  // response.credential = the Google ID token. We send it to OUR backend.
  show("Google answered - sending the ID token to our backend ...");
  try {
    const r = await fetch("__API__/auth/google", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({id_token: response.credential})});
    const data = await r.json();
    show("POST /auth/google -> " + r.status);
    if (!data.access_token) { show(JSON.stringify(data, null, 2)); return; }
    show("token_type: " + data.token_type + ", expires_in: " + data.expires_in);
    // Use OUR access token, exactly like after a password login.
    const me = await fetch("__API__/auth/me", {headers: {Authorization: "Bearer " + data.access_token}});
    show("\nGET /auth/me -> " + me.status + "\n" + JSON.stringify(await me.json(), null, 2));
  } catch (err) {
    show("Error: " + err);
  }
}
</script>
<!-- Google's script LAST: when it has loaded, startGoogle() already exists. -->
<script src="https://accounts.google.com/gsi/client" async onload="startGoogle()"></script>
</body></html>"""


@router.get("/google/test-page", response_class=HTMLResponse, include_in_schema=False)
def google_test_page():
    """A tiny page with Google's button, ONLY for development (no React yet)."""
    if settings.environment == "production" or not settings.google_client_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    return GOOGLE_TEST_PAGE.replace("__CLIENT_ID__", settings.google_client_id).replace("__API__", settings.api_prefix)
