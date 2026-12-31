
import json
import logging

from app.services.order_worker import process_order_event

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    records = event.get("Records", [])
    batch_item_failures = []

    for record in records:
        message_id = record.get("messageId", "unknown")

        try:
            body = json.loads(record["body"])
            process_order_event(body)

            logger.info(
                "Successfully processed SQS message %s",
                message_id
            )

        except Exception:
            logger.exception(
                "Failed to process SQS message %s",
                message_id
            )

            batch_item_failures.append({
                "itemIdentifier": message_id
            })

    return {
        "batchItemFailures": batch_item_failures
    }
