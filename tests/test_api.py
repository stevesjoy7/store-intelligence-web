from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()

def test_ingest_duplicate():
    event = {
        "event_id": "test-id-split",
        "store_id": "ST1",
        "camera_id": "CAM1",
        "visitor_id": "v1",
        "event_type": "ENTRY",
        "timestamp": "2026-04-23T08:00:00Z",
        "confidence": 0.99
    }
    # Initial insert
    resp = client.post("/events/ingest", json=[event])
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    
    # Check idempotency/duplicate
    resp2 = client.post("/events/ingest", json=[event])
    assert resp2.status_code == 200
