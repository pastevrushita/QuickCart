import logging
from datetime import datetime, timezone

from app.database.connection import SessionLocal
from app.models.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


def update_worker_heartbeat(status="RUNNING"):
    db = SessionLocal()

    try:
        worker = db.get(WorkerStatus, "quickcart-worker")

        if worker:
            worker.status = status
            worker.last_heartbeat = datetime.now(timezone.utc)
        else:
            worker = WorkerStatus(
                worker_name="quickcart-worker",
                status=status,
                last_heartbeat=datetime.now(timezone.utc)
            )
            db.add(worker)

        db.commit()

    except Exception:
        db.rollback()
        logger.exception("Could not update worker heartbeat.")

    finally:
        db.close()
