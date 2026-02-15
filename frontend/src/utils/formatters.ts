import { TemperatureUnit } from '../types/weather';

/**
 * Convert Celsius to Fahrenheit.
 */
export function celsiusToFahrenheit(c: number): number {
  return Math.round((c * 9) / 5 + 32);
}

/**
 * Format temperature based on unit preference.
 */
export function formatTemp(celsius: number, unit: TemperatureUnit): string {
  if (unit === 'fahrenheit') {
    return `${celsiusToFahrenheit(celsius)}°F`;
  }
  return `${Math.round(celsius)}°C`;
}

/**
 * Format a UNIX timestamp to locale time string.
 */
export function formatTime(ts: number): string {
  if (!ts) return '--:--';
  return new Date(ts * 1000).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
  });
}

/**
 * Format a date string (YYYY-MM-DD) to a short display format.
 */
export function formatDate(dateStr: string): string {
  const d = new Date(dateStr + 'T12:00:00');
  const today = new Date();
  const tomorrow = new Date();
  tomorrow.setDate(today.getDate() + 1);

  if (d.toDateString() === today.toDateString()) return 'Today';
  if (d.toDateString() === tomorrow.toDateString()) return 'Tomorrow';

  return d.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' });
}

/**
 * Derive a weather theme from the condition string.
 */
export function getWeatherTheme(
  condition: string,
): 'clear' | 'clouds' | 'rain' | 'snow' | 'thunderstorm' | 'mist' | 'default' {
  const lower = condition.toLowerCase();
  if (lower.includes('thunder')) return 'thunderstorm';
  if (lower.includes('snow') || lower.includes('sleet')) return 'snow';
  if (lower.includes('rain') || lower.includes('drizzle') || lower.includes('shower')) return 'rain';
  if (lower.includes('cloud') || lower.includes('overcast')) return 'clouds';
  if (lower.includes('clear') || lower.includes('sun')) return 'clear';
  if (lower.includes('mist') || lower.includes('fog') || lower.includes('haze') || lower.includes('smoke'))
    return 'mist';
  return 'default';
}
