import { useReviewPhotos } from '@/api/queries';
import { PhotoStrip } from './PhotoStrip';

// Episode 050: "Customer photos" — every APPROVED photo of this product's reviews.
// No photos (or still loading) → nothing at all: no empty box.
export function CustomerPhotos({ productId }: { productId: number }) {
  const { data } = useReviewPhotos(productId);
  if (!data || data.length === 0) return null;

  return (
    <section aria-labelledby="customer-photos" className="flex flex-col gap-2">
      <h3 id="customer-photos" className="text-body font-semibold">
        Customer photos ({data.length})
      </h3>
      <PhotoStrip photos={data} label="Customer photos" max={8} />
    </section>
  );
}
