# build_structure.py
import os
import logging
from pathlib import Path

# Setup basic logging for the script
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

def create_project_structure():
    """
    Automatically generates the required micro-monolith folder structure.
    Creates directories and necessary __init__.py files.
    """
    base_dir = Path(__file__).parent.absolute()
    
    # Define the directory tree
    directories = [
        "data",
        "logs",
        "src/api/routers",
        "src/api/schemas",
        "src/analytics",
        "src/cv/models",
        "src/cv/pipeline",
        "src/db/models",
        "src/db/crud",
        "src/events",
        "src/ui/pages",
        "tests/api",
        "tests/cv",
        "tests/db",
        "scripts"
    ]

    logger.info("Initializing project structure...")

    for dir_path in directories:
        full_path = base_dir / dir_path
        
        # Create directory if it doesn't exist
        if not full_path.exists():
            full_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")
        
        # If it's inside 'src' or 'tests', it needs an __init__.py to be a Python package
        if full_path.parts[-1] not in ["data", "logs", "scripts", "models"]:
            # Traverse up to 'src' or 'tests' and ensure __init__.py exists at every level
            current = full_path
            while current != base_dir and current.name not in ["data", "logs", "scripts", "ui"]:
                init_file = current / "__init__.py"
                if not init_file.exists():
                    init_file.touch()
                    logger.debug(f"Created package init: {init_file.relative_to(base_dir)}")
                current = current.parent

    # Create placeholder for YOLO model to prevent errors later
    yolo_placeholder = base_dir / "data" / ".gitkeep"
    if not yolo_placeholder.exists():
        yolo_placeholder.touch()

    logger.info("Project structure generated successfully!")

if __name__ == "__main__":
    create_project_structure()