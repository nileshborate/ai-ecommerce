import { useState } from 'react';
import { Link } from 'react-router';
import type { Review } from '@/api/types';
import { CheckIcon, ThumbUpIcon } from '@/components/ui/icons';
import { formatDate } from '@/lib/format';
import { StarBadge } from './StarBadge';
import { PhotoStrip } from './PhotoStrip';

// Episode 049: one review. Plain text only (React escapes it): a review can never run a script.
export function ReviewCard({ review }: { review: Review }) {
  // Voting needs a login. The login page comes in Episode 052:
  // until then the button explains that instead of doing nothing.
  const [askLogin, setAskLogin] = useState(false);

  return (
    <article className="flex flex-col gap-2 border-b border-line py-4 last:border-b-0">
      <div className="flex items-center gap-2">
        <StarBadge stars={review.rating} />
        <h3 className="text-body font-semibold">{review.title}</h3>
      </div>
      <p className="text-body whitespace-pre-line">{review.body}</p>

      {/* Episode 050: the photos of THIS review (only approved ones come from the API) */}
      {review.photos.length > 0 && (
        <PhotoStrip
          photos={review.photos}
          label={`Photos from ${review.author}`}
          size="sm"
        />
      )}

      <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-caption text-muted">
        <span className="font-semibold text-ink">{review.author}</span>
        {review.is_verified_purchase && (
          <span className="inline-flex items-center gap-1 font-semibold text-success-600 [&_svg]:size-4">
            <CheckIcon />
            Verified Purchase
          </span>
        )}
        <time dateTime={review.created_at}>
          {formatDate(review.created_at)}
        </time>
      </div>

      <div className="flex flex-wrap items-center gap-3 text-caption">
        <button
          type="button"
          onClick={() => setAskLogin(true)}
          className="inline-flex items-center gap-1.5 rounded-full border border-line px-3 py-1 text-muted hover:border-brand-600 hover:text-brand-600 [&_svg]:size-4"
        >
          <ThumbUpIcon />
          Helpful
          {review.helpful_count > 0 && ` (${review.helpful_count})`}
        </button>
        {askLogin && (
          <p role="status">
            <Link to="/account" className="font-semibold text-brand-600">
              Log in
            </Link>{' '}
            to vote.
          </p>
        )}
      </div>
    </article>
  );
}
