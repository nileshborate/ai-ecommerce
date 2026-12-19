import type { ReactNode } from 'react';
import { cn } from '@/lib/cn';

// A wireframe block: dashed border + label. No colours, no images, only layout.
export function Box({
  label,
  className,
  children,
}: {
  label?: string;
  className?: string;
  children?: ReactNode;
}) {
  return (
    <div
      className={cn(
        'flex min-h-10 flex-col gap-2 rounded-lg border-2 border-dashed border-muted/40 bg-surface p-2 text-caption text-muted',
        className,
      )}
    >
      {label && <span className="font-medium">{label}</span>}
      {children}
    </div>
  );
}
