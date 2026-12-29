import type { Product } from '@/api/types';
import { formatPrice } from '@/lib/format';
import { BuyButtons } from './BuyButtons';

// Episode 047: phones only. When the big Add to Cart / Buy Now buttons have scrolled out of
// view (you are reading the specifications), this bar sits just above the bottom navigation.
// The page tells us WHEN (show) with an IntersectionObserver — see useInView.
export function StickyBuyBar({
  product,
  show,
}: {
  product: Product;
  show: boolean;
}) {
  return (
    <div
      aria-hidden={!show} // hidden bar: screen readers and the Tab key skip it
      inert={!show}
      className={`fixed inset-x-0 bottom-16 z-20 border-t border-line bg-surface px-4 py-2 shadow-card transition-transform duration-200 motion-reduce:transition-none md:hidden ${
        show
          ? 'translate-y-0'
          : 'pointer-events-none translate-y-[calc(100%+4rem)]'
      }`}
    >
      <div className="mb-1.5 flex items-baseline justify-between gap-3">
        <p className="truncate text-caption font-semibold">{product.name}</p>
        <p className="shrink-0 text-body font-bold">
          {formatPrice(product.price)}
        </p>
      </div>
      <BuyButtons product={product} compact />
    </div>
  );
}
