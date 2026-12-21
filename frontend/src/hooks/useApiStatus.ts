import { friendlyMessage } from '@/api/errors';
import { useProducts } from '@/api/queries';

export type ApiStatus =
  | { state: 'loading' }
  | { state: 'online'; totalProducts: number }
  | { state: 'offline'; error: string };

// Episode 040: the same answer as before, but React Query does the fetching,
// the cancelling and the caching. No useEffect, no AbortController here any more.
export function useApiStatus(): ApiStatus {
  const { data, error, isPending } = useProducts({ size: 1 });
  if (isPending) return { state: 'loading' };
  if (error) return { state: 'offline', error: friendlyMessage(error) };
  return { state: 'online', totalProducts: data.total };
}
