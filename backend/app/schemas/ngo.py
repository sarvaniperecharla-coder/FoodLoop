
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Literal


# Schema for creating an NGO profile
class NGOCreate(BaseModel):

    organization_name: str = Field(
        min_length=3,
        max_length=150
    )

    registration_number: str | None = Field(
        default=None,
        max_length=100
    )

    description: str | None = None

    address: str = Field(min_length=5)

    city: str = Field(min_length=2, max_length=100)

    state: str = Field(min_length=2, max_length=100)

    pincode: str = Field(
        pattern=r"^[0-9]{6}$"
    )

    service_radius_km: int = Field(
        default=10,
        gt=0,
        le=100
    )

    latitude: float | None = None
    longitude: float | None = None


# Schema for updating an NGO profile
class NGOUpdate(BaseModel):

    organization_name: str | None = Field(
        default=None,
        min_length=3,
        max_length=150
    )

    registration_number: str | None = Field(
        default=None,
        max_length=100
    )

    description: str | None = None

    address: str | None = Field(
        default=None,
        min_length=5
    )

    city: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    state: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    pincode: str | None = Field(
        default=None,
        pattern=r"^[0-9]{6}$"
    )

    service_radius_km: int | None = Field(
        default=None,
        gt=0,
        le=100
    )

    latitude: float | None = None
    longitude: float | None = None


# Schema for returning NGO profile details
class NGOResponse(BaseModel):

    id: int
    user_id: int
    organization_name: str
    registration_number: str | None
    description: str | None
    address: str
    city: str
    state: str
    pincode: str
    service_radius_km: int
    verification_status: str
    rejection_reason: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    latitude: float | None
    longitude: float | None




class NGOApprovalDecision(BaseModel):
    status: Literal["approved", "rejected"]
    rejection_reason: str | None = None

    @model_validator(mode="after")
    def validate_decision(self):
        if self.status == "rejected":
            if not self.rejection_reason or not self.rejection_reason.strip():
                raise ValueError(
                    "A rejection reason is required when rejecting an NGO"
                )

        if self.status == "approved":
            self.rejection_reason = None

        return self