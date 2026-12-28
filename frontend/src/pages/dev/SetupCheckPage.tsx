import { ApiDemo } from '@/components/dev/ApiDemo';
import { Container } from '@/components/layout/Container';
import { Button } from '@/components/ui/Button';
import { useCart } from '@/features/cart/useCart';
import { useApiStatus } from '@/hooks/useApiStatus';

// Episode 038: a "setup check" page. It proves that React, TypeScript,
// Tailwind, our design tokens, the breakpoints and the API proxy all work.
// Episode 040 adds real products through the typed API client.
// Episode 041: "Add to Cart" raises the cart badge in the header (shared CartContext).
// Episode 042: moved from / to /dev, because / is now the real homepage.

const SWATCHES = [
  { name: 'brand-600', className: 'bg-brand-600' },
  { name: 'brand-100', className: 'bg-brand-100' },
  { name: 'accent-500', className: 'bg-accent-500' },
  { name: 'success-600', className: 'bg-success-600' },
  { name: 'danger-600', className: 'bg-danger-600' },
  { name: 'ink', className: 'bg-ink' },
  { name: 'muted', className: 'bg-muted' },
  { name: 'page', className: 'bg-page border border-line' },
];

export function SetupCheckPage() {
  const api = useApiStatus();
  const cart = useCart();

  return (
    <div className="py-6 md:py-10">
      <Container className="space-y-6">
        <section className="rounded-card bg-surface p-6 shadow-card md:p-8">
          <p className="text-sm font-semibold tracking-wide text-brand-600 uppercase">
            Phase 7 starts
          </p>
          <h1 className="mt-2 text-2xl font-extrabold tracking-tight md:text-4xl">
            The ShopSphere storefront
          </h1>
          <p className="mt-3 max-w-2xl text-muted">
            React + TypeScript + Vite + Tailwind CSS. Every colour, font and
            size on this page comes from our design tokens.
          </p>
          <div className="mt-5 flex flex-wrap gap-3">
            <Button onClick={() => cart.add(1)}>Add to Cart</Button>
            <Button variant="accent">Buy Now</Button>
            <Button variant="outline">Wishlist</Button>
          </div>
        </section>

        <section className="rounded-card bg-surface p-6 shadow-card">
          <h2 className="text-lg font-bold">Backend connection</h2>
          {api.state === 'loading' && (
            <p className="mt-2 text-muted">Checking the API…</p>
          )}
          {api.state === 'online' && (
            <p className="mt-2 font-medium text-success-600">
              ● Online: {api.totalProducts.toLocaleString('en-IN')} products in
              the catalog
            </p>
          )}
          {api.state === 'offline' && (
            <p className="mt-2 font-medium text-danger-600">
              ● Offline ({api.error}). Is FastAPI running on port 8000?
            </p>
          )}
        </section>

        <section className="rounded-card bg-surface p-6 shadow-card">
          <h2 className="text-lg font-bold">Colour tokens</h2>
          <div className="mt-4 grid grid-cols-2 gap-3 xs:grid-cols-4 lg:grid-cols-8">
            {SWATCHES.map((swatch) => (
              <div key={swatch.name}>
                <div className={`h-14 rounded-lg ${swatch.className}`} />
                <p className="mt-1 font-mono text-xs text-muted">
                  {swatch.name}
                </p>
              </div>
            ))}
          </div>
        </section>

        <ApiDemo />
      </Container>
    </div>
  );
}
