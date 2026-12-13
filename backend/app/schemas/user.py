from datetime import datetime

from typing import Annotated
 
from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, ValidationInfo, field_validator
 
from ..core.passwords import MAX_LENGTH, password_problems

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
    
FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
# Indian mobile: 10 digits, starting with 6, 7, 8 or 9.
Mobile = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[6-9]\d{9}$")]

class UserCreate(BaseModel):
    """The sign-up form. Only these 4 fields are accepted."""

    # extra="forbid": any other field (is_active, role, id ...) is a 422.
    # A customer must never be able to make himself admin or active by sending a field.
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"email": "priya@example.com", "full_name": "Priya Sharma","mobile": "9876543210", "password": "mango river 2026"}]},
    )
    email: EmailStr
    full_name: FullName
    mobile: Mobile | None = None
    password: str = Field(max_length=MAX_LENGTH, json_schema_extra={"format": "password"})
    
    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()
    
    @field_validator("password")
    @classmethod
    def strong_password(cls, value: str, info: ValidationInfo) -> str:
        # Fields are validated in order, so email and full_name are ready in info.data
        # (if they were valid). The error is reported on "body.password".
        problems = password_problems(value, email=info.data.get("email", ""), full_name=info.data.get("full_name", ""))
        if problems:
            raise ValueError("Password needs: " + ", ".join(problems))
        return value