import {
  createContext,
  useContext,
  useCallback,
  useMemo,
  ReactNode,
} from 'react';
import {
  WeatherState,
  Coordinates,
  TemperatureUnit,
  RecentSearch,
} from '../types/weather';
import { useLocalStorage } from '../hooks/useLocalStorage';
import {
  fetchWeather,
  fetchForecast,
  getUserLocation,
} from '../services/weatherApi';
import { useState } from 'react';

interface WeatherContextValue {
  state: WeatherState;
  unit: TemperatureUnit;
  recentSearches: RecentSearch[];
  getWeatherByLocation: () => Promise<void>;
  getWeatherByCoords: (coords: Coordinates, name?: string) => Promise<void>;
  toggleUnit: () => void;
  clearRecentSearches: () => void;
}

const WeatherContext = createContext<WeatherContextValue | null>(null);

const MAX_RECENT = 8;

export function WeatherProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<WeatherState>({ status: 'idle' });
  const [unit, setUnit] = useLocalStorage<TemperatureUnit>('temp-unit', 'celsius');
  const [recentSearches, setRecentSearches] = useLocalStorage<RecentSearch[]>(
    'recent-searches',
    [],
  );

  const addRecentSearch = useCallback(
    (name: string, coords: Coordinates) => {
      setRecentSearches((prev) => {
        const filtered = prev.filter(
          (s) => !(Math.abs(s.coords.lat - coords.lat) < 0.01 && Math.abs(s.coords.lon - coords.lon) < 0.01),
        );
        return [{ name, coords, timestamp: Date.now() }, ...filtered].slice(0, MAX_RECENT);
      });
    },
    [setRecentSearches],
  );

  const getWeatherByCoords = useCallback(
    async (coords: Coordinates, name?: string) => {
      try {
        setState({ status: 'loading', coords });

        const [data, forecastData] = await Promise.all([
          fetchWeather(coords),
          fetchForecast(coords).catch(() => null),
        ]);

        setState({ status: 'success', data, forecast: forecastData, coords });
        addRecentSearch(name ?? data.location, coords);
      } catch (err) {
        const message = err instanceof Error ? err.message : 'An unexpected error occurred';
        setState({ status: 'error', message });
      }
    },
    [addRecentSearch],
  );

  const getWeatherByLocation = useCallback(async () => {
    try {
      setState({ status: 'locating' });
      const coords = await getUserLocation();
      await getWeatherByCoords(coords);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'An unexpected error occurred';
      setState({ status: 'error', message });
    }
  }, [getWeatherByCoords]);

  const toggleUnit = useCallback(() => {
    setUnit((prev) => (prev === 'celsius' ? 'fahrenheit' : 'celsius'));
  }, [setUnit]);

  const clearRecentSearches = useCallback(() => {
    setRecentSearches([]);
  }, [setRecentSearches]);

  const value = useMemo<WeatherContextValue>(
    () => ({
      state,
      unit,
      recentSearches,
      getWeatherByLocation,
      getWeatherByCoords,
      toggleUnit,
      clearRecentSearches,
    }),
    [state, unit, recentSearches, getWeatherByLocation, getWeatherByCoords, toggleUnit, clearRecentSearches],
  );

  return (
    <WeatherContext.Provider value={value}>{children}</WeatherContext.Provider>
  );
}

/**
 * Hook to access the weather context. Must be used inside WeatherProvider.
 */
export function useWeatherContext(): WeatherContextValue {
  const ctx = useContext(WeatherContext);
  if (!ctx) {
    throw new Error('useWeatherContext must be used within a WeatherProvider');
  }
  return ctx;
}
