import { useState, useCallback, useRef, useEffect } from 'react';
import { GeocodingResult } from '../types/weather';
import { searchCity } from '../services/weatherApi';
import { useWeatherContext } from '../context/WeatherContext';
import './SearchBar.css';

/**
 * City search with debounced autocomplete dropdown.
 */
export function SearchBar() {
  const { getWeatherByCoords } = useWeatherContext();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<GeocodingResult[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [isSearching, setIsSearching] = useState(false);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Debounced search
  const handleInput = useCallback((value: string) => {
    setQuery(value);
    if (timerRef.current) clearTimeout(timerRef.current);

    if (value.trim().length < 2) {
      setResults([]);
      setIsOpen(false);
      return;
    }

    setIsSearching(true);
    timerRef.current = setTimeout(async () => {
      try {
        const data = await searchCity(value.trim());
        setResults(data);
        setIsOpen(data.length > 0);
      } catch {
        setResults([]);
      } finally {
        setIsSearching(false);
      }
    }, 350);
  }, []);

  const handleSelect = useCallback(
    (result: GeocodingResult) => {
      const displayName = [result.name, result.state, result.country].filter(Boolean).join(', ');
      setQuery(displayName);
      setResults([]);
      setIsOpen(false);
      getWeatherByCoords({ lat: result.lat, lon: result.lon }, result.name);
    },
    [getWeatherByCoords],
  );

  // Close dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Keyboard navigation
  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === 'Escape') {
        setIsOpen(false);
      }
      if (e.key === 'Enter' && results.length > 0) {
        handleSelect(results[0]);
      }
    },
    [results, handleSelect],
  );

  return (
    <div className="search-bar" ref={containerRef} data-testid="search-bar">
      <div className="search-bar__input-wrap">
        <span className="search-bar__icon">🔍</span>
        <input
          className="search-bar__input"
          type="text"
          placeholder="Search city..."
          value={query}
          onChange={(e) => handleInput(e.target.value)}
          onKeyDown={handleKeyDown}
          aria-label="Search for a city"
          aria-autocomplete="list"
          aria-expanded={isOpen}
        />
        {isSearching && <span className="search-bar__spinner" />}
      </div>

      {isOpen && results.length > 0 && (
        <ul className="search-bar__dropdown" role="listbox" data-testid="search-dropdown">
          {results.map((r, i) => (
            <li
              key={`${r.lat}-${r.lon}-${i}`}
              className="search-bar__item"
              role="option"
              aria-selected={false}
              onClick={() => handleSelect(r)}
            >
              <span className="search-bar__item-name">{r.name}</span>
              <span className="search-bar__item-detail">
                {[r.state, r.country].filter(Boolean).join(', ')}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
