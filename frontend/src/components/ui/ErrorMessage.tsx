import { ApiError, friendlyMessage } from '@/api/errors';
import { Button } from '@/components/ui/Button';

// How every failed request looks to the shopper (Episode 040): a friendly sentence,
// a "Try again" button, and the request id so support can find it in the server logs.
export function ErrorMessage({
  error,
  onRetry,
}: {
  error: unknown;
  onRetry?: () => void;
}) {
  const requestId = error instanceof ApiError ? error.requestId : undefined;
  return (
    <div
      role="alert"
      className="flex flex-col items-start gap-3 rounded-card border border-danger-600/30 bg-danger-100 p-4"
    >
      <p className="text-body font-medium text-danger-600">
        {friendlyMessage(error)}
      </p>
      {requestId && (
        <p className="text-caption text-muted">Error reference: {requestId}</p>
      )}
      {onRetry && (
        <Button variant="outline" onClick={onRetry}>
          Try again
        </Button>
      )}
    </div>
  );
}
