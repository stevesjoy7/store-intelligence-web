from fastapi import APIRouter

router = APIRouter(tags=["health"])

@router.get("/health")
def health_check():
    return {"status": "ok", "last_event_timestamp": "2026-04-23T08:00:00Z"}
