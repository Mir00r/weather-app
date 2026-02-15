import { describe, it, expect } from 'vitest';
import {
  celsiusToFahrenheit,
  formatTemp,
  formatDate,
  getWeatherTheme,
} from '../utils/formatters';

describe('celsiusToFahrenheit', () => {
  it('converts 0°C to 32°F', () => {
    expect(celsiusToFahrenheit(0)).toBe(32);
  });

  it('converts 100°C to 212°F', () => {
    expect(celsiusToFahrenheit(100)).toBe(212);
  });

  it('converts negative temperatures', () => {
    expect(celsiusToFahrenheit(-40)).toBe(-40);
  });
});

describe('formatTemp', () => {
  it('formats Celsius with rounding', () => {
    expect(formatTemp(28.7, 'celsius')).toBe('29°C');
  });

  it('formats Fahrenheit', () => {
    expect(formatTemp(0, 'fahrenheit')).toBe('32°F');
  });
});

describe('formatDate', () => {
  it('returns "Today" for today', () => {
    const today = new Date().toISOString().split('T')[0];
    expect(formatDate(today)).toBe('Today');
  });

  it('returns "Tomorrow" for tomorrow', () => {
    const d = new Date();
    d.setDate(d.getDate() + 1);
    const tomorrow = d.toISOString().split('T')[0];
    expect(formatDate(tomorrow)).toBe('Tomorrow');
  });

  it('returns formatted date for other days', () => {
    // A far-away date shouldn't be "Today" or "Tomorrow"
    const result = formatDate('2020-01-15');
    expect(result).not.toBe('Today');
    expect(result).not.toBe('Tomorrow');
    expect(result.length).toBeGreaterThan(0);
  });
});

describe('getWeatherTheme', () => {
  it('returns clear for sunny conditions', () => {
    expect(getWeatherTheme('Clear sky')).toBe('clear');
    expect(getWeatherTheme('Sunny')).toBe('clear');
  });

  it('returns clouds for cloudy conditions', () => {
    expect(getWeatherTheme('Overcast clouds')).toBe('clouds');
    expect(getWeatherTheme('Broken clouds')).toBe('clouds');
  });

  it('returns rain for rainy conditions', () => {
    expect(getWeatherTheme('Light rain')).toBe('rain');
    expect(getWeatherTheme('Heavy drizzle')).toBe('rain');
    expect(getWeatherTheme('Shower rain')).toBe('rain');
  });

  it('returns snow for snowy conditions', () => {
    expect(getWeatherTheme('Light snow')).toBe('snow');
  });

  it('returns thunderstorm for storms', () => {
    expect(getWeatherTheme('Thunderstorm with rain')).toBe('thunderstorm');
  });

  it('returns mist for foggy conditions', () => {
    expect(getWeatherTheme('Mist')).toBe('mist');
    expect(getWeatherTheme('Fog')).toBe('mist');
    expect(getWeatherTheme('Haze')).toBe('mist');
  });

  it('returns default for unknown conditions', () => {
    expect(getWeatherTheme('Something weird')).toBe('default');
  });
});
