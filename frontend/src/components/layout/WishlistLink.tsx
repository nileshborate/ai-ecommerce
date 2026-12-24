import { Link } from 'react-router';
import { HeartIcon } from '@/components/ui/icons';
import { useWishlist } from '@/features/wishlist/useWishlist';
import { CartBadge } from './CartLink';

// Episode 044: a heart in the header with the number of saved products.
// It reads the same store as every card, so it updates the moment you tap a heart.
export function WishlistLink() {
  const { count } = useWishlist();
  return (
    <Link
      to="/wishlist"
      aria-label={`Wishlist, ${count} items`}
      className="relative flex h-11 items-center gap-1.5 rounded-lg px-2 text-white hover:bg-white/10"
    >
      <HeartIcon />
      {count > 0 && <CartBadge count={count} />}
      <span className="hidden text-caption font-semibold lg:inline">
        Wishlist
      </span>
    </Link>
  );
}
