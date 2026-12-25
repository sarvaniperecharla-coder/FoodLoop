from sqlalchemy.orm import Session

from app.models.donation import Donation
from app.models.ngo import NGO
from app.utils.location import calculate_distance
from datetime import datetime


def find_matching_ngos(
    donation_id: int,
    db: Session
):
    # Step 1: Retrieve the donation
    donation = db.query(Donation).filter(
        Donation.id == donation_id
    ).first()

    if not donation:
        return None

    # Check whether donation is available
    if donation.status != "available":
     return []

# Check whether donation has expired
    if donation.expiry_date <= datetime.now():
     return []

    # Step 2: Check whether donation has coordinates
    if donation.latitude is None or donation.longitude is None:
        return []

    # Step 3: Retrieve approved NGOs
    approved_ngos = db.query(NGO).filter(
        NGO.verification_status == "approved"
    ).all()


    # Step 4: Store suitable NGO matches
    matching_ngos = []

    # Step 5: Calculate distance for each approved NGO
    for ngo in approved_ngos:

        # Skip NGOs without geographical coordinates
        if ngo.latitude is None or ngo.longitude is None:
            continue

        distance = calculate_distance(
            donation.latitude,
            donation.longitude,
            ngo.latitude,
            ngo.longitude
        )

        # Step 6: Check the NGO's service radius
        if distance <= ngo.service_radius_km:

            matching_ngos.append({
                "ngo": ngo,
                "distance_km": distance
            })

    # Step 7: Sort NGOs by nearest distance
    matching_ngos.sort(
        key=lambda match: match["distance_km"]
    )

    return matching_ngos
