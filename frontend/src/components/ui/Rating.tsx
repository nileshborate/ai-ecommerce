// Five stars plus the number of reviews. The coloured part is just a clipped width.
export function Rating({ value, count }: { value: number; count?: number }) {
  const percent = Math.max(0, Math.min(5, value)) * 20;
  return (
    <div
      className="flex items-center gap-1.5"
      aria-label={`Rated ${value} out of 5`}
    >
      <span className="relative inline-block text-body leading-none tracking-widest">
        <span className="text-line">★★★★★</span>
        <span
          className="absolute inset-0 overflow-hidden text-star"
          style={{ width: `${percent}%` }}
        >
          ★★★★★
        </span>
      </span>
      <span className="text-caption text-muted">
        {value.toFixed(1)}
        {count !== undefined && ` (${count.toLocaleString('en-IN')})`}
      </span>
    </div>
  );
}
