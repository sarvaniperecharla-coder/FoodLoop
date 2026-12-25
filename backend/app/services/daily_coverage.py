from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from app.models.system_heartbeat import SystemHeartbeat


EXPECTED_HEARTBEATS_PER_DAY = 288
MINIMUM_HEARTBEATS = 260
MAXIMUM_HEARTBEAT_GAP_MINUTES = 10


def verify_daily_operations(
    db: Session,
    monitoring_date: date
):

    if monitoring_date >= date.today():
        return {
            "operational": False,
            "message": "Only completed days can be verified."
        }

    start_datetime = datetime.combine(
        monitoring_date,
        time.min
    )

    end_datetime = start_datetime + timedelta(days=1)

    heartbeat_records = (
        db.query(SystemHeartbeat.recorded_at)
        .filter(
            SystemHeartbeat.recorded_at >= start_datetime,
            SystemHeartbeat.recorded_at < end_datetime
        )
        .order_by(SystemHeartbeat.recorded_at.asc())
        .all()
    )

    heartbeat_times = [
        record.recorded_at
        for record in heartbeat_records
    ]

    heartbeat_count = len(heartbeat_times)

    maximum_gap = timedelta(0)

    for index in range(1, heartbeat_count):

        gap = (
            heartbeat_times[index]
            - heartbeat_times[index - 1]
        )

        maximum_gap = max(maximum_gap, gap)

    count_satisfied = (
        heartbeat_count >= MINIMUM_HEARTBEATS
    )

    gap_satisfied = (
        heartbeat_count > 0
        and maximum_gap <= timedelta(
            minutes=MAXIMUM_HEARTBEAT_GAP_MINUTES
        )
    )

    operational = count_satisfied and gap_satisfied

    return {
        "date": monitoring_date.isoformat(),
        "heartbeat_count": heartbeat_count,
        "expected_heartbeats": EXPECTED_HEARTBEATS_PER_DAY,
        "minimum_required": MINIMUM_HEARTBEATS,
        "maximum_gap_minutes": round(
            maximum_gap.total_seconds() / 60,
            2
        ),
        "operational": operational,
        "message": (
            "Operational monitoring checks satisfied."
            if operational
            else "Operational monitoring checks failed."
        )
    }