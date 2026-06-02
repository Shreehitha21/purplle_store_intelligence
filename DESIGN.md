# System Architecture & Design

## Overview
The Purplle Store Intelligence System is built as a fully decoupled, event-driven microservice architecture. It is designed to simulate a real-time production environment where edge AI devices stream physical tracking events into a centralized cloud database, merging them with point-of-sale (POS) systems.

## Data Pipeline Flow

1. **The Edge (Computer Vision AI)**
   * **Component:** YOLOv8 + OpenCV.
   * **Function:** Processes raw `.mp4` CCTV footage. Instead of just detecting people, it utilizes **Virtual Polygon Zones** (configured via NumPy) to map 2D pixel coordinates to real-world store aisles (e.g., Skincare, Makeup, Entrance). 
   * **Output:** Generates discrete state-change events (`ZONE_ENTER`, `QUEUE_EXIT`).

2. **The Speed Layer (Message Broker)**
   * **Component:** Redis.
   * **Function:** Acts as a Pub/Sub queue. In a live multi-camera store, direct database inserts would cause locking. Redis handles the high-throughput, low-latency streaming of AI events.

3. **The Historical Ledger (Database)**
   * **Component:** PostgreSQL + SQLAlchemy.
   * **Function:** Stores strict relational schemas for both `VideoEvent` data (footfall) and `SalesTransaction` data (revenue). It enforces data integrity (e.g., preventing duplicate `person_id` tracks).

4. **The Aggregation Brain (FastAPI)**
   * **Component:** FastAPI + Uvicorn.
   * **Function:** The backend does all the heavy mathematical lifting. It executes optimized SQL `GROUP BY` and `JOIN` operations to calculate live KPIs (like Conversion Rate and Hourly Dwell Time) directly at the database layer.

5. **The Executive UI (Frontend)**
   * **Component:** Streamlit + Plotly.
   * **Function:** A "dumb" frontend that exclusively consumes JSON from the API. It employs defensive programming to gracefully handle database outages without crashing.