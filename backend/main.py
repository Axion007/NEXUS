from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.connectors import REGISTRY
from backend.db.database import initialize_database
from backend.models import WeatherObservation
from backend.services.ingestion import get_observations, ingest_source
from backend.services.weather import get_current_weather

app = FastAPI(
    title="NEXUS API",
    description="Multi-Source Disaster Intelligence Platform",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    initialize_database()


@app.get("/")
def root():
    return {
        "name": "NEXUS",
        "message": "NEXUS API is running",
        "version": "0.2.0",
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


@app.get("/api/earthquakes")
def current_earthquakes():
    try:
        observations = REGISTRY["usgs"].fetch()

        return {
            "source": "usgs",
            "event_type": "earthquake",
            "count": len(observations),
            "observations": [
                {
                    "external_id": observation.external_id,
                    "source": observation.source,
                    "event_type": observation.event_type,
                    "title": observation.title,
                    "latitude": observation.latitude,
                    "longitude": observation.longitude,
                    "observed_at": (
                        observation.observed_at.isoformat()
                        if observation.observed_at
                        else None
                    ),
                    "severity": observation.severity,
                    "severity_label": observation.severity_label,
                    "properties": observation.properties,
                }
                for observation in observations
            ],
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Earthquake source unavailable: {error}",
        )


@app.post("/api/ingest/{source_key}")
def run_ingestion(source_key: str):
    try:
        return ingest_source(source_key)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Ingestion failed: {error}",
        )


@app.get("/api/observations")
def observations(
    event_type: str | None = None,
    source: str | None = None,
    limit: int = 100,
):
    try:
        results = get_observations(
            event_type=event_type,
            source=source,
            limit=limit,
        )

        return {
            "count": len(results),
            "observations": results,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Observation query failed: {error}",
        )
