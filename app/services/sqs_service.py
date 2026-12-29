import boto3
import json
import os
from dotenv import load_dotenv

load_dotenv()

sqs = boto3.client(
    "sqs",
    region_name=os.getenv("AWS_REGION", "ap-south-1")
)

QUEUE_URL = os.getenv("SQS_QUEUE_URL")

def send_order_event(order_data):
    if not QUEUE_URL:
        raise ValueError("SQS_QUEUE_URL is missing in .env")

    response = sqs.send_message(
        QueueUrl=QUEUE_URL,
        MessageBody=json.dumps(order_data)
    )

    return response["MessageId"]