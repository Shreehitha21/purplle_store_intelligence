# src/events/publisher.py
import redis
import json
from typing import Dict, Any
from src.core.config import settings
from src.core.logger import setup_logger

logger = setup_logger("event_publisher")

class EventPublisher:
    """Publishes high-velocity video events to Redis Streams."""
    def __init__(self):
        try:
            # Connect to Redis using the URL from our strict Pydantic settings
            self.redis_client = redis.from_url(settings.redis_url)
            self.redis_client.ping()
            logger.info("Successfully connected to Redis Event Bus.")
        except Exception as e:
            logger.error(f"CRITICAL: Failed to connect to Redis. Is Docker running? Error: {e}")
            raise

    def publish(self, stream_name: str, event_data: Dict[str, Any]) -> str:
        """
        Pushes a dictionary to a Redis Stream.
        We serialize the dict to JSON to safely handle nested metadata.
        """
        try:
            payload = {"payload": json.dumps(event_data)}
            # XADD is the Redis command to add to a stream. '*' means auto-generate ID.
            message_id = self.redis_client.xadd(stream_name, payload, id="*")
            return message_id
        except Exception as e:
            logger.error(f"Failed to publish event to {stream_name}: {e}")
            return ""