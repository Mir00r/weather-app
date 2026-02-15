import { memo } from 'react';
import { WeatherData } from '../types/weather';
import { useWeatherContext } from '../context/WeatherContext';
import { formatTemp, formatTime } from '../utils/formatters';
import './WeatherCard.css';

interface WeatherCardProps {
  data: WeatherData;
}

/**
 * Displays weather information in a structured card layout.
 * Uses WeatherContext for unit preference.
 */
export const WeatherCard = memo(function WeatherCard({ data }: WeatherCardProps) {
  const { unit } = useWeatherContext();

  const iconUrl = data.icon
    ? `https://openweathermap.org/img/wn/${data.icon}@2x.png`
    : undefined;

  return (
    <div className="weather-card" data-testid="weather-card">
      <div className="weather-card__header">
        <h2 className="weather-card__location">{data.location}</h2>
        {iconUrl && (
          <img
            className="weather-card__icon"
            src={iconUrl}
            alt={data.condition}
            width={64}
            height={64}
          />
        )}
      </div>

      <div className="weather-card__condition">{data.condition}</div>

      <div className="weather-card__temp">
        <span className="weather-card__temp-value">
          {formatTemp(data.temperature, unit)}
        </span>
        <span className="weather-card__feels-like">
          Feels like {formatTemp(data.feels_like, unit)}
        </span>
      </div>

      <div className="weather-card__details">
        <div className="weather-card__detail">
          <span className="weather-card__detail-label">Humidity</span>
          <span className="weather-card__detail-value">{data.humidity}%</span>
        </div>
        <div className="weather-card__detail">
          <span className="weather-card__detail-label">Wind</span>
          <span className="weather-card__detail-value">{data.wind_speed} m/s</span>
        </div>
        <div className="weather-card__detail">
          <span className="weather-card__detail-label">Pressure</span>
          <span className="weather-card__detail-value">{data.pressure} hPa</span>
        </div>
      </div>

      {(data.sunrise > 0 || data.sunset > 0 || data.visibility > 0) && (
        <div className="weather-card__extra">
          {data.sunrise > 0 && (
            <div className="weather-card__detail">
              <span className="weather-card__detail-label">🌅 Sunrise</span>
              <span className="weather-card__detail-value">{formatTime(data.sunrise)}</span>
            </div>
          )}
          {data.sunset > 0 && (
            <div className="weather-card__detail">
              <span className="weather-card__detail-label">🌇 Sunset</span>
              <span className="weather-card__detail-value">{formatTime(data.sunset)}</span>
            </div>
          )}
          {data.visibility > 0 && (
            <div className="weather-card__detail">
              <span className="weather-card__detail-label">👁 Visibility</span>
              <span className="weather-card__detail-value">{(data.visibility / 1000).toFixed(1)} km</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
});
