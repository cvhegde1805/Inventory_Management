import { useEffect, useState } from 'react';

/**
 * Debounce a value — delays updating the returned value until
 * `delay` milliseconds have passed since the last change.
 * Used for search inputs to avoid firing API calls on every keystroke.
 */
export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}
