from random import random
from uuid import uuid4

from locust import HttpUser, between, task

class DeviceStatsUser(HttpUser):
    wait_time = between(0.05, 0.2)

    def on_start(self):
        self.device_id = f"device-{uuid4()}"
        self.client.post("/devices", json={"id": self.device_id}, name="/devices")

    @task(8)
    def send_measurement(self):
        self.client.post(
            f"/devices/{self.device_id}/measurements",
            json={"x": random() * 100, "y": random() * 100, "z": random() * 100},
            name="/devices/{device_id}/measurements",
        )

    @task(2)
    def read_analytics(self):
        self.client.get(
            f"/devices/{self.device_id}/analytics",
            name="/devices/{device_id}/analytics",
        )
