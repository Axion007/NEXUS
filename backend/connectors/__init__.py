from backend.connectors.earthquake import USGSEarthquakeConnector

REGISTRY = {
    "usgs": USGSEarthquakeConnector(),
}
