from fastapi import APIRouter
from app.database import get_db

router = APIRouter(prefix="/stores", tags=["funnel"])

@router.get("/{store_id}/funnel")
def get_funnel(store_id: str):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(DISTINCT visitor_id) as c FROM events WHERE zone_id = 'ENTRY'")
    entry = cursor.fetchone()['c'] or 0

    cursor.execute("SELECT COUNT(DISTINCT visitor_id) as c FROM events WHERE zone_id IN ('FLOOR_SKINCARE', 'FLOOR_MAKEUP')")
    zone_visit = cursor.fetchone()['c'] or 0

    cursor.execute("SELECT COUNT(DISTINCT visitor_id) as c FROM events WHERE zone_id = 'BILLING'")
    billing = cursor.fetchone()['c'] or 0

    cursor.execute("SELECT COUNT(*) as c FROM transactions")
    purchases = cursor.fetchone()['c'] or 0

    conn.close()

    # Ensure funnel display logically cascades even if data is partial
    entry = max(entry, zone_visit, billing, purchases, 1)
    
    return {
        "store_id": store_id,
        "funnel": {
            "entry": entry,
            "zone_visit": zone_visit,
            "billing_queue": billing,
            "purchase": purchases,
            "drop_off": {
                "entry_to_zone": max(0, entry - zone_visit),
                "zone_to_queue": max(0, zone_visit - billing),
                "queue_to_purchase": max(0, billing - purchases)
            }
        }
    }

