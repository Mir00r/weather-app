import {
  WeatherData,
  ForecastData,
  GeocodingResult,
  Coordinates,
  ApiError,
} from '../types/weather';

const API_BASE = '/api/v1';

/** Shared abort controller for cancelling in-flight requests */
let currentController: AbortController | null = null;

function getSignal(): AbortSignal {
  if (currentController) currentController.abort();
  currentController = new AbortController();
  return currentController.signal;
}

/**
 * Fetch current weather data from the backend API.
 */
export async function fetchWeather(coords: Coordinates): Promise<WeatherData> {
  const url = `${API_BASE}/weather/current?lat=${coords.lat}&lon=${coords.lon}`;
  const response = await fetch(url, { signal: getSignal() });

  if (!response.ok) {
    const errorBody: ApiError = await response.json().catch(() => ({
      error: `HTTP ${response.status}: ${response.statusText}`,
    }));
    throw new Error(errorBody.error);
  }

  return response.json();
}

/**
 * Fetch 5-day forecast from the backend API.
 */
export async function fetchForecast(coords: Coordinates): Promise<ForecastData> {
  const url = `${API_BASE}/weather/forecast?lat=${coords.lat}&lon=${coords.lon}`;
  const response = await fetch(url);

  if (!response.ok) {
    const errorBody: ApiError = await response.json().catch(() => ({
      error: `HTTP ${response.status}: ${response.statusText}`,
    }));
    throw new Error(errorBody.error);
  }

  return response.json();
}

/**
 * Search for a city by name (geocoding).
 */
export async function searchCity(query: string): Promise<GeocodingResult[]> {
  const url = `${API_BASE}/weather/search?q=${encodeURIComponent(query)}`;
  const response = await fetch(url);

  if (!response.ok) {
    return [];
  }

  return response.json();
}

/**
 * Get user's current geolocation via browser API.
 */
export function getUserLocation(): Promise<Coordinates> {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error('Geolocation is not supported by your browser'));
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        resolve({
          lat: position.coords.latitude,
          lon: position.coords.longitude,
        });
      },
      (error) => {
        switch (error.code) {
          case error.PERMISSION_DENIED:
            reject(new Error('Location permission denied. Please enable location access or search for a city.'));
            break;
          case error.POSITION_UNAVAILABLE:
            reject(new Error('Location information unavailable. Try searching for a city.'));
            break;
          case error.TIMEOUT:
            reject(new Error('Location request timed out. Try searching for a city.'));
            break;
          default:
            reject(new Error('An unknown error occurred while getting location.'));
        }
      },
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 },
    );
  });
}
