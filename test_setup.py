# test_setup.py
import sys
import os
from dotenv import load_dotenv

# We must load a mock .env for the test script to pass Pydantic's strict validation
# Creating a temporary .env file for the test
with open(".env", "w") as f:
    f.write('DATABASE_URL="postgresql://mock:mock@localhost/mock"\n')
    f.write('REDIS_URL="redis://localhost:6379/0"\n')
    f.write('DEBUG=True\n')

from src.core.config import settings
from src.core.logger import setup_logger

logger = setup_logger("setup_test")

def run_diagnostics():
    logger.info(f"Starting {settings.project_name} v{settings.version}")
    logger.debug("Debug mode is ACTIVE.")
    
    try:
        import cv2
        import ultralytics
        import fastapi
        import pandas
        logger.info("All primary dependencies imported successfully!")
    except ImportError as e:
        logger.error(f"Dependency check failed: {e}")
        sys.exit(1)
        
    logger.info("Phase 1 Setup Complete. Ready for Phase 2.")

if __name__ == "__main__":
    run_diagnostics()
    # Cleanup the test .env
    os.remove(".env")