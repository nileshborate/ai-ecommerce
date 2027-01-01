import {
  keepPreviousData,
  useInfiniteQuery,
  useQuery,
} from '@tanstack/react-query';
import { api, unwrap } from './client';
import { ApiError } from './errors';
import type { ProductQuery, ReviewSort } from './types';

// Query keys in one place, so the same data always has the same key (= one cache entry).
export const queryKeys = {
  products: (query: ProductQuery) => ['products', 'list', query] as const,
  product: (id: number) => ['products', 'detail', id] as const,
  categories: () => ['categories'] as const,
  categoryTree: () => ['categories', 'tree'] as const,
  home: () => ['home'] as const,
  facets: (query: ProductQuery) => ['products', 'facets', query] as const,
  offers: (id: number) => ['products', 'detail', id, 'offers'] as const,
  similar: (id: number) => ['products', 'detail', id, 'similar'] as const, // Episode 047
  byIds: (ids: number[]) => ['products', 'by-ids', ids] as const, // Episode 047
  suggestions: (q: string) => ['search', 'suggestions', q] as const, // Episode 048
  searchHelp: () => ['search', 'help'] as const, // Episode 048
  // Episode 049: everything about one product's reviews starts with ['reviews', id]
  reviews: (id: number, sort: ReviewSort, rating: number | null) =>
    ['reviews', id, 'list', sort, rating] as const,
  reviewSummary: (id: number) => ['reviews', id, 'summary'] as const,
  reviewPhotos: (id: number) => ['reviews', id, 'photos'] as const, // Episode 050

  delivery: (id: number, pincode: string) =>
    ['products', 'detail', id, 'delivery', pincode] as const,
};

// GET /api/v1/products: a page of products. The answer type comes from the OpenAPI spec.
export function useProducts(query: ProductQuery = {}) {
  return useQuery({
    queryKey: queryKeys.products(query),
    queryFn: ({ signal }) =>
      unwrap(api.GET('/api/v1/products', { params: { query }, signal })),
    placeholderData: keepPreviousData, // keep the old page on screen while the next one loads
  });
}

// GET /api/v1/products/{product_id}
// Episode 046: id null (a bad URL) = do not ask the server at all.
export function useProduct(id: number | null) {
  return useQuery({
    queryKey: queryKeys.product(id ?? 0),
    enabled: id !== null,
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}', {
          params: { path: { product_id: id ?? 0 } },
          signal,
        }),
      ),
    retry: (count, error) =>
      !(error instanceof ApiError && error.status === 404) && count < 2, // 404 will not change: do not retry
  });
}

// GET /api/v1/categories: changes rarely, so it stays fresh for 5 minutes.
export function useCategories() {
  return useQuery({
    queryKey: queryKeys.categories(),
    queryFn: ({ signal }) => unwrap(api.GET('/api/v1/categories', { signal })),
    staleTime: 5 * 60_000,
  });
}

// GET /api/v1/categories/tree: parents with their children, for the menus (Episode 041).
export function useCategoryTree() {
  return useQuery({
    queryKey: queryKeys.categoryTree(),
    queryFn: ({ signal }) =>
      unwrap(api.GET('/api/v1/categories/tree', { signal })),
    staleTime: 5 * 60_000,
  });
}

// Episode 043: GET /api/v1/home — deals, best sellers, new arrivals and top brands in ONE request.
// Fresh for 1 minute: the homepage is visited often, the numbers change slowly.
export function useHome() {
  return useQuery({
    queryKey: queryKeys.home(),
    queryFn: ({ signal }) => unwrap(api.GET('/api/v1/home', { signal })),
    staleTime: 60_000,
  });
}

// Episode 045: GET /api/v1/products/facets — the brand list with counts and the price range
// for the filter sidebar. Same filters as the list; the old answer stays while the new one loads.
export function useProductFacets(query: ProductQuery = {}) {
  return useQuery({
    queryKey: queryKeys.facets(query),
    queryFn: ({ signal }) =>
      unwrap(api.GET('/api/v1/products/facets', { params: { query }, signal })),
    placeholderData: keepPreviousData,
    staleTime: 60_000,
  });
}

// Episode 046: GET /api/v1/products/{id}/offers — the offers box on the product page.
export function useProductOffers(id: number) {
  return useQuery({
    queryKey: queryKeys.offers(id),
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}/offers', {
          params: { path: { product_id: id } },
          signal,
        }),
      ),
    staleTime: 5 * 60_000,
  });
}

