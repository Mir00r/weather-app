# Testing Strategy

## Backend
- Pytest
- 90% coverage target

Test Types:
- Unit tests (service layer)
- Integration tests (API layer)
- Mock external weather API
- Edge cases:
  - Invalid coordinates
  - API timeout
  - Rate limiting

## Frontend
- Jest
- React Testing Library
- E2E using Playwright
