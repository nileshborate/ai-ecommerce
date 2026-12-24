import { useParams } from 'react-router';
import { useProducts } from '@/api/queries';
import { ProductGrid } from '@/components/product/ProductGrid';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { PlaceholderPage } from './PlaceholderPage';

// Episode 041: /c/:slug, e.g. /c/electronics. useParams reads ":slug" from the URL.
// Episode 044: the products now show as ProductCards in a grid.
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
      {isPending && <ProductGrid loading />}
      {error && <ErrorMessage error={error} onRetry={() => void refetch()} />}
      {data && (
        <>
          <p className="text-body font-semibold">
            {data.total} products in this category
          </p>
          <ProductGrid products={data.items} />
        </>
      )}
    </PlaceholderPage>
  );
}
