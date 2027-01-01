import { useState } from 'react';
import { REVIEWS_PAGE_SIZE, useReviewSummary, useReviews } from '@/api/queries';
import type { ReviewSort } from '@/api/types';
import { Skeleton } from '@/components/ui/Skeleton';
import { RatingSummary } from './RatingSummary';
import { ReviewCard } from './ReviewCard';
import { CustomerPhotos } from './CustomerPhotos';

const SORTS: { value: ReviewSort; label: string }[] = [
  { value: 'recent', label: 'Newest first' },
  { value: 'helpful', label: 'Most helpful' },
  { value: 'highest', label: 'Highest rating' },
  { value: 'lowest', label: 'Lowest rating' },
];

// Episode 049: "Ratings & reviews" on the product page.
// Left: the summary with the star bars. Right: the reviews, sort, star filter, "Show more".
export function Reviews({ productId }: { productId: number }) {
  const [sort, setSort] = useState<ReviewSort>('recent');
  const [stars, setStars] = useState<number | null>(null);
  const summary = useReviewSummary(productId);
  const reviews = useReviews(productId, sort, stars);

  const items = reviews.data?.pages.flatMap((page) => page.items) ?? [];
  const total = reviews.data?.pages[0]?.total ?? 0;

  return (
    <section
      id="reviews" // the rating under the product name links here: /p/...#reviews
      aria-labelledby="reviews-title"
      className="scroll-mt-28 rounded-card bg-surface p-4 shadow-card md:p-6"
    >
      <h2 id="reviews-title" className="mb-4 text-heading font-bold">
        Ratings & reviews
      </h2>

      {summary.isPending && <Skeleton className="h-40 w-full max-w-sm" />}
      {summary.data && summary.data.count === 0 && (
        <p className="text-body text-muted">
          No reviews yet. Bought this product? Your review will be the first.
        </p>
      )}

      {summary.data && summary.data.count > 0 && (
        <div className="grid gap-8 lg:grid-cols-[18rem_1fr] lg:gap-12">
          <RatingSummary
            summary={summary.data}
            selected={stars}
            onSelect={setStars}
          />

          <div className="flex min-w-0 flex-col gap-4">
            <CustomerPhotos productId={productId} />
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line pb-3">
              <p className="text-caption text-muted" aria-live="polite">
                {stars
                  ? `${total} ${total === 1 ? 'review' : 'reviews'} with ${stars} ★`
                  : `${total} ${total === 1 ? 'review' : 'reviews'}`}
                {stars && (
                  <button
                    type="button"
                    onClick={() => setStars(null)}
                    className="ml-2 font-semibold text-brand-600"
                  >
                    Show all
                  </button>
                )}
              </p>
              <label className="flex items-center gap-2 text-caption">
                Sort
                <select
                  value={sort}
                  onChange={(e) => setSort(e.target.value as ReviewSort)}
                  className="rounded-lg border border-line bg-surface px-2 py-1.5 text-caption"
                >
                  {SORTS.map((s) => (
                    <option key={s.value} value={s.value}>
                      {s.label}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            {reviews.isPending &&
              Array.from({ length: 3 }, (_, i) => (
                <Skeleton key={i} className="my-4 h-24 w-full" />
              ))}
            {reviews.isError && (
              <p className="py-4 text-body text-danger-600">
                Could not load the reviews. Please try again.
              </p>
            )}
            {/* a new sort or filter is loading: the old list is dimmed, not removed */}
            <div
              className={reviews.isPlaceholderData ? 'opacity-60' : undefined}
            >
              {items.map((review) => (
                <ReviewCard key={review.id} review={review} />
              ))}
            </div>

            {reviews.hasNextPage && (
              <button
                type="button"
                onClick={() => reviews.fetchNextPage()}
                disabled={reviews.isFetchingNextPage}
                className="mt-2 w-full rounded-lg border border-line py-2.5 text-body font-semibold text-brand-600 hover:bg-page disabled:opacity-60"
              >
                {reviews.isFetchingNextPage
                  ? 'Loading…'
                  : `Show ${Math.min(REVIEWS_PAGE_SIZE, total - items.length)} more reviews`}
              </button>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
