import { NavLink } from 'react-router';
import { CartIcon, GridIcon, HomeIcon, UserIcon } from '@/components/ui/icons';
import { useCart } from '@/features/cart/useCart';
import { cn } from '@/lib/cn';
import { CartBadge } from './CartLink';

const ITEMS = [
  { to: '/', label: 'Home', icon: HomeIcon, end: true },
  { to: '/categories', label: 'Categories', icon: GridIcon, end: false },
  { to: '/account', label: 'Account', icon: UserIcon, end: false },
  { to: '/cart', label: 'Cart', icon: CartIcon, end: false },
];

// Episode 041: phones only (md:hidden). The thumb reaches the bottom of the screen,
// so the four most used places live here. NavLink knows which one is active.
export function BottomNav() {
  const { count } = useCart();
  return (
    <nav
      aria-label="Main"
      className="fixed inset-x-0 bottom-0 z-30 border-t border-line bg-surface md:hidden"
    >
      <ul className="grid grid-cols-4">
        {ITEMS.map(({ to, label, icon: Icon, end }) => (
          <li key={label}>
            <NavLink
              to={to}
              end={end}
              className={({ isActive }) =>
                cn(
                  'relative flex h-16 flex-col items-center justify-center gap-0.5 text-caption',
                  isActive ? 'font-semibold text-brand-600' : 'text-muted',
                )
              }
            >
              <Icon />
              {label === 'Cart' && count > 0 && <CartBadge count={count} />}
              {label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  );
}
