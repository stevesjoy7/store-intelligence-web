# Design Document

## Schema Design
The `Event` model captures all physical events inside the store.
We chose to store fields such as `event_id`, `camera_id`, `zone_id`, and `is_staff`.
- The IDs are UUIDs.
- `visitor_id` is linked to tracks outputted by the ByteTrack CV model.
- SQLite acts as the underlying state to quickly calculate metrics via SQL queries rather than heavy python dict iterations.

## AI Usage
AI assisted in scaffolding the initial FastAPI logic, structuring endpoints (`ingestion.py`, `metrics.py`), building `SQL` tables with `sqlite3`, and integrating YOLOv8 + ByteTrack using Ultralytics.
The decision to utilize a unified tracker directly via `model.track()` rather than splitting into `YOLO` and `DeepSORT` separately saved development time while preserving precision tracking needed across frames.
