import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import App from '../App';
import * as weatherApi from '../services/weatherApi';

// Mock the weather API module
vi.mock('../services/weatherApi');
const mockGetUserLocation = vi.mocked(weatherApi.getUserLocation);
const mockFetchWeather = vi.mocked(weatherApi.fetchWeather);

const mockWeatherData = {
  location: 'Kuala Lumpur',
  temperature: 30,
  humidity: 78,
  wind_speed: 10,
  condition: 'Cloudy',
  icon: '04d',
  feels_like: 32,
  pressure: 1013,
};

describe('App', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('renders the initial state with Get My Weather button', () => {
    render(<App />);

    expect(screen.getByText('🌤 Weather Intelligence')).toBeInTheDocument();
    expect(screen.getByTestId('get-weather-btn')).toBeInTheDocument();
  });

  it('shows weather data after successful fetch', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockResolvedValue(mockWeatherData);

    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('weather-card')).toBeInTheDocument();
    expect(screen.getByText('Kuala Lumpur')).toBeInTheDocument();
    expect(screen.getByText('30°C')).toBeInTheDocument();
    expect(screen.getByText('78%')).toBeInTheDocument();
    expect(screen.getByText('10 m/s')).toBeInTheDocument();
  });

  it('shows error when geolocation fails', async () => {
    mockGetUserLocation.mockRejectedValue(
      new Error('Location permission denied.')
    );

    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('error-message')).toBeInTheDocument();
    expect(screen.getByText('Location permission denied.')).toBeInTheDocument();
  });

  it('shows error when API call fails', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockRejectedValue(
      new Error('Weather service unavailable')
    );

    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('error-message')).toBeInTheDocument();
    expect(screen.getByText('Weather service unavailable')).toBeInTheDocument();
  });

  it('shows refresh button after successful fetch', async () => {
    mockGetUserLocation.mockResolvedValue({ lat: 3.14, lon: 101.69 });
    mockFetchWeather.mockResolvedValue(mockWeatherData);

    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByTestId('get-weather-btn'));

    expect(await screen.findByTestId('refresh-btn')).toBeInTheDocument();
  });

  it('shows Try Again button on error', async () => {
    mockGetUserLocation.mockRejectedValue(new Error('Network error'));

    const user = userEvent.setup();
    render(<App />);

    await user.click(screen.getByTestId('get-weather-btn'));

    const retryBtn = await screen.findByText('Try Again');
    expect(retryBtn).toBeInTheDocument();
  });
});
