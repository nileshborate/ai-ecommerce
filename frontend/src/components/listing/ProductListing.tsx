import { useState, type ReactNode } from 'react';
import { useProductFacets, useProducts } from '@/api/queries';
import type { ProductQuery } from '@/api/types';
import { Container } from '@/components/layout/Container';
import { ProductGrid } from '@/components/product/ProductGrid';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import {
  toFacetsQuery,
  toProductQuery,
} from '@/features/listing/listingFilters';
import { useListingFilters } from '@/features/listing/useListingFilters';
import { cn } from '@/lib/cn';
import { ActiveFilters } from './ActiveFilters';
import { FilterDrawer } from './FilterDrawer';
import { FilterSidebar } from './FilterSidebar';
import { Pagination } from './Pagination';
import { SortBar } from './SortBar';

interface ProductListingProps {
  title: string;
  base: ProductQuery; // what the page is about: { category: 'electronics' } or { q: 'yoga' }
  noResults?: ReactNode; // Episode 048: shown when NOTHING matches and no filter is on
}

// Episode 045: THE listing page. The category page and the search page both use it;
// they only give a different title and base query.
//   laptop: filters on the left (sticky), sort bar + grid + pages on the right
//   phone:  a "Filters" button opens the same filters in a drawer
export function ProductListing({
  title,
  base,
  noResults,
}: ProductListingProps) {
  const { filters, update, toggleBrand, clearAll, activeCount } =
    useListingFilters();
  const [drawerOpen, setDrawerOpen] = useState(false);

  const products = useProducts(toProductQuery(filters, base));
  const facets = useProductFacets(toFacetsQuery(filters, base));
  const data = products.data;

  const goToPage = (page: number) => {
    update({ page });
    // back to the top of the list, smooth unless the user asked for less motion
    const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)')
      .matches;
    window.scrollTo({ top: 0, behavior: smooth ? 'smooth' : 'auto' });
  };

  const sidebar = (heading: boolean) => (
    <FilterSidebar
      facets={facets.data}
      filters={filters}
      activeCount={activeCount}
      update={update}
      toggleBrand={toggleBrand}
      clearAll={clearAll}
      heading={heading}
    />
  );

  return (
    <Container className="py-6">
      <h1 className="mb-4 text-title font-bold">{title}</h1>

      <div className="grid gap-6 lg:grid-cols-[16rem_1fr]">
        {/* laptop: the sidebar stays in view while the grid scrolls (sticky) */}
        <aside className="hidden lg:block">
          <Card className="sticky top-24 max-h-[calc(100dvh-7rem)] overflow-y-auto px-4">
            {sidebar(true)}
          </Card>
        </aside>

        <section className="flex min-w-0 flex-col gap-4" aria-label="Products">
          <SortBar
            total={data?.total}
            page={filters.page}
            sort={filters.sort}
            activeCount={activeCount}
            onSort={(sort) => update({ sort })}
            onOpenFilters={() => setDrawerOpen(true)}
          />
          <ActiveFilters
            filters={filters}
            update={update}
            toggleBrand={toggleBrand}
            clearAll={clearAll}
          />

          {products.error && (
            <ErrorMessage
              error={products.error}
              onRetry={() => void products.refetch()}
            />
          )}
          {products.isPending && <ProductGrid loading />}

          {/* Episode 048: no filter is on, yet nothing matches → the search itself found nothing */}
          {data && data.total === 0 && activeCount === 0 && noResults}

          {data && data.total === 0 && (activeCount > 0 || !noResults) && (
            <Card className="flex flex-col items-center gap-3 p-10 text-center">
              <p className="text-body font-semibold">
                No products match these filters.
              </p>
              <Button variant="outline" onClick={clearAll}>
                Clear filters
              </Button>
            </Card>
          )}

          {data && data.total > 0 && (
            // while the next page loads, the old one stays (keepPreviousData) but fades a little
            <div
              className={cn(
                'transition-opacity',
                products.isPlaceholderData && 'opacity-60',
              )}
              aria-busy={products.isFetching}
            >
              <ProductGrid products={data.items} />
            </div>
          )}

          {data && (
            <Pagination
              page={filters.page}
              pages={data.pages}
              onPage={goToPage}
            />
          )}
        </section>
      </div>

      {/* phone: the same filters in a drawer */}
      <FilterDrawer
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        footer={
          <Button className="w-full" onClick={() => setDrawerOpen(false)}>
            {data ? `Show ${data.total} products` : 'Show products'}
          </Button>
        }
      >
        {sidebar(false)}
      </FilterDrawer>
    </Container>
  );
}
