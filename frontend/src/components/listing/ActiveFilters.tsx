import { CloseIcon } from '@/components/ui/icons';
import type { ListingFilters } from '@/features/listing/listingFilters';
import { formatPrice } from '@/lib/format';

interface ActiveFiltersProps {
  filters: ListingFilters;
  update: (patch: Partial<ListingFilters>) => void;
  toggleBrand: (brand: string) => void;
  clearAll: () => void;
}

// Episode 045: the chosen filters as small chips above the grid. × removes one.
// On a phone the sidebar is hidden, so this is how you SEE what is filtered.
export function ActiveFilters({
  filters,
  update,
  toggleBrand,
  clearAll,
}: ActiveFiltersProps) {
  const chips: { label: string; remove: () => void }[] = [
    ...filters.brand.map((b) => ({ label: b, remove: () => toggleBrand(b) })),
  ];
  if (filters.min_price !== undefined || filters.max_price !== undefined) {
    const label =
      filters.min_price !== undefined && filters.max_price !== undefined
        ? `${formatPrice(filters.min_price)} – ${formatPrice(filters.max_price)}`
        : filters.min_price !== undefined
          ? `Over ${formatPrice(filters.min_price)}`
          : `Under ${formatPrice(filters.max_price!)}`;
    chips.push({
      label,
      remove: () => update({ min_price: undefined, max_price: undefined }),
    });
  }
  if (filters.min_rating !== undefined)
    chips.push({
      label: `${filters.min_rating}★ & up`,
      remove: () => update({ min_rating: undefined }),
    });
  if (filters.min_discount !== undefined)
    chips.push({
      label: `${filters.min_discount}%+ off`,
      remove: () => update({ min_discount: undefined }),
    });
  if (filters.in_stock)
    chips.push({
      label: 'In stock',
      remove: () => update({ in_stock: undefined }),
    });

  if (chips.length === 0) return null;

  return (
    <ul
      className="flex flex-wrap items-center gap-2"
      aria-label="Active filters"
    >
      {chips.map((chip) => (
        <li key={chip.label}>
          <button
            type="button"
            onClick={chip.remove}
            aria-label={`Remove filter ${chip.label}`}
            className="flex h-8 items-center gap-1 rounded-full border border-brand-200 bg-brand-50 pr-2 pl-3 text-caption font-semibold text-brand-700 hover:border-brand-600 [&_svg]:size-4"
          >
            {chip.label}
            <CloseIcon />
          </button>
        </li>
      ))}
      <li>
        <button
          type="button"
          onClick={clearAll}
          className="px-2 text-caption font-semibold text-muted hover:text-ink"
        >
          Clear all
        </button>
      </li>
    </ul>
  );
}
