import { useState } from 'react';
import { useCategories, useProduct, useProducts } from '@/api/queries';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Price } from '@/components/ui/Price';
import { Rating } from '@/components/ui/Rating';
import { Skeleton } from '@/components/ui/Skeleton';

// Episode 040: real data through the typed client + React Query.
// The real product card and listing come in Episodes 044–045.

function LatestProducts() {
  const { data, error, isPending, isFetching, refetch } = useProducts({
    size: 8,
    sort: 'newest',
  });

  if (isPending) {
    return (
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {Array.from({ length: 8 }, (_, i) => (
          <Card key={i} className="flex flex-col gap-2 p-3">
            <Skeleton className="aspect-[4/3] w-full" />
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-4 w-1/3" />
          </Card>
        ))}
      </div>
    );
  }
  if (error)
    return <ErrorMessage error={error} onRetry={() => void refetch()} />;

  return (
    <div className="flex flex-col gap-2">
      <p className="text-caption text-muted">
        {data.items.length} of {data.total.toLocaleString('en-IN')} products{' '}
        {isFetching && '• refreshing…'}
      </p>
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {data.items.map((product) => (
          <Card key={product.id} className="flex flex-col gap-2 p-3">
            <div className="flex aspect-[4/3] items-center justify-center overflow-hidden rounded-lg bg-page">
              {product.main_image_url ? (
                <img
                  src={product.main_image_url}
                  alt={product.name}
                  className="size-full object-cover"
                  loading="lazy"
                />
              ) : (
                <span className="text-caption text-muted">No image</span>
              )}
            </div>
            <p className="line-clamp-2 text-body font-medium">{product.name}</p>
            <Rating
              value={Number(product.rating)}
              count={product.rating_count}
            />
            <Price price={product.price} mrp={product.mrp} />
            {!product.in_stock && (
              <span className="self-start">
                <Badge tone="danger">Out of stock</Badge>
              </span>
            )}
          </Card>
        ))}
      </div>
    </div>
  );
}

function Categories() {
  const { data, error } = useCategories();
  if (error) return <ErrorMessage error={error} />;
  return (
    <div className="flex flex-wrap gap-2">
      {(data ?? []).map((category) => (
        <Badge key={category.id} tone="new">
          {category.name}
        </Badge>
      ))}
    </div>
  );
}

function MissingProduct() {
  const { error, isPending } = useProduct(999999); // this id does not exist → 404
  if (isPending) return <Skeleton className="h-20 w-full" />;
  return error ? <ErrorMessage error={error} /> : null;
}

export function ApiDemo() {
  const [showMissing, setShowMissing] = useState(false);
  return (
    <section className="flex flex-col gap-4 rounded-card bg-surface p-6 shadow-card">
      <div>
        <h2 className="text-heading font-bold">
          Typed API client + React Query
        </h2>
        <p className="text-body text-muted">
          Types from /openapi.json, cached by React Query, errors in one format.
        </p>
      </div>
      <Categories />
      <LatestProducts />
      <div className="flex flex-col items-start gap-3">
        <Button variant="outline" onClick={() => setShowMissing((v) => !v)}>
          {showMissing ? 'Hide' : 'Show'} the error demo (product 999999)
        </Button>
        {showMissing && <MissingProduct />}
      </div>
    </section>
  );
}
