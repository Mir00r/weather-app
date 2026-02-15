/** Weather data returned from the API */
export interface WeatherData {
  location: string;
  temperature: number;
  humidity: number;
  wind_speed: number;
  condition: string;
  icon: string;
  feels_like: number;
  pressure: number;
}

/** Error response from the API */
export interface ApiError {
  error: string;
}

/** Geolocation coordinates */
export interface Coordinates {
  lat: number;
  lon: number;
}

/** Application state for weather fetching */
export type WeatherState =
  | { status: 'idle' }
  | { status: 'locating' }
  | { status: 'loading'; coords: Coordinates }
  | { status: 'success'; data: WeatherData; coords: Coordinates }
  | { status: 'error'; message: string };
