import { isRouteErrorResponse, Link, useRouteError } from 'react-router';
import { Container } from '@/components/layout/Container';
import { Card } from '@/components/ui/Card';

// Episode 041: a URL that matches no route (path "*").
export function NotFoundPage() {
  return (
    <Container className="py-8">
      <Card className="flex flex-col items-start gap-3 p-6 md:p-8">
        <p className="text-display font-extrabold text-brand-600">404</p>
        <h1 className="text-title font-bold">This page does not exist</h1>
        <p className="text-body text-muted">The link may be old or mistyped.</p>
        <Link to="/" className="text-body font-semibold text-brand-600">
          ← Back to the store
        </Link>
      </Card>
    </Container>
  );
}

// If a page CRASHES while rendering, the router shows this instead of a white screen.
export function RouteError() {
  const error = useRouteError();
  const text = isRouteErrorResponse(error)
    ? `${error.status} ${error.statusText}`
    : 'Something went wrong on this page.';
  return (
    <Container className="py-8">
      <Card className="flex flex-col items-start gap-3 p-6">
        <h1 className="text-title font-bold">Oops</h1>
        <p className="text-body text-muted">{text}</p>
        <a href="/" className="text-body font-semibold text-brand-600">
          Reload the store
        </a>
      </Card>
    </Container>
  );
}
