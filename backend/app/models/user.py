
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    func
)

from app.core.database import Base


class User(Base):

    __tablename__ = "users"

    # Unique ID for every user
    id = Column(Integer, primary_key=True, index=True)

    # Basic user information
    full_name = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False, index=True)

    phone = Column(String(15), nullable=True)

    # Store the hashed password, never the original password
    password_hash = Column(String(255), nullable=False)

    # User role: donor, ngo, volunteer, or admin
    role = Column(String(20), nullable=False)

    # Account status
    is_active = Column(Boolean, default=True, nullable=False)

    # Account creation timestamp
    created_at = Column(
        DateTime,
        server_default=func.current_timestamp(),
        nullable=False
    )
