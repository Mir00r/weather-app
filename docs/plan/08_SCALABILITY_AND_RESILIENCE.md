# Scalability & Resilience

## Backend Scaling
- Stateless service
- Horizontal scaling via containers
- Load balancer compatible

## Caching
- Redis for:
  - Frequently requested locations
  - 5-minute TTL

## Resilience
- Circuit breaker for weather API
- Retry with exponential backoff
- Timeout configuration

## Availability
- Health check endpoint
- Graceful shutdown
