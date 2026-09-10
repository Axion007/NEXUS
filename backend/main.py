from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.models import WeatherObservation
from backend.services.weather import get_current_weather

app = FastAPI(
    title="NEXUS API",
    description="Multi-Source Disaster Intelligence Platform",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "name": "NEXUS",
        "message": "NEXUS API is running",
        "version": "0.1.0",
        "status": "online",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "nexus-backend",
    }


@app.get("/api/weather", response_model=WeatherObservation)
def current_weather(latitude: float, longitude: float):
    try:
        return get_current_weather(latitude, longitude)
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Weather source unavailable: {error}",
        )