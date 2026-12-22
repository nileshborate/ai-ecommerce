import { useRef, useState } from 'react';
import type { KeyboardEvent, PointerEvent } from 'react';
import {
  ChevronLeftIcon,
  ChevronRightIcon,
  PauseIcon,
  PlayIcon,
} from '@/components/ui/icons';
import { BANNERS } from '@/features/home/banners';
import type { Banner } from '@/features/home/banners';
import { useInterval } from '@/hooks/useInterval';
import { useReducedMotion } from '@/hooks/useReducedMotion';
import { cn } from '@/lib/cn';
import { HeroSlide } from './HeroSlide';

const SWIPE_PX = 50; // a finger must move at least this far to count as a swipe

interface HeroCarouselProps {
  banners?: Banner[];
  intervalMs?: number;
}

// Episode 042: the auto-sliding banner at the top of the homepage.
//  • all slides sit in ONE row; we move the row with translateX(-index × 100%)
//  • a timer moves to the next slide every 5 s
//  • it pauses on hover / keyboard focus, with the Pause button, and for reduced motion
//  • arrows, dots, keyboard ← → and finger swipe all call the same goTo()
export function HeroCarousel({
  banners = BANNERS,
  intervalMs = 5000,
}: HeroCarouselProps) {
  const [index, setIndex] = useState(0);
  const [hovered, setHovered] = useState(false); // mouse over or focus inside
  const [stopped, setStopped] = useState(false); // the user pressed Pause
  const reducedMotion = useReducedMotion();
  const swipeStartX = useRef<number | null>(null);
  const total = banners.length;

  // % total wraps around: after the last slide comes the first, before the first comes the last
  const goTo = (i: number) => setIndex((i + total) % total);
  const next = () => goTo(index + 1);
  const prev = () => goTo(index - 1);

  const playing = !hovered && !stopped && !reducedMotion && total > 1;
  useInterval(
    () => setIndex((i) => (i + 1) % total),
    playing ? intervalMs : null,
  );

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'ArrowRight') next();
    if (e.key === 'ArrowLeft') prev();
  };
  const onPointerDown = (e: PointerEvent) => {
    swipeStartX.current = e.clientX;
  };
  const onPointerUp = (e: PointerEvent) => {
    if (swipeStartX.current === null) return;
    const moved = e.clientX - swipeStartX.current;
    swipeStartX.current = null;
    if (moved <= -SWIPE_PX) next(); // finger moved left → next slide
    if (moved >= SWIPE_PX) prev();
  };

  if (total === 0) return null;

  return (
    <section
      aria-roledescription="carousel"
      aria-label="Today's offers"
      className="relative overflow-hidden rounded-card shadow-card"
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      onFocus={() => setHovered(true)}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) setHovered(false); // focus left the whole carousel
      }}
      onKeyDown={onKeyDown}
    >
      {/* The track: every slide in one row, moved left by whole slide widths */}
      <div
        className="flex touch-pan-y transition-transform duration-500 ease-out select-none motion-reduce:transition-none"
        style={{ transform: `translateX(-${index * 100}%)` }}
        onPointerDown={onPointerDown}
        onPointerUp={onPointerUp}
        onPointerCancel={() => (swipeStartX.current = null)}
        aria-live={playing ? 'off' : 'polite'} // announce slide changes only when the user changes them
      >
        {banners.map((banner, i) => (
          <HeroSlide
            key={banner.id}
            banner={banner}
            position={i + 1}
            total={total}
            active={i === index}
          />
        ))}
      </div>

      {/* Arrows: laptop only. On phones people swipe. */}
      <button
        type="button"
        onClick={prev}
        aria-label="Previous slide"
        className="absolute top-1/2 left-3 hidden -translate-y-1/2 rounded-full bg-white/80 p-2 text-ink shadow-card hover:bg-white md:block"
      >
        <ChevronLeftIcon />
      </button>
      <button
        type="button"
        onClick={next}
        aria-label="Next slide"
        className="absolute top-1/2 right-3 hidden -translate-y-1/2 rounded-full bg-white/80 p-2 text-ink shadow-card hover:bg-white md:block"
      >
        <ChevronRightIcon />
      </button>
      {/* Dots: one per slide, the active one is wide */}
      <div className="absolute inset-x-0 bottom-3 flex items-center justify-center gap-2">
        {banners.map((banner, i) => (
          <button
            key={banner.id}
            type="button"
            onClick={() => goTo(i)}
            aria-label={`Go to slide ${i + 1}`}
            aria-current={i === index}
            className={cn(
              'h-2 rounded-full bg-white transition-all',
              i === index ? 'w-6' : 'w-2 opacity-50 hover:opacity-80',
            )}
          />
        ))}
        <button
          type="button"
          onClick={() => setStopped((s) => !s)}
          aria-label={stopped ? 'Play slides' : 'Pause slides'}
          className="ml-2 rounded-full bg-black/30 p-1 text-white hover:bg-black/50"
        >
          {stopped ? <PlayIcon /> : <PauseIcon />}
        </button>
      </div>
    </section>
  );
}
