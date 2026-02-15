import { useState, useCallback } from 'react';
import { WeatherState } from '../types/weather';
import { fetchWeather, getUserLocation } from '../services/weatherApi';

/**
 * Custom hook to manage weather data fetching lifecycle.
 */
export function useWeather() {
  const [state, setState] = useState<WeatherState>({ status: 'idle' });

  const getWeather = useCallback(async () => {
    try {
      // Step 1: Get user location
      setState({ status: 'locating' });
      const coords = await getUserLocation();

      // Step 2: Fetch weather data
      setState({ status: 'loading', coords });
      const data = await fetchWeather(coords);

      // Step 3: Success
      setState({ status: 'success', data, coords });
    } catch (err) {
      const message = err instanceof Error ? err.message : 'An unexpected error occurred';
      setState({ status: 'error', message });
    }
  }, []);

  const reset = useCallback(() => {
    setState({ status: 'idle' });
  }, []);

  return { state, getWeather, reset };
}
