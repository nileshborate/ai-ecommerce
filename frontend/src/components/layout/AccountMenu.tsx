import { useCallback, useRef, useState } from 'react';
import { Link } from 'react-router';
import { ChevronDownIcon, UserIcon } from '@/components/ui/icons';
import { useDismiss } from '@/hooks/useDismiss';

const LINKS = [
  { to: '/account', label: 'My account' },
  { to: '/account', label: 'My orders' },
  { to: '/account', label: 'Wishlist' },
];

// Episode 041: account dropdown. Login and register screens come in Episode 052,
// so today everyone is a guest and "Sign in" goes to the account page placeholder.
export function AccountMenu() {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const close = useCallback(() => setOpen(false), []);
  useDismiss(ref, open, close);

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        aria-expanded={open}
        aria-haspopup="menu"
        onClick={() => setOpen((v) => !v)}
        className="flex h-11 items-center gap-1.5 rounded-lg px-2 text-white hover:bg-white/10"
      >
        <UserIcon />
        <span className="text-left leading-tight">
          <span className="block text-caption text-brand-100">
            Hello, guest
          </span>
          <span className="block text-caption font-semibold">Account</span>
        </span>
        <ChevronDownIcon />
      </button>
      {open && (
        <div
          role="menu"
          className="absolute top-full right-0 z-40 mt-1 w-56 rounded-card bg-surface p-2 text-ink shadow-card"
        >
          <Link
            role="menuitem"
            to="/account"
            onClick={close}
            className="mb-2 block rounded-lg bg-brand-600 px-3 py-2 text-center text-caption font-semibold text-white"
          >
            Sign in
          </Link>
          {LINKS.map((link) => (
            <Link
              key={link.label}
              role="menuitem"
              to={link.to}
              onClick={close}
              className="block rounded-lg px-3 py-2 text-body hover:bg-page"
            >
              {link.label}
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
