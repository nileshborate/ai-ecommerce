// Episode 046: product URLs are /p/boat-airdopes-141-12
//   • the words (slug) are for people and Google: you can read where a link goes
//   • the number at the end is the id: the ONLY part we use to load the product
// So a renamed product keeps working: /p/old-name-12 still finds product 12,
// and the page then replaces the address with the new name.

export function productPath(product: { id: number; slug: string }): string {
  return `/p/${product.slug}-${product.id}`;
}

// "boat-airdopes-141-12" → 12     "12" → 12 (the old Episode 043 links)     "abc" → null
export function productIdFromParam(param: string | undefined): number | null {
  const match = /(?:^|-)(\d+)$/.exec(param ?? '');
  if (!match) return null;
  const id = Number(match[1]);
  return Number.isSafeInteger(id) && id > 0 ? id : null;
}
