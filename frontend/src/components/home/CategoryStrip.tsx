import { Link } from 'react-router';
import { useCategoryTree } from '@/api/queries';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Skeleton } from '@/components/ui/Skeleton';
import { CategoryIcon } from '@/features/home/categoryIcons';

// Episode 042: a row of round category icons under the banner.
// Phones: one row that scrolls sideways (snap to each icon). Laptops: all icons fit.
// Same data as the mega-menu (useCategoryTree) → same cache entry, no second request.
export function CategoryStrip() {
  const { data, error, isPending, refetch } = useCategoryTree();

  if (error)
    return <ErrorMessage error={error} onRetry={() => void refetch()} />;

  return (
    <nav
      aria-label="Shop by category"
      className="rounded-card bg-surface p-4 shadow-card"
    >
      <ul className="flex snap-x gap-4 overflow-x-auto md:justify-around md:overflow-visible">
        {isPending &&
          Array.from({ length: 6 }, (_, i) => (
            <li
              key={i}
              className="flex w-20 shrink-0 flex-col items-center gap-2"
            >
              <Skeleton className="size-16 rounded-full" />
              <Skeleton className="h-3 w-14" />
            </li>
          ))}
        {data?.map((category) => (
          <li key={category.id} className="w-20 shrink-0 snap-start">
            <Link
              to={`/c/${category.slug}`}
              className="group flex flex-col items-center gap-2 text-center"
            >
              <span className="grid size-16 place-items-center rounded-full bg-brand-50 text-brand-600 transition group-hover:scale-105 group-hover:bg-brand-100 [&_svg]:size-8">
                <CategoryIcon slug={category.slug} />
              </span>
              <span className="text-caption leading-tight font-medium group-hover:text-brand-600">
                {category.name}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
