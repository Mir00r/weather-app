import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { ForecastDisplay } from '../components/ForecastDisplay';
import { WeatherProvider } from '../context/WeatherContext';

const mockForecast = [
  {
    date: '2026-02-16',
    temp_min: 24,
    temp_max: 32,
    humidity: 75,
    wind_speed: 8,
    condition: 'Rain',
    icon: '10d',
  },
  {
    date: '2026-02-17',
    temp_min: 25,
    temp_max: 33,
    humidity: 70,
    wind_speed: 6,
    condition: 'Clouds',
    icon: '04d',
  },
];

describe('ForecastDisplay', () => {
  it('renders forecast cards', () => {
    render(
      <WeatherProvider>
        <ForecastDisplay forecast={mockForecast} />
      </WeatherProvider>,
    );

    expect(screen.getByTestId('forecast-display')).toBeInTheDocument();
    expect(screen.getByText('5-Day Forecast')).toBeInTheDocument();
    expect(screen.getByText('Rain')).toBeInTheDocument();
    expect(screen.getByText('Clouds')).toBeInTheDocument();
  });

  it('renders nothing for empty forecast', () => {
    const { container } = render(
      <WeatherProvider>
        <ForecastDisplay forecast={[]} />
      </WeatherProvider>,
    );

    expect(container.innerHTML).toBe('');
  });

  it('renders temperature values', () => {
    render(
      <WeatherProvider>
        <ForecastDisplay forecast={mockForecast} />
      </WeatherProvider>,
    );

    // Should show max/min temps in Celsius
    expect(screen.getByText('32°C')).toBeInTheDocument();
    expect(screen.getByText('24°C')).toBeInTheDocument();
  });
});
