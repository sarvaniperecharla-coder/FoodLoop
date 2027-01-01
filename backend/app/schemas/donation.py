
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


# --------------------------------------------------
# 1. CREATE DONATION SCHEMA
# --------------------------------------------------

class DonationCreate(BaseModel):

    food_name: str = Field(
        min_length=2,
        max_length=100
    )

    description: str | None = None

    quantity: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    unit: Literal["kg", "litres", "packets", "plates"]

    food_category: Literal[
        "vegetarian",
        "non-vegetarian",
        "vegan"
    ]

    expiry_date: datetime

    pickup_address: str = Field(
        min_length=5
    )
    locality: str = Field(
    min_length=2,
    max_length=100
)

    latitude: float | None = None
    longitude: float | None = None


# --------------------------------------------------
# 2. UPDATE DONATION SCHEMA
# --------------------------------------------------

class DonationUpdate(BaseModel):

    food_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    description: str | None = None

    quantity: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2
    )

    unit: Literal["kg", "litres", "packets", "plates"] | None = None

    food_category: Literal[
        "vegetarian",
        "non-vegetarian",
        "vegan"
    ] | None = None

    expiry_date: datetime | None = None

    pickup_address: str | None = Field(
        default=None,
        min_length=5
    )
    locality: str | None = Field(
    default=None,
    min_length=2,
    max_length=100
    )
    city: str | None = Field(default=None, min_length=2, max_length=100)
    state: str | None = Field(default=None, min_length=2, max_length=100)

    latitude: float | None = None
    longitude: float | None = None


# --------------------------------------------------
# 3. DONATION RESPONSE SCHEMA
# --------------------------------------------------

class DonationResponse(BaseModel):

    id: int
    donor_id: int
    food_name: str
    description: str | None
    quantity: Decimal
    unit: str
    food_category: str
    expiry_date: datetime
    pickup_address: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    latitude: float | None
    longitude: float | None
