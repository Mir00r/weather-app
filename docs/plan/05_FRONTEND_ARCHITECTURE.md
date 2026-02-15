# Frontend Architecture

## Tech
- React 18 with TypeScript
- Vite build tool
- CSS Modules / vanilla CSS
- Vitest + React Testing Library

## Structure
```
frontend/src/
├── main.tsx             # Entry point
├── App.tsx              # Root component + state orchestration
├── index.css            # Global styles
├── vite-env.d.ts        # Vite type declarations
├── components/
│   ├── WeatherCard.tsx  # Weather data display
│   ├── LoadingSpinner.tsx
│   └── ErrorMessage.tsx
├── hooks/
│   └── useWeather.ts    # Weather fetch lifecycle hook
├── services/
│   └── weatherApi.ts    # API client + geolocation
├── types/
│   └── weather.ts       # TypeScript interfaces
└── test/
    ├── setup.ts         # Test environment
    ├── App.test.tsx
    ├── WeatherCard.test.tsx
    ├── ErrorMessage.test.tsx
    └── LoadingSpinner.test.tsx
```

## State Machine
```
idle → locating → loading → success
                          → error (with retry)
```

## Design Principles
- Single responsibility per component
- Custom hooks for logic extraction
- Service layer for API abstraction
- Type-safe props and state
