import { useEffect } from 'react';
import { useHome } from '@/api/queries';
import { ProductCard } from '@/components/product/ProductCard';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { BrandStrip } from './BrandStrip';
import { Countdown } from './Countdown';
import { ProductRail, RailItem } from './ProductRail';

// Episode 043: everything below the hero, from ONE request: GET /api/v1/home.
// Episode 044: the rows show the reusable ProductCard.
export function HomeSections() {
  const { data, error, isPending, refetch, dataUpdatedAt } = useHome();

  // When the deals end (midnight), ask the server for the new ones.
  const endsAt = data?.deals.ends_at;
  useEffect(() => {
    if (!endsAt) return;
    const ms = Date.parse(endsAt) - Date.now() + 2000; // 2 s after the end
    const id = window.setTimeout(() => void refetch(), Math.max(ms, 0));
    return () => window.clearTimeout(id);
  }, [endsAt, refetch]);

  if (error)
    return <ErrorMessage error={error} onRetry={() => void refetch()} />;

  if (isPending) {
    return (
      <>
        <ProductRail title="Deals of the Day" loading />
        <ProductRail title="Best Sellers" loading />
      </>
    );
  }

  return (
    <>
      <ProductRail
        title="Deals of the Day"
        action={
          <Countdown
            endsAt={data.deals.ends_at}
            serverTime={data.server_time}
            receivedAt={dataUpdatedAt}
          />
        }
      >
        {data.deals.items.map((p) => (
          <RailItem key={p.id}>
            <ProductCard product={p} showDeal />
          </RailItem>
        ))}
      </ProductRail>

      <ProductRail title="Best Sellers">
        {data.best_sellers.map((p) => (
          <RailItem key={p.id}>
            <ProductCard product={p} />
          </RailItem>
        ))}
      </ProductRail>

      <ProductRail title="New Arrivals">
        {data.new_arrivals.map((p) => (
          <RailItem key={p.id}>
            <ProductCard product={p} />
          </RailItem>
        ))}
      </ProductRail>

      <BrandStrip brands={data.top_brands} />
    </>
  );
}
