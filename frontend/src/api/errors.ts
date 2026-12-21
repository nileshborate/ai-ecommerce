// One error type for every API call (Episode 040).
// The backend always answers errors in one shape (Episode 026):
//   {"code": "not_found", "message": "Product not found", "details": [], "request_id": "a1b2c3d4e5f6"}

export interface ErrorDetail {
  field?: string;
  message: string;
  type?: string;
}

export class ApiError extends Error {
  readonly status: number; // 0 = no answer at all (server down, no internet)
  readonly code: string;
  readonly details: ErrorDetail[];
  readonly requestId?: string;

  constructor(
    status: number,
    code: string,
    message: string,
    details: ErrorDetail[] = [],
    requestId?: string,
  ) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.details = details;
    this.requestId = requestId;
  }
}

interface ErrorBody {
  code?: unknown;
  message?: unknown;
  details?: unknown;
  request_id?: unknown;
}

// Turn ANY failed answer into an ApiError: our JSON format, or plain text from a proxy (502).
export function toApiError(
  status: number,
  body: unknown,
  requestId?: string | null,
): ApiError {
  if (body && typeof body === 'object') {
    const b = body as ErrorBody;
    return new ApiError(
      status,
      typeof b.code === 'string' ? b.code : `http_${status}`,
      typeof b.message === 'string' ? b.message : `HTTP ${status}`,
      Array.isArray(b.details) ? (b.details as ErrorDetail[]) : [],
      typeof b.request_id === 'string'
        ? b.request_id
        : (requestId ?? undefined),
    );
  }
  return new ApiError(
    status,
    `http_${status}`,
    `HTTP ${status}`,
    [],
    requestId ?? undefined,
  );
}

// What the SHOPPER reads. Technical text stays in the console.
export function friendlyMessage(error: unknown): string {
  if (!(error instanceof ApiError))
    return 'Something went wrong. Please try again.';
  if (error.status === 0)
    return 'Cannot reach ShopSphere. Check your internet connection.';
  if (error.status === 401) return 'Please log in again.';
  if (error.status === 403) return 'You do not have permission to do this.';
  if (error.status === 404)
    return 'We could not find what you are looking for.';
  if (error.status === 422)
    return error.details[0]?.message ?? 'Please check the form and try again.';
  if (error.status === 429) return 'Too many tries. Please wait a moment.';
  if (error.status >= 500)
    return 'Our server is having trouble. Please try again in a minute.';
  return error.message;
}
