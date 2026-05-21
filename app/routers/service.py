from fastapi import APIRouter

router = APIRouter(tags=["Service"])

@router.get("/")
def root():
    return {
        "service": "Device statistics service API",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
    }

@router.get("/health")
def health():
    return {"status": "ok"}
