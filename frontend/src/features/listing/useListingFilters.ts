import { useCallback, useMemo } from 'react';
import { useSearchParams } from 'react-router';
import {
  countActive,
  DEFAULT_SORT,
  parseFilters,
  writeFilters,
  type ListingFilters,
} from './listingFilters';

// Episode 045: read the filters from the URL and change them by changing the URL.
// The URL is the ONE source of truth: there is no copy in useState that could get out of sync.
export function useListingFilters() {
  const [params, setParams] = useSearchParams();
  const filters = useMemo(() => parseFilters(params), [params]);

  // Any filter change goes back to page 1 (page 3 of a new, shorter list may not exist).
  // Only an explicit { page } keeps the page.
  const update = useCallback(
    (patch: Partial<ListingFilters>) => {
      setParams((current) =>
        writeFilters({ ...parseFilters(current), page: 1, ...patch }, current),
      );
    },
    [setParams],
  );

  const toggleBrand = useCallback(
    (brand: string) => {
      const has = filters.brand.includes(brand);
      update({
        brand: has
          ? filters.brand.filter((b) => b !== brand)
          : [...filters.brand, brand],
      });
    },
    [filters.brand, update],
  );

  // Clear the filters, keep the sort (and ?q= on the search page).
  const clearAll = useCallback(
    () =>
      update({
        brand: [],
        min_price: undefined,
        max_price: undefined,
        min_rating: undefined,
        min_discount: undefined,
        in_stock: undefined,
      }),
    [update],
  );

  return {
    filters,
    update,
    toggleBrand,
    clearAll,
    activeCount: countActive(filters),
    isDefaultSort: filters.sort === DEFAULT_SORT,
  };
}
