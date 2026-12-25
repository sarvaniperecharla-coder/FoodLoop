
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal
from app.services.heartbeat import record_heartbeat


logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def heartbeat_job():
    db = SessionLocal()

    try:
        record_heartbeat(db)

    except Exception:
        logger.exception("Heartbeat recording failed.")

    finally:
        db.close()


def start_heartbeat_scheduler():

    if not scheduler.running:

        scheduler.add_job(
            heartbeat_job,
            trigger="interval",
            minutes=5,
            id="foodloop_heartbeat",
            replace_existing=True,
            max_instances=1,
            misfire_grace_time=300
        )

        scheduler.start()
        logger.info("FoodLoop heartbeat scheduler started.")
