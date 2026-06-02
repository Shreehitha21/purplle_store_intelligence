# Engineering Choices & Trade-offs

During the development of this system, several deliberate engineering decisions were made to prioritize production readiness, data accuracy, and system stability over theoretical AI complexity.

### 1. Mathematical Time-Normalization over "Fake Multipliers"
**The Problem:** The provided datasets had a severe time mismatch. The AI CCTV video was ~1 minute long, while the POS CSV dataset covered a full 8-hour shift. Dividing 24 sales by 6 visitors results in a physically impossible 400% conversion rate.
**The Choice:** Instead of faking the dashboard metrics with a hidden multiplier for presentation purposes, I engineered a **Time-Normalization Algorithm** directly into the FastAPI backend. 
* It calculates physical footfall velocity (visitors per hour).
* It calculates transaction velocity (sales per hour).
* It derives the true, scientifically accurate Store Conversion Rate from those synchronized velocities. 
**Trade-off:** The raw UI numbers appear low, but the mathematics remain strictly honest and production-ready for real continuous video streams.

### 2. Handling Re-entry, Staff, and Double-Counting
**The Problem:** In retail, staff walk the floor continuously, and customers frequently re-enter (e.g., stepping out for a call). A naive event-counting system will count these as distinct visits, destroying the accuracy of the Store Conversion Rate funnel.
**The Choice:** I implemented a two-layer deduplication strategy:
1. **AI Layer:** Utilized YOLOv8's built-in tracking (ByteTrack) to maintain persistent `person_id` assignments across frames based on spatial trajectory.
2. **Database Layer:** Built the FastAPI aggregation endpoints using strict SQL `COUNT(DISTINCT person_id)` queries. 
**Trade-off:** Even if the AI tracker generates 100 separate `ZONE_ENTER` events for a single staff member pacing the aisle, the database mathematically flattens them into a single unique session. This guarantees the funnel is session-based and immune to double-counting.

### 3. Cloud Batch Processing vs. Local Real-Time Streaming
**The Problem:** Running 5 concurrent YOLOv8 models locally on a standard CPU bottlenecked the real-time Redis streaming architecture, processing at less than 5 FPS.
**The Choice:** I pivoted to a Lambda Architecture approach for the hackathon. I offloaded the computer vision processing to a cloud GPU (Google Colab). Instead of streaming live to Redis, the GPU batch-processed the videos into a master event CSV, which was then injected into PostgreSQL.
**Trade-off:** We bypassed the live Redis stream for the demo, but gained the ability to process thousands of frames rapidly. The backend (FastAPI) and frontend (Streamlit) were designed to be agnostic, meaning they function perfectly on this batch data and are ready to plug back into a live Redis stream for production deployment.

### 4. Virtual Polygons vs. Deep Learning Zone Classifiers
**The Problem:** Determining if a customer is in the "Skincare" aisle versus the "Makeup" aisle.
**The Choice:** I chose to project **Virtual Polygons** (using `cv2.pointPolygonTest`) onto a standard YOLOv8 tracking output rather than training a custom spatial classification model. 
**Trade-off:** Virtual Polygons require zero extra GPU compute, execute in microseconds, and allow Store Managers to easily redraw zones if the physical store layout changes.

### 5. Decoupled Aggregation (Backend vs. Frontend)
**The Problem:** Calculating metrics like "Peak Hourly Dwell Time" and routing data to the frontend UI safely.
**The Choice:** I chose to push all mathematical aggregations down to the PostgreSQL layer via FastAPI (`func.count`, `extract('hour')`), rather than sending raw rows to Streamlit and calculating it in Pandas.
**Trade-off:** Writing strict SQL expressions is harder to debug during development, but it guarantees the UI will not run out of RAM or crash when scaling from 10,000 events to 10,000,000 events. 

### 6. Crash-Proof Defensive Frontend
**The Problem:** SQL databases occasionally fail or return empty sets during deployment or edge cases (like a store having 0 visitors at opening time).
**The Choice:** Implemented explicit type-checking and list-validation in the Streamlit UI before passing data to Pandas/Plotly. 
**Trade-off:** If the backend fails, the UI gracefully renders a targeted error box (or defaults to 0) instead of crashing the entire user session with a Python Traceback.