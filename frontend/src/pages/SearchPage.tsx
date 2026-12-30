import { useSearchParams } from 'react-router';
import { Container } from '@/components/layout/Container';
import { ProductListing } from '@/components/listing/ProductListing';
import { NoResults } from '@/components/search/NoResults';
import { SearchHelp } from '@/components/search/SearchHelp';

// Episode 041: /search?q=... The word lives in the URL, so Back, reload and sharing work.
// Episode 043: /search?brand=Boat (the Top Brands links on the homepage).
// Episode 045: search results use the same listing page: filters, sort and pages.
// Episode 048: every word must match (name OR brand), help when nothing is found,
//              and an empty /search shows popular categories instead of a placeholder.
export function SearchPage() {
  const [params] = useSearchParams();
  const q = (params.get('q') ?? '').trim();
  const brands = params.getAll('brand');

  if (q.length < 2 && brands.length === 0) {
    return (
      <Container className="flex flex-col gap-6 py-6">
        <div>
          <h1 className="text-title font-bold">Search</h1>
          <p className="text-body text-muted">
            Type at least 2 characters in the search bar, or start here:
          </p>
        </div>
        <SearchHelp />
      </Container>
    );
  }

  // The brand is just one of the listing filters (it stays ticked in the sidebar).
  const title =
    q.length >= 2
      ? `Results for "${q}"`
      : brands.length === 1
        ? brands[0]
        : 'Brands';
  return (
    <ProductListing
      key={q}
      title={title}
      base={q.length >= 2 ? { q } : {}}
      noResults={q.length >= 2 ? <NoResults query={q} /> : undefined}
    />
  );
}
