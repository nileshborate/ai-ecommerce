from datetime import datetime

from pydantic import BaseModel, ConfigDict

class UserRead(BaseModel):
    """What the API may show about a user. There is NO password field here:
    a response model is a whitelist, so the hash can never leak by accident."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    mobile: str | None
    is_active: bool
    created_at: datetime