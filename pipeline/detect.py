import uuid
import time
import requests
import os
import sys
from datetime import datetime, timezone

API_URL = "http://localhost:8000/events/ingest"

CAM_ZONES = {
    "CAM1": "FLOOR_SKINCARE",
    "CAM2": "FLOOR_MAKEUP",
    "CAM3": "ENTRY",
    "CAM4": "STOCKROOM",
    "CAM5": "BILLING"
}

def generate_event(cam_id: str, track_id: int, event_type: str, is_staff: bool, confidence: float):
    return {
        "event_id": str(uuid.uuid4()),
        "store_id": "STORE_APEX_001",
        "camera_id": cam_id,
        "visitor_id": f"visitor_{track_id}",
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "zone_id": CAM_ZONES[cam_id],
        "dwell_ms": 0,
        "is_staff": is_staff,
        "confidence": confidence,
        "metadata": {}
    }

def process_video(cam_id: str, video_path: str, model):
    print(f"Processing {video_path} for {cam_id}...")
    if not os.path.exists(video_path):
        print(f"Video {video_path} not found.")
        return

    # Using ByteTrack embedded in Ultralytics YOLOv8
    results = model.track(source=video_path, tracker="bytetrack.yaml", stream=True, classes=[0], verbose=False)
    
    known_tracks = set()
    events_batch = []
    
    for frame_idx, r in enumerate(results):
        if r.boxes is not None and r.boxes.id is not None:
            boxes = r.boxes.xyxy.cpu().numpy()
            track_ids = r.boxes.id.cpu().numpy().astype(int)
            confidences = r.boxes.conf.cpu().numpy()
            
            for box, track_id, conf in zip(boxes, track_ids, confidences):
                is_staff = (cam_id == "CAM4") # Simplistic heuristics: CAM4 is stockroom
                
                # Check for entry event
                if track_id not in known_tracks:
                    known_tracks.add(track_id)
                    event_type = "ENTRY" if cam_id == "CAM3" else "ZONE_ENTER"
                    e = generate_event(cam_id, track_id, event_type, is_staff, float(conf))
                    events_batch.append(e)
                
                # Every 30 frames (about 1-2 sec depending on fps) send a dwell event
                elif frame_idx % 30 == 0:
                    e = generate_event(cam_id, track_id, "ZONE_DWELL", is_staff, float(conf))
                    # approx dwell
                    e["dwell_ms"] = 1000 
                    events_batch.append(e)
        
        # Batch upload to avoid spamming the API
        if len(events_batch) >= 20:
            try:
                requests.post(API_URL, json=events_batch)
            except requests.exceptions.ConnectionError:
                print("Warning: API is down. Events not ingested.")
            events_batch.clear()
            
    # flush remaining
    if events_batch:
        try:
            requests.post(API_URL, json=events_batch)
        except requests.exceptions.ConnectionError:
            pass

def run_pipeline():
    import cv2
    from ultralytics import YOLO
    print("Loading YOLOv8 model on GPU if available...")
    model = YOLO("yolov8n.pt") 
    
    clips_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "clips")
    for cam_id in CAM_ZONES.keys():
        video_filename = f"STORE_APEX_001_{cam_id}.mp4"
        video_path = os.path.join(clips_dir, video_filename)
        process_video(cam_id, video_path, model)
        
    print("Pipeline finished.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "dummy":
        # Keep dummy option for rapid testing without GPU
        print("Emitting dummy data...")
        events = [generate_event("CAM1", 999, "ZONE_ENTER", False, 0.99)]
        try:
            print(requests.post(API_URL, json=events).json())
        except Exception as e:
            print(e)
    else:
        run_pipeline()
