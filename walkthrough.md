# Store Intelligence API Walkthrough

The Store Intelligence tracking pipeline has been fully architected, implemented, and connected.

## Overview

Here is a summary of the accomplishments:
- **Project Scaffolded**: Set up a modular `app/` FastApi backend for `metrics`, `ingestion`, `health`, etc.
- **Computer Vision Trackers**: Integrated **YOLOv8** with robust logic and native embeddings for high speed tracking. Processing is sequential over the `.mp4` instances in `/clips/` with automated metric logging.
- **Event Data Platform**: An embedded SQLite schema securely captures every tracking ping and automatically rejects deduplicated `event_id` keys from API calls.
- **Deployment**: Both a `Dockerfile` and `docker-compose.yml` natively support building the API component container.

## What Was Covered

1. **Detection Hookups (`pipeline/detect.py`)**: Uses the CUDA-compatible `Ultralytics` library to run ByteTrack, reading frame-by-frame IDs. As objects persist or appear across frames, custom logic triggers `ENTRY`, `ZONE_ENTER`, and `ZONE_DWELL` hooks based on time thresholds and stores mapping logic.
2. **Backend API**: The REST server uses Python 3.11 asynchronous lifecycle endpoints properly mapping incoming JSON to the database cache arrays.
3. **Storage Handling (`app/database.py`)**: Embedded SQLite seamlessly bootstraps `events.sqlite` using raw execute commands with `pydantic`-to-relational normalization, drastically speeding up queries compared to Python dictionaries.
4. **Docs & Tests**: Setup local unit tests mocking `TestClient` ingestion inputs and outlined key technical AI usage tradeoffs in the new `docs` directory.

## Testing Out Locally

You can initiate the processes locally with your GPU by first entering `c:\STEVE\APPS_WEB_DEV\store-intelligence-webapp`.

> [!TIP]
> Ensure you create a virtual environment first, followed by:
> `pip install -r requirements.txt`

1. Start up the backend:
`uvicorn app.main:app --reload`

2. Open another terminal and execute the pipeline across your camera feeds:
`python pipeline/detect.py`

3. Open your browser to `http://localhost:8000/docs` to see live interactions!
