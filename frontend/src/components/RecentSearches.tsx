import { useWeatherContext } from '../context/WeatherContext';
import './RecentSearches.css';

function formatTimestamp(ts: number): string {
  const d = new Date(ts);
  const now = new Date();
  if (d.toDateString() === now.toDateString()) {
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }
  return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
}

/**
 * Displays the user's recent weather searches stored in localStorage.
 * Clicking a search re-fetches weather for that location.
 */
export function RecentSearches() {
  const { recentSearches, getWeatherByCoords, clearRecentSearches } = useWeatherContext();

  if (recentSearches.length === 0) return null;

  return (
    <div className="recent-searches" data-testid="recent-searches">
      <div className="recent-searches__header">
        <h3 className="recent-searches__title">Recent Searches</h3>
        <button
          className="recent-searches__clear"
          onClick={clearRecentSearches}
          aria-label="Clear recent searches"
        >
          Clear
        </button>
      </div>
      <ul className="recent-searches__list">
        {recentSearches.map((search, index) => (
          <li key={`${search.lat}-${search.lon}-${index}`} className="recent-searches__item">
            <button
              className="recent-searches__button"
              onClick={() => getWeatherByCoords(search.lat, search.lon)}
              aria-label={`View weather for ${search.name}`}
            >
              <span className="recent-searches__name">{search.name}</span>
              <span className="recent-searches__date">{formatTimestamp(search.timestamp)}</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
