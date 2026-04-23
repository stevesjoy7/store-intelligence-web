from fastapi import APIRouter
from app.models import Event
from app.database import insert_events

router = APIRouter(prefix="/events", tags=["events"])

@router.post("/ingest")
def ingest(events: list[Event]):
    event_dicts = [e.model_dump() for e in events]
    stored_count = insert_events(event_dicts)
    return {"status": "ok", "stored_count": stored_count}
