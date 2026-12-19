import { cn } from '@/lib/cn';

// A grey pulsing block shown while data loads, so the page does not jump.
export function Skeleton({ className }: { className?: string }) {
  return <div className={cn('animate-pulse rounded-lg bg-line', className)} />;
}
