
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import (
    get_current_user,
    require_approved_ngo
)

from app.models.user import User
from app.models.donation import Donation
from app.models.ngo import NGO
from app.models.volunteer import Volunteer
from app.models.pickup import Pickup

from app.schemas.pickup import (
    PickupCreate,
    PickupResponse
)
from app.services.matching import find_matching_ngos
from app.utils.location import calculate_distance
from app.services.connection_manager import manager
from sqlalchemy.exc import IntegrityError


router = APIRouter(
    prefix="/pickups",
    tags=["Pickup Management"]
)


@router.post(
    "/request",
    response_model=PickupResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_pickup_request(
    pickup_data: PickupCreate,
    db: Session = Depends(get_db),
    current_ngo: NGO = Depends(require_approved_ngo())
):

    # Step 1: Find the requested donation
    donation = db.query(Donation).filter(
        Donation.id == pickup_data.donation_id
    ).first()

    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    # Step 2: Check donation availability
    if donation.status != "available":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This donation is not available for pickup"
        )

    # Step 3: Check expiry
    if donation.expiry_date <= datetime.now():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This donation has expired"
        )

    # Step 4: Verify that this NGO matches the donation
    matches = find_matching_ngos(donation.id, db)

    if not matches or not any(
        match["ngo"].id == current_ngo.id
        for match in matches
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This donation is outside your service area or not eligible"
        )

    # Step 5: Create the pickup request
    new_pickup = Pickup(
        donation_id=donation.id,
        ngo_id=current_ngo.id,
        notes=pickup_data.notes,
        status="requested"
    )

    db.add(new_pickup)

    # Reserve the donation so another NGO cannot request it
    donation.status = "claimed"

    try:
        db.commit()
        db.refresh(new_pickup)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A pickup request already exists for this donation"
        )

    # Send real-time notification to the donor
    await manager.send_personal_message(
        {
            "type": "donation_requested",
            "message": "An NGO has requested your food donation.",
            "pickup_id": new_pickup.id,
            "donation_id": donation.id,
            "food_name": donation.food_name,
            "ngo_id": current_ngo.id
        },
        donation.donor_id
    )

    return new_pickup

@router.get(
    "/my-requests",
    response_model=list[PickupResponse]
)
def get_my_pickup_requests(
    db: Session = Depends(get_db),
    current_ngo: NGO = Depends(require_approved_ngo())
):
    # Retrieve pickup requests belonging to the logged-in NGO
    pickups = db.query(Pickup).filter(
        Pickup.ngo_id == current_ngo.id
    ).order_by(
        Pickup.requested_at.desc()
    ).all()

    return pickups

@router.get(
    "/available",
    response_model=list[PickupResponse]
)
def get_available_pickups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can view available pickups"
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

    # Step 3: Check volunteer availability
    if not volunteer.is_available:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be available to view pickup requests"
        )

    # Step 4: Verify current GPS location exists
    if volunteer.latitude is None or volunteer.longitude is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current location is required to view nearby pickups"
        )

    # Step 5: Retrieve unassigned, non-expired pickup requests
    current_time = datetime.now()

    pickups = (
        db.query(Pickup)
        .join(Donation, Pickup.donation_id == Donation.id)
        .filter(
            Pickup.status == "requested",
            Pickup.volunteer_id.is_(None),
            Donation.expiry_date > current_time
        )
        .order_by(Pickup.requested_at.asc())
        .all()
    )
    # Step 6: Filter pickups within 10 km
    nearby_pickups = []

    for pickup in pickups:
        donation = pickup.donation

        if donation.latitude is None or donation.longitude is None:
            continue

        distance = calculate_distance(
            volunteer.latitude,
            volunteer.longitude,
            donation.latitude,
            donation.longitude
        )

        if distance <= 10:
            nearby_pickups.append(pickup)

    return nearby_pickups

@router.get(
    "/my-assignments",
    response_model=list[PickupResponse]
)
def get_my_assignments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can view their assignments"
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

    # Step 3: Retrieve pickups assigned to this volunteer
    pickups = db.query(Pickup).filter(
        Pickup.volunteer_id == volunteer.id
    ).order_by(
        Pickup.assigned_at.desc()
    ).all()

    return pickups




