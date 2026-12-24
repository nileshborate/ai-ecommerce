import type { Product } from '@/api/types';
import { ProductCard, ProductCardSkeleton } from './ProductCard';

// Episode 044: the same ProductCard in a grid: 2 columns on phones, 3 on tablets, 4 on laptops.
// The listing page (Episode 045) adds filters, sorting and pages around this grid.
export function ProductGrid({
  products,
  loading = false,
}: {
  products?: Product[];
  loading?: boolean;
}) {
  return (
    <ul className="grid w-full grid-cols-2 gap-3 sm:grid-cols-3 md:gap-4 lg:grid-cols-4">
      {loading
        ? Array.from({ length: 8 }, (_, i) => (
            <li key={i}>
              <ProductCardSkeleton />
            </li>
          ))
        : products?.map((product) => (
            <li key={product.id}>
              <ProductCard product={product} />
            </li>
          ))}
    </ul>
  );
}
