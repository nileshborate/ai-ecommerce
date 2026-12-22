import { Link, useSearchParams } from 'react-router';
import { useProducts } from '@/api/queries';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Skeleton } from '@/components/ui/Skeleton';
import { PlaceholderPage } from './PlaceholderPage';

// Episode 041: /search?q=... The word lives in the URL, so Back, reload and sharing work.
// The full search page (filters, suggestions) comes in Episode 048.
export function SearchPage() {
  const [params] = useSearchParams();
  const q = (params.get('q') ?? '').trim();
  const valid = q.length >= 2;
  const { data, error, isPending, refetch } = useProducts(
    valid ? { q, size: 8 } : { size: 1 },
  );

  return (
    <PlaceholderPage
      title={valid ? `Results for "${q}"` : 'Search'}
      episode="Episode 048 (full search)"
    >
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
