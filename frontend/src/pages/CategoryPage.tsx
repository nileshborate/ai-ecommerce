import { useParams } from 'react-router';
import { useProducts } from '@/api/queries';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Skeleton } from '@/components/ui/Skeleton';
import { PlaceholderPage } from './PlaceholderPage';

// Episode 041: /c/:slug, e.g. /c/electronics. useParams reads ":slug" from the URL.
// The real listing page with filters and the product grid comes in Episode 045.
export function CategoryPage() {
  const { slug = '' } = useParams();
  const { data, error, isPending, refetch } = useProducts({
    category: slug,
    size: 8,
  });

  return (
    <PlaceholderPage
      title={`Category: ${slug}`}
      episode="Episode 045 (listing page)"
    >
      {isPending && <Skeleton className="h-24 w-full max-w-md" />}
      {error && <ErrorMessage error={error} onRetry={() => void refetch()} />}
      {data && (
        <>
          <p className="text-body font-semibold">
            {data.total} products in this category
          </p>
          <ul className="list-disc pl-5 text-body">
            {data.items.map((product) => (
              <li key={product.id}>{product.name}</li>
            ))}
          </ul>
        </>
      )}
    </PlaceholderPage>
  );
}
