import type { ReactNode } from 'react';
import type { ProductFacets } from '@/api/types';
import { Skeleton } from '@/components/ui/Skeleton';
import {
  DISCOUNT_OPTIONS,
  RATING_OPTIONS,
  type ListingFilters,
} from '@/features/listing/listingFilters';
import { BrandFilter } from './BrandFilter';
import { ChoiceFilter } from './ChoiceFilter';
import { PriceFilter } from './PriceFilter';

interface FilterSidebarProps {
  facets?: ProductFacets;
  filters: ListingFilters;
  activeCount: number;
  update: (patch: Partial<ListingFilters>) => void;
  toggleBrand: (brand: string) => void;
  clearAll: () => void;
  heading?: boolean; // false inside the drawer: the drawer has its own title
}

// Episode 045: all filters in one column. The same component is used twice:
// in the sidebar on laptops and inside the drawer on phones.
export function FilterSidebar({
  facets,
  filters,
  activeCount,
  update,
  toggleBrand,
  clearAll,
  heading = true,
}: FilterSidebarProps) {
  if (!facets) {
    return (
      <div className="flex flex-col gap-3" aria-hidden="true">
        {Array.from({ length: 6 }, (_, i) => (
          <Skeleton key={i} className="h-6 w-full" />
        ))}
      </div>
    );
  }

  const bounds =
    facets.min_price !== null && facets.max_price !== null
      ? {
          min: Math.floor(Number(facets.min_price)),
          max: Math.ceil(Number(facets.max_price)),
        }
      : null;

  return (
    <div className="flex flex-col divide-y divide-line">
      {(heading || activeCount > 0) && (
        <div className="flex min-h-10 items-center justify-between py-2">
          {heading && <h2 className="text-body font-bold">Filters</h2>}
          {activeCount > 0 && (
            <button
              type="button"
              onClick={clearAll}
              className="text-caption font-semibold text-brand-600 hover:underline"
            >
              Clear all ({activeCount})
            </button>
          )}
        </div>
      )}

      <Section title="Price">
        {bounds ? (
          <PriceFilter
            // a new key = a fresh slider when the range or the URL changes from outside (Clear all, Back)
            key={`${bounds.min}-${bounds.max}-${filters.min_price}-${filters.max_price}`}
            bounds={bounds}
            value={{ min: filters.min_price, max: filters.max_price }}
            onCommit={(min, max) => update({ min_price: min, max_price: max })}
          />
        ) : (
          <p className="text-caption text-muted">No products</p>
        )}
      </Section>

      <Section title="Brand">
        <BrandFilter
          brands={facets.brands}
          selected={filters.brand}
          onToggle={toggleBrand}
        />
      </Section>

      <Section title="Customer rating">
        <ChoiceFilter
          options={RATING_OPTIONS.map((r) => ({
            value: r,
            label: `${r}★ & up`,
          }))}
          value={filters.min_rating}
          onChange={(v) => update({ min_rating: v })}
        />
      </Section>

      <Section title="Discount">
        <ChoiceFilter
          options={DISCOUNT_OPTIONS.map((d) => ({
            value: d,
            label: `${d}% or more`,
          }))}
          value={filters.min_discount}
          onChange={(v) => update({ min_discount: v })}
        />
      </Section>

      <Section title="Availability">
        <label className="flex min-h-9 cursor-pointer items-center gap-2.5 px-1 text-body">
          <input
            type="checkbox"
            checked={filters.in_stock === true}
            onChange={(e) =>
              update({ in_stock: e.target.checked || undefined })
            }
            className="size-4 accent-brand-600"
          />
          Hide out of stock
        </label>
      </Section>
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-2 py-4">
      <h3 className="text-caption font-bold tracking-wide text-muted uppercase">
        {title}
      </h3>
      {children}
    </section>
  );
}
