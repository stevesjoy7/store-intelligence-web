# Architectural Choices

1. **Storage: SQLite**
   - Chosen for its simplicity. We aren't doing complex sharding and scaling yet. SQLite runs embedded within the API layer and doesn't require an external PostgreSQL cluster for standard validation.
   - We utilize Python's built-in `sqlite3`.

2. **Metrics & Anomalies API**
   - Rather than storing precomputed arrays, metrics compute dynamically via SQL aggregates (e.g. `COUNT(DISTINCT visitor_id)`).

3. **Detection Pipeline: YOLOv8 + ByteTrack**
   - The user possesses an NVIDIA 4060 GPU and i7. YOLOv8 Nano runs extremely fast (150+ FPS contextually) over 5 video clips via sequential batching, allowing us to generate reliable tracking IDs and bounding boxes natively without heavy custom pipelines. BoTSORT/ByteTrack via `ultralytics` wraps the logic perfectly.

4. **Integration Approach**
   - Real-time HTTP generation via POST simulating the pipeline vs batch JSONL files ensures the API stays robust as if working in a real live setting.
