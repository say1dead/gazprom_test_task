from fastapi import FastAPI

from app.database import init_db
from app.routers import analytics, devices, service, users

app = FastAPI(
    title="Device statistics service API",
    description="REST API for collecting and analyzing device measurements.",
    version="1.0.0",
)

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(service.router)
app.include_router(users.router)
app.include_router(devices.router)
app.include_router(analytics.router)
