import { useState } from 'react';
import { Link } from 'react-router';
import type { Product } from '@/api/types';
import { Badge } from '@/components/ui/Badge';
import { Price } from '@/components/ui/Price';
import { Rating } from '@/components/ui/Rating';
import { Skeleton } from '@/components/ui/Skeleton';
import { cn } from '@/lib/cn';
import { productPath } from '@/lib/productUrl';
import { WishlistButton } from './WishlistButton';

export const LOW_STOCK = 5; // "Only 3 left" below this number (Episode 046: the product page too)

interface ProductCardProps {
  product: Product;
  showDeal?: boolean; // Deals of the Day: a big "40% off" badge on the image
}

// Episode 044: ONE product card for the homepage rows, the category page and search.
// Change it here once and every page changes. (Episode 043's ProductTile is gone.)
//
// The whole card is clickable, but the card is NOT one big <a>:
// a button (the heart) inside a link is invalid HTML and a click on it would open the page.
// Instead the TITLE is the link, and its ::after layer is stretched over the whole card
// ("stretched link"). The heart sits above that layer with z-10, so it gets its own clicks.
export function ProductCard({ product, showDeal = false }: ProductCardProps) {
  const url = productPath(product); // Episode 046: /p/boat-airdopes-141-12
  const second = product.images.find((img) => !img.is_main)?.url; // shown on hover, if there is one
  const lowStock = product.in_stock && product.stock <= LOW_STOCK;
  return (
    <article
      className={cn(
        'group relative flex h-full flex-col gap-1.5 rounded-card bg-surface p-3 shadow-card transition duration-200',
        'hover:-translate-y-1 hover:shadow-card-hover', // laptop: lift on hover (Tailwind's hover: only fires on real hover devices)
        'active:scale-[0.98]', // phone: a small press when the finger taps
        'motion-reduce:transform-none motion-reduce:transition-none',
        'has-[a:focus-visible]:ring-2 has-[a:focus-visible]:ring-brand-500', // keyboard: ring around the WHOLE card
      )}
    >
      <div className="relative mb-1 aspect-square overflow-hidden rounded-lg bg-page">
        <ProductImage
          src={product.main_image_url}
          hoverSrc={second}
          alt={product.name}
          dim={!product.in_stock}
        />

        <div className="absolute top-2 left-2 flex flex-col items-start gap-1">
          {!product.in_stock && <Badge tone="danger">Out of stock</Badge>}
          {lowStock && <Badge tone="deal">Only {product.stock} left</Badge>}
          {showDeal && product.in_stock && product.discount_percent > 0 && (
            <Badge tone="deal">{product.discount_percent}% off</Badge>
          )}
        </div>
      </div>

      {product.brand && (
        <p className="text-caption font-semibold tracking-wide text-muted uppercase">
          {product.brand}
        </p>
      )}

      <h3 className="text-body leading-5 font-medium">
        <Link
          to={url}
          className="line-clamp-2 min-h-10 outline-none group-hover:text-brand-600 after:absolute after:inset-0 after:content-['']"
        >
          {product.name}
        </Link>
      </h3>

      {product.rating_count > 0 ? (
        <Rating value={Number(product.rating)} count={product.rating_count} />
      ) : (
        <p className="text-caption text-muted">No reviews yet</p>
      )}

      {/* mt-auto pushes the price to the bottom, so prices line up across a row */}
      <div className="mt-auto pt-1">
        <Price price={product.price} mrp={product.mrp} />
      </div>

      {/* Last in the HTML = last for the Tab key: a keyboard user hears the name first, then the heart.
          absolute puts it back in the image corner (card padding 12px + 8px = top-5 right-5). */}
      <div className="absolute top-5 right-5 z-10">
        <WishlistButton productId={product.id} productName={product.name} />
      </div>
    </article>
  );
}

// The picture: lazy loading, a grey box when there is no image (or it fails),
// and on laptops the second photo fades in on hover.
function ProductImage({
  src,
  hoverSrc,
  alt,
  dim,
}: {
  src?: string | null;
  hoverSrc?: string;
  alt: string;
  dim: boolean;
}) {
  const [broken, setBroken] = useState(false);

  if (!src || broken) {
    return (
      <div className="grid size-full place-items-center text-caption text-muted">
        No image
      </div>
    );
  }

  return (
    <>
      <img
        src={src}
        alt={alt}
        loading="lazy" // only load when the card scrolls near the screen
        decoding="async"
        onError={() => setBroken(true)}
        className={cn(
          'size-full object-cover transition duration-300 group-hover:scale-105 motion-reduce:transform-none',
          dim && 'opacity-60 grayscale',
        )}
      />
      {hoverSrc && !dim && (
        <img
          src={hoverSrc}
          alt="" // decorative: same product, the first image already has the name
          loading="lazy"
          decoding="async"
          className="absolute inset-0 size-full object-cover opacity-0 transition duration-300 group-hover:opacity-100"
        />
      )}
    </>
  );
}

// Same size as a real card, so nothing jumps when the products arrive.
export function ProductCardSkeleton() {
  return (
    <div
      className="flex h-full flex-col gap-2 rounded-card bg-surface p-3 shadow-card"
      aria-hidden="true"
    >
      <Skeleton className="aspect-square w-full" />
      <Skeleton className="h-3 w-1/3" />
      <Skeleton className="h-4 w-full" />
      <Skeleton className="h-4 w-2/3" />
      <Skeleton className="mt-auto h-5 w-1/2" />
    </div>
  );
}
