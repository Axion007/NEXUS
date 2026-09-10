import { useEffect, useState } from "react";
import "./App.css";

const LATITUDE = 26.8467;
const LONGITUDE = 80.9462;

function App() {
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchWeather() {
      try {
        const response = await fetch(
          `http://127.0.0.1:8000/api/weather?latitude=${LATITUDE}&longitude=${LONGITUDE}`
        );

        if (!response.ok) {
          throw new Error("Backend unavailable");
        }

        const data = await response.json();
        setWeather(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchWeather();
  }, []);

  return (
    <div className="app">
      <header className="header">
        <h1>NEXUS</h1>
        <p>Open Multi-Source Disaster Intelligence Platform</p>
      </header>

      <main className="dashboard">
        <section className="weather-card">
          <h2>Live Weather Feed</h2>

          {loading && <p>Loading weather...</p>}

          {error && <p className="error">{error}</p>}

          {weather && (
            <div className="weather-grid">
              <div>
                <span>Temperature</span>
                <strong>{weather.weather.temperature_c}&deg;C</strong>
              </div>

              <div>
                <span>Humidity</span>
                <strong>{weather.weather.humidity_percent}%</strong>
              </div>

              <div>
                <span>Wind</span>
                <strong>{weather.weather.wind_speed_kmh} km/h</strong>
              </div>

              <div>
                <span>Rainfall</span>
                <strong>{weather.weather.precipitation_mm} mm</strong>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;