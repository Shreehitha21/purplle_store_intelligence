# src/analytics/ai_batch_ingestor.py
import os
import pandas as pd
from src.db.database import SessionLocal
from src.db.models import VideoEvent, Camera
from src.core.logger import setup_logger

logger = setup_logger("ai_batch_ingestor")

def inject_ai_events():
    csv_path = "data/master_ai_events.csv"
    if not os.path.exists(csv_path):
        logger.error(f"❌ File not found at {csv_path}. Did you download it from Colab?")
        return
        
    db = SessionLocal()
    logger.info("🧹 Clearing old test events from database to ensure a clean slate...")
    db.query(VideoEvent).delete()
    db.commit()

    logger.info(f"📂 Loading AI events from {csv_path}...")
    df = pd.read_csv(csv_path)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Ensure cameras exist
    system_cameras = [("CAM1", "Skincare"), ("CAM2", "Makeup"), ("CAM3", "Entrance"), ("CAM4", "Storage"), ("CAM5", "Billing")]
    for cam_id, name in system_cameras:
        if not db.query(Camera).filter_by(camera_id=cam_id).first():
            db.add(Camera(camera_id=cam_id, name=name, purpose="Analytics"))
    db.commit()

    logger.info("💾 Injecting AI events into PostgreSQL...")
    events_to_insert = []
    
    for _, row in df.iterrows():
        events_to_insert.append(
            VideoEvent(
                event_type=row['event_type'],
                camera_id=row['camera_id'],
                person_id=str(row['person_id']),
                zone=str(row['zone']),
                timestamp=row['timestamp']
            )
        )
        
    # Bulk insert is much faster
    db.bulk_save_objects(events_to_insert)
    db.commit()
    db.close()
    
    logger.info(f"✅ Successfully injected {len(events_to_insert)} AI events into your database!")

if __name__ == "__main__":
    inject_ai_events()