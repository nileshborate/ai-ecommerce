import { useParams } from 'react-router';
import { useCategoryTree } from '@/api/queries';
import type { CategoryNode } from '@/api/types';
import { ProductListing } from '@/components/listing/ProductListing';

// Episode 041: /c/:slug, e.g. /c/electronics. useParams reads ":slug" from the URL.
// Episode 045: the real listing page — filters, sort, pages — for this category.
export function CategoryPage() {
  const { slug = '' } = useParams();
  const { data: tree } = useCategoryTree();
  const title = findName(tree ?? [], slug) ?? slug; // "Electronics" once the tree is loaded

  // key={slug}: a new category = a fresh listing (drawer closed, nothing left over)
  return <ProductListing key={slug} title={title} base={{ category: slug }} />;
}

// The tree has parents with children: look in both levels.
function findName(nodes: CategoryNode[], slug: string): string | undefined {
  for (const node of nodes) {
    if (node.slug === slug) return node.name;
    const child = findName(node.children ?? [], slug);
    if (child) return child;
  }
  return undefined;
}
