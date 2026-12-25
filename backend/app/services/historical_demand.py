
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.pickup import Pickup
from app.models.donation import Donation
from app.models.ngo import NGO
from app.models.demand_data_coverage import DemandDataCoverage


def get_historical_demand(
    db: Session,
    city: str,
    food_category: str,
    target_date: date
):
    # Require 30 completed historical days.
    required_start_date = target_date - timedelta(days=30)

    # Retrieve verified coverage dates.
    coverage_records = (
        db.query(DemandDataCoverage.coverage_date)
        .filter(
            DemandDataCoverage.city == city,
            DemandDataCoverage.food_category == food_category,
            DemandDataCoverage.coverage_date >= required_start_date,
            DemandDataCoverage.coverage_date < target_date
        )
        .all()
    )

    verified_dates = {
        record.coverage_date
        for record in coverage_records
    }

    required_dates = {
        target_date - timedelta(days=days)
        for days in range(1, 31)
    }

    missing_dates = required_dates - verified_dates

    if missing_dates:
        raise ValueError(
            "Insufficient verified historical data. "
            f"{len(missing_dates)} of 30 required days "
            "are missing verified coverage."
        )

    # Retrieve actual pickup requests.
    results = (
        db.query(Pickup.requested_at)
        .join(
            Donation,
            Pickup.donation_id == Donation.id
        )
        .join(
            NGO,
            Pickup.ngo_id == NGO.id
        )
        .filter(
            NGO.city == city,
            Donation.food_category == food_category,
            Pickup.requested_at >= required_start_date,
            Pickup.requested_at < target_date
        )
        .all()
    )

    # Count requests per calendar day.
    daily_counts = {}

    for result in results:
        request_date = result.requested_at.date()

        daily_counts[request_date] = (
            daily_counts.get(request_date, 0) + 1
        )

    # Calculate features using the previous seven days.
    historical_dates = [
        target_date - timedelta(days=days)
        for days in range(7, 0, -1)
    ]

    historical_requests = [
        daily_counts.get(day, 0)
        for day in historical_dates
    ]

    previous_day_requests = historical_requests[-1]

    previous_7day_avg = sum(historical_requests) / 7

    return {
        "previous_day_requests": previous_day_requests,
        "previous_7day_avg": round(previous_7day_avg, 2)
    }