import { useRef } from 'react';
import type { ReactNode } from 'react';
import { ChevronLeftIcon, ChevronRightIcon } from '@/components/ui/icons';
import { Skeleton } from '@/components/ui/Skeleton';

interface ProductRailProps {
  title: string;
  action?: ReactNode; // right side of the heading: a countdown, a "View all" link ...
  loading?: boolean;
  children?: ReactNode; // the tiles
}

// Episode 043: one homepage row: a heading + a sideways-scrolling row of cards.
// The browser does the scrolling (overflow-x-auto + scroll snap); the arrows only call scrollBy.
export function ProductRail({
  title,
  action,
  loading = false,
  children,
}: ProductRailProps) {
  const rowRef = useRef<HTMLUListElement>(null);

  const scroll = (direction: 1 | -1) => {
    const row = rowRef.current;
    if (row)
      row.scrollBy({
        left: direction * row.clientWidth * 0.9,
        behavior: 'smooth',
      }); // ~ one screen of cards
  };

  return (
    <section
      aria-label={title}
      className="rounded-card bg-surface p-4 shadow-card md:p-5"
    >
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-heading font-bold">{title}</h2>
        <div className="flex items-center gap-2">
          {action}
          <button
            type="button"
            onClick={() => scroll(-1)}
            aria-label={`Scroll ${title} left`}
            className="hidden rounded-full border border-line p-1.5 hover:bg-page md:block"
          >
            <ChevronLeftIcon />
          </button>
          <button
            type="button"
            onClick={() => scroll(1)}
            aria-label={`Scroll ${title} right`}
            className="hidden rounded-full border border-line p-1.5 hover:bg-page md:block"
          >
            <ChevronRightIcon />
          </button>
        </div>
      </div>
      <ul
        ref={rowRef}
        className="flex snap-x gap-3 overflow-x-auto scroll-smooth pb-2 md:gap-4"
      >
        {loading
          ? Array.from({ length: 6 }, (_, i) => (
              <li key={i} className="w-40 shrink-0 md:w-48">
                <Skeleton className="aspect-square w-full" />
                <Skeleton className="mt-2 h-4 w-3/4" />
                <Skeleton className="mt-2 h-4 w-1/2" />
              </li>
            ))
          : children}
      </ul>
    </section>
  );
}

// One cell of the row: fixed width, snaps into place.
export function RailItem({ children }: { children: ReactNode }) {
  return <li className="w-40 shrink-0 snap-start md:w-48">{children}</li>;
}
