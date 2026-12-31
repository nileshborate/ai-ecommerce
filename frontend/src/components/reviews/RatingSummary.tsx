import type { ReviewSummary } from '@/api/types';
import { cn } from '@/lib/cn';

// Episode 049: the big number + one bar per star. A click on a bar shows only those reviews
// (click it again to show all). Every bar is a real <button>: keyboard and screen readers work.
export function RatingSummary({
  summary,
  selected,
  onSelect,
}: {
  summary: ReviewSummary;
  selected: number | null;
  onSelect: (stars: number | null) => void;
}) {
  const average = Number(summary.average);
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center gap-4">
        <p className="text-[2.75rem] leading-none font-bold">
          {average.toFixed(1)}
          <span className="text-heading text-star"> ★</span>
        </p>
        <p className="text-caption text-muted">
          {summary.count.toLocaleString('en-IN')}{' '}
          {summary.count === 1 ? 'rating' : 'ratings'}
        </p>
      </div>

      <ul className="flex flex-col gap-1.5">
        {summary.breakdown.map(({ stars, count }) => {
          // width of the coloured part: share of ALL reviews (0 reviews → 0%, never NaN)
          const percent = summary.count ? (count / summary.count) * 100 : 0;
          const active = selected === stars;
          return (
            <li key={stars}>
              <button
                type="button"
                onClick={() => onSelect(active ? null : stars)}
                disabled={count === 0}
                aria-pressed={active}
                aria-label={`${stars} star: ${count} ${count === 1 ? 'review' : 'reviews'}`}
                className={cn(
                  'flex w-full items-center gap-3 rounded px-1 py-0.5 text-caption hover:bg-page disabled:cursor-default disabled:hover:bg-transparent',
                  active && 'bg-brand-50 font-semibold',
                )}
              >
                <span className="w-7 shrink-0 text-left">{stars} ★</span>
                <span className="h-2 flex-1 overflow-hidden rounded-full bg-line">
                  <span
                    className={cn(
                      'block h-full rounded-full',
                      stars >= 4
                        ? 'bg-success-600'
                        : stars === 3
                          ? 'bg-accent-500'
                          : 'bg-danger-600',
                    )}
                    style={{ width: `${percent}%` }}
                  />
                </span>
                <span className="w-8 shrink-0 text-right text-muted">
                  {count}
                </span>
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
