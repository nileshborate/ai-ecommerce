import { useSimilarProducts } from '@/api/queries';
import { ProductRail, RailItem } from '@/components/home/ProductRail';
import { ProductCard } from '@/components/product/ProductCard';

// Episode 047: the homepage row (Episode 043) again, filled with GET .../similar.
// Nothing similar (or the request failed)? The row simply is not there.
export function SimilarProducts({ productId }: { productId: number }) {
  const { data, isPending, isError } = useSimilarProducts(productId);
  if (isError || data?.length === 0) return null;

  return (
    <ProductRail title="Similar products" loading={isPending}>
      {data?.map((p) => (
        <RailItem key={p.id}>
          <ProductCard product={p} />
        </RailItem>
      ))}
    </ProductRail>
  );
}
