import { HeartIcon } from '@/components/ui/icons';
import { useWishlist } from '@/features/wishlist/useWishlist';
import { cn } from '@/lib/cn';

// Episode 044: the heart in the corner of every product card.
// It is a BUTTON (it changes something on this page), not a link (a link goes to another page).
// aria-pressed tells a screen reader it is a toggle: "Add to wishlist, toggle button, pressed".
export function WishlistButton({
  productId,
  productName,
}: {
  productId: number;
  productName: string;
}) {
  const { has, toggle } = useWishlist();
  const saved = has(productId);

  return (
    <button
      type="button"
      onClick={() => toggle(productId)}
      aria-pressed={saved}
      aria-label={
        saved
          ? `Remove ${productName} from wishlist`
          : `Add ${productName} to wishlist`
      }
      title={saved ? 'Remove from wishlist' : 'Add to wishlist'}
      className={cn(
        // size-10 = 40px, with the card padding the tap area is big enough for a finger
        'grid size-10 place-items-center rounded-full bg-white/90 shadow-card backdrop-blur transition',
        'hover:scale-110 active:scale-90 motion-reduce:transform-none',
        'focus-visible:ring-2 focus-visible:ring-brand-500 focus-visible:outline-none',
        saved ? 'text-danger-600' : 'text-muted hover:text-danger-600',
      )}
    >
      {/* key changes when saved flips: React makes a new span, so the pop animation plays again */}
      <span
        key={String(saved)}
        className={cn(saved && 'animate-heart-pop motion-reduce:animate-none')}
      >
        <HeartIcon filled={saved} />
      </span>
    </button>
  );
}
