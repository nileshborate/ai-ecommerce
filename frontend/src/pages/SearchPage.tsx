import { Link, useSearchParams } from 'react-router';
import { useProducts } from '@/api/queries';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Skeleton } from '@/components/ui/Skeleton';
import { PlaceholderPage } from './PlaceholderPage';

// The full search page (filters, suggestions) comes in Episode 048.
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
      {valid && isPending && <Skeleton className="h-24 w-full max-w-md" />}
      {valid && error && (
        <ErrorMessage error={error} onRetry={() => void refetch()} />
      )}
      {valid && data && (
        <>
          <p className="text-body font-semibold">{data.total} products found</p>
          <ul className="list-disc pl-5 text-body">
            {data.items.map((product) => (
              <li key={product.id}>{product.name}</li>
            ))}
          </ul>
        </>
      )}
      <Link to="/search?q=yoga" className="text-caption text-muted">
        Example: /search?q=yoga
      </Link>
    </PlaceholderPage>
  );
}
