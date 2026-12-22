import { Link } from 'react-router';
import { CartIcon } from '@/components/ui/icons';
import { useCart } from '@/features/cart/useCart';

// The cart is a LINK: it goes to a page, so it gets a real URL (open in new tab works).
// The label says the number too, because a screen reader cannot "see" the badge.
export function CartLink() {
  const { count } = useCart();
  return (
    <Link
      to="/cart"
      aria-label={`Cart, ${count} items`}
      className="relative flex h-11 items-center gap-1.5 rounded-lg px-2 text-white hover:bg-white/10"
    >
      <CartIcon />
      {count > 0 && <CartBadge count={count} />}
      <span className="hidden text-caption font-semibold lg:inline">Cart</span>
    </Link>
  );
}

export function CartBadge({ count }: { count: number }) {
  return (
    <span className="absolute -top-0.5 left-5 min-w-5 rounded-full bg-accent-500 px-1 text-center text-[11px] leading-5 font-bold text-ink">
      {count > 99 ? '99+' : count}
    </span>
  );
}
