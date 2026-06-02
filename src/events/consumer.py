# src/events/consumer.py
import os
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"

import redis
import json
import cv2
from sqlalchemy.orm import Session
from src.core.config import settings
from src.core.logger import setup_logger
from src.db.database import SessionLocal
from src.db.models import VideoEvent, EventType, Camera
from src.analytics.zones import STORE_ZONES

logger = setup_logger("production_analytics_worker")

class EventConsumer:
    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url)
        self.stream_name = "cv_events"
        self.group_name = "analytics_group"
        self.consumer_name = "worker_1"
        
        self.person_history = {} 
        self.person_zones = {}   

        try:
            self.redis_client.xgroup_create(self.stream_name, self.group_name, id="0", mkstream=True)
        except redis.exceptions.ResponseError:
            pass

    def process_events(self):
        logger.info(f"Production Worker started. Listening on: {self.stream_name}...")
        db: Session = SessionLocal()
        
        # Ensure ALL cameras exist in the database before processing starts
        system_cameras = [
            ("CAM1", "Skincare Zone"),
            ("CAM2", "Makeup Zone"),
            ("CAM3", "Main Entrance"),
            ("CAM4", "Storage Room"),
            ("CAM5", "Billing Counter")
        ]
        for cam_id, name in system_cameras:
            if not db.query(Camera).filter_by(camera_id=cam_id).first():
                db.add(Camera(camera_id=cam_id, name=name, purpose="Analytics"))
        db.commit()

        try:
            while True:
                messages = self.redis_client.xreadgroup(
                    self.group_name, self.consumer_name, {self.stream_name: ">"}, count=50, block=1000
                )
                
                if not messages:
                    continue
                    
                for stream, payload_list in messages:
                    for msg_id, payload in payload_list:
                        data = json.loads(payload[b"payload"].decode("utf-8"))
                        
                        person_id = data["person_id"]
                        bbox = data["bbox"]
                        camera_id = data["camera_id"]
                        
                        foot_x = (bbox[0] + bbox[2]) / 2
                        foot_y = bbox[3]
                        
                        camera_zones = STORE_ZONES.get(camera_id, {})
                        current_zone = None
                        
                        for zone_name, polygon in camera_zones.items():
                            is_inside = cv2.pointPolygonTest(polygon, (foot_x, foot_y), measureDist=False)
                            if is_inside >= 0:
                                current_zone = zone_name
                                break 
                                
                        previous_zone = self.person_zones.get(person_id)
                        
                        if current_zone != previous_zone:
                            if previous_zone:
                                e_type = EventType.QUEUE_EXIT if "Queue" in previous_zone else EventType.ZONE_EXIT
                                logger.info(f"[{camera_id}] 📤 {person_id} EXITED {previous_zone}")
                                db.add(VideoEvent(event_type=e_type, camera_id=camera_id, person_id=person_id, zone=previous_zone))
                                
                            if current_zone:
                                e_type = EventType.QUEUE_ENTER if "Queue" in current_zone else EventType.ZONE_ENTER
                                logger.info(f"[{camera_id}] 📥 {person_id} ENTERED {current_zone}")
                                db.add(VideoEvent(event_type=e_type, camera_id=camera_id, person_id=person_id, zone=current_zone))
                                
                            self.person_zones[person_id] = current_zone
                            db.commit()

                            if current_zone == "Billing_Queue" or previous_zone == "Billing_Queue":
                                queue_length = sum(1 for z in self.person_zones.values() if z == "Billing_Queue")
                                logger.warning(f"🛒 LIVE QUEUE UPDATE: {queue_length} people in line.")

                        # Entry/Exit Logic exclusively for CAM3
                        if camera_id == "CAM3":
                            threshold_y = 300
                            if person_id in self.person_history:
                                prev_y = self.person_history[person_id]
                                if prev_y <= threshold_y and foot_y > threshold_y:
                                    logger.info(f"[{camera_id}] 🔥 ENTRY RECORDED: {person_id}")
                                    db.add(VideoEvent(event_type=EventType.ENTRY, camera_id=camera_id, person_id=person_id, zone="Entrance"))
                                    db.commit()
                                elif prev_y >= threshold_y and foot_y < threshold_y:
                                    logger.info(f"[{camera_id}] 🚪 EXIT RECORDED: {person_id}")
                                    db.add(VideoEvent(event_type=EventType.EXIT, camera_id=camera_id, person_id=person_id, zone="Entrance"))
                                    db.commit()
                                    
                        # Storage Room Activity Logic exclusively for CAM4
                        if camera_id == "CAM4":
                            # Any track in CAM4 generates a storage activity event
                            # In a real scenario, we might throttle this to 1 event per 10 seconds per person
                            db.add(VideoEvent(event_type=EventType.STORAGE_ACTIVITY, camera_id=camera_id, person_id=person_id, zone="Storage"))
                            db.commit()

                        self.person_history[person_id] = foot_y
                        self.redis_client.xack(self.stream_name, self.group_name, msg_id)
                        
        except KeyboardInterrupt:
            logger.info("Stopping consumer worker gracefully...")
        finally:
            db.close()

if __name__ == "__main__":
    consumer = EventConsumer()
    consumer.process_events()