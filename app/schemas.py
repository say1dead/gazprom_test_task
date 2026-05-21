from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class DeviceCreate(BaseModel):
    id: str = Field(min_length=1, max_length=128)


class DeviceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: Optional[int] = None


class MeasurementCreate(BaseModel):
    x: float
    y: float
    z: float


class MeasurementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: str
    timestamp: datetime
    x: float
    y: float
    z: float


class MetricStats(BaseModel):
    min: Optional[float]
    max: Optional[float]
    count: int
    sum: float
    median: Optional[float]


class Metrics(BaseModel):
    x: MetricStats
    y: MetricStats
    z: MetricStats


class DeviceAnalytics(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "device_id": "sensor-1",
                "period_from": None,
                "period_to": None,
                "metrics": {
                    "x": {"min": 0, "max": 10, "count": 3, "sum": 11, "median": 1},
                    "y": {"min": 0, "max": 10, "count": 3, "sum": 11, "median": 1},
                    "z": {"min": 0, "max": 10, "count": 3, "sum": 11, "median": 1},
                },
            }
        }
    )

    device_id: str
    period_from: Optional[datetime] = None
    period_to: Optional[datetime] = None
    metrics: Metrics


class UserAnalytics(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": 1,
                "period_from": None,
                "period_to": None,
                "aggregate": {
                    "x": {"min": 0, "max": 10, "count": 3, "sum": 11, "median": 1},
                    "y": {"min": 0, "max": 10, "count": 3, "sum": 11, "median": 1},
                    "z": {"min": 0, "max": 10, "count": 3, "sum": 11, "median": 1},
                },
                "devices": [],
            }
        }
    )

    user_id: int
    period_from: Optional[datetime] = None
    period_to: Optional[datetime] = None
    aggregate: Metrics
    devices: List[DeviceAnalytics]


class AsyncTaskRead(BaseModel):
    task_id: str
    status: str
    result: Optional[dict] = None
