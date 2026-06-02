# run_live_ai.py
import cv2

from ultralytics import YOLO
from datetime import datetime
import time
from src.db.database import SessionLocal
from src.db.models import VideoEvent

# 1. Load the Open-Source YOLO model
print("🧠 Loading YOLOv8 AI Model...")
model = YOLO('yolov8n.pt') 

# 2. Connect to Database
db = SessionLocal()

# 3. Open Webcam (0 is usually the default laptop camera)
print("📷 Starting Live Webcam Feed...")
cap = cv2.VideoCapture(0)

tracked_people = set()

try:
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break
            
        # Run YOLO inference on the live frame
       
        
       
        # class 0 is 'person'
        results = model.track(frame, persist=True, classes=[0], tracker="botsort.yaml", conf=0.3, iou=0.5, verbose=False)
        if results[0].boxes.id is not None:
            # Get the IDs of people currently in the camera frame
            current_ids = results[0].boxes.id.int().cpu().tolist()
            
            for person_id in current_ids:
                # If the AI sees a NEW person it hasn't tracked yet
                if person_id not in tracked_people:
                    tracked_people.add(person_id)
                    
                    # Push the actual physical event to the Database
                    event = VideoEvent(
                        camera_id="CAM1",
                        person_id=person_id + 5000, # Offset ID to not clash with hackathon data
                        event_type="ZONE_ENTER",
                        zone="Live_Demo_Zone",
                        timestamp=datetime.now()
                    )
                    db.add(event)
                    db.commit()
                    
                    print(f"✅ REAL PIPELINE ALERT: AI detected Person #{person_id}. Event pushed to Database!")
        
        # Show the live AI feed on your screen
        annotated_frame = results[0].plot()
        cv2.imshow("Live AI Pipeline Demo", annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

except KeyboardInterrupt:
    pass
finally:
    print("\n🛑 Shutting down live pipeline.")
    cap.release()
    cv2.destroyAllWindows()
    db.close()