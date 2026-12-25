
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.models.donation import Donation
from app.models.user import User
from app.models.pickup import Pickup
from sqlalchemy import func



router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.get("/donations")
def get_donation_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    current_time = datetime.now()

    total_donations = db.query(Donation).count()

    available_donations = db.query(Donation).filter(
        Donation.status == "available",
        Donation.expiry_date > current_time
    ).count()

    claimed_donations = db.query(Donation).filter(
        Donation.status == "claimed"
    ).count()

    delivered_donations = db.query(Donation).filter(
        Donation.status == "delivered"
    ).count()

    expired_donations = db.query(Donation).filter(
        Donation.status == "available",
        Donation.expiry_date <= current_time
    ).count()

    return {
        "total_donations": total_donations,
        "available_donations": available_donations,
        "claimed_donations": claimed_donations,
        "delivered_donations": delivered_donations,
        "expired_donations": expired_donations
    }


@router.get("/pickups")
def get_pickup_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    total_pickups = db.query(Pickup).count()

    requested_pickups = db.query(Pickup).filter(
        Pickup.status == "requested"
    ).count()

    assigned_pickups = db.query(Pickup).filter(
        Pickup.status == "assigned"
    ).count()

    picked_up_pickups = db.query(Pickup).filter(
        Pickup.status == "picked_up"
    ).count()

    delivered_pickups = db.query(Pickup).filter(
        Pickup.status == "delivered"
    ).count()

    return {
        "total_pickups": total_pickups,
        "requested_pickups": requested_pickups,
        "assigned_pickups": assigned_pickups,
        "picked_up_pickups": picked_up_pickups,
        "delivered_pickups": delivered_pickups
    }


@router.get("/users")
def get_user_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    total_users = db.query(User).count()

    donor_count = db.query(User).filter(
        User.role == "donor"
    ).count()

    ngo_count = db.query(User).filter(
        User.role == "ngo"
    ).count()

    volunteer_count = db.query(User).filter(
        User.role == "volunteer"
    ).count()

    admin_count = db.query(User).filter(
        User.role == "admin"
    ).count()

    return {
        "total_users": total_users,
        "donors": donor_count,
        "ngos": ngo_count,
        "volunteers": volunteer_count,
        "admins": admin_count
    }


@router.get("/food-categories")
def get_food_category_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    category_counts = db.query(
        Donation.food_category,
        func.count(Donation.id).label("total_donations")
    ).group_by(
        Donation.food_category
    ).all()

    return {
        "food_categories": [
            {
                "category": category,
                "total_donations": count
            }
            for category, count in category_counts
        ]
    }


@router.get("/monthly-donations")
def get_monthly_donation_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    monthly_data = db.query(
        func.date_format(
            Donation.created_at, "%Y-%m"
        ).label("month"),
        func.count(Donation.id).label("total_donations")
    ).group_by(
        func.date_format(Donation.created_at, "%Y-%m")
    ).order_by(
        func.date_format(Donation.created_at, "%Y-%m")
    ).all()

    return {
        "monthly_donations": [
            {
                "month": month,
                "total_donations": count
            }
            for month, count in monthly_data
        ]
    }


@router.get("/monthly-pickups")
def get_monthly_pickup_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):

    monthly_data = db.query(
        func.date_format(
            Pickup.requested_at, "%Y-%m"
        ).label("month"),
        func.count(Pickup.id).label("total_pickups")
    ).group_by(
        func.date_format(Pickup.requested_at, "%Y-%m")
    ).order_by(
        func.date_format(Pickup.requested_at, "%Y-%m")
    ).all()

    return {
        "monthly_pickups": [
            {
                "month": month,
                "total_pickups": count
            }
            for month, count in monthly_data
        ]
    }
