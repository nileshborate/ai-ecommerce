import { Link } from 'react-router';
import { useCategoryTree } from '@/api/queries';
import { Container } from '@/components/layout/Container';
import { Card } from '@/components/ui/Card';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Skeleton } from '@/components/ui/Skeleton';

// Episode 041: /categories, the "Categories" tab of the phone bottom nav.
export function CategoriesPage() {
  const { data, error, isPending, refetch } = useCategoryTree();
  return (
    <Container className="flex flex-col gap-4 py-6">
      <h1 className="text-title font-bold">All categories</h1>
      {isPending && <Skeleton className="h-40 w-full" />}
      {error && <ErrorMessage error={error} onRetry={() => void refetch()} />}
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {data?.map((parent) => (
          <Card key={parent.id} className="p-4">
            <Link
              to={`/c/${parent.slug}`}
              className="text-heading font-semibold hover:text-brand-600"
            >
              {parent.name}
            </Link>
            <ul className="mt-1">
              {(parent.children ?? []).map((child) => (
                <li key={child.id}>
                  <Link
                    to={`/c/${child.slug}`}
                    className="text-caption text-muted hover:text-brand-600"
                  >
                    {child.name}
                  </Link>
                </li>
              ))}
            </ul>
          </Card>
        ))}
      </div>
    </Container>
  );
}
