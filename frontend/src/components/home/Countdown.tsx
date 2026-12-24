import { useCountdown } from '@/hooks/useCountdown';

const two = (n: number) => String(n).padStart(2, '0'); // 5 → "05"

// Episode 043: "Ends in 05 : 12 : 47" for Deals of the Day.
export function Countdown({
  endsAt,
  serverTime,
  receivedAt,
}: {
  endsAt: string;
  serverTime: string;
  receivedAt: number;
}) {
  const { hours, minutes, seconds, done } = useCountdown(
    endsAt,
    serverTime,
    receivedAt,
  );

  if (done)
    return (
      <span className="text-caption font-semibold text-danger-600">
        Deals ended — new deals soon
      </span>
    );

  return (
    <span className="flex items-center gap-1 text-caption font-semibold">
      <span className="text-muted">Ends in</span>
      {/* role="timer": a screen reader knows this changes; aria-live off, so it does not read every second */}
      <span
        role="timer"
        aria-live="off"
        aria-label={`${hours} hours ${minutes} minutes left`}
        className="flex gap-1 font-mono"
      >
        {[hours, minutes, seconds].map((n, i) => (
          <span
            key={i}
            className="rounded-md bg-danger-600 px-1.5 py-0.5 text-white tabular-nums"
          >
            {two(n)}
          </span>
        ))}
      </span>
    </span>
  );
}
