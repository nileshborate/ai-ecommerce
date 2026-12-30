import { Link } from 'react-router';
import { Card } from '@/components/ui/Card';
import { SearchHelp } from './SearchHelp';

// Episode 048: "earbudz" finds nothing. An empty page loses the shopper, so we show:
//   1. what we searched (so a typo is easy to see)
//   2. tips that usually help
//   3. popular categories and best sellers (SearchHelp)
// Automatic "Did you mean earbuds?" needs typo-tolerant search: that is planned for EP152–153.
export function NoResults({ query }: { query: string }) {
  return (
    <div className="flex flex-col gap-6">
      <Card className="flex flex-col gap-3 p-6 md:p-8">
        <h2 className="text-title font-bold" role="status">
          No results for "{query}"
        </h2>
        <ul className="list-disc space-y-1 pl-5 text-body text-muted">
          <li>Check the spelling (for example "earbuds", not "earbudz").</li>
          <li>
            Use fewer or more general words: "earbuds" instead of "black
            wireless earbuds".
          </li>
          <li>Search for a brand, like "Samsung" or "Boat".</li>
        </ul>
        <Link
          to="/categories"
          className="text-body font-semibold text-brand-600"
        >
          Browse all categories →
        </Link>
      </Card>
      <SearchHelp />
    </div>
  );
}
