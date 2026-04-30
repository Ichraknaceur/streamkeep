"""Simulates real-time user activity events and publishes them to Kafka."""
import json
import random
import time
import uuid
from datetime import datetime

from kafka import KafkaProducer

from utils import generate_event

KAFKA_BOOTSTRAP_SERVERS = __import__("os").getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC = __import__("os").getenv("KAFKA_TOPIC_USER_EVENTS", "user-events")
EVENTS_PER_SECOND = 10

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    key_serializer=lambda k: k.encode("utf-8"),
)


def stream():
    print(f"Streaming to topic '{KAFKA_TOPIC}' at {EVENTS_PER_SECOND} events/s...")
    while True:
        event = generate_event()
        producer.send(KAFKA_TOPIC, key=event["subscriber_id"], value=event)
        time.sleep(1 / EVENTS_PER_SECOND)


if __name__ == "__main__":
    stream()
