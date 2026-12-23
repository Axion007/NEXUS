# NEXUS

An open, multi-source disaster intelligence platform. NEXUS collects live hazard data from public sources, converts it into one common format, stores it, and serves it through a single API.

> **Status:** in progress. The backend handles earthquakes, wildfires, natural events and weather. The frontend currently shows the live weather feed only.

## Data sources

| Source | Data | Key |
| --- | --- | --- |
| USGS | Earthquakes | `usgs` |
| NASA EONET | Open natural events | `nasa_eonet` |
| NASA FIRMS | Active fire detections | `nasa_firms` |
| Open-Meteo | Current weather | separate endpoint |

## How it works

1. Each connector fetches data from one source and converts it into a shared observation format with location, time and severity.
2. The ingestion service saves observations to SQLite.
3. The API returns stored observations, filtered by source or event type.

## Tech stack

- **Backend:** Python, FastAPI, Pydantic, httpx, SQLite
- **Frontend:** React, Vite

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Health check |
| GET | `/api/weather?latitude=&longitude=` | Current weather for a location |
| GET | `/api/earthquakes` | Live earthquakes from USGS |
| POST | `/api/ingest/{source_key}` | Fetch and store data from one source |
| GET | `/api/observations` | Stored observations, with optional `event_type`, `source` and `limit` |

## Run locally

Use Python 3.13. The pinned `pydantic` version has no prebuilt package for Python 3.15, so the install can stall there.

Backend, from the project root:

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The NASA FIRMS connector needs a free map key. Set it as the `NASA_FIRMS_MAP_KEY` environment variable before starting the backend. The other sources work without a key.
