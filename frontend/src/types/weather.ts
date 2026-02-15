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
  sunrise: number;
  sunset: number;
  visibility: number;
}

/** Single day in forecast */
export interface ForecastDay {
  date: string;
  temp_min: number;
  temp_max: number;
  humidity: number;
  wind_speed: number;
  condition: string;
  icon: string;
}

/** 5-day forecast response */
export interface ForecastData {
  location: string;
  forecast: ForecastDay[];
}

/** Geocoding result */
export interface GeocodingResult {
  name: string;
  lat: number;
  lon: number;
  country: string;
  state: string;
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

/** Temperature unit */
export type TemperatureUnit = 'celsius' | 'fahrenheit';

/** Saved search entry */
export interface RecentSearch {
  name: string;
  coords: Coordinates;
  timestamp: number;
}

/** Application state for weather fetching */
export type WeatherState =
  | { status: 'idle' }
  | { status: 'locating' }
  | { status: 'loading'; coords: Coordinates }
  | { status: 'success'; data: WeatherData; forecast: ForecastData | null; coords: Coordinates }
  | { status: 'error'; message: string };

/** Weather condition category for theming */
export type WeatherTheme =
  | 'clear'
  | 'clouds'
  | 'rain'
  | 'snow'
  | 'thunderstorm'
  | 'mist'
  | 'default';
