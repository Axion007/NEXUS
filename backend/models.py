from pydantic import BaseModel


class Location(BaseModel):
    latitude: float
    longitude: float


class WeatherData(BaseModel):
    temperature_c: float
    humidity_percent: float
    precipitation_mm: float
    wind_speed_kmh: float


class WeatherObservation(BaseModel):
    source: str
    location: Location
    observed_at: str
    weather: WeatherData