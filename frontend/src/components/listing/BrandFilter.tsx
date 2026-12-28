import { useState } from 'react';
import type { BrandCount } from '@/api/types';

const VISIBLE = 6; // like Amazon: a few brands, then "+ 4 more"

interface BrandFilterProps {
  brands: BrandCount[]; // from the facets, most products first
  selected: string[];
  onToggle: (brand: string) => void;
}

// Episode 045: one checkbox per brand, with the number of products next to it.
// Checkboxes (not radio buttons): you can pick several brands — Boat OR Sony.
export function BrandFilter({ brands, selected, onToggle }: BrandFilterProps) {
  const [showAll, setShowAll] = useState(false);

  // A brand from the URL that has no products with the other filters still shows (with 0),
  // otherwise you could never untick it.
  const missing = selected
    .filter(
      (s) => !brands.some((b) => b.name.toLowerCase() === s.toLowerCase()),
    )
    .map((name) => ({ name, product_count: 0 }));
  const all = [...brands, ...missing];
  const visible = showAll ? all : all.slice(0, VISIBLE);

  if (all.length === 0)
    return <p className="text-caption text-muted">No brands</p>;

  return (
    <div className="flex flex-col gap-1">
      {visible.map((b) => {
        const checked = selected.some(
          (s) => s.toLowerCase() === b.name.toLowerCase(),
        );
        return (
          <label
            key={b.name}
            className="flex min-h-9 cursor-pointer items-center gap-2.5 rounded-md px-1 text-body hover:bg-page"
          >
            <input
              type="checkbox"
              checked={checked}
              onChange={() => onToggle(b.name)}
              className="size-4 accent-brand-600"
            />
            <span className="flex-1">{b.name}</span>
            <span className="text-caption text-muted">{b.product_count}</span>
          </label>
        );
      })}
      {all.length > VISIBLE && (
        <button
          type="button"
          onClick={() => setShowAll((v) => !v)}
          className="self-start px-1 py-1 text-caption font-semibold text-brand-600 hover:underline"
        >
          {showAll ? 'Show less' : `+ ${all.length - VISIBLE} more`}
        </button>
      )}
    </div>
  );
}
