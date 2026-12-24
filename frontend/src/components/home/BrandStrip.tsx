import { Link } from 'react-router';
import type { BrandCount } from '@/api/types';

// Episode 043: Top Brands. We have no brand logos yet, so each brand gets a round badge
// with its first letters and a colour picked from its name (the same name → the same colour).
const COLOURS = [
  'bg-brand-100 text-brand-700',
  'bg-accent-100 text-accent-600',
  'bg-success-100 text-success-600',
  'bg-danger-100 text-danger-600',
];

function colourFor(name: string) {
  const sum = [...name].reduce((total, ch) => total + ch.charCodeAt(0), 0);
  return COLOURS[sum % COLOURS.length];
}

function initials(name: string) {
  return name
    .split(/\s+/)
    .map((word) => word[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();
}

export function BrandStrip({ brands }: { brands: BrandCount[] }) {
  if (brands.length === 0) return null;
  return (
    <section
      aria-label="Top brands"
      className="rounded-card bg-surface p-4 shadow-card md:p-5"
    >
      <h2 className="mb-3 text-heading font-bold">Top Brands</h2>
      <ul className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-8">
        {brands.map((brand) => (
          <li key={brand.name}>
            <Link
              to={`/search?brand=${encodeURIComponent(brand.name)}`}
              className="flex flex-col items-center gap-2 rounded-card border border-line p-3 text-center transition hover:border-brand-600 hover:shadow-card"
            >
              <span
                className={`grid size-14 place-items-center rounded-full text-heading font-extrabold ${colourFor(brand.name)}`}
              >
                {initials(brand.name)}
              </span>
              <span className="text-body font-semibold">{brand.name}</span>
              <span className="text-caption text-muted">
                {brand.product_count} products
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
