import { useState, type ReactNode } from 'react';
import { Container } from '@/components/layout/Container';
import {
  ProductCard,
  ProductCardSkeleton,
} from '@/components/product/ProductCard';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Price } from '@/components/ui/Price';
import { Rating } from '@/components/ui/Rating';
import { Skeleton } from '@/components/ui/Skeleton';
import { cn } from '@/lib/cn';
import { SAMPLE_PRODUCTS } from './sampleProducts';
import {
  CartWireframe,
  HomeWireframe,
  ListingWireframe,
  ProductWireframe,
} from './Wireframes';

// Episode 039: one page that shows every design decision of the store.

const COLOURS: Array<[string, string, string]> = [
  ['brand-600', 'bg-brand-600', 'buttons, links, header'],
  ['brand-50', 'bg-brand-50', 'selected, "new" badge'],
  ['accent-500', 'bg-accent-500', 'Buy now, deals'],
  ['success-600', 'bg-success-600', 'in stock, % off'],
  ['danger-600', 'bg-danger-600', 'errors, few left'],
  ['star', 'bg-star', 'rating stars'],
  ['ink', 'bg-ink', 'main text'],
  ['muted', 'bg-muted', 'second text'],
  ['line', 'bg-line', 'borders'],
  ['page', 'bg-page', 'page background'],
];

const TYPE: Array<[string, string, string]> = [
  ['text-display', 'text-display font-extrabold', 'Big Diwali Sale'],
  ['text-title', 'text-title font-bold', 'Wireless Headphones'],
  ['text-heading', 'text-heading font-semibold', 'Deals of the day'],
  ['text-body', 'text-body', 'Free delivery on orders above ₹499.'],
  ['text-caption', 'text-caption text-muted', 'Sold by ShopSphere Retail'],
];

const WIREFRAMES = {
  Home: HomeWireframe,
  Listing: ListingWireframe,
  Product: ProductWireframe,
  Cart: CartWireframe,
};
type WireframeName = keyof typeof WIREFRAMES;

function Section({
  title,
  note,
  children,
}: {
  title: string;
  note: string;
  children: ReactNode;
}) {
  return (
    <section className="flex flex-col gap-4">
      <div>
        <h2 className="text-title font-bold">{title}</h2>
        <p className="text-body text-muted">{note}</p>
      </div>
      {children}
    </section>
  );
}

export function DesignSystemPage() {
  const [active, setActive] = useState<WireframeName>('Home');
  const ActiveWireframe = WIREFRAMES[active];

  return (
    <Container className="flex flex-col gap-12 py-8">
      <Section
        title="Colours"
        note="Each colour has one job. Change a token in index.css and the whole store follows."
      >
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          {COLOURS.map(([name, cls, use]) => (
            <Card key={name} className="overflow-hidden">
              <div className={cn('h-14 border-b border-line', cls)} />
              <div className="p-3">
                <p className="text-caption font-semibold">{name}</p>
                <p className="text-caption text-muted">{use}</p>
              </div>
            </Card>
          ))}
        </div>
      </Section>

      <Section
        title="Typography"
        note="Five sizes only, all Inter. Weight shows importance, not a new size."
      >
        <Card className="divide-y divide-line">
          {TYPE.map(([name, cls, sample]) => (
            <div
              key={name}
              className="flex flex-col gap-1 p-4 sm:flex-row sm:items-baseline sm:gap-6"
            >
              <code className="w-32 shrink-0 text-caption text-muted">
                {name}
              </code>
              <span className={cls}>{sample}</span>
            </div>
          ))}
        </Card>
      </Section>

      <Section
        title="Components"
        note="Small building blocks. Every page is made from these."
      >
        <div className="grid items-start gap-4 md:grid-cols-2">
          <Card className="flex flex-col gap-4 p-5">
            <h3 className="text-heading font-semibold">Buttons & badges</h3>
            <div className="flex flex-wrap gap-2">
              <Button>Add to cart</Button>
              <Button variant="accent">Buy now</Button>
              <Button variant="outline">Wishlist</Button>
              <Button disabled>Out of stock</Button>
            </div>
            <div className="flex flex-wrap gap-2">
              <Badge tone="deal">25% off</Badge>
              <Badge tone="new">New</Badge>
              <Badge tone="success">In stock</Badge>
              <Badge tone="danger">Only 2 left</Badge>
              <Badge>Free delivery</Badge>
            </div>
          </Card>

          <Card className="flex flex-col gap-4 p-5">
            <h3 className="text-heading font-semibold">Price & rating</h3>
            <Price price="1299.00" mrp="1999.00" size="lg" />
            <Price price="499.00" />
            <Rating value={4.3} count={12840} />
            <Rating value={3.5} />
          </Card>

          <Card className="flex flex-col gap-4 p-5">
            <h3 className="text-heading font-semibold">Form fields</h3>
            <Input label="Email" type="email" placeholder="you@example.com" />
            <Input
              label="Pincode"
              defaultValue="4110"
              error="Pincode must have 6 digits"
            />
          </Card>

          <Card className="flex flex-col gap-3 p-5">
            <h3 className="text-heading font-semibold">Loading skeleton</h3>
            <Skeleton className="aspect-[4/3] w-full max-w-56" />
            <Skeleton className="h-4 w-40" />
            <Skeleton className="h-4 w-20" />
          </Card>
        </div>
      </Section>

      <Section
        title="Wireframes"
        note="Layout only: where things go on each page. Resize the window to see phone and desktop."
      >
        <div className="flex flex-wrap gap-2" role="tablist">
          {(Object.keys(WIREFRAMES) as WireframeName[]).map((name) => (
            <button
              key={name}
              role="tab"
              aria-selected={active === name}
              onClick={() => setActive(name)}
              className={cn(
                'h-9 rounded-full px-4 text-caption font-semibold transition-colors',
                active === name
                  ? 'bg-brand-600 text-white'
                  : 'border border-line bg-surface text-ink hover:border-brand-600',
              )}
            >
              {name}
            </button>
          ))}
        </div>
        <Card className="bg-page p-3 sm:p-4">
          <ActiveWireframe />
        </Card>
      </Section>

      <Section
        title="Product card (Episode 044)"
        note="Every state of the one card the whole store uses. Hover, tap a heart, press Tab."
      >
        <ul className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
          {SAMPLE_PRODUCTS.map(({ label, product, showDeal }) => (
            <li key={product.id} className="flex flex-col gap-2">
              <code className="text-caption text-muted">{label}</code>
              <ProductCard product={product} showDeal={showDeal} />
            </li>
          ))}
          <li className="flex flex-col gap-2">
            <code className="text-caption text-muted">Loading</code>
            <ProductCardSkeleton />
          </li>
        </ul>
      </Section>
    </Container>
  );
}
