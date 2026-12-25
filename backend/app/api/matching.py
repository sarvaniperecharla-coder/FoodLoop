
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.donation import Donation
from app.services.matching import find_matching_ngos


router = APIRouter(
    prefix="/matching",
    tags=["Smart Food Matching"]
)


@router.get("/donations/{donation_id}/ngos")
def get_matching_ngos(
    donation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Step 1: Allow only donors
    if current_user.role != "donor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only donors can access matching results"
        )

    # Step 2: Find the requested donation
    donation = db.query(Donation).filter(
        Donation.id == donation_id
    ).first()

    if not donation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Donation not found"
        )

    # Step 3: Verify donation ownership
    if donation.donor_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot view matches for another donor's donation"
        )

    # Step 4: Check whether coordinates exist
    if donation.latitude is None or donation.longitude is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Donation location coordinates are missing"
        )

    # Step 5: Find matching NGOs
    matches = find_matching_ngos(
        donation_id=donation_id,
        db=db
    )

    # Step 6: Return matching NGO details
    return {
        "donation_id": donation_id,
        "total_matches": len(matches),
        "matches": [
            {
                "ngo_id": match["ngo"].id,
                "organization_name": match["ngo"].organization_name,
                "city": match["ngo"].city,
                "distance_km": match["distance_km"],
                "service_radius_km": match["ngo"].service_radius_km
            }
            for match in matches
        ]
    }
