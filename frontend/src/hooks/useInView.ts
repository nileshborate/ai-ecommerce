import { useEffect, useState, type RefObject } from 'react';

// Episode 047: is this element on the screen right now?
// IntersectionObserver: the BROWSER tells us when the element enters or leaves the screen.
// No scroll event that runs 60 times a second, no getBoundingClientRect on every pixel.
// Returns null until the first answer (so nothing flashes on page load).
export function useInView(ref: RefObject<Element | null>): boolean | null {
  const [inView, setInView] = useState<boolean | null>(null);

  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const observer = new IntersectionObserver(([entry]) =>
      setInView(entry.isIntersecting),
    );
    observer.observe(element);
    return () => observer.disconnect(); // page left: stop watching
  }, [ref]);

  return inView;
}
