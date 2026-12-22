import { useCallback, useRef, useState } from 'react';
import { Link } from 'react-router';
import { useCategoryTree } from '@/api/queries';
import { ChevronDownIcon } from '@/components/ui/icons';
import { Skeleton } from '@/components/ui/Skeleton';
import { useDismiss } from '@/hooks/useDismiss';

// Episode 041: the desktop "mega-menu". One button opens a big panel with every
// parent category and its children, read from /api/v1/categories/tree.
export function CategoryMenu() {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const close = useCallback(() => setOpen(false), []);
  useDismiss(ref, open, close);
  const { data, isPending, error } = useCategoryTree();

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        aria-expanded={open}
        aria-controls="category-menu"
        onClick={() => setOpen((v) => !v)}
        className="flex h-10 items-center gap-1 rounded-lg px-3 text-caption font-semibold text-white hover:bg-white/10"
      >
        All categories <ChevronDownIcon />
      </button>

      {open && (
        <div
          id="category-menu"
          className="absolute top-full left-0 z-40 mt-1 w-[min(56rem,90vw)] rounded-card bg-surface p-6 text-ink shadow-card"
        >
          {isPending && <Skeleton className="h-32 w-full" />}
          {error && (
            <p className="text-body text-danger-600">
              Categories could not be loaded.
            </p>
          )}
          {data && (
            <div className="grid grid-cols-2 gap-6 lg:grid-cols-4">
              {data.map((parent) => (
                <div key={parent.id}>
                  <Link
                    to={`/c/${parent.slug}`}
                    onClick={close}
                    className="text-heading font-semibold hover:text-brand-600"
                  >
                    {parent.name}
                  </Link>
                  <ul className="mt-2 space-y-1">
                    {(parent.children ?? []).map((child) => (
                      <li key={child.id}>
                        <Link
                          to={`/c/${child.slug}`}
                          onClick={close}
                          className="text-body text-muted hover:text-brand-600"
                        >
                          {child.name}
                        </Link>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
