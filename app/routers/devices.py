from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Device, User
from app.schemas import DeviceCreate, DeviceRead

router = APIRouter(tags=["Device actions"])

@router.post("/devices", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    if db.get(Device, payload.id) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Device already exists")

    device = Device(id=payload.id)
    db.add(device)
    db.commit()
    db.refresh(device)
    return device

@router.get("/devices", response_model=List[DeviceRead])
def list_devices(
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    return db.query(Device).order_by(Device.id).offset(offset).limit(limit).all()

@router.get("/devices/{device_id}", response_model=DeviceRead)
def get_device(device_id: str, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device

@router.post("/users/{user_id}/devices", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def create_user_device(user_id: int, payload: DeviceCreate, db: Session = Depends(get_db)):
    if db.get(User, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    device = db.get(Device, payload.id)
    if device is None:
        device = Device(id=payload.id, user_id=user_id)
        db.add(device)
    else:
        device.user_id = user_id

    db.commit()
    db.refresh(device)
    return device
