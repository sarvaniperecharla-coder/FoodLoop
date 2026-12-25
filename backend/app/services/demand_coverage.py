from datetime import date

from sqlalchemy.orm import Session

from app.models.demand_data_coverage import DemandDataCoverage


def record_demand_coverage(
    db: Session,
    city: str,
    food_category: str,
    coverage_date: date,
    verification_source: str
):
    if coverage_date >= date.today():
        raise ValueError(
            "Only completed days can be recorded."
        )

    if not verification_source or not verification_source.strip():
        raise ValueError(
            "A verification source is required."
        )

    existing_record = (
        db.query(DemandDataCoverage)
        .filter(
            DemandDataCoverage.city == city,
            DemandDataCoverage.food_category == food_category,
            DemandDataCoverage.coverage_date == coverage_date
        )
        .first()
    )

    if existing_record:
        return existing_record

    coverage_record = DemandDataCoverage(
        city=city,
        food_category=food_category,
        coverage_date=coverage_date,
        verification_source=verification_source.strip()
    )

    db.add(coverage_record)
    db.commit()
    db.refresh(coverage_record)

    return coverage_record