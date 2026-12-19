import type { ReactNode } from 'react';
import { cn } from '@/lib/cn';

type Tone = 'deal' | 'new' | 'success' | 'danger' | 'neutral';

const TONES: Record<Tone, string> = {
  deal: 'bg-accent-100 text-accent-600',
  new: 'bg-brand-50 text-brand-700',
  success: 'bg-success-100 text-success-600',
  danger: 'bg-danger-100 text-danger-600',
  neutral: 'bg-page text-muted',
};

// Small label on a card: "25% off", "New", "In stock", "Only 2 left".
export function Badge({
  tone = 'neutral',
  children,
}: {
  tone?: Tone;
  children: ReactNode;
}) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-caption font-semibold',
        TONES[tone],
      )}
    >
      {children}
    </span>
  );
}
