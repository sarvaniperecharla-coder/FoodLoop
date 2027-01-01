
from pydantic import BaseModel, Field
from datetime import datetime



class PickupCreate(BaseModel):

    donation_id: int = Field(gt=0)

    notes: str | None = Field(
        default=None,
        max_length=1000
    )


class PickupStatusUpdate(BaseModel):

    status: str = Field(
        min_length=1,
        max_length=20
    )

    notes: str | None = Field(
        default=None,
        max_length=1000
    )

class DonationDetails(BaseModel):

    food_name: str
    quantity: float
    unit: str
    food_category: str
    expiry_date: datetime
    pickup_address: str

    model_config = {
        "from_attributes": True
    }
class NGODeliveryDetails(BaseModel):
    organization_name: str
    address: str
    city: str
    state: str
    pincode: str

    model_config = {
        "from_attributes": True
    }
class PickupResponse(BaseModel):

    id: int
    donation_id: int
    donation: DonationDetails
    ngo_id: int
    ngo: NGODeliveryDetails
    volunteer_id: int | None

    status: str
    notes: str | None

    requested_at: datetime
    assigned_at: datetime | None
    picked_up_at: datetime | None
    delivered_at: datetime | None

    model_config = {
        "from_attributes": True
    }
