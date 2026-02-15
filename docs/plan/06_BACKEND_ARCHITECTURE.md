# Backend Architecture

## Tech
- Python 3.11
- FastAPI
- Pydantic
- HTTPX
- Redis (optional caching)

## Layers

backend/
 ├── app/
 │   ├── main.py
 │   ├── controllers/
 │   ├── services/
 │   ├── adapters/
 │   ├── models/
 │   ├── core/
 │   └── tests/

## Responsibilities

Controller:
- Request validation
- Response formatting

Service:
- Business logic
- Orchestration

Adapter:
- External weather API calls

Core:
- Config
- Logging
- Middleware
