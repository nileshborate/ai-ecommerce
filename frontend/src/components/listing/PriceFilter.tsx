import { useState } from 'react';
import { formatPrice } from '@/lib/format';

interface PriceFilterProps {
  bounds: { min: number; max: number }; // cheapest and most expensive product (from the facets)
  value: { min?: number; max?: number }; // the filter in the URL
  onCommit: (min: number | undefined, max: number | undefined) => void;
}

// Episode 045: a price slider with TWO thumbs (min and max).
// While you drag, only this component re-renders (local state).
// The URL — and so the API — changes once, when you let go: no request for every pixel.
export function PriceFilter({ bounds, value, onCommit }: PriceFilterProps) {
  const [lo, setLo] = useState(clamp(value.min ?? bounds.min, bounds));
  const [hi, setHi] = useState(clamp(value.max ?? bounds.max, bounds));

  if (bounds.min >= bounds.max)
    return (
      <p className="text-caption text-muted">
        One price only: {formatPrice(bounds.min)}
      </p>
    );

  // The thumb at the very end means "no limit", so we leave it out of the URL.
  const commit = () =>
    onCommit(
      lo > bounds.min ? lo : undefined,
      hi < bounds.max ? hi : undefined,
    );
  const percent = (n: number) =>
    ((n - bounds.min) / (bounds.max - bounds.min)) * 100;

  return (
    <div className="flex flex-col gap-3">
      <p className="text-body font-semibold" aria-live="polite">
        {formatPrice(lo)} – {formatPrice(hi)}
      </p>

      <div className="relative h-6">
        {/* the grey track, and the blue part between the two thumbs */}
        <div className="absolute top-1/2 h-1.5 w-full -translate-y-1/2 rounded-full bg-line" />
        <div
          className="absolute top-1/2 h-1.5 -translate-y-1/2 rounded-full bg-brand-600"
          style={{ left: `${percent(lo)}%`, right: `${100 - percent(hi)}%` }}
        />
        {/* two real <input type="range"> on top of each other: keyboard and screen readers work for free */}
        <input
          type="range"
          aria-label="Minimum price"
          min={bounds.min}
          max={bounds.max}
          value={lo}
          onChange={(e) => setLo(Math.min(Number(e.target.value), hi))} // never past the max thumb
          onPointerUp={commit}
          onKeyUp={commit}
          className={THUMB}
        />
        <input
          type="range"
          aria-label="Maximum price"
          min={bounds.min}
          max={bounds.max}
          value={hi}
          onChange={(e) => setHi(Math.max(Number(e.target.value), lo))}
          onPointerUp={commit}
          onKeyUp={commit}
          className={THUMB}
        />
      </div>

      <div className="flex justify-between text-caption text-muted">
        <span>{formatPrice(bounds.min)}</span>
        <span>{formatPrice(bounds.max)}</span>
      </div>
    </div>
  );
}
function clamp(n: number, { min, max }: { min: number; max: number }) {
  return Math.min(Math.max(n, min), max);
}

// The input itself is invisible and lets clicks through (pointer-events-none);
// only its round thumb catches the pointer. That is how two sliders share one track.
const THUMB = [
  'pointer-events-none absolute inset-0 w-full appearance-none bg-transparent',
  '[&::-webkit-slider-thumb]:pointer-events-auto [&::-webkit-slider-thumb]:size-5 [&::-webkit-slider-thumb]:cursor-pointer',
  '[&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:border-2',
  '[&::-webkit-slider-thumb]:border-brand-600 [&::-webkit-slider-thumb]:bg-white [&::-webkit-slider-thumb]:shadow-card',
  '[&::-moz-range-thumb]:pointer-events-auto [&::-moz-range-thumb]:size-5 [&::-moz-range-thumb]:cursor-pointer',
  '[&::-moz-range-thumb]:rounded-full [&::-moz-range-thumb]:border-2 [&::-moz-range-thumb]:border-brand-600 [&::-moz-range-thumb]:bg-white',
  'focus-visible:outline-none focus-visible:[&::-webkit-slider-thumb]:ring-4 focus-visible:[&::-webkit-slider-thumb]:ring-brand-100',
].join(' ');
