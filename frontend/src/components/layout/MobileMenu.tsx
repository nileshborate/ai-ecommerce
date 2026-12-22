import { useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { Link } from 'react-router';
import { useCategoryTree } from '@/api/queries';
import { CloseIcon } from '@/components/ui/icons';
import { Skeleton } from '@/components/ui/Skeleton';

// Episode 041: the phone menu behind the hamburger. A panel slides over the page,
// the page behind does not scroll, Escape or the dark backdrop closes it.
// createPortal renders it at the end of <body>, so it covers the header AND the bottom nav.
export function MobileMenu({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const closeButton = useRef<HTMLButtonElement>(null);
  const { data, isPending } = useCategoryTree();

  useEffect(() => {
    if (!open) return;
    closeButton.current?.focus(); // keyboard focus moves into the menu
    document.body.style.overflow = 'hidden'; // lock the page behind
    const onKey = (event: KeyboardEvent) => event.key === 'Escape' && onClose();
    document.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = '';
      document.removeEventListener('keydown', onKey);
    };
  }, [open, onClose]);

  if (!open) return null;
  return createPortal(
    <div className="fixed inset-0 z-50 md:hidden">
      <div
        className="absolute inset-0 bg-ink/50"
        onClick={onClose}
        aria-hidden="true"
      />
      <nav
        aria-label="Menu"
        className="absolute inset-y-0 left-0 flex w-80 max-w-[85vw] flex-col overflow-y-auto bg-surface text-ink shadow-card"
      >
        <div className="flex items-center justify-between bg-brand-600 px-4 py-3 text-white">
          <span className="text-heading font-bold">Hello, guest</span>
          <button
            ref={closeButton}
            type="button"
            onClick={onClose}
            aria-label="Close menu"
            className="rounded-lg p-1 hover:bg-white/10"
          >
            <CloseIcon />
          </button>
        </div>
        <p className="px-4 pt-4 text-caption font-semibold tracking-wide text-muted uppercase">
          Shop by category
        </p>
        {isPending && <Skeleton className="m-4 h-40" />}
        <ul className="py-2">
          {data?.map((parent) => (
            <li key={parent.id}>
              <Link
                to={`/c/${parent.slug}`}
                onClick={onClose}
                className="block px-4 py-2.5 text-body font-semibold hover:bg-page"
              >
                {parent.name}
              </Link>
              {(parent.children ?? []).map((child) => (
                <Link
                  key={child.id}
                  to={`/c/${child.slug}`}
                  onClick={onClose}
                  className="block py-2 pr-4 pl-8 text-body text-muted hover:bg-page"
                >
                  {child.name}
                </Link>
              ))}
            </li>
          ))}
        </ul>
        <div className="mt-auto border-t border-line p-4">
          <Link
            to="/design"
            onClick={onClose}
            className="text-body text-brand-600"
          >
            Design system
          </Link>
        </div>
      </nav>
    </div>,
    document.body,
  );
}
