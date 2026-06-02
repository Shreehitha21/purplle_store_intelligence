# run_cameras.py
import os
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"

import time
from src.cv.pipeline import VideoPipeline
from src.core.logger import setup_logger

logger = setup_logger("sequential_runner")

CAMERA_SOURCES = {
    "CAM3": "data/cam3.mp4", # Main Entrance (Best for Entry/Exit)
    "CAM5": "data/cam5.mp4", # Billing (Best for Queue)
    # We will just run these two for now to save time! 
    # You can uncomment the others later if you want a massive dataset.
    # "CAM1": "data/cam1.mp4", 
    # "CAM2": "data/cam2.mp4", 
    # "CAM4": "data/cam4.mp4", 
}

def run_single_camera(cam_id: str, video_path: str):
    if not os.path.exists(video_path):
        logger.error(f"Missing file {video_path}!")
        return
        
    logger.info(f"🚀 Launching Pipeline for {cam_id}")
    pipeline = VideoPipeline(camera_id=cam_id, video_source=video_path)
    pipeline.process_stream()

if __name__ == "__main__":
    logger.info("Starting Purplle Store Intelligence - Sequential Engine")
    
    # Process one camera completely, then move to the next.
    for cam_id, video_file in CAMERA_SOURCES.items():
        if os.path.exists(video_file):
            logger.info(f"--- STARTING {cam_id} ---")
            run_single_camera(cam_id, video_file)
            
            logger.info(f"--- FINISHED {cam_id} ---")
            logger.info("Taking a 5-second break to let the CPU cool down...")
            time.sleep(5)
        else:
            logger.warning(f"Skipping {cam_id}: File not found.")
            
    logger.info("All selected cameras processed successfully! Your database is now populated.")