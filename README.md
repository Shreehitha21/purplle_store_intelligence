# 🟣 Purplle Store Intelligence Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-yellow)](https://github.com/ultralytics/ultralytics)

An enterprise-grade, privacy-compliant, end-to-end retail analytics platform that bridges the gap between physical storefront traffic and Point-of-Sale (POS) data. Powered entirely by free, open-source technologies, the system executes real-time multi-object computer vision tracking on edge-camera arrays, streams decoupled event metrics through a high-performance FastAPI engine, and serves an executive live operational intelligence dashboard.

---

## 🏗️ System Architecture

```text
[ Physical Storefront ]
        │
        ▼
[ Edge Webcams / CCTV ] ──(Real-Time Frames)──> [ YOLOv8 + BoT-SKey Features
1. Edge AI Detection & Tracking Pipeline
Hybrid Tracking System: Uses state-of-the-art YOLOv8 coupled with an upgraded BoT-SORT tracking algorithm to execute spatial and visual Re-Identification (ReID).

Motion Blur Calibration: Calibrated with fine-tuned confidence thresholds (conf=0.3, iou=0.5) to prevent tracking dropouts and ID switches caused by rapid lateral movements close to low-cost edge webcams.

2. Real-Time Intelligence APIs
Decoupled Architecture: Asynchronous microservices powered by FastAPI compute complex retail metrics on the fly.

Advanced Aggregations: Computes time-normalized conversion rates, traffic-to-revenue peak hour velocities, and area-specific unique customer dwell impacts.

3. Interactive Store Policy Engine
Dynamic Guardrails: Allows operators to adjust target conversion rates and maximum queue occupancy limits on the fly using dashboard controls.

Automated Alert Matrix: Generates real-time, context-aware operational recommendations (e.g., dispatching backup checkout cashiers or deploying floor staff to high-traffic store segments).

4. Enterprise Production Readiness & Edge-Case Resilience
Fault-Tolerant Deduplication: Built on relational database integrity constraints that utilize COUNT(DISTINCT) windowing loops to flatten camera anomalies at the software layer.

Process Polling Supervisor: Implements active background subprocess lifecycle tracking using state memory. If an edge camera is disconnected or closed manually, the UI self-heals and updates system status cleanly.

DPDP Act Compliance Mode: Features a toggleable privacy-first framework that discards biometric vector scales and anonymizes bounding-box telemetry to adhere strictly to Indian data protection regulations.

🛠️ Tech Stack
Computer Vision: Ultralytics YOLOv8, BoT-SORT, OpenCV

Backend Infrastructure: FastAPI, Uvicorn, SQLAlchemy

Database Engine: PostgreSQL (with strict relational constraints)

Frontend Layer: Streamlit (with continuous state polling)

Data Engineering Suite: Pandas, Plotly Express


Repository Structure

purplle_store_intelligence/
├── src/
│   ├── api/                 # FastAPI routes and endpoints
│   ├── db/                  # SQLAlchemy models and database connection
│   └── main.py              # FastAPI application entry point
├── dashboard.py             # Streamlit executive frontend
├── run_live_ai.py           # YOLOv8 Edge Node processing script
├── requirements.txt         # Project dependencies
├── CHOICES.md               # Architectural Decision Records (ADR)
├── DESIGN.md                # System design and data schemas
└── README.md                # Project documentation


Quick Start & Production Launch Sequence
To launch the microservice array locally without any hidden console inputs, execute the following launch sequence across separate terminals:

Prerequisites
Ensure your local Python virtual environment is activated and all dependencies are up to date:

pip install --upgrade ultralytics fastapi uvicorn sqlalchemy psycopg2 streamlit pandas plotly requests


Execution Steps
Launch the Relational Database Engine: Ensure your PostgreSQL server instance is running locally and your master cameras seed table contains the required primary key entries (e.g., CAM1).

Boot the Backend Microservice (Terminal 1):

python -m src.main


Launch the Executive Dashboard (Terminal 2):


streamlit run dashboard.py

