import { useRef, type PointerEvent } from 'react';

const MIN_DISTANCE = 40; // px: shorter moves are a tap, not a swipe

// Episode 046: swipe left / right on a picture (finger, pen or mouse drag).
// Pointer events work for all three, so we need no touch library.
// wasSwipe() tells the click handler to ignore the click that ends a swipe.
export function useSwipe(onNext: () => void, onPrevious: () => void) {
  const startX = useRef<number | null>(null);
  const swiped = useRef(false);

  return {
    handlers: {
      onPointerDown: (e: PointerEvent) => {
        startX.current = e.clientX;
        swiped.current = false;
      },
      onPointerUp: (e: PointerEvent) => {
        if (startX.current === null) return;
        const dx = e.clientX - startX.current;
        startX.current = null;
        if (Math.abs(dx) < MIN_DISTANCE) return;
        swiped.current = true;
        if (dx < 0)
          onNext(); // finger moved left → the next picture comes in from the right
        else onPrevious();
      },
      onPointerCancel: () => {
        startX.current = null;
      },
    },
    wasSwipe: () => swiped.current,
  };
}
