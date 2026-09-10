from backend.connectors.eonet import NASAEONETConnector
from backend.connectors.earthquake import USGSEarthquakeConnector
from backend.connectors.firms import NASAFIRMSConnector

REGISTRY = {
    "usgs": USGSEarthquakeConnector(),
    "nasa_eonet": NASAEONETConnector(),
    "nasa_firms": NASAFIRMSConnector(),
}
