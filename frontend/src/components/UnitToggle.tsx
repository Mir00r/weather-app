import { useWeatherContext } from '../context/WeatherContext';
import './UnitToggle.css';

/**
 * Celsius / Fahrenheit toggle switch.
 */
export function UnitToggle() {
  const { unit, toggleUnit } = useWeatherContext();

  return (
    <button
      className="unit-toggle"
      onClick={toggleUnit}
      aria-label={`Switch to ${unit === 'celsius' ? 'Fahrenheit' : 'Celsius'}`}
      data-testid="unit-toggle"
    >
      <span className={`unit-toggle__option ${unit === 'celsius' ? 'unit-toggle__option--active' : ''}`}>
        °C
      </span>
      <span className="unit-toggle__divider">/</span>
      <span className={`unit-toggle__option ${unit === 'fahrenheit' ? 'unit-toggle__option--active' : ''}`}>
        °F
      </span>
    </button>
  );
}
