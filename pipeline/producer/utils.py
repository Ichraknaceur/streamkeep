import random
import uuid
from datetime import datetime

PLAN_TYPES = ["free", "basic", "premium"]
EVENT_TYPES = ["watch", "pause", "resume", "search", "login", "logout", "skip"]
GENRES = ["drama", "comedy", "action", "documentary", "sci-fi", "thriller", "animation"]


def generate_event() -> dict:
    return {
        "event_id": str(uuid.uuid4()),
        "subscriber_id": f"sub_{random.randint(1000, 9999)}",
        "event_type": random.choice(EVENT_TYPES),
        "plan_type": random.choice(PLAN_TYPES),
        "genre": random.choice(GENRES),
        "watch_duration_minutes": round(random.uniform(0, 180), 1),
        "device": random.choice(["mobile", "tv", "desktop", "tablet"]),
        "timestamp": datetime.utcnow().isoformat(),
    }
