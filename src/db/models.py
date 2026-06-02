# src/db/models.py
from datetime import datetime, date, time
from typing import Any, Dict, Optional
from sqlalchemy import String, Integer, Float, DateTime, Date, Time, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from src.db.database import Base

# --- Enums ---
class EventType(str, enum.Enum):
    ENTRY = "ENTRY"
    EXIT = "EXIT"
    ZONE_ENTER = "ZONE_ENTER"
    ZONE_EXIT = "ZONE_EXIT"
    CHECKOUT_VISIT = "CHECKOUT_VISIT"
    QUEUE_ENTER = "QUEUE_ENTER"
    QUEUE_EXIT = "QUEUE_EXIT"
    PURCHASE = "PURCHASE"
    STORAGE_ACTIVITY = "STORAGE_ACTIVITY"
    ANOMALY = "ANOMALY"

# --- Models ---
class Camera(Base):
    __tablename__ = "cameras"
    
    camera_id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False) # e.g., CAM3
    purpose: Mapped[str] = mapped_column(String, nullable=False) # e.g., Store Entrance
    
    events = relationship("VideoEvent", back_populates="camera")

class VideoEvent(Base):
    """Stores all tracked actions from the CCTV footage."""
    __tablename__ = "video_events"

    event_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_type: Mapped[EventType] = mapped_column(SQLEnum(EventType), index=True, nullable=False)
    camera_id: Mapped[str] = mapped_column(ForeignKey("cameras.camera_id"), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    person_id: Mapped[str] = mapped_column(String, index=True, nullable=False) # From ByteTrack
    zone: Mapped[Optional[str]] = mapped_column(String, index=True) # Skincare, Makeup, etc.
    
    # JSONB allows us to store arbitrary data like bounding boxes, specific anomaly types, etc.
    metadata_col: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)

    camera = relationship("Camera", back_populates="events")

class SalesTransaction(Base):
    """Stores the exact schema of the provided CSV."""
    __tablename__ = "sales_transactions"

    # Using an auto-incrementing ID as primary key because an order_id might have multiple SKUs
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    order_id: Mapped[str] = mapped_column(String, index=True)
    coupon_code: Mapped[Optional[str]] = mapped_column(String)
    offer_name: Mapped[Optional[str]] = mapped_column(String)
    discount_code: Mapped[Optional[str]] = mapped_column(String)
    invoice_number: Mapped[str] = mapped_column(String, index=True)
    invoice_type: Mapped[Optional[str]] = mapped_column(String)
    order_date: Mapped[date] = mapped_column(Date, index=True)
    order_time: Mapped[time] = mapped_column(Time)
    return_id: Mapped[Optional[str]] = mapped_column(String)
    store_id: Mapped[str] = mapped_column(String, index=True)
    store_name: Mapped[str] = mapped_column(String)
    city: Mapped[str] = mapped_column(String)
    customer_name: Mapped[Optional[str]] = mapped_column(String)
    sku: Mapped[str] = mapped_column(String, index=True)
    product_id: Mapped[str] = mapped_column(String)
    brand_name: Mapped[str] = mapped_column(String, index=True)
    dep_name: Mapped[Optional[str]] = mapped_column(String)
    sub_category: Mapped[Optional[str]] = mapped_column(String)
    brand_type: Mapped[Optional[str]] = mapped_column(String)
    tax: Mapped[Optional[float]] = mapped_column(Float)
    hsn_code: Mapped[Optional[str]] = mapped_column(String)
    salesperson_id: Mapped[Optional[str]] = mapped_column(String, index=True)
    employee_code: Mapped[Optional[str]] = mapped_column(String)
    salesperson_name: Mapped[Optional[str]] = mapped_column(String)
    qty: Mapped[int] = mapped_column(Integer, default=1)
    gmv: Mapped[Optional[float]] = mapped_column(Float)
    nmv: Mapped[Optional[float]] = mapped_column(Float)
    coupon_amount: Mapped[Optional[float]] = mapped_column(Float)
    item_promotion: Mapped[Optional[float]] = mapped_column(Float)
    amt_without_gwp: Mapped[Optional[float]] = mapped_column(Float)
    total_amount: Mapped[float] = mapped_column(Float)
    pb_eb_sale: Mapped[Optional[str]] = mapped_column(String)
    week_assigned: Mapped[Optional[str]] = mapped_column(String)
    tax_m: Mapped[Optional[float]] = mapped_column(Float)
    taxable_amt: Mapped[Optional[float]] = mapped_column(Float)
    tax_amt: Mapped[Optional[float]] = mapped_column(Float)