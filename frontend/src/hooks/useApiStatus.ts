import { useEffect, useState } from 'react';
import { config } from '@/lib/config';
import type { Page, ProductSummary } from '@/types/api';

export type ApiStatus =
  | { state: 'loading' }
  | { state: 'online'; totalProducts: number }
  | { state: 'offline'; error: string };

// Asks the backend for ONE product: is FastAPI running, and how big is the catalog?
export function useApiStatus(): ApiStatus {
  const [status, setStatus] = useState<ApiStatus>({ state: 'loading' });

  useEffect(() => {
    // StrictMode runs effects twice in development: the abort cancels the first call.
    const controller = new AbortController();
    fetch(`${config.apiBaseUrl}/products?size=1`, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const page = (await response.json()) as Page<ProductSummary>;
        setStatus({ state: 'online', totalProducts: page.total });
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        setStatus({
          state: 'offline',
          error: error instanceof Error ? error.message : String(error),
        });
      });
    return () => controller.abort();
  }, []);

  return status;
}
