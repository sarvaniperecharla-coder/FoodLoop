import re

from typing import Literal

from pydantic import BaseModel, Field, field_validator

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(max_length=150)
    phone: str | None = Field(default=None)
    password: str = Field(min_length=8)
    role: Literal["donor", "ngo", "volunteer"]

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        value = value.strip()

        if not re.fullmatch(r"[A-Za-z ]{2,100}", value):
            raise ValueError(
                "Full name must contain only letters and spaces"
            )

        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()

        email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        if not re.fullmatch(email_pattern, value):
            raise ValueError("Enter a valid email address")

        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if value is not None and value != "":
            if not re.fullmatch(r"[0-9]{10}", value):
                raise ValueError(
                    "Phone number must contain exactly 10 digits"
                )

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must contain at least 8 characters")

        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain an uppercase letter")

        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain a lowercase letter")

        if not re.search(r"[0-9]", value):
            raise ValueError("Password must contain a number")

        if not re.search(r"[^A-Za-z0-9]", value):
            raise ValueError("Password must contain a special character")

        return value

class UserResponse(BaseModel):

    id: int
    full_name: str
    email: str
    phone: str | None
    role: str
    is_active: bool

    model_config = {"from_attributes": True}


class Token(BaseModel):

    access_token: str
    token_type: str
