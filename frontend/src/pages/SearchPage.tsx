import { Link, useSearchParams } from 'react-router';
import { useProducts } from '@/api/queries';
import { ProductGrid } from '@/components/product/ProductGrid';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { PlaceholderPage } from './PlaceholderPage';

// Episode 041: /search?q=... The word lives in the URL, so Back, reload and sharing work.
// The full search page (filters, suggestions) comes in Episode 048.
// Episode 044: results show as ProductCards in a grid.
// Episode 043: /search?brand=Philips also works (the Top Brands links on the homepage).
export function SearchPage() {
  const [params] = useSearchParams();
  const q = (params.get('q') ?? '').trim();
  const brand = (params.get('brand') ?? '').trim();
  const valid = q.length >= 2 || brand.length > 0;
  const query = brand ? { brand, size: 8 } : { q, size: 8 };
  const { data, error, isPending, refetch } = useProducts(
    valid ? query : { size: 1 },
  );
  const title = brand
    ? `Brand: ${brand}`
    : valid
      ? `Results for "${q}"`
      : 'Search';

  return (
    <PlaceholderPage title={title} episode="Episode 048 (full search)">
      {!valid && (
        <p className="text-body">
          Type at least 2 characters in the search bar.
        </p>
      )}
      {valid && isPending && <ProductGrid loading />}
      {valid && error && (
        <ErrorMessage error={error} onRetry={() => void refetch()} />
      )}
      {valid && data && (
        <>
          <p className="text-body font-semibold">{data.total} products found</p>
          <ProductGrid products={data.items} />
        </>
      )}
      <Link to="/search?q=yoga" className="text-caption text-muted">
        Example: /search?q=yoga
      </Link>
    </PlaceholderPage>
  );
}
