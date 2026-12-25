
from pydantic import BaseModel, Field


class VolunteerCreate(BaseModel):

    address: str = Field(min_length=5, max_length=500)

    city: str = Field(min_length=2, max_length=100)

    latitude: float | None = None

    longitude: float | None = None


class VolunteerUpdate(BaseModel):

    address: str | None = Field(
        default=None,
        min_length=5,
        max_length=500
    )

    city: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    latitude: float | None = None

    longitude: float | None = None

    is_available: bool | None = None


class VolunteerResponse(BaseModel):

    id: int

    user_id: int

    address: str

    city: str

    latitude: float | None

    longitude: float | None

    is_available: bool

    model_config = {
        "from_attributes": True
    }


class VolunteerAvailabilityUpdate(BaseModel):
    is_available: bool
