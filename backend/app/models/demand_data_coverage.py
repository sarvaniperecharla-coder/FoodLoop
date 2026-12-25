from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    UniqueConstraint,
    func
)

from app.core.database import Base


class DemandDataCoverage(Base):

    __tablename__ = "demand_data_coverage"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    city = Column(
        String(100),
        nullable=False
    )

    food_category = Column(
        String(30),
        nullable=False
    )

    coverage_date = Column(
        Date,
        nullable=False
    )

    verification_source = Column(
        String(100),
        nullable=False
    )

    verified_at = Column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        UniqueConstraint(
            "city",
            "food_category",
            "coverage_date",
            name="uq_demand_coverage"
        ),
    )