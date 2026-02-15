# Weather Intelligence Platform

A production-grade, full-stack weather application built with **FastAPI** + **React** + **Redis**, featuring clean architecture, circuit breaker resilience, and structured observability.

## Architecture

```
Frontend (React + Vite)  →  Backend (FastAPI)  →  OpenWeatherMap API
                                    ↕
                              Redis Cache (5-min TTL)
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

## API

| Endpoint | Method | Description |
|---|---|---|
| `/api/v1/weather/current?lat=&lon=` | GET | Current weather for coordinates |
| `/api/v1/health` | GET | Health check |
| `/docs` | GET | Interactive OpenAPI docs |

## Project Structure

```
weather-app/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI app entrypoint
│       ├── controllers/         # HTTP endpoints
│       ├── services/            # Business logic
│       ├── adapters/            # External API integration
│       ├── models/              # Pydantic schemas
│       ├── core/                # Config, logging, cache, middleware
│       └── tests/               # Pytest test suite
├── frontend/
│   └── src/
│       ├── App.tsx              # Root component
│       ├── components/          # UI components
│       ├── hooks/               # Custom React hooks
│       ├── services/            # API client
│       ├── types/               # TypeScript types
│       └── test/                # Vitest test suite
├── .github/workflows/           # CI/CD pipelines
├── docker-compose.yml           # Full-stack orchestration
└── docs/plan/                   # Architecture & design docs
```

## Engineering Highlights

- **Clean Architecture**: Controller → Service → Adapter layers
- **Circuit Breaker**: Auto-opens after 5 failures, 30s cooldown
- **Retry with Backoff**: 3 attempts with exponential backoff on transient errors
- **Redis Caching**: 5-minute TTL, coordinates rounded to 2 decimals
- **Rate Limiting**: 60 req/min per client IP
- **Security Headers**: HSTS, CSP, X-Frame-Options, etc.
- **Structured Logging**: JSON-formatted request/response logs
- **87%+ Backend Coverage** | **22 Frontend Tests**

## Testing

```bash
# Backend (20 tests, 87% coverage)
cd backend && source .venv/bin/activate
pytest app/tests/ -v --cov=app

# Frontend (22 tests)
cd frontend && npm test
```

## License
MIT