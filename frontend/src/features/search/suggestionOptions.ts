import type { SearchSuggestions } from '@/api/types';
import { formatPrice } from '@/lib/format';
import { productPath } from '@/lib/productUrl';

// Episode 048: the dropdown has GROUPS (products, categories, brands), but the arrow keys
// move through ONE list. So we turn the answer into a flat array of options:
// ↓ simply means index + 1, ↑ means index - 1, Enter opens options[index].href.

export type SuggestionKind = 'product' | 'category' | 'brand' | 'search';

export interface SuggestionOption {
  id: string; // unique, also the HTML id (aria-activedescendant points at it)
  kind: SuggestionKind;
  label: string;
  detail?: string; // grey text on the right: price, "Category", "Brand"
  imageUrl?: string | null;
  href: string;
}

export const GROUP_TITLES: Record<SuggestionKind, string> = {
  product: 'Products',
  category: 'Categories',
  brand: 'Brands',
  search: 'Search',
};

export function toOptions(
  q: string,
  data: SearchSuggestions | undefined,
): SuggestionOption[] {
  const text = q.trim();
  const options: SuggestionOption[] = [];

  for (const p of data?.products ?? []) {
    options.push({
      id: `suggest-product-${p.id}`,
      kind: 'product',
      label: p.name,
      detail: formatPrice(p.price),
      imageUrl: p.image_url,
      href: productPath(p),
    });
  }
  for (const c of data?.categories ?? []) {
    options.push({
      id: `suggest-category-${c.slug}`,
      kind: 'category',
      label: c.name,
      detail: 'Category',
      href: `/c/${c.slug}`,
    });
  }
  for (const brand of data?.brands ?? []) {
    options.push({
      id: `suggest-brand-${brand}`,
      kind: 'brand',
      label: brand,
      detail: 'Brand',
      href: `/search?brand=${encodeURIComponent(brand)}`,
    });
  }
  // The LAST row is always "Search for …": the full results page, even when nothing matched.
  if (text.length >= 2) {
    options.push({
      id: 'suggest-search',
      kind: 'search',
      label: `Search for "${text}"`,
      href: `/search?q=${encodeURIComponent(text)}`,
    });
  }
  return options;
}
