# Store Intelligence Pipeline

An end-to-end Store Intelligence API leveraging Computer Vision.

## Setup Instructions

1. **Start the API Server (Docker)**
`docker-compose up -d --build`
If not using Docker, simply run:
`uvicorn app.main:app --reload`
This handles ingestion on `http://localhost:8000/events/ingest`.

2. **Run Pipeline**
Ensure CUDA torch is installed if using GPU processing.
`pip install -r requirements.txt`
`python pipeline/detect.py`

This will sequentially connect to `STORE_APEX_001_CAM[1-5].mp4` in `/clips/`, run ByteTrack bounding box aggregation, and POST live events directly to the ingestion API.

3. **Read Analytics**
View docs directly at `http://localhost:8000/docs`
Get Metrics at `http://localhost:8000/stores/STORE_APEX_001/metrics`
