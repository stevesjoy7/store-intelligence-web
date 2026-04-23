import sqlite3
import pandas as pd
from typing import List, Dict, Any
import os

DB_FILE = "events.sqlite"

def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY,
            store_id TEXT,
            camera_id TEXT,
            visitor_id TEXT,
            event_type TEXT,
            timestamp DATETIME,
            zone_id TEXT,
            dwell_ms INTEGER,
            is_staff BOOLEAN,
            confidence REAL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            timestamp DATETIME,
            amount REAL
        )
    ''')
    conn.commit()

    # Seed mock pos_transactions if the csv exists
    csv_path = "pos_transactions.csv"
    if os.path.exists(csv_path):
        cursor.execute('SELECT COUNT(*) as count FROM transactions')
        count = cursor.fetchone()['count']
        if count == 0:
            df = pd.read_csv(csv_path)
            df.to_sql('transactions', conn, if_exists='append', index=False)
    
    conn.close()

def insert_events(events_list: List[Dict[str, Any]]):
    if not events_list:
        return 0
    conn = get_db()
    cursor = conn.cursor()
    count = 0
    for e in events_list:
        try:
            cursor.execute('''
                INSERT INTO events (
                    event_id, store_id, camera_id, visitor_id, event_type, 
                    timestamp, zone_id, dwell_ms, is_staff, confidence
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                e['event_id'], e['store_id'], e['camera_id'], e['visitor_id'],
                e['event_type'], e['timestamp'], e.get('zone_id'), e.get('dwell_ms', 0),
                e.get('is_staff', False), e.get('confidence', 0.0)
            ))
            count += 1
        except sqlite3.IntegrityError:
            # Handle duplicate event_id idempotency
            continue
    conn.commit()
    conn.close()
    return count
