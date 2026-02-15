# Tech Stack Decision

## Backend
| Category | Choice | Rationale |
|---|---|---|
| Language | Python 3.11 | Async support, ecosystem, rapid development |
| Framework | FastAPI | Async-native, auto-generated OpenAPI, Pydantic validation |
| HTTP Client | HTTPX | Async, modern, drop-in requests replacement |
| Validation | Pydantic v2 | Fast, type-safe, integrated with FastAPI |
| Caching | Redis | Industry standard, sub-ms latency |
| Resilience | Custom Circuit Breaker + Tenacity | Async-compatible retry and fault tolerance |
| Rate Limiting | SlowAPI | FastAPI-native rate limiter |

## Frontend
| Category | Choice | Rationale |
|---|---|---|
| Language | TypeScript | Type safety, IDE support |
| Framework | React 18 | Component model, ecosystem, hooks |
| Build Tool | Vite | Fast HMR, ESM-native, TypeScript support |
| Testing | Vitest + Testing Library | Fast, Jest-compatible, React-aware |

## Infrastructure
| Category | Choice | Rationale |
|---|---|---|
| Containerization | Docker | Portable, reproducible builds |
| Orchestration | Docker Compose | Local multi-service development |
| CI/CD | GitHub Actions | Native GitHub integration, free tier |
| Registry | GHCR | GitHub Container Registry, zero config |
