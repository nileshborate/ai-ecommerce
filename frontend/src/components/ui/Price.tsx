import { discountPercent, formatPrice } from '@/lib/format';
import { cn } from '@/lib/cn';

interface PriceProps {
  price: string | number;
  mrp?: string | number;
  size?: 'md' | 'lg';
}

// Selling price, the old price crossed out, and the discount: the same everywhere.
export function Price({ price, mrp, size = 'md' }: PriceProps) {
  const off = mrp ? discountPercent(price, mrp) : 0;
  return (
    <div className="flex flex-wrap items-baseline gap-2">
      <span
        className={cn(
          'font-bold text-ink',
          size === 'lg' ? 'text-title' : 'text-heading',
        )}
      >
        {formatPrice(price)}
      </span>
      {off > 0 && mrp && (
        <>
          <span className="text-caption text-muted line-through">
            {formatPrice(mrp)}
          </span>
          <span className="text-caption font-semibold text-success-600">
            {off}% off
          </span>
        </>
      )}
    </div>
  );
}
