import { QueryCache, QueryClient } from '@tanstack/react-query';
import { ApiError } from './errors';

// React Query settings for the whole store (Episode 040).
export const queryClient = new QueryClient({
  // The ONE error handler for every query: log it with the request id we can search in the backend logs.
  queryCache: new QueryCache({
    onError: (error, query) => {
      const id = error instanceof ApiError ? error.requestId : undefined;
      console.error(
        `[api] ${JSON.stringify(query.queryKey)} failed:`,
        error.message,
        id ? `(request ${id})` : '',
      );
    },
  }),
  defaultOptions: {
    queries: {
      staleTime: 30_000, // data younger than 30 s is fresh: no new request
      refetchOnWindowFocus: false, // no surprise reloads while recording or shopping
      retry: (failureCount, error) => {
        // 4xx is OUR mistake: asking again gives the same answer. Retry only 5xx and network errors.
        if (
          error instanceof ApiError &&
          error.status >= 400 &&
          error.status < 500
        )
          return false;
        return failureCount < 2;
      },
    },
  },
});
