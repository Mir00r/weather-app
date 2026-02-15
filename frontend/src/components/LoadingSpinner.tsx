import './LoadingSpinner.css';

interface LoadingSpinnerProps {
  message?: string;
}

/**
 * Loading indicator with optional message.
 */
export function LoadingSpinner({ message = 'Loading...' }: LoadingSpinnerProps) {
  return (
    <div className="loading-spinner" data-testid="loading-spinner">
      <div className="loading-spinner__circle" />
      <p className="loading-spinner__message">{message}</p>
    </div>
  );
}
