from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import Device, User

METRICS = ("x", "y", "z")

def _empty_metric(count: int = 0) -> Dict[str, Any]:
    return {"min": None, "max": None, "count": count, "sum": 0.0, "median": None}


def _to_float(value):
    return None if value is None else float(value)

def _build_where(
    device_id: Optional[str],
    user_id: Optional[int],
    period_from: Optional[datetime],
    period_to: Optional[datetime],
):
    clauses = []
    params = {}

    if device_id is not None:
        clauses.append("m.device_id = :device_id")
        params["device_id"] = device_id
    if user_id is not None:
        clauses.append("d.user_id = :user_id")
        params["user_id"] = user_id
    if period_from is not None:
        clauses.append("m.timestamp >= :period_from")
        params["period_from"] = period_from
    if period_to is not None:
        clauses.append("m.timestamp <= :period_to")
        params["period_to"] = period_to

    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    return where_sql, params

def _stats_query(where_sql: str):
    return text(
        f"""
        SELECT
            count(*)::int AS count,
            min(m.x) AS x_min,
            max(m.x) AS x_max,
            coalesce(sum(m.x), 0) AS x_sum,
            percentile_cont(0.5) WITHIN GROUP (ORDER BY m.x) AS x_median,
            min(m.y) AS y_min,
            max(m.y) AS y_max,
            coalesce(sum(m.y), 0) AS y_sum,
            percentile_cont(0.5) WITHIN GROUP (ORDER BY m.y) AS y_median,
            min(m.z) AS z_min,
            max(m.z) AS z_max,
            coalesce(sum(m.z), 0) AS z_sum,
            percentile_cont(0.5) WITHIN GROUP (ORDER BY m.z) AS z_median
        FROM measurements m
        LEFT JOIN devices d ON d.id = m.device_id
        {where_sql}
        """
    )

def _row_to_metrics(row) -> Dict[str, Dict[str, Any]]:
    if row is None:
        return {metric: _empty_metric() for metric in METRICS}

    data = row._mapping
    count = int(data["count"] or 0)
    metrics = {}
    for metric in METRICS:
        metrics[metric] = {
            "min": _to_float(data[f"{metric}_min"]),
            "max": _to_float(data[f"{metric}_max"]),
            "count": count,
            "sum": float(data[f"{metric}_sum"] or 0),
            "median": _to_float(data[f"{metric}_median"]),
        }
    return metrics

def calculate_metrics(
    db: Session,
    *,
    device_id: Optional[str] = None,
    user_id: Optional[int] = None,
    period_from: Optional[datetime] = None,
    period_to: Optional[datetime] = None,
) -> Dict[str, Dict[str, Any]]:
    where_sql, params = _build_where(device_id, user_id, period_from, period_to)
    row = db.execute(_stats_query(where_sql), params).first()
    return _row_to_metrics(row)

def get_device_analytics(
    db: Session,
    device_id: str,
    period_from: Optional[datetime] = None,
    period_to: Optional[datetime] = None,
):
    if db.get(Device, device_id) is None:
        return None

    return {
        "device_id": device_id,
        "period_from": period_from,
        "period_to": period_to,
        "metrics": calculate_metrics(
            db,
            device_id=device_id,
            period_from=period_from,
            period_to=period_to,
        ),
    }

def get_user_analytics(
    db: Session,
    user_id: int,
    period_from: Optional[datetime] = None,
    period_to: Optional[datetime] = None,
):
    if db.get(User, user_id) is None:
        return None

    devices = db.query(Device).filter(Device.user_id == user_id).order_by(Device.id).all()
    return {
        "user_id": user_id,
        "period_from": period_from,
        "period_to": period_to,
        "aggregate": calculate_metrics(
            db,
            user_id=user_id,
            period_from=period_from,
            period_to=period_to,
        ),
        "devices": [
            get_device_analytics(db, device.id, period_from=period_from, period_to=period_to)
            for device in devices
        ],
    }
