# src/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.router import router as analytics_router
from src.core.logger import setup_logger

logger = setup_logger("api_main")

# This variable MUST be named exactly 'app' and be completely left-aligned
app = FastAPI(
    title="Purplle Store Intelligence API",
    description="Enterprise-grade Video AI & Retail Sales Data Analytics Layer",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register endpoints
app.include_router(analytics_router)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "system": "Purplle Store Intelligence Core Engine",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Initializing Uvicorn Backend Server...")
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)