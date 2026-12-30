import { useEffect, useState } from 'react';

// Episode 048: the value, but only after the user STOPPED changing it for `delay` ms.
// Typing "samsung" = 7 key presses. Without this: 7 requests. With it: 1 request,
// sent 250 ms after the last key. Every key press restarts the timer (clearTimeout).
export function useDebouncedValue<T>(value: T, delay = 250): T {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(value), delay);
    return () => window.clearTimeout(timer); // a new key press cancels the old timer
  }, [value, delay]);

  return debounced;
}
