import type { ReactNode } from 'react';
import { ChevronLeftIcon, ChevronRightIcon } from '@/components/ui/icons';
import { pageItems } from '@/features/listing/listingFilters';
import { cn } from '@/lib/cn';

// Episode 045: Previous • page numbers • Next. The current page is highlighted.
export function Pagination({
  page,
  pages,
  onPage,
}: {
  page: number;
  pages: number;
  onPage: (page: number) => void;
}) {
  if (pages <= 1) return null;

  return (
    <nav
      aria-label="Pagination"
      className="flex items-center justify-center gap-1"
    >
      <PageButton
        disabled={page <= 1}
        onClick={() => onPage(page - 1)}
        label="Previous page"
      >
        <ChevronLeftIcon />
      </PageButton>
      {pageItems(page, pages).map((item, i) =>
        item === '…' ? (
          <span key={`gap-${i}`} className="px-1 text-muted">
            …
          </span>
        ) : (
          <PageButton
            key={item}
            current={item === page}
            onClick={() => onPage(item)}
            label={`Page ${item}`}
          >
            {item}
          </PageButton>
        ),
      )}
      <PageButton
        disabled={page >= pages}
        onClick={() => onPage(page + 1)}
        label="Next page"
      >
        <ChevronRightIcon />
      </PageButton>
    </nav>
  );
}

function PageButton({
  children,
  label,
  current = false,
  disabled = false,
  onClick,
}: {
  children: ReactNode;
  label: string;
  current?: boolean;
  disabled?: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-label={label}
      aria-current={current ? 'page' : undefined} // a screen reader says "Page 2, current page"
      className={cn(
        'grid size-10 place-items-center rounded-lg text-body font-semibold transition-colors',
        current
          ? 'bg-brand-600 text-white'
          : 'bg-surface text-ink hover:bg-brand-50',
        'disabled:cursor-not-allowed disabled:opacity-40',
      )}
    >
      {children}
    </button>
  );
}
