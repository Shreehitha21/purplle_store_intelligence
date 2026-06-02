# src/core/logger.py
import logging
import sys
from src.core.config import settings

def setup_logger(name: str) -> logging.Logger:
    """
    Centralized logging configuration.
    Provides standard formatting and respects the DEBUG environment variable.
    """
    logger = logging.getLogger(name)
    
    # Prevent duplicate logs if logger is already configured
    if logger.hasHandlers():
        return logger

    # Determine log level based on environment config
    level = logging.DEBUG if settings.debug else logging.INFO
    logger.setLevel(level)

    # Create console handler with stdout (better for Docker/cloud than stderr)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    # Define standard production-grade formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger