
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.services.geocoding import get_coordinates

from app.models.user import User
from app.models.volunteer import Volunteer

from app.schemas.volunteer import (
    VolunteerCreate,
    VolunteerUpdate,
    VolunteerResponse,
    VolunteerAvailabilityUpdate,
    VolunteerLocationUpdate
)


router = APIRouter(
    prefix="/volunteers",
    tags=["Volunteer Management"]
)


@router.post(
    "/profile",
    response_model=VolunteerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_volunteer_profile(
    volunteer_data: VolunteerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Verify user role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can create volunteer profiles"
        )

    # Step 2: Check whether profile already exists
    existing_profile = db.query(Volunteer).filter(
        Volunteer.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Volunteer profile already exists"
        )

    # Step 3: Generate coordinates from address and city
    full_address = f"{volunteer_data.address}, {volunteer_data.city}, India"

    coordinates = get_coordinates(full_address)

    if coordinates is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not determine volunteer location. Please check the address."
        )

    # Step 4: Create volunteer profile
    new_volunteer = Volunteer(
        user_id=current_user.id,
        address=volunteer_data.address,
        city=volunteer_data.city,
        latitude=coordinates["latitude"],
        longitude=coordinates["longitude"]
    )

    db.add(new_volunteer)
    db.commit()
    db.refresh(new_volunteer)

    return new_volunteer



@router.get(
    "/profile",
    response_model=VolunteerResponse
)
def get_volunteer_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can access this resource"
        )

    # Step 2: Retrieve the volunteer profile
    volunteer = db.query(Volunteer).filter(
        Volunteer.user_id == current_user.id
    ).first()

    # Step 3: Check whether profile exists
    if not volunteer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Volunteer profile not found"
        )

    return volunteer


@router.patch(
    "/profile",
    response_model=VolunteerResponse
)
def update_volunteer_profile(
    volunteer_data: VolunteerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can update profiles"
        )

    # Step 2: Find volunteer profile
    volunteer = db.query(Volunteer).filter(
        Volunteer.user_id == current_user.id
    ).first()

    if not volunteer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Volunteer profile not found"
        )

    # Step 3: Get only fields provided by the user
    update_data = volunteer_data.model_dump(
        exclude_unset=True
    )

    # Step 4: Update profile fields
    for field, value in update_data.items():
        setattr(volunteer, field, value)

    # Step 5: Save changes
    db.commit()
    db.refresh(volunteer)

    return volunteer


@router.patch(
    "/availability",
    response_model=VolunteerResponse
)
def update_volunteer_availability(
    availability_data: VolunteerAvailabilityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can update availability"
        )

    # Step 2: Find volunteer profile
    volunteer = db.query(Volunteer).filter(
        Volunteer.user_id == current_user.id
    ).first()

    if not volunteer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Volunteer profile not found"
        )

    # Step 3: Update availability
    volunteer.is_available = availability_data.is_available

    # Step 4: Save changes
    db.commit()
    db.refresh(volunteer)

    return volunteer

@router.patch(
    "/location",
    response_model=VolunteerResponse
)
def update_volunteer_location(
    location_data: VolunteerLocationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can update their location"
        )

    # Step 2: Find volunteer profile
    volunteer = db.query(Volunteer).filter(
        Volunteer.user_id == current_user.id
    ).first()

    if not volunteer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Volunteer profile not found"
        )

    # Step 3: Update current GPS coordinates
    volunteer.latitude = location_data.latitude
    volunteer.longitude = location_data.longitude

    # Step 4: Save changes
    db.commit()
    db.refresh(volunteer)

    return volunteer
