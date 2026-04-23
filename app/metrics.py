from fastapi import APIRouter
from app.database import get_db

router = APIRouter(prefix="/stores", tags=["metrics"])

@router.get("/{store_id}/metrics")
def get_metrics(store_id: str):
    conn = get_db()
    cursor = conn.cursor()
    
    # Unique visitors
    cursor.execute('SELECT COUNT(DISTINCT visitor_id) as count FROM events WHERE store_id = ?', (store_id,))
    unique_visitors = cursor.fetchone()['count'] or 0
    
    # Average dwell time per zone
    cursor.execute('''
        SELECT zone_id, AVG(dwell_ms) as avg_dwell 
        FROM events 
        WHERE store_id = ? AND zone_id IS NOT NULL 
        GROUP BY zone_id
    ''', (store_id,))
    avg_dwell_per_zone = {row['zone_id']: row['avg_dwell'] / 1000 for row in cursor.fetchall()}
    
    # Conversion rate based on mock POS transactions
    cursor.execute('SELECT COUNT(*) as count FROM transactions')
    tx_count = cursor.fetchone()['count'] or 0
    conversion_rate = (tx_count / unique_visitors) if unique_visitors > 0 else 0.0
    
    # Queue depth (e.g. distinct visitors who appeared in BILLING recently)
    # Using simple COUNT of visitors in BILLING for dashboard dynamic effect
    cursor.execute("SELECT COUNT(DISTINCT visitor_id) as queue_count FROM events WHERE zone_id = 'BILLING'")
    queue_depth = cursor.fetchone()['queue_count'] or 0
    
    conn.close()
    
    return {
        "store_id": store_id,
        "unique_visitors": unique_visitors,
        "conversion_rate": conversion_rate,
        "avg_dwell_per_zone_seconds": avg_dwell_per_zone,
        "queue_depth": queue_depth,
        "abandonment_rate": 0.1
    }

