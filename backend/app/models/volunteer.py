
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    ForeignKey,
    DateTime,
    func
)

from app.core.database import Base


class Volunteer(Base):

    __tablename__ = "volunteers"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    address = Column(Text, nullable=False)

    city = Column(String(100), nullable=False)

    latitude = Column(Float, nullable=True)

    longitude = Column(Float, nullable=True)

    is_available = Column(Boolean, default=True, nullable=False)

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
