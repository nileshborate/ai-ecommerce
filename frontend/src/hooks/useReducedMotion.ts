import { useSyncExternalStore } from 'react';

// Episode 042: true when the user asked the operating system for less motion
// (Windows: Settings → Accessibility → Visual effects → Animation effects OFF).
// useSyncExternalStore reads a value that lives OUTSIDE React and re-renders when it changes.
const QUERY = '(prefers-reduced-motion: reduce)';

function subscribe(onChange: () => void) {
  const media = window.matchMedia(QUERY);
  media.addEventListener('change', onChange);
  return () => media.removeEventListener('change', onChange);
}

export function useReducedMotion() {
  return useSyncExternalStore(
    subscribe,
    () => window.matchMedia(QUERY).matches,
  );
}