// Episode 046: GET /api/v1/products/{id}/delivery?pincode=411039 — runs only when
// the shopper pressed Check with a valid pincode (pincode null = not asked yet).
export function useDeliveryEstimate(id: number, pincode: string | null) {
  return useQuery({
    queryKey: queryKeys.delivery(id, pincode ?? ''),
    enabled: pincode !== null,
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}/delivery', {
          params: {
            path: { product_id: id },
            query: { pincode: pincode ?? '' },
          },
          signal,
        }),
      ),
    staleTime: 10 * 60_000,
    retry: false, // a 422 (bad pincode) will not fix itself
  });
}

// Episode 047: GET /api/v1/products/{id}/similar — same category, closest price first.
export function useSimilarProducts(id: number) {
  return useQuery({
    queryKey: queryKeys.similar(id),
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}/similar', {
          params: { path: { product_id: id }, query: { limit: 8 } },
          signal,
        }),
      ),
    staleTime: 5 * 60_000,
  });
}

// Episode 047: GET /api/v1/products/by-ids?ids=12&ids=7 — Recently Viewed in ONE request.
// The browser keeps only the ids; prices and stock always come fresh from the server.
export function useProductsByIds(ids: number[]) {
  return useQuery({
    queryKey: queryKeys.byIds(ids),
    enabled: ids.length > 0, // nothing viewed yet: no request
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/by-ids', {
          params: { query: { ids } },
          signal,
        }),
      ),
    placeholderData: keepPreviousData, // a new id in front: the old row stays until the new one arrives
  });
}

// Episode 048: GET /api/v1/search/suggestions?q=sam — the dropdown under the search box.
// q is ALREADY debounced by the caller. Under 2 characters: no request at all.
// Each text is cached: typing "sam" → "sams" → Backspace → "sam" again is instant (no request).
export function useSearchSuggestions(q: string) {
  const query = q.trim();
  return useQuery({
    queryKey: queryKeys.suggestions(query.toLowerCase()),
    enabled: query.length >= 2,
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/search/suggestions', {
          params: { query: { q: query, limit: 5 } },
          signal, // an old request still running is cancelled when the text changes
        }),
      ),
    staleTime: 60_000,
    placeholderData: keepPreviousData, // the old list stays while the new one loads (no flicker)
  });
}

// Episode 048: GET /api/v1/search/help — popular categories + best sellers for "no results".
export function useSearchHelp() {
  return useQuery({
    queryKey: queryKeys.searchHelp(),
    queryFn: ({ signal }) => unwrap(api.GET('/api/v1/search/help', { signal })),
    staleTime: 5 * 60_000,
  });
}

// Episode 049: GET /api/v1/products/{id}/reviews/summary — average, count and the 5 star bars.
export function useReviewSummary(productId: number) {
  return useQuery({
    queryKey: queryKeys.reviewSummary(productId),
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}/reviews/summary', {
          params: { path: { product_id: productId } },
          signal,
        }),
      ),
  });
}

export const REVIEWS_PAGE_SIZE = 5;

// Episode 049: GET /api/v1/products/{id}/reviews — "Show more reviews" loads the next page
// and ADDS it under the others. useInfiniteQuery keeps all loaded pages in one list:
//   data.pages = [page 1, page 2, ...]   fetchNextPage() loads the next one.
export function useReviews(
  productId: number,
  sort: ReviewSort,
  rating: number | null,
) {
  return useInfiniteQuery({
    queryKey: queryKeys.reviews(productId, sort, rating),
    initialPageParam: 1,
    queryFn: ({ pageParam, signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}/reviews', {
          params: {
            path: { product_id: productId },
            query: {
              sort,
              page: pageParam,
              size: REVIEWS_PAGE_SIZE,
              ...(rating ? { rating } : {}), // no star filter → no parameter at all
            },
          },
          signal,
        }),
      ),
    // undefined = there is no next page → hasNextPage is false → no "Show more" button
    getNextPageParam: (last) =>
      last.page < last.pages ? last.page + 1 : undefined,
    placeholderData: keepPreviousData, // a new sort: the old list stays until the new one arrives
  });
}

// Episode 050: GET /api/v1/products/{id}/review-photos — approved customer photos, newest first.
export function useReviewPhotos(productId: number) {
  return useQuery({
    queryKey: queryKeys.reviewPhotos(productId),
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}/review-photos', {
          params: { path: { product_id: productId } },
          signal,
        }),
      ),
  });
}
