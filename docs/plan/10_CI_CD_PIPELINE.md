# CI/CD Pipeline

## GitHub Actions Workflow

1. Lint
2. Run Tests
3. Build Docker Image
4. Push to Registry
5. Deploy to staging

Branch Strategy:
- main
- develop
- feature/*

Protection:
- PR review required
- Status checks required
