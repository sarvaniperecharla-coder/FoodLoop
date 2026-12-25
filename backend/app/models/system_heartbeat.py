from sqlalchemy import Column, Integer, DateTime, func

from app.core.database import Base


class SystemHeartbeat(Base):

    __tablename__ = "system_heartbeats"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    recorded_at = Column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )