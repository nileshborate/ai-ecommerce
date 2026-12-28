import type { Product } from '@/api/types';
import { Badge } from '@/components/ui/Badge';
import { LOW_STOCK } from '@/components/product/ProductCard';

// Episode 046: three states, the same rule as the product card ("Only 3 left" below 5).
export function StockBadge({ product }: { product: Product }) {
  if (!product.in_stock) return <Badge tone="danger">Out of stock</Badge>;
  if (product.stock <= LOW_STOCK)
    return <Badge tone="deal">Only {product.stock} left — order soon</Badge>;
  return <Badge tone="success">In stock</Badge>;
}
