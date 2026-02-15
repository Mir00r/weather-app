import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { WeatherCard } from '../components/WeatherCard';

const mockData = {
  location: 'Singapore',
  temperature: 28.5,
  humidity: 85,
  wind_speed: 5.2,
  condition: 'Partly Cloudy',
  icon: '02d',
  feels_like: 31.0,
  pressure: 1010,
};

describe('WeatherCard', () => {
  it('renders location name', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('Singapore')).toBeInTheDocument();
  });

  it('renders temperature rounded', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('29°C')).toBeInTheDocument();
  });

  it('renders humidity', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('85%')).toBeInTheDocument();
  });

  it('renders wind speed', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('5.2 m/s')).toBeInTheDocument();
  });

  it('renders weather condition', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('Partly Cloudy')).toBeInTheDocument();
  });

  it('renders pressure', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('1010 hPa')).toBeInTheDocument();
  });

  it('renders feels like temperature', () => {
    render(<WeatherCard data={mockData} />);
    expect(screen.getByText('Feels like 31°C')).toBeInTheDocument();
  });

  it('renders weather icon', () => {
    render(<WeatherCard data={mockData} />);
    const icon = screen.getByAltText('Partly Cloudy');
    expect(icon).toHaveAttribute(
      'src',
      'https://openweathermap.org/img/wn/02d@2x.png'
    );
  });
});
