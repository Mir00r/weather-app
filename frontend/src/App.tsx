import { useWeather } from './hooks/useWeather';
import { WeatherCard } from './components/WeatherCard';
import { LoadingSpinner } from './components/LoadingSpinner';
import { ErrorMessage } from './components/ErrorMessage';
import './App.css';

/**
 * Root application component.
 * Orchestrates the weather fetching flow and renders appropriate UI states.
 */
function App() {
  const { state, getWeather, reset } = useWeather();

  return (
    <div className="app">
      <header className="app__header">
        <h1 className="app__title">🌤 Weather Intelligence</h1>
        <p className="app__subtitle">Real-time weather for your location</p>
      </header>

      <main className="app__main">
        {state.status === 'idle' && (
          <button
            className="app__cta"
            onClick={getWeather}
            data-testid="get-weather-btn"
          >
            Get My Weather
          </button>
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
            <button
              className="app__refresh"
              onClick={getWeather}
              data-testid="refresh-btn"
            >
              Refresh
            </button>
          </div>
        )}

        {state.status === 'error' && (
          <ErrorMessage message={state.message} onRetry={getWeather} />
        )}
      </main>

      <footer className="app__footer">
        <p>Weather Intelligence Platform &copy; 2026</p>
      </footer>
    </div>
  );
}

export default App;
