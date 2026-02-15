# Weather Intelligence Platform

A production-grade, full-stack weather application built with **FastAPI** + **React** + **Redis**, featuring clean architecture, circuit breaker resilience, weather-themed UI, and structured observability.

## Features

- **Current Weather** — Temperature, humidity, wind, pressure, sunrise/sunset, visibility
- **5-Day Forecast** — Daily summaries with min/max temps, conditions, humidity, wind
- **City Search** — Debounced autocomplete via OpenWeatherMap Geocoding API
- **Unit Toggle** — Celsius / Fahrenheit preference (persisted in localStorage)
- **Recent Searches** — Last 8 searches saved locally for quick re-access
- **Weather Theming** — Background gradients adapt to weather conditions (clear, clouds, rain, snow, thunderstorm, mist)
- **Error Boundary** — Graceful error recovery for rendering failures
- **Circuit Breaker** — Automatic protection against cascading external API failures
- **Redis Caching** — 5-minute TTL on weather data, 1-hour on geocoding
- **Rate Limiting** — 60 requests/minute per client IP

## Architecture

```
Frontend (React + Vite)  →  Backend (FastAPI)  →  OpenWeatherMap API
                                    ↕
                              Redis Cache (TTL)
```

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Redis (optional, gracefully degrades)
- OpenWeatherMap API key ([get one free](https://openweathermap.org/appid))

### Backend
```bash
cd backend
cp .env.example .env          # Add your WEATHER_API_KEY
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev                   # Proxies /api to localhost:8000
```

### Docker Compose (full stack)
```bash
docker-compose up --build
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/v1/weather/current?lat=&lon=` | GET | Current weather for coordinates |
| `/api/v1/weather/forecast?lat=&lon=` | GET | 5-day daily forecast |
| `/api/v1/weather/search?q=` | GET | City search (geocoding) |
| `/api/v1/health` | GET | Health check |
| `/api/v1/ready` | GET | Readiness probe |
| `/docs` | GET | Interactive OpenAPI docs |

## Project Structure

```
weather-app/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI app entrypoint
│       ├── controllers/         # HTTP endpoints (weather, health)
│       ├── services/            # Business logic & orchestration
│       ├── adapters/            # External API integration + circuit breaker
│       ├── models/              # Pydantic schemas (weather, forecast, geocoding)
│       ├── core/                # Config, logging, cache, middleware, exceptions
│       └── tests/               # Pytest test suite (39 tests)
├── frontend/
│   └── src/
│       ├── App.tsx              # Root component with weather theming
│       ├── components/          # UI components (WeatherCard, ForecastDisplay, SearchBar, UnitToggle, RecentSearches, ErrorBoundary)
│       ├── context/             # WeatherContext (state, unit toggle, recent searches)
│       ├── hooks/               # Custom hooks (useLocalStorage, useDebounce)
│       ├── utils/               # Formatters (temp, date, weather themes)
│       ├── services/            # API client (weather, forecast, search)
│       ├── types/               # TypeScript types
│       └── test/                # Vitest test suite (45 tests)
├── .github/workflows/           # CI/CD pipelines
├── docker-compose.yml           # Full-stack orchestration
└── docs/plan/                   # Architecture & design docs
```

## Engineering Highlights

- **Clean Architecture**: Controller → Service → Adapter layers with dependency injection
- **Circuit Breaker**: Auto-opens after 5 failures, 30s cooldown, half-open recovery
- **Retry with Backoff**: 3 attempts with exponential backoff on transient errors
- **Redis Caching**: Weather (5-min TTL), Forecast (5-min), Geocoding (1-hour)
- **Rate Limiting**: 60 req/min per client IP via SlowAPI
- **Security Headers**: HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Request ID tracking
- **Structured Logging**: JSON-formatted request/response logs with request IDs
- **React Context**: Centralized state management with unit toggle + recent searches
- **React.memo + Lazy Loading**: ForecastDisplay code-split; WeatherCard memoized
- **Weather-Themed UI**: Dynamic background gradients based on weather conditions
- **90% Backend Coverage** | **45 Frontend Tests**

## Testing

```bash
# Backend (39 tests, 90% coverage)
cd backend && source .venv/bin/activate
pytest app/tests/ -v --cov=app

# Frontend (45 tests)
cd frontend && npm test
```

## License
MIT