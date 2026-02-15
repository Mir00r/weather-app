import { memo } from 'react';
import { ForecastDay } from '../types/weather';
import { useWeatherContext } from '../context/WeatherContext';
import { formatTemp, formatDate } from '../utils/formatters';
import './ForecastDisplay.css';

interface ForecastDisplayProps {
  forecast: ForecastDay[];
}

/**
 * Horizontal scrolling 5-day forecast display.
 */
export const ForecastDisplay = memo(function ForecastDisplay({ forecast }: ForecastDisplayProps) {
  const { unit } = useWeatherContext();

  if (!forecast.length) return null;

  return (
    <div className="forecast" data-testid="forecast-display">
      <h3 className="forecast__title">5-Day Forecast</h3>
      <div className="forecast__scroll">
        {forecast.map((day) => {
          const iconUrl = day.icon
            ? `https://openweathermap.org/img/wn/${day.icon}@2x.png`
            : undefined;
          return (
            <div className="forecast__card" key={day.date}>
              <span className="forecast__date">{formatDate(day.date)}</span>
              {iconUrl && (
                <img
                  className="forecast__icon"
                  src={iconUrl}
                  alt={day.condition}
                  width={48}
                  height={48}
                />
              )}
              <span className="forecast__condition">{day.condition}</span>
              <div className="forecast__temps">
                <span className="forecast__high">{formatTemp(day.temp_max, unit)}</span>
                <span className="forecast__low">{formatTemp(day.temp_min, unit)}</span>
              </div>
              <div className="forecast__meta">
                <span>💧 {day.humidity}%</span>
                <span>💨 {day.wind_speed} m/s</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
});

export default ForecastDisplay;
