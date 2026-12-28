import { useId } from 'react';
import type { ProductSort } from '@/api/types';
import { FilterIcon } from '@/components/ui/icons';
import { PAGE_SIZE, SORT_OPTIONS } from '@/features/listing/listingFilters';

interface SortBarProps {
  total?: number;
  page: number;
  sort: ProductSort;
  activeCount: number;
  onSort: (sort: ProductSort) => void;
  onOpenFilters: () => void; // phones only: opens the filter drawer
}

// Episode 045: "Showing 13–24 of 37 products" + the Sort by menu (+ the Filters button on phones).
export function SortBar({
  total,
  page,
  sort,
  activeCount,
  onSort,
  onOpenFilters,
}: SortBarProps) {
  const id = useId();
  const from = total ? (page - 1) * PAGE_SIZE + 1 : 0;
  const to = total ? Math.min(page * PAGE_SIZE, total) : 0;

  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <p className="text-body text-muted" aria-live="polite">
        {total === undefined
          ? 'Loading…'
          : total === 0
            ? 'No products'
            : `Showing ${from}–${to} of ${total} products`}
      </p>

      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={onOpenFilters}
          className="relative flex h-10 items-center gap-2 rounded-lg border border-line bg-surface px-3 text-body font-semibold lg:hidden"
        >
          <FilterIcon /> Filters
          {activeCount > 0 && (
            <span className="grid size-5 place-items-center rounded-full bg-brand-600 text-caption text-white">
              {activeCount}
            </span>
          )}
        </button>

        <label htmlFor={id} className="hidden text-body text-muted sm:inline">
          Sort by
        </label>
        {/* a native <select>: on phones it opens the system picker, keyboard works for free */}
        <select
          id={id}
          value={sort}
          onChange={(e) => onSort(e.target.value as ProductSort)}
          className="h-10 rounded-lg border border-line bg-surface px-3 text-body font-semibold focus:border-brand-600 focus:outline-none"
        >
          {SORT_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>
              {o.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
