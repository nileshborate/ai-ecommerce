import type { Product } from '@/api/types';
import { Price } from '@/components/ui/Price';
import { formatPrice } from '@/lib/format';

// Episode 046: the price on the product page — bigger than on a card, with the saving in
// rupees (people understand "Save ₹1,749" faster than "45% off") and the tax note.
export function PriceBlock({ product }: { product: Product }) {
  const saves = Number(product.savings) > 0;
  return (
    <div className="flex flex-col gap-1">
      {saves && (
        <p className="text-caption font-semibold text-success-600">
          Special price
        </p>
      )}
      <Price price={product.price} mrp={product.mrp} size="lg" />
      {saves && (
        <p className="text-body text-success-600">
          You save {formatPrice(product.savings)}
        </p>
      )}
      <p className="text-caption text-muted">Inclusive of all taxes</p>
    </div>
  );
}
