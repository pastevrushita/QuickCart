
import json
import logging
import time

from botocore.exceptions import BotoCoreError, ClientError
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.services.sqs_service import sqs, QUEUE_URL
from app.services.worker_heartbeat import update_worker_heartbeat
from app.database.connection import SessionLocal
from app.models.order import Order
from app.models.processed_event import ProcessedEvent


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)

POLL_WAIT_SECONDS = 10
MAX_BACKOFF_SECONDS = 30


def process_order_event(event):
    if not isinstance(event, dict):
        raise ValueError("Event must be a JSON object")

    event_type = event.get("event_type")
    order_id = event.get("order_id")

    if event_type != "ORDER_PLACED":
        raise ValueError("Unsupported event type")

    if not order_id:
        raise ValueError("Missing order_id")

    event_key = f"{event_type}:{order_id}"

    db: Session = SessionLocal()

    try:
        order = (
            db.query(Order)
            .filter(Order.order_id == order_id)
            .with_for_update()
            .first()
        )

        if not order:
            raise ValueError(f"Order not found: {order_id}")

        result = db.execute(
            insert(ProcessedEvent)
            .values(
                event_key=event_key,
                event_type=event_type,
                order_id=order_id
            )
            .on_conflict_do_nothing(
                index_elements=["event_key"]
            )
        )

        if result.rowcount == 0:
            db.rollback()
            logger.info(
                "Duplicate event detected. Skipping order %s.",
                order_id
            )
            return

        if order.status == "PLACED":
            order.status = "PROCESSING"
            logger.info("Order %s: PROCESSING", order_id)

        if order.status == "PROCESSING":
            # Simulated order completion.
            order.status = "COMPLETED"
            logger.info("Order %s: COMPLETED", order_id)

        elif order.status != "COMPLETED":
            raise ValueError(
                f"Unexpected order status: {order.status}"
            )

        db.commit()

        logger.info("Order %s processed successfully.", order_id)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def handle_message(message):
    receipt_handle = message["ReceiptHandle"]
    message_id = message.get("MessageId", "unknown")

    try:
        event = json.loads(message["Body"])
        process_order_event(event)

        sqs.delete_message(
            QueueUrl=QUEUE_URL,
            ReceiptHandle=receipt_handle
        )

        logger.info("Message %s deleted after success.", message_id)

    except (json.JSONDecodeError, ValueError):
        logger.exception(
            "Invalid message %s. Leaving for DLQ retry.",
            message_id
        )

    except Exception:
        logger.exception(
            "Processing failed for message %s.",
            message_id
        )


def start_worker():
    logger.info("QuickCart Order Worker started.")

    update_worker_heartbeat("RUNNING")

    backoff = 1

    while True:
        try:
            # Update heartbeat before each SQS polling cycle.
            update_worker_heartbeat("RUNNING")

            response = sqs.receive_message(
                QueueUrl=QUEUE_URL,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=POLL_WAIT_SECONDS
            )

            backoff = 1

            for message in response.get("Messages", []):
                handle_message(message)

        except (BotoCoreError, ClientError):
            logger.exception("AWS SQS polling error.")

            update_worker_heartbeat("DEGRADED")

            time.sleep(backoff)
            backoff = min(backoff * 2, MAX_BACKOFF_SECONDS)

        except Exception:
            logger.exception("Unexpected worker error.")

            update_worker_heartbeat("DEGRADED")

            time.sleep(backoff)
            backoff = min(backoff * 2, MAX_BACKOFF_SECONDS)


if __name__ == "__main__":
    start_worker()
