import { lazy, Suspense } from 'react';
import { useWeatherContext } from './context/WeatherContext';
import { WeatherCard } from './components/WeatherCard';
import { SearchBar } from './components/SearchBar';
import { UnitToggle } from './components/UnitToggle';
import { RecentSearches } from './components/RecentSearches';
import { LoadingSpinner } from './components/LoadingSpinner';
import { ErrorMessage } from './components/ErrorMessage';
import { getWeatherTheme } from './utils/formatters';
import './App.css';

const ForecastDisplay = lazy(() => import('./components/ForecastDisplay'));

/**
 * Root application component.
 * Orchestrates the weather fetching flow and renders appropriate UI states.
 */
function App() {
  const { state, getWeatherByLocation } = useWeatherContext();

  const theme =
    state.status === 'success' ? getWeatherTheme(state.data.condition) : 'default';

  return (
    <div className={`app app--theme-${theme}`} data-testid="app-root">
      <header className="app__header">
        <h1 className="app__title">🌤 Weather Intelligence</h1>
        <p className="app__subtitle">Real-time weather for your location</p>
        <div className="app__toolbar">
          <SearchBar />
          <UnitToggle />
        </div>
      </header>

      <main className="app__main">
        {state.status === 'idle' && (
          <div className="app__idle">
            <button
              className="app__cta"
              onClick={getWeatherByLocation}
              data-testid="get-weather-btn"
            >
              Get My Weather
            </button>
            <RecentSearches />
          </div>
        )}

        {state.status === 'locating' && (
          <LoadingSpinner message="Detecting your location..." />
        )}

        {state.status === 'loading' && (
          <LoadingSpinner message="Fetching weather data..." />
        )}

        {state.status === 'success' && (
          <div className="app__result">
            <WeatherCard data={state.data} />
            {state.forecast && (
              <Suspense fallback={<LoadingSpinner message="Loading forecast..." />}>
                <ForecastDisplay forecast={state.forecast.forecast} />
              </Suspense>
            )}
            <button
              className="app__refresh"
              onClick={getWeatherByLocation}
              data-testid="refresh-btn"
            >
              Refresh
            </button>
            <RecentSearches />
          </div>
        )}

        {state.status === 'error' && (
          <div className="app__error-wrap">
            <ErrorMessage message={state.message} onRetry={getWeatherByLocation} />
            <RecentSearches />
          </div>
        )}
      </main>

      <footer className="app__footer">
        <p>Weather Intelligence Platform &copy; 2026</p>
      </footer>
    </div>
  );
}

export default App;
