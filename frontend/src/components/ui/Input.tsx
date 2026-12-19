import { useId, type InputHTMLAttributes } from 'react';
import { cn } from '@/lib/cn';

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
}

// Label + input + error message, always together. useId links them for screen readers.
export function Input({ label, error, className, ...props }: InputProps) {
  const id = useId();
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-caption font-medium text-ink">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? `${id}-error` : undefined}
        className={cn(
          'h-11 rounded-lg border bg-surface px-3 text-body text-ink placeholder:text-muted',
          'focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-100',
          error ? 'border-danger-600' : 'border-line',
          className,
        )}
        {...props}
      />
      {error && (
        <p id={`${id}-error`} className="text-caption text-danger-600">
          {error}
        </p>
      )}
    </div>
  );
}
