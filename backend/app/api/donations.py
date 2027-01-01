
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.models.donation import Donation
from app.models.user import User
from app.services.geocoding import get_coordinates
from app.models.ngo import NGO
from app.utils.location import calculate_distance


from app.schemas.donation import (
    DonationCreate,
    DonationResponse,
    DonationUpdate
)
from app.core.dependencies import get_db, require_roles, get_current_user


router = APIRouter(
    prefix="/donations",
    tags=["Food Donations"]
)


# --------------------------------------------------
# 1. CREATE FOOD DONATION
# --------------------------------------------------

@router.post(
    "/",
    response_model=DonationResponse,
    status_code=status.HTTP_201_CREATED
)

def create_donation(
    donation_data: DonationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("donor"))
):

    # Check whether the food has already expired
    if donation_data.expiry_date <= datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expiry date must be in the future"
        )

    # Get coordinates from the pickup address
    coordinates = get_coordinates(
    donation_data.pickup_address + ", India",
    fallback_address=(
        f"{donation_data.locality}, "
        f"{donation_data.city}, "
        f"{donation_data.state}, India"
    )
)
    # Stop creation if the address cannot be located
    if coordinates is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not determine the pickup location. Please enter a more specific address."
        )

    # Create a new donation
    new_donation = Donation(
        donor_id=current_user.id,
        food_name=donation_data.food_name,
        description=donation_data.description,
        quantity=donation_data.quantity,
        unit=donation_data.unit,
        food_category=donation_data.food_category,
        expiry_date=donation_data.expiry_date,
        pickup_address=donation_data.pickup_address,
        latitude=coordinates["latitude"],
        longitude=coordinates["longitude"]
    )

    try:
        db.add(new_donation)
        db.commit()
        db.refresh(new_donation)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create donation"
        )

    return new_donation


# --------------------------------------------------
# 2. VIEW AVAILABLE FOOD DONATIONS
# --------------------------------------------------


@router.get(
    "/",
    response_model=list[DonationResponse]
)
def get_donations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Step 1: Get the current date and time
    current_time = datetime.now()

    # Step 2: Retrieve available and non-expired donations
    donations = db.query(Donation).filter(
        Donation.status == "available",
        Donation.expiry_date > current_time
    ).order_by(
        Donation.created_at.desc()
    ).all()

    # Step 3: Apply geographical filtering for NGOs
    if current_user.role == "ngo":

        # Retrieve the logged-in NGO's profile
        ngo = db.query(NGO).filter(
            NGO.user_id == current_user.id
        ).first()

        if not ngo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="NGO profile not found"
            )

        # Only approved NGOs can view available donations
        if ngo.verification_status != "approved":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only approved NGOs can view available donations"
            )

        # Check whether NGO coordinates exist
        if ngo.latitude is None or ngo.longitude is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="NGO location coordinates are missing"
            )

        # Store donations within the NGO's service radius
        nearby_donations = []

        for donation in donations:

            # Skip donations without coordinates
            if donation.latitude is None or donation.longitude is None:
                continue

            # Calculate distance between NGO and donation
            distance = calculate_distance(
                ngo.latitude,
                ngo.longitude,
                donation.latitude,
                donation.longitude
            )

            # Include donation only if it is within service radius
            if distance <= ngo.service_radius_km:
                nearby_donations.append(donation)

        return nearby_donations

    # Step 4: Preserve existing behaviour for other roles
    return donations


# --------------------------------------------------
# 2A. VIEW MY DONATIONS
# --------------------------------------------------

@router.get(
    "/my",
    response_model=list[DonationResponse]
)
def get_my_donations(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("donor"))
):

    donations = db.query(Donation).filter(
        Donation.donor_id == current_user.id
    ).order_by(
        Donation.created_at.desc()
    ).all()

    return donations



# --------------------------------------------------
# 3. UPDATE FOOD DONATION
# --------------------------------------------------


@router.patch(
    "/{donation_id}",
    response_model=DonationResponse
)
def update_donation(
    donation_id: int,
    donation_data: DonationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("donor"))
):
    # Find the donation
    donation = db.query(Donation).filter(
        Donation.id == donation_id
    ).first()

    # Check whether donation exists
    if donation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    # Verify donation ownership
    if donation.donor_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update another donor's donation"
        )

    # Get only the fields provided by the user
    update_data = donation_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update information provided"
        )

    # Validate the expiry date if provided
    if "expiry_date" in update_data:
        current_time = datetime.now(timezone.utc).replace(
            tzinfo=None
        )

        if update_data["expiry_date"] <= current_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Expiry date must be in the future"
            )

        # Extract location details (not database columns)
    locality = update_data.pop("locality", None)
    city = update_data.pop("city", None)
    state = update_data.pop("state", None)

    # Recalculate coordinates if the pickup address changes
    if (
        "pickup_address" in update_data
        and update_data["pickup_address"] != donation.pickup_address
    ):

        if not locality or not city or not state:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Locality, city, and state are required when updating the pickup address"
            )

        coordinates = get_coordinates(
            update_data["pickup_address"] + ", India",
            fallback_address=f"{locality}, {city}, {state}, India"
        )

        if coordinates is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not determine the updated pickup location. Please enter a more specific address."
            )

        update_data["latitude"] = coordinates["latitude"]
        update_data["longitude"] = coordinates["longitude"]

    # Update the donation fields
    for field, value in update_data.items():
        setattr(donation, field, value)

    try:
        db.commit()
        db.refresh(donation)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not update donation"
        )

    return donation
# --------------------------------------------------
# 4. DELETE FOOD DONATION
# --------------------------------------------------

@router.delete("/{donation_id}")
def delete_donation(
    donation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("donor"))
):
    # Find the donation
    donation = db.query(Donation).filter(
        Donation.id == donation_id
    ).first()

    # Check whether donation exists
    if donation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    # Verify donation ownership
    if donation.donor_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete another donor's donation"
        )

    # Allow deletion only when the donation is available
    if donation.status != "available":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only available donations can be deleted"
        )

    try:
        db.delete(donation)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not delete donation"
        )

    return {
        "message": "Donation deleted successfully"
    }
