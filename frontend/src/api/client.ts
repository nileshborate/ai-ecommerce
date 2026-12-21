import createClient from 'openapi-fetch';
import { config } from '@/lib/config';
import { ApiError, toApiError } from './errors';
import type { paths } from './schema';

// The typed API client (Episode 040). Every URL, parameter and answer is checked by TypeScript:
// a wrong path or a missing parameter is a red line in VS Code, not a bug in the browser.
export const api = createClient<paths>({ baseUrl: config.apiOrigin });

interface FetchResult<T> {
  data?: T;
  error?: unknown;
  response: Response;
}

// The ONE place that decides success or failure: returns the data, or throws an ApiError.
export async function unwrap<T>(call: Promise<FetchResult<T>>): Promise<T> {
  let result: FetchResult<T>;
  try {
    result = await call;
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError')
      throw error; // cancelled, not failed
    throw new ApiError(
      0,
      'network_error',
      'Network error: the server did not answer',
    );
  }
  const { data, error, response } = result;
  if (!response.ok || error !== undefined) {
    throw toApiError(
      response.status,
      error,
      response.headers.get('X-Request-ID'),
    );
  }
  return data as T;
}
