import type { ProductQuery, ProductSort } from '@/api/types';

// Episode 045: the listing page keeps ALL its filters in the URL:
//   /c/electronics?brand=Boat&brand=Sony&min_price=500&sort=price_asc&page=2
// Why the URL and not useState? Reload keeps them, Back undoes the last filter,
// and you can share the link: your friend sees exactly the same list.
// This file only converts URL <-> filters (pure functions, no React), so it is easy to test.

export const PAGE_SIZE = 12;

export const SORT_OPTIONS: { value: ProductSort; label: string }[] = [
  { value: 'popularity', label: 'Popularity' },
  { value: 'newest', label: 'Newest first' },
  { value: 'price_asc', label: 'Price: low to high' },
  { value: 'price_desc', label: 'Price: high to low' },
  { value: 'rating', label: 'Customer rating' },
  { value: 'discount', label: 'Biggest discount' },
];
export const DEFAULT_SORT: ProductSort = 'popularity';

export const RATING_OPTIONS = [4, 3, 2]; // "4★ & up"
export const DISCOUNT_OPTIONS = [50, 40, 25, 10]; // "50% or more"

export interface ListingFilters {
  brand: string[];
  min_price?: number;
  max_price?: number;
  min_rating?: number;
  min_discount?: number;
  in_stock?: boolean;
  sort: ProductSort;
  page: number;
}

// The URL keys this page owns. Others (like ?q= on the search page) are left alone.
const KEYS = [
  'brand',
  'min_price',
  'max_price',
  'min_rating',
  'min_discount',
  'in_stock',
  'sort',
  'page',
];

// "abc", "-5" or "" in the URL must not break the page: bad values are simply ignored.
function positive(value: string | null): number | undefined {
  if (value === null || value.trim() === '') return undefined;
  const n = Number(value);
  return Number.isFinite(n) && n >= 0 ? n : undefined;
}

export function parseFilters(params: URLSearchParams): ListingFilters {
  const sort = params.get('sort');
  const page = positive(params.get('page'));
  return {
    brand: params.getAll('brand').filter(Boolean), // getAll: ?brand=Boat&brand=Sony → ['Boat', 'Sony']
    min_price: positive(params.get('min_price')),
    max_price: positive(params.get('max_price')),
    min_rating: positive(params.get('min_rating')),
    min_discount: positive(params.get('min_discount')),
    in_stock: params.get('in_stock') === 'true' ? true : undefined,
    sort: SORT_OPTIONS.some((o) => o.value === sort)
      ? (sort as ProductSort)
      : DEFAULT_SORT,
    page: page && page >= 1 ? Math.floor(page) : 1,
  };
}

// The other direction: filters → URL. Empty values and defaults are left out,
// so the address stays short: page 1 and the default sort are not written.
export function writeFilters(
  filters: ListingFilters,
  current: URLSearchParams,
): URLSearchParams {
  const next = new URLSearchParams(current);
  KEYS.forEach((key) => next.delete(key));
  filters.brand.forEach((b) => next.append('brand', b));
  if (filters.min_price !== undefined)
    next.set('min_price', String(filters.min_price));
  if (filters.max_price !== undefined)
    next.set('max_price', String(filters.max_price));
  if (filters.min_rating !== undefined)
    next.set('min_rating', String(filters.min_rating));
  if (filters.min_discount !== undefined)
    next.set('min_discount', String(filters.min_discount));
  if (filters.in_stock) next.set('in_stock', 'true');
  if (filters.sort !== DEFAULT_SORT) next.set('sort', filters.sort);
  if (filters.page > 1) next.set('page', String(filters.page));
  return next;
}

// Filters + the page's own base (category or search word) → the API query.
export function toProductQuery(
  filters: ListingFilters,
  base: ProductQuery,
): ProductQuery {
  return {
    ...base,
    brand: filters.brand.length ? filters.brand : undefined,
    min_price: filters.min_price,
    max_price: filters.max_price,
    min_rating: filters.min_rating,
    min_discount: filters.min_discount,
    in_stock: filters.in_stock,
    sort: filters.sort,
    page: filters.page,
    size: PAGE_SIZE,
  };
}

// The facets do not depend on sort or page: leaving them out means one cache entry
// for all pages and sorts of the same filters.
export function toFacetsQuery(
  filters: ListingFilters,
  base: ProductQuery,
): ProductQuery {
  const {
    sort: _sort,
    page: _page,
    size: _size,
    ...rest
  } = toProductQuery(filters, base);
  return rest;
}

export function countActive(filters: ListingFilters): number {
  return (
    filters.brand.length +
    (filters.min_price !== undefined || filters.max_price !== undefined
      ? 1
      : 0) +
    (filters.min_rating !== undefined ? 1 : 0) +
    (filters.min_discount !== undefined ? 1 : 0) +
    (filters.in_stock ? 1 : 0)
  );
}

// Episode 045: page numbers like 1 … 4 5 6 … 10: the first, the last, and the pages around this one.
export function pageItems(current: number, total: number): (number | '…')[] {
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1);
  const pages = new Set([1, total, current - 1, current, current + 1]);
  const sorted = [...pages]
    .filter((p) => p >= 1 && p <= total)
    .sort((a, b) => a - b);
  const items: (number | '…')[] = [];
  sorted.forEach((p, i) => {
    if (i > 0 && p - sorted[i - 1] > 1) items.push('…'); // a gap → three dots
    items.push(p);
  });
  return items;
}
