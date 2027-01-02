
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.dependencies import get_db, require_roles
from app.models.user import User
from app.models.ngo import NGO
from app.schemas.ngo import NGOCreate, NGOUpdate, NGOResponse
from app.services.geocoding import get_coordinates


router = APIRouter(
    prefix="/ngos",
    tags=["NGO Management"]
)


# --------------------------------------------------
# CREATE NGO PROFILE
# --------------------------------------------------

@router.post(
    "/profile",
    response_model=NGOResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ngo_profile(
    ngo_data: NGOCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ngo"))
):

    # Check whether this NGO user already has a profile
    existing_ngo = db.query(NGO).filter(
        NGO.user_id == current_user.id
    ).first()

    if existing_ngo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="NGO profile already exists"
        )

    # Build the complete NGO address
    full_address = (
        f"{ngo_data.address}, {ngo_data.city}, "
        f"{ngo_data.state}, {ngo_data.pincode}, India"
    )

    # Get NGO coordinates
    # Try the complete address first, then the city-level address
    coordinates = get_coordinates(
        f"{ngo_data.city}, {ngo_data.state}, India",
        fallback_address=full_address
    )

    if coordinates is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not determine NGO location. Please check the address."
        )

    # Create NGO profile
    new_ngo = NGO(
        user_id=current_user.id,
        organization_name=ngo_data.organization_name,
        registration_number=ngo_data.registration_number,
        description=ngo_data.description,
        address=ngo_data.address,
        city=ngo_data.city,
        state=ngo_data.state,
        pincode=ngo_data.pincode,
        service_radius_km=ngo_data.service_radius_km,
        verification_status="pending",
        latitude=coordinates["latitude"],
        longitude=coordinates["longitude"]
    )

    try:
        db.add(new_ngo)
        db.commit()
        db.refresh(new_ngo)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration number already exists"
        )

    return new_ngo


# --------------------------------------------------
# GET NGO PROFILE
# --------------------------------------------------

@router.get(
    "/profile",
    response_model=NGOResponse
)
def get_ngo_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ngo"))
):

    ngo = db.query(NGO).filter(
        NGO.user_id == current_user.id
    ).first()

    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO profile not found"
        )

    return ngo


# --------------------------------------------------
# UPDATE NGO PROFILE
# --------------------------------------------------

@router.patch(
    "/profile",
    response_model=NGOResponse
)
def update_ngo_profile(
    ngo_data: NGOUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("ngo"))
):

    # Find the logged-in NGO's profile
    ngo = db.query(NGO).filter(
        NGO.user_id == current_user.id
    ).first()

    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO profile not found"
        )

    # Get only the fields provided in the request
    update_data = ngo_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    # Check whether the address has changed
    address_fields = {"address", "city", "state", "pincode"}

    if address_fields.intersection(update_data.keys()):

        new_address = update_data.get("address", ngo.address)
        new_city = update_data.get("city", ngo.city)
        new_state = update_data.get("state", ngo.state)
        new_pincode = update_data.get("pincode", ngo.pincode)

        full_address = (
            f"{new_address}, {new_city}, "
            f"{new_state}, {new_pincode}, India"
        )

        # Try the complete address first, then the city-level address
        coordinates = get_coordinates(
            f"{new_city}, {new_state}, India",
            fallback_address=full_address
        )

        if coordinates is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not determine NGO location. Please check the address."
            )

        update_data["latitude"] = coordinates["latitude"]
        update_data["longitude"] = coordinates["longitude"]

    # Update the NGO profile
    for field, value in update_data.items():
        setattr(ngo, field, value)

    try:
        db.commit()
        db.refresh(ngo)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration number already exists"
        )

    return ngo
