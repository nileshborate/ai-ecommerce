import type { ReactNode } from 'react';
import { cn } from '@/lib/cn';

// The white box we use everywhere: product cards, filters, cart summary.
export function Card({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        'rounded-card border border-line bg-surface shadow-card',
        className,
      )}
    >
      {children}
    </div>
  );
}
