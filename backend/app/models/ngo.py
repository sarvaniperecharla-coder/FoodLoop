
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
    func,
    Float
)

from app.core.database import Base


class NGO(Base):

    __tablename__ = "ngos"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)

    # Link NGO profile to its login account
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    # Organization information
    organization_name = Column(String(150), nullable=False)

    registration_number = Column(
        String(100),
        unique=True,
        nullable=True
    )

    description = Column(Text, nullable=True)

    # NGO location
    address = Column(Text, nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    pincode = Column(String(10), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Maximum area within which the NGO can collect donations
    service_radius_km = Column(
        Integer,
        default=10,
        nullable=False
    )

    # Admin verification status
    verification_status = Column(
        String(20),
        default="pending",
        nullable=False
    )

    rejection_reason = Column(Text, nullable=True)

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
