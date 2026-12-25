from sqlalchemy.orm import Session

from app.models.system_heartbeat import SystemHeartbeat


def record_heartbeat(db: Session):
    heartbeat = SystemHeartbeat()

    db.add(heartbeat)
    db.commit()
    db.refresh(heartbeat)

    return heartbeat