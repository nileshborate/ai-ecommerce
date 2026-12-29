import { useState } from 'react';
import { Link, useNavigate } from 'react-router';
import type { Product } from '@/api/types';
import { Button } from '@/components/ui/Button';
import { BoltIcon, CartIcon } from '@/components/ui/icons';
import { useCart } from '@/features/cart/useCart';

// Episode 046: Add to Cart and Buy Now.
//   Add to Cart = put it in the cart and STAY here (keep shopping). Then the button becomes
//                 "Go to cart", so a second click does not add a second piece by mistake.
//   Buy Now     = put it in the cart and go straight on (cart today, checkout in Episode 059+).
// The cart is in this browser for now; the server cart comes in Episode 056.
// Episode 047: compact = the smaller version inside the sticky bar on phones (no message line).
export function BuyButtons({
  product,
  compact = false,
}: {
  product: Product;
  compact?: boolean;
}) {
  const { quantityOf, add } = useCart();
  const navigate = useNavigate();
  const [justAdded, setJustAdded] = useState(false);
  const inCart = quantityOf(product.id) > 0;
  const height = compact ? 'h-11' : 'h-12';

  if (!product.in_stock) {
    if (compact)
      return (
        <Button disabled className={`${height} w-full`}>
          Out of stock
        </Button>
      );
    return (
      <div className="flex flex-col gap-2">
        <Button disabled className="h-12 w-full sm:max-w-md">
          Out of stock
        </Button>
        <p className="text-caption text-muted">
          This product is not available right now.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2">
      <div
        className={`grid grid-cols-2 sm:max-w-md ${compact ? 'gap-2' : 'gap-3'}`}
      >
        {inCart ? (
          // A LINK, not a button: it goes to another page (Episode 041 rule)
          <Link
            to="/cart"
            className={`inline-flex ${height} items-center justify-center gap-2 rounded-lg border-2 border-brand-600 px-4 text-body font-semibold text-brand-600 hover:bg-brand-50 [&_svg]:size-5`}
          >
            <CartIcon /> Go to cart
          </Link>
        ) : (
          <Button
            variant="outline"
            onClick={() => {
              add(product.id);
              setJustAdded(true);
            }}
            className={`${height} gap-2 border-2 border-brand-600 text-brand-600 [&_svg]:size-5`}
          >
            <CartIcon /> Add to cart
          </Button>
        )}
        <Button
          variant="accent"
          onClick={() => {
            if (!inCart) add(product.id); // already in the cart: do not add a second piece
            navigate('/cart');
          }}
          className={`${height} gap-2 [&_svg]:size-5`}
        >
          <BoltIcon /> Buy now
        </Button>
      </div>
      {!compact && (
        <p role="status" className="min-h-5 text-caption text-success-600">
          {justAdded && 'Added to your cart'}
        </p>
      )}
    </div>
  );
}
