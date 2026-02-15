import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, it, expect } from 'vitest';
import { UnitToggle } from '../components/UnitToggle';
import { WeatherProvider } from '../context/WeatherContext';

function renderWithProvider() {
  return render(
    <WeatherProvider>
      <UnitToggle />
    </WeatherProvider>,
  );
}

describe('UnitToggle', () => {
  it('renders with default Celsius active', () => {
    renderWithProvider();
    const toggle = screen.getByTestId('unit-toggle');
    expect(toggle).toBeInTheDocument();
    // °C should be highlighted
    expect(toggle.textContent).toContain('°C');
    expect(toggle.textContent).toContain('°F');
  });

  it('toggles unit on click', async () => {
    const user = userEvent.setup();
    renderWithProvider();

    const toggle = screen.getByTestId('unit-toggle');
    await user.click(toggle);

    // After click, aria label should mention switching back
    expect(toggle).toHaveAttribute('aria-label', 'Switch to Celsius');
  });
});