@router.post(
    "/{pickup_id}/accept",
    response_model=PickupResponse
)
async def accept_pickup(
    pickup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can accept pickups"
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

    # Step 3: Check volunteer availability
    if not volunteer.is_available:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are currently unavailable for pickups"
        )

    # Step 4: Verify current GPS location
    if volunteer.latitude is None or volunteer.longitude is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current location is required to accept pickups"
        )

    # Step 5: Check whether pickup exists
    pickup = db.query(Pickup).filter(
        Pickup.id == pickup_id
    ).first()

    if not pickup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pickup request not found"
        )

    # Step 6: Retrieve the donation
    donation = db.query(Donation).filter(
        Donation.id == pickup.donation_id
    ).first()

    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    # Step 7: Verify pickup coordinates
    if donation.latitude is None or donation.longitude is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pickup location coordinates are missing"
        )

    # Step 8: Calculate distance
    distance = calculate_distance(
        volunteer.latitude,
        volunteer.longitude,
        donation.latitude,
        donation.longitude
    )

    if distance > 10:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This pickup is outside your 10 km service radius"
        )

    # Step 9: Atomically assign the pickup
    updated_rows = db.query(Pickup).filter(
        Pickup.id == pickup_id,
        Pickup.status == "requested",
        Pickup.volunteer_id.is_(None)
    ).update(
        {
            Pickup.volunteer_id: volunteer.id,
            Pickup.status: "assigned",
            Pickup.assigned_at: datetime.now()
        },
        synchronize_session=False
    )

    # Step 10: Check whether assignment succeeded
    if updated_rows == 0:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Pickup has already been assigned"
        )

    # Step 11: Save assignment
    db.commit()
    db.refresh(pickup)

    # Step 12: Send notification to the NGO
    ngo = db.query(NGO).filter(
        NGO.id == pickup.ngo_id
    ).first()

    if ngo:
        await manager.send_personal_message(
            {
                "type": "pickup_accepted",
                "message": "A volunteer has accepted your pickup request.",
                "pickup_id": pickup.id,
                "volunteer_id": volunteer.id,
                "ngo_id": ngo.id
            },
            ngo.user_id
        )

    # Step 13: Return updated pickup
    return pickup

@router.patch(
    "/{pickup_id}/picked-up",
    response_model=PickupResponse
)
async def mark_pickup_collected(
    pickup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Verify volunteer role
    if current_user.role != "volunteer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only volunteers can confirm food collection"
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

    # Step 3: Find the assigned pickup
    pickup = db.query(Pickup).filter(
        Pickup.id == pickup_id,
        Pickup.volunteer_id == volunteer.id
    ).first()

    if not pickup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pickup not found or not assigned to you"
        )

    # Step 4: Verify current pickup status
    if pickup.status != "assigned":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only assigned pickups can be marked as collected"
        )

    # Step 5: Update pickup status
    pickup.status = "picked_up"
    pickup.picked_up_at = datetime.now()

    db.commit()
    db.refresh(pickup)

    # Step 6: Find the NGO
    ngo = db.query(NGO).filter(
        NGO.id == pickup.ngo_id
    ).first()

    # Step 7: Notify the NGO
    if ngo:
        await manager.send_personal_message(
            {
                "type": "pickup_picked_up",
                "message": "The volunteer has picked up your food donation.",
                "pickup_id": pickup.id,
                "donation_id": pickup.donation_id,
                "volunteer_id": volunteer.id,
                "ngo_id": ngo.id
            },
            ngo.user_id
        )

    return pickup

@router.patch(
    "/{pickup_id}/delivered",
    response_model=PickupResponse
)
async def confirm_pickup_delivery(
    pickup_id: int,
    db: Session = Depends(get_db),
    current_ngo: NGO = Depends(require_approved_ngo())
):

    # Step 1: Find the pickup
    pickup = db.query(Pickup).filter(
        Pickup.id == pickup_id
    ).first()

    if not pickup:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pickup request not found"
        )

    # Step 2: Verify NGO ownership
    if pickup.ngo_id != current_ngo.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot confirm delivery for another NGO's pickup"
        )

    # Step 3: Verify pickup status
    if pickup.status != "picked_up":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only collected pickups can be marked as delivered"
        )

    # Step 4: Update delivery status
    pickup.status = "delivered"
    pickup.delivered_at = datetime.now()

    # Step 5: Update donation status
    donation = db.query(Donation).filter(
        Donation.id == pickup.donation_id
    ).first()

    if donation:
        donation.status = "delivered"

    # Step 6: Save changes
    db.commit()
    db.refresh(pickup)

    # Step 7: Notify the donor
    if donation:
        await manager.send_personal_message(
            {
                "type": "donation_delivered",
                "message": "Your food donation has been successfully delivered.",
                "pickup_id": pickup.id,
                "donation_id": donation.id,
                "food_name": donation.food_name,
                "ngo_id": current_ngo.id
            },
            donation.donor_id
        )

    return pickup
