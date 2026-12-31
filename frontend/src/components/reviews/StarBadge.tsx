import { cn } from '@/lib/cn';

// Episode 049: "4 ★" in a coloured box, like the big Indian stores:
// green = good (4–5), amber = okay (3), red = bad (1–2). The colour is never the ONLY signal:
// the number is always there (colour-blind users, black-and-white printouts).
export function StarBadge({ stars }: { stars: number }) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-0.5 rounded px-1.5 py-0.5 text-caption font-bold text-white',
        stars >= 4
          ? 'bg-success-600'
          : stars === 3
            ? 'bg-accent-600'
            : 'bg-danger-600',
      )}
    >
      {stars}
      <span aria-hidden="true">★</span>
      <span className="sr-only"> out of 5 stars</span>
    </span>
  );
}
