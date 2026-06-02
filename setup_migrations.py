# setup_migrations.py
import os
import subprocess
from pathlib import Path
from src.core.logger import setup_logger

logger = setup_logger("setup_migrations")

def init_alembic():
    logger.info("Initializing Alembic for automated migrations...")
    
    # 1. Run standard alembic init if it doesn't exist
    if not os.path.exists("alembic"):
        subprocess.run(["alembic", "init", "alembic"], check=True)
        logger.info("Created alembic directory structure.")

    # 2. Modify alembic/env.py to load our models and dynamic DB URL
    env_py_path = Path("alembic/env.py")
    with open(env_py_path, "r") as f:
        env_content = f.read()

    if "from src.db.models import Base" not in env_content:
        logger.info("Configuring env.py for SQLAlchemy models...")
        
        # Inject our imports at the top
        custom_imports = """
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.config import settings
from src.db.models import Base
"""
        env_content = custom_imports + env_content
        
        # Replace the target_metadata assignment
        env_content = env_content.replace(
            "target_metadata = None", 
            "target_metadata = Base.metadata"
        )
        
        # Override the sqlalchemy.url dynamically using our settings
        setup_logic = """
config.set_main_option("sqlalchemy.url", settings.database_url)
"""
        env_content = env_content.replace(
            "if context.is_offline_mode():", 
            setup_logic + "if context.is_offline_mode():"
        )
        
        with open(env_py_path, "w") as f:
            f.write(env_content)
        
    logger.info("Generating initial migration script...")
    try:
        subprocess.run(["alembic", "revision", "--autogenerate", "-m", "Initial Schema"], check=True)
        logger.info("Applying migration to PostgreSQL...")
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        logger.info("Database Schema generated and applied successfully!")
    except subprocess.CalledProcessError as e:
        logger.error(f"Migration failed. Ensure PostgreSQL is running and credentials in .env are correct. Details: {e}")

if __name__ == "__main__":
    init_alembic()