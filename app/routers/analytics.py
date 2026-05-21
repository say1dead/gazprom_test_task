from datetime import datetime, timezone
from typing import Optional

from celery.result import AsyncResult
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.analytics import get_device_analytics, get_user_analytics
from app.database import get_db
from app.models import Device, Measurement
from app.schemas import AsyncTaskRead, DeviceAnalytics, MeasurementCreate, MeasurementRead, UserAnalytics
from app.tasks import calculate_device_analytics_task, calculate_user_analytics_task, celery_app

router = APIRouter(tags=["Analytics/Measurement actions"])

@router.post(
    "/devices/{device_id}/measurements",
    response_model=MeasurementRead,
    status_code=status.HTTP_201_CREATED,
)
def collect_measurement(device_id: str, payload: MeasurementCreate, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if device is None:
        device = Device(id=device_id)
        db.add(device)
        db.flush()

    measurement = Measurement(
        device_id=device.id,
        timestamp=datetime.now(timezone.utc),
        x=payload.x,
        y=payload.y,
        z=payload.z,
    )
    db.add(measurement)
    db.commit()
    db.refresh(measurement)
    return measurement

@router.get("/devices/{device_id}/analytics", response_model=DeviceAnalytics)
def read_device_analytics(
    device_id: str,
    period_from: Optional[datetime] = Query(default=None),
    period_to: Optional[datetime] = Query(default=None),
    db: Session = Depends(get_db),
):
    result = get_device_analytics(db, device_id, period_from=period_from, period_to=period_to)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return result

@router.get("/users/{user_id}/analytics", response_model=UserAnalytics)
def read_user_analytics(
    user_id: int,
    period_from: Optional[datetime] = Query(default=None),
    period_to: Optional[datetime] = Query(default=None),
    db: Session = Depends(get_db),
):
    result = get_user_analytics(db, user_id, period_from=period_from, period_to=period_to)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return result

@router.post(
    "/analytics/tasks/devices/{device_id}",
    response_model=AsyncTaskRead,
    status_code=status.HTTP_202_ACCEPTED,
)
def enqueue_device_analytics(
    device_id: str,
    period_from: Optional[datetime] = Query(default=None),
    period_to: Optional[datetime] = Query(default=None),
):
    task = calculate_device_analytics_task.delay(
        device_id,
        period_from.isoformat() if period_from else None,
        period_to.isoformat() if period_to else None,
    )
    return {"task_id": task.id, "status": task.status}

@router.post(
    "/analytics/tasks/users/{user_id}",
    response_model=AsyncTaskRead,
    status_code=status.HTTP_202_ACCEPTED,
)
def enqueue_user_analytics(
    user_id: int,
    period_from: Optional[datetime] = Query(default=None),
    period_to: Optional[datetime] = Query(default=None),
):
    task = calculate_user_analytics_task.delay(
        user_id,
        period_from.isoformat() if period_from else None,
        period_to.isoformat() if period_to else None,
    )
    return {"task_id": task.id, "status": task.status}

@router.get("/analytics/tasks/{task_id}", response_model=AsyncTaskRead)
def get_task(task_id: str):
    task = AsyncResult(task_id, app=celery_app)
    result = task.result if task.successful() else None
    return {"task_id": task.id, "status": task.status, "result": result}
