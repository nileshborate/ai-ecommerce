// Money and numbers, formatted the Indian way (Episode 039).
// The backend sends prices as text ("1299.00"), so we turn them into numbers only here, for display.
const whole = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  maximumFractionDigits: 0,
});
const paise = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
  minimumFractionDigits: 2,
});

// "1299.00" → "₹1,299"    "642.50" → "₹642.50"    "125000" → "₹1,25,000"
export function formatPrice(value: string | number): string {
  const n = Number(value);
  return Number.isInteger(n) ? whole.format(n) : paise.format(n);
}

// Percent off, rounded down so we never promise more than the real discount.
export function discountPercent(
  price: string | number,
  mrp: string | number,
): number {
  const p = Number(price);
  const m = Number(mrp);
  if (!(m > p) || p <= 0) return 0;
  return Math.floor(((m - p) / m) * 100);
}

// Episode 049: review dates. "2026-12-28T10:15:00Z" → "28 Dec 2026"
const dateFormat = new Intl.DateTimeFormat('en-IN', {
  day: 'numeric',
  month: 'short',
  year: 'numeric',
});
export function formatDate(iso: string): string {
  return dateFormat.format(new Date(iso));
}
