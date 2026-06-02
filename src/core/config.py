# src/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    """
    Application settings managed by Pydantic.
    Ensures type safety and fails fast if required environment variables are missing.
    """
    project_name: str = Field(default="Purplle Store Intelligence")
    version: str = Field(default="1.0.0")
    debug: bool = Field(default=False)
    
    # Infrastructure
    database_url: str = Field(..., description="PostgreSQL Connection String")
    redis_url: str = Field(..., description="Redis Connection String")
    
    # Computer Vision Settings
    yolo_model_path: str = Field(default="yolov8n.pt")
    confidence_threshold: float = Field(default=0.5)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore" # Ignore extra variables in the environment
    )

# Instantiate the settings object to be imported across the app
try:
    settings = Settings()
except Exception as e:
    import sys
    print(f"CRITICAL ERROR: Failed to load configuration. {e}")
    sys.exit(1)