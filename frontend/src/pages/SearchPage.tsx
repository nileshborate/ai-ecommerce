import { useSearchParams } from 'react-router';
import { ProductListing } from '@/components/listing/ProductListing';
import { PlaceholderPage } from './PlaceholderPage';

// Episode 041: /search?q=... The word lives in the URL, so Back, reload and sharing work.
// Episode 043: /search?brand=Boat (the Top Brands links on the homepage).
// Episode 045: search results use the same listing page: filters, sort and pages.
// The full search (suggestions, typo tolerance) comes in Episode 048.
export function SearchPage() {
  const [params] = useSearchParams();
  const q = (params.get('q') ?? '').trim();
  const brands = params.getAll('brand');

  if (q.length < 2 && brands.length === 0) {
    return (
      <PlaceholderPage title="Search" episode="Episode 048 (full search)">
        <p className="text-body">
          Type at least 2 characters in the search bar.
        </p>
      </PlaceholderPage>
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
    <ProductListing key={q} title={title} base={q.length >= 2 ? { q } : {}} />
  );
}
