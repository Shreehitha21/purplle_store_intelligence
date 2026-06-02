# src/cv/pipeline.py
import os
# --- NEW: Bypass PyTorch 2.6 Security for Trusted YOLO Models ---
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
# --------------------------------------------------
import cv2
from ultralytics import YOLO
from src.events.publisher import EventPublisher
from src.core.logger import setup_logger
from src.core.config import settings

logger = setup_logger("cv_pipeline")

class VideoPipeline:
    """Ingests video, runs YOLOv8 + ByteTrack, and publishes events."""
    
    def __init__(self, camera_id: str, video_source: str):
        self.camera_id = camera_id
        self.video_source = video_source
        self.publisher = EventPublisher()
        
        logger.info(f"Loading YOLO model from {settings.yolo_model_path}...")
        # Ultralytics will automatically download yolov8n.pt if it's missing
        self.model = YOLO(settings.yolo_model_path)
        
    def process_stream(self, max_frames: int = None):
        logger.info(f"Starting pipeline for Camera: {self.camera_id} on source: {self.video_source}")
        
        cap = cv2.VideoCapture(self.video_source)
        if not cap.isOpened():
            logger.error(f"Failed to open video source: {self.video_source}")
            return
            
        frame_count = 0
        
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                logger.info("End of video stream reached.")
                break
                
            # Run YOLOv8 Tracking with ByteTrack.
            # classes=[0] ensures we ONLY track people, ignoring chairs, bags, etc.
            results = self.model.track(
                frame, 
                persist=True, 
                tracker="bytetrack.yaml", 
                classes=[0], 
                conf=settings.confidence_threshold,
                verbose=False # Turn off YOLO's spammy console logs
            )
            
            # Ensure we detected people and the tracker assigned IDs
            if results[0].boxes is not None and results[0].boxes.id is not None:
                boxes = results[0].boxes.xyxy.cpu().numpy()
                track_ids = results[0].boxes.id.int().cpu().tolist()
                
                for box, track_id in zip(boxes, track_ids):
                    # For Phase 4, we generate raw tracking events. 
                    # In Phase 5, we will upgrade this to Entry/Exit zone logic.
                    event_data = {
                        "event_type": "RAW_TRACK",
                        "camera_id": self.camera_id,
                        "person_id": f"person_{track_id}",
                        "bbox": [float(x) for x in box]
                    }
                    
                    # Publish instantly to Redis memory
                    self.publisher.publish("cv_events", event_data)
            
            frame_count += 1
            if max_frames and frame_count >= max_frames:
                logger.info(f"Reached debug max_frames limit ({max_frames}). Stopping.")
                break
                
        cap.release()
        logger.info(f"Camera {self.camera_id} shut down. Processed {frame_count} frames.")