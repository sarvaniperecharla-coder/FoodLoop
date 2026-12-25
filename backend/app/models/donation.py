
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    func,
    Float
)

from app.core.database import Base


class Donation(Base):

    __tablename__ = "donations"

    # Unique donation ID
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Donor who created this donation
    donor_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    # Food information
    food_name = Column(
        String(100),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    quantity = Column(
        Numeric(10, 2),
        nullable=False
    )

    unit = Column(
        String(20),
        nullable=False
    )

    food_category = Column(
        String(30),
        nullable=False
    )

    # Food expiry information
    expiry_date = Column(
        DateTime,
        nullable=False
    )

    # Food collection location
    pickup_address = Column(
        Text,
        nullable=False
    )

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Donation status
    status = Column(
        String(20),
        default="available",
        nullable=False
    )

    # Timestamps
    created_at = Column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )

    updated_at = Column(
        DateTime,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        nullable=False
    )
