import { WeatherData } from '../types/weather';
import './WeatherCard.css';

interface WeatherCardProps {
  data: WeatherData;
}

/**
 * Displays weather information in a structured card layout.
 */
export function WeatherCard({ data }: WeatherCardProps) {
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
          {Math.round(data.temperature)}°C
        </span>
        <span className="weather-card__feels-like">
          Feels like {Math.round(data.feels_like)}°C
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
    </div>
  );
}
