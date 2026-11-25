"""
backend/app/main.py

Main FastAPI Application Entrypoint.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.api.endpoints.traffic import router as traffic_router
from backend.app.database.session import Base, engine

# Create DB tables
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"[Main] Notice initializing database: {e}")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(traffic_router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {
        "message": "AI Traffic Congestion Prediction & Adaptive Signal Optimization API is operational",
        "docs": "/docs",
        "version": settings.VERSION,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
