# test_pipeline.py
import os
# --- NEW: Bypass PyTorch 2.6 Security for Trusted YOLO Models ---
os.environ["TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD"] = "1"
import os
import urllib.request
from src.cv.pipeline import VideoPipeline
from src.core.logger import setup_logger

logger = setup_logger("test_runner")

def download_test_video():
    video_path = "data/test_video.mp4"
    if not os.path.exists(video_path):
        logger.info("Downloading a tiny sample video for testing...")
        # Standard open-source person-walking clip
        url = "https://github.com/intel-iot-devkit/sample-videos/raw/master/people-detection.mp4"
        urllib.request.urlretrieve(url, video_path)
        logger.info(f"Downloaded test video to {video_path}")
    return video_path

if __name__ == "__main__":
    # 1. Download test video
    video_path = download_test_video()
    
    # 2. Initialize Pipeline as CAM3 (Store Entrance)
    pipeline = VideoPipeline(camera_id="CAM3", video_source=video_path)
    
    # 3. Process exactly 30 frames to prove it works without running forever
    logger.info("Running AI Pipeline for 300 frames...")
    pipeline.process_stream(max_frames=300)
    
    logger.info("Phase 4 Test Complete! Check logs above to verify it connected to Redis.")