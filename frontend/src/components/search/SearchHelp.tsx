import { Link } from 'react-router';
import { useSearchHelp } from '@/api/queries';
import { ProductGrid } from '@/components/product/ProductGrid';
import { Skeleton } from '@/components/ui/Skeleton';

// Episode 048: popular categories + best sellers. Used by "no results" AND by the empty
// search page, so the shopper ALWAYS has a next click (never a dead end).
export function SearchHelp() {
  const { data, isPending, error } = useSearchHelp();
  if (error) return null; // only extra help: the page still works without it

  return (
    <div className="flex flex-col gap-6">
      <section aria-labelledby="popular-categories">
        <h2 id="popular-categories" className="mb-3 text-body font-semibold">
          Popular categories
        </h2>
        <ul className="flex flex-wrap gap-2">
          {isPending &&
            Array.from({ length: 6 }, (_, i) => (
              <li key={i}>
                <Skeleton className="h-9 w-28 rounded-full" />
              </li>
            ))}
          {data?.categories.map((c) => (
            <li key={c.slug}>
              <Link
                to={`/c/${c.slug}`}
                className="flex h-9 items-center gap-2 rounded-full border border-line bg-surface px-4 text-caption font-semibold hover:border-brand-600 hover:text-brand-600"
              >
                {c.name}
                <span className="font-normal text-muted">
                  {c.product_count}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="search-best-sellers">
        <h2 id="search-best-sellers" className="mb-3 text-body font-semibold">
          Best sellers
        </h2>
        <ProductGrid loading={isPending} products={data?.products} />
      </section>
    </div>
  );
}
