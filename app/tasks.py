from datetime import datetime

from celery import Celery

from app.analytics import get_device_analytics, get_user_analytics
from app.config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND
from app.database import SessionLocal

celery_app = Celery(
    "device_stats",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
)

def _parse_datetime(value):
    if value is None or isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value)

def _json_ready(value):
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _json_ready(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_json_ready(item) for item in value]
    return value

@celery_app.task(name="analytics.device")
def calculate_device_analytics_task(device_id, period_from=None, period_to=None):
    db = SessionLocal()
    try:
        return _json_ready(
            get_device_analytics(
                db,
                device_id,
                period_from=_parse_datetime(period_from),
                period_to=_parse_datetime(period_to),
            )
        )
    finally:
        db.close()

@celery_app.task(name="analytics.user")
def calculate_user_analytics_task(user_id, period_from=None, period_to=None):
    db = SessionLocal()
    try:
        return _json_ready(
            get_user_analytics(
                db,
                user_id,
                period_from=_parse_datetime(period_from),
                period_to=_parse_datetime(period_to),
            )
        )
    finally:
        db.close()
