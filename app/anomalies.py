from fastapi import APIRouter

router = APIRouter(prefix="/stores", tags=["anomalies"])

@router.get("/{store_id}/anomalies")
def get_anomalies(store_id: str):
    return [
        {"type": "QUEUE_SPIKE", "severity": "WARN", "suggested_action": "Add staff to billing"},
        {"type": "CONVERSION_DROP", "severity": "CRITICAL", "suggested_action": "Investigate floor layout"}
    ]
