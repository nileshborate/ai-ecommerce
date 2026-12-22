import { useEffect, useEffectEvent } from 'react';

// Episode 042: run `callback` every `delay` ms. Pass `null` as the delay to pause.
// useEffectEvent always calls the LATEST callback, so the timer is not restarted
// on every render — it restarts only when the delay changes (or pauses).
export function useInterval(callback: () => void, delay: number | null) {
  const onTick = useEffectEvent(callback);

  useEffect(() => {
    if (delay === null) return;
    const id = window.setInterval(() => onTick(), delay);
    return () => window.clearInterval(id); // cleanup: stop the old timer
  }, [delay]);
}
