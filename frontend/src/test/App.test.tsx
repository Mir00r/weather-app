import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import App from '../App';
import { WeatherProvider } from '../context/WeatherContext';
import * as weatherApi from '../services/weatherApi';

// Mock the weather API module
vi.mock('../services/weatherApi');
const mockGetUserLocation = vi.mocked(weatherApi.getUserLocation);
const mockFetchWeather = vi.mocked(weatherApi.fetchWeather);
const mockFetchForecast = vi.mocked(weatherApi.fetchForecast);

const mockWeatherData = {
  location: 'Kuala Lumpur',
  temperature: 30,
  humidity: 78,
  wind_speed: 10,
  condition: 'Cloudy',
  icon: '04d',
  feels_like: 32,
  pressure: 1013,
  sunrise: 1700000000,
  sunset: 1700040000,
  visibility: 10000,
};

const mockForecastData = {
  location: 'Kuala Lumpur',
  forecast: [
    {
      date: '2026-02-16',
      temp_min: 24,
      temp_max: 32,
      humidity: 75,
      wind_speed: 8,
      condition: 'Rain',
      icon: '10d',
    },
  ],
};

function renderApp() {
  return render(
    <WeatherProvider>
      <App />
    </WeatherProvider>,
  );
}

describe('App', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    // Default mock for forecast (non-critical)
    mockFetchForecast.mockResolvedValue(mockForecastData);
  });

  it('renders the initial state with Get My Weather button', () => {
    renderApp();

    expect(screen.getByText('🌤 Weather Intelligence')).toBeInTheDocument();
    expect(screen.getByTestId('get-weather-btn')).toBeInTheDocument();
  });

  it('renders search bar and unit toggle', () => {
    renderApp();

    expect(screen.getByTestId('search-bar')).toBeInTheDocument();
    expect(screen.getByTestId('unit-toggle')).toBeInTheDocument();
  });

  it('shows weather data after successful fetch', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockResolvedValue(mockWeatherData);

    const user = userEvent.setup();
    renderApp();

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('weather-card')).toBeInTheDocument();
    expect(screen.getAllByText('Kuala Lumpur').length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText('30°C')).toBeInTheDocument();
    expect(screen.getByText('78%')).toBeInTheDocument();
    expect(screen.getByText('10 m/s')).toBeInTheDocument();
  });

  it('shows error when geolocation fails', async () => {
    mockGetUserLocation.mockRejectedValue(
      new Error('Location permission denied.'),
    );

    const user = userEvent.setup();
    renderApp();

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('error-message')).toBeInTheDocument();
    expect(screen.getByText('Location permission denied.')).toBeInTheDocument();
  });

  it('shows error when API call fails', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockRejectedValue(
      new Error('Weather service unavailable'),
    );

    const user = userEvent.setup();
    renderApp();

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('error-message')).toBeInTheDocument();
    expect(screen.getByText('Weather service unavailable')).toBeInTheDocument();
  });

  it('shows refresh button after successful fetch', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockResolvedValue(mockWeatherData);

    const user = userEvent.setup();
    renderApp();

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('refresh-btn')).toBeInTheDocument();
  });

  it('shows Try Again button on error', async () => {
    mockGetUserLocation.mockRejectedValue(new Error('Network error'));

    const user = userEvent.setup();
    renderApp();

    await user.click(screen.getByTestId('get-weather-btn'));

    const retryBtn = await screen.findByText('Try Again');
    expect(retryBtn).toBeInTheDocument();
  });

  it('applies weather theme class on success', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockResolvedValue(mockWeatherData);

    const user = userEvent.setup();
    renderApp();

    await user.click(screen.getByTestId('get-weather-btn'));
    await screen.findByTestId('weather-card');

    const root = screen.getByTestId('app-root');
    expect(root.className).toContain('app--theme-clouds');
  });
});
