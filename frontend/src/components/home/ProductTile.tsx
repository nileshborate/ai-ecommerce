import { Link } from 'react-router';
import type { Product } from '@/api/types';
import { Badge } from '@/components/ui/Badge';
import { Price } from '@/components/ui/Price';
import { Rating } from '@/components/ui/Rating';

// Episode 043: a small product card for the homepage rows.
// Episode 044 turns it into the full, reusable ProductCard (wishlist, add to cart, ...).
export function ProductTile({
  product,
  showDeal = false,
}: {
  product: Product;
  showDeal?: boolean;
}) {
  return (
    <Link
      to={`/p/${product.id}`}
      className="group flex h-full flex-col gap-2 rounded-card bg-surface p-3 shadow-card transition hover:-translate-y-0.5 hover:shadow-lg"
    >
      <div className="relative aspect-square overflow-hidden rounded-lg bg-page">
        {product.main_image_url ? (
          <img
            src={product.main_image_url}
            alt={product.name}
            loading="lazy" // below the first screen: load only when scrolled near
            className="size-full object-cover transition group-hover:scale-105"
          />
        ) : (
          <div className="grid size-full place-items-center text-caption text-muted">
            No image
          </div>
        )}
        {showDeal && product.discount_percent > 0 && (
          <span className="absolute top-2 left-2">
            <Badge tone="deal">{product.discount_percent}% off</Badge>
          </span>
        )}
      </div>
      <p className="line-clamp-2 min-h-10 text-body leading-5 font-medium group-hover:text-brand-600">
        {product.name}
      </p>
      <Rating value={Number(product.rating)} count={product.rating_count} />
      <Price price={product.price} mrp={product.mrp} />
    </Link>
  );
}
