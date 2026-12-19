// Join class names and skip the empty ones:
// cn('px-4', isActive && 'bg-brand-600')  →  "px-4 bg-brand-600" or "px-4"
export function cn(
  ...classes: Array<string | false | null | undefined>
): string {
  return classes.filter(Boolean).join(' ');
}
