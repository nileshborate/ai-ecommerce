import { keepPreviousData, useQuery } from '@tanstack/react-query';
import { api, unwrap } from './client';
import type { ProductQuery } from './types';

// Query keys in one place, so the same data always has the same key (= one cache entry).
export const queryKeys = {
  products: (query: ProductQuery) => ['products', 'list', query] as const,
  product: (id: number) => ['products', 'detail', id] as const,
  categories: () => ['categories'] as const,
  categoryTree: () => ['categories', 'tree'] as const,
  home: () => ['home'] as const,
  facets: (query: ProductQuery) => ['products', 'facets', query] as const,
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
export function useProduct(id: number) {
  return useQuery({
    queryKey: queryKeys.product(id),
    queryFn: ({ signal }) =>
      unwrap(
        api.GET('/api/v1/products/{product_id}', {
          params: { path: { product_id: id } },
          signal,
        }),
      ),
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
