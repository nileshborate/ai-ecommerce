from datetime import datetime

from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, ValidationInfo, field_validator, model_validator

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
    role: str   # Episode 032: "customer" or "admin" (read-only for the user)
    email_verified_at: datetime | None    # Episode 034: None = not verified yet
    totp_enabled_at: datetime | None      # Episode 036: None = two-factor login is off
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

class UserUpdate(BaseModel):
    """Edit my profile (Episode 031). Only name and mobile can change.
    email, password, is_active, id ... are NOT here, and extra="forbid"
    turns any of them into a 422: a customer can never activate, block
    or promote himself through this endpoint.
    """

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"full_name": "Priya S. Sharma", "mobile": "9123456789"}]},
    )

    full_name: FullName | None = None
    mobile: Mobile | None = None          # send null to remove the mobile number

    @field_validator("full_name")
    @classmethod
    def name_cannot_be_removed(cls, value: str | None) -> str:
        # Leaving full_name OUT is fine. Sending "full_name": null is not.
        if value is None:
            raise ValueError("full_name cannot be empty")
        return value

    @model_validator(mode="after")
    def something_to_update(self) -> "UserUpdate":
        if not self.model_fields_set:
            raise ValueError("Send at least one field: full_name or mobile")
        return self

class ChangePassword(BaseModel):
    """Body for POST /auth/change-password (Episode 031)."""

    model_config = ConfigDict(extra="forbid")

    current_password: str = Field(min_length=1, max_length=MAX_LENGTH, json_schema_extra={"format": "password"})
    new_password: str = Field(max_length=MAX_LENGTH, json_schema_extra={"format": "password"})

    @field_validator("new_password")
    @classmethod
    def strong_and_different(cls, value: str, info: ValidationInfo) -> str:
        if value == info.data.get("current_password"):
            raise ValueError("New password must be different from the current password")
        problems = password_problems(value)      # email + name are checked in the service
        if problems:
            raise ValueError("Password needs: " + ", ".join(problems))
        return value