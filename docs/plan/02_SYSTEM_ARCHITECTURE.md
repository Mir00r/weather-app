# System Architecture

## High-Level Architecture

[ React Frontend ]
        |
        v
[ FastAPI Backend ]
        |
        v
[ Weather API Provider ]
        |
        v
[ Optional Cache Layer - Redis ]

## Architectural Style

- Frontend: SPA (Single Page Application)
- Backend: Clean Architecture (Controller → Service → Adapter)
- Infra: Containerized (Docker)
- Cloud-native ready

## Design Patterns

- Adapter Pattern (External API integration)
- Circuit Breaker (Resilience)
- Dependency Injection
- Repository Pattern (if DB introduced)
