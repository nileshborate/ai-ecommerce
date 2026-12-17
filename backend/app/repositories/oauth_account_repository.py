from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import OAuthAccount


def add(db: Session, account: OAuthAccount) -> OAuthAccount:
    db.add(account)
    return account

def get_by_provider_id(db: Session, provider: str, provider_user_id: str) -> OAuthAccount | None:
    # Look up by Google's stable id, NOT by email: an email can change at Google.
    return db.scalar(select(OAuthAccount).where(
        OAuthAccount.provider == provider, OAuthAccount.provider_user_id == provider_user_id))