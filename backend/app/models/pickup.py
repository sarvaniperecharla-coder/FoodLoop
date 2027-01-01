
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime,
    func
)

from app.core.database import Base
from sqlalchemy.orm import relationship


class Pickup(Base):

    __tablename__ = "pickups"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    donation_id = Column(
        Integer,
        ForeignKey("donations.id"),
        unique=True,
        nullable=False
    )

    ngo_id = Column(
        Integer,
        ForeignKey("ngos.id"),
        nullable=False
    )

    volunteer_id = Column(
        Integer,
        ForeignKey("volunteers.id"),
        nullable=True
    )

    status = Column(
        String(20),
        default="requested",
        nullable=False
    )

    notes = Column(
        Text,
        nullable=True
    )

    requested_at = Column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )

    assigned_at = Column(
        DateTime,
        nullable=True
    )

    picked_up_at = Column(
        DateTime,
        nullable=True
    )

    delivered_at = Column(
        DateTime,
        nullable=True
    )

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
    donation = relationship("Donation")
    ngo = relationship("NGO")
