import { WeatherData, Coordinates, ApiError } from '../types/weather';

const API_BASE = '/api/v1';

/**
 * Fetch current weather data from the backend API.
 */
export async function fetchWeather(coords: Coordinates): Promise<WeatherData> {
  const url = `${API_BASE}/weather/current?lat=${coords.lat}&lon=${coords.lon}`;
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
            reject(new Error('Location permission denied. Please enable location access.'));
            break;
          case error.POSITION_UNAVAILABLE:
            reject(new Error('Location information unavailable.'));
            break;
          case error.TIMEOUT:
            reject(new Error('Location request timed out.'));
            break;
          default:
            reject(new Error('An unknown error occurred while getting location.'));
        }
      },
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 },
    );
  });
}
