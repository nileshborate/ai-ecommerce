import { useProductsByIds } from '@/api/queries';
import { ProductRail, RailItem } from '@/components/home/ProductRail';
import { ProductCard } from '@/components/product/ProductCard';
import {
  clearRecentlyViewed,
  useRecentlyViewed,
} from '@/features/recent/useRecentlyViewed';

// Episode 047: the products you looked at before — without the one on the screen now.
export function RecentlyViewed({ currentId }: { currentId?: number }) {
  const ids = useRecentlyViewed().filter((id) => id !== currentId);
  const { data, isPending } = useProductsByIds(ids);

  if (ids.length === 0) return null; // first product ever viewed: no row

  return (
    <ProductRail
      title="Recently viewed"
      loading={isPending}
      action={
        <button
          type="button"
          onClick={clearRecentlyViewed}
          className="text-caption font-semibold text-brand-600 hover:underline"
        >
          Clear
        </button>
      }
    >
      {data?.map((p) => (
        <RailItem key={p.id}>
          <ProductCard product={p} />
        </RailItem>
      ))}
    </ProductRail>
  );
}
