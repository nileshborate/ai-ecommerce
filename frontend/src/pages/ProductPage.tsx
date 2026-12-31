import { useEffect, useRef } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router';
import { ApiError } from '@/api/errors';
import { useCategoryTree, useProduct } from '@/api/queries';
import type { CategoryNode, Product } from '@/api/types';
import { Container } from '@/components/layout/Container';
import { Breadcrumbs, type Crumb } from '@/components/product-page/Breadcrumbs';
import { BuyButtons } from '@/components/product-page/BuyButtons';
import { DeliveryCheck } from '@/components/product-page/DeliveryCheck';
import { Description } from '@/components/product-page/Description';
import { Highlights } from '@/components/product-page/Highlights';
import { ImageGallery } from '@/components/product-page/ImageGallery';
import { OffersList } from '@/components/product-page/OffersList';
import { PriceBlock } from '@/components/product-page/PriceBlock';
import { RecentlyViewed } from '@/components/product-page/RecentlyViewed';
import { Reviews } from '@/components/reviews/Reviews';
import { SimilarProducts } from '@/components/product-page/SimilarProducts';
import { Specifications } from '@/components/product-page/Specifications';
import { StickyBuyBar } from '@/components/product-page/StickyBuyBar';
import { StockBadge } from '@/components/product-page/StockBadge';
import { ErrorMessage } from '@/components/ui/ErrorMessage';
import { Rating } from '@/components/ui/Rating';
import { Skeleton } from '@/components/ui/Skeleton';
import { addRecentlyViewed } from '@/features/recent/useRecentlyViewed';
import { useInView } from '@/hooks/useInView';
import { productIdFromParam, productPath } from '@/lib/productUrl';
import { PlaceholderPage } from './PlaceholderPage';

// Episode 046: /p/boat-airdopes-141-12 — the product details page, part 1.
// Episode 047 (part 2): highlights, description, specifications, similar products,
// recently viewed and a sticky buy bar on phones.
export function ProductPage() {
  const { slugId } = useParams();
  const id = productIdFromParam(slugId); // only the number at the end counts
  const { data: product, error, isPending, refetch } = useProduct(id);
  const navigate = useNavigate();
  const { pathname, search } = useLocation();

  // Old or wrong name in the URL (/p/12, /p/old-name-12) → show the right address.
  // replace: true = no extra entry in the history, so Back still works normally.
  useEffect(() => {
    if (!product) return;
    const correct = productPath(product);
    if (pathname !== correct) navigate(correct + search, { replace: true });
  }, [product, pathname, search, navigate]);

  if (id === null) return <ProductNotFound />;
  if (isPending) return <ProductPageSkeleton />;
  if (error) {
    if (error instanceof ApiError && error.status === 404)
      return <ProductNotFound />;
    return (
      <Container className="py-8">
        <ErrorMessage error={error} onRetry={() => refetch()} />
      </Container>
    );
  }
  if (!product.is_active) return <ProductNotFound />; // hidden by the admin

  // key: another product = a fresh page (picture 1, no "Added" message left over)
  return <ProductDetails key={product.id} product={product} />;
}

function ProductDetails({ product }: { product: Product }) {
  const { data: tree } = useCategoryTree();
  const buyRef = useRef<HTMLDivElement>(null);
  const buyInView = useInView(buyRef); // Episode 047: are the big buttons on the screen?

  // Episode 047: remember this product for "Recently viewed" (newest first)
  useEffect(() => {
    addRecentlyViewed(product.id);
  }, [product.id]);

  const crumbs: Crumb[] = [
    { label: 'Home', to: '/' },
    ...categoryPath(tree ?? [], product.category.slug).map((c) => ({
      label: c.name,
      to: `/c/${c.slug}`,
    })),
    { label: product.name },
  ];

  return (
    <Container className="py-4 md:py-8">
      {/* React 19: a <title> anywhere is moved into <head> — the browser tab shows the product */}
      <title>{`${product.name} | ShopSphere`}</title>

      <Breadcrumbs items={crumbs} />

      <div className="mt-4 grid gap-6 md:grid-cols-2 lg:gap-12">
        {/* sticky: on a laptop the pictures stay in view while you read the right side */}
        <div className="md:sticky md:top-24 md:self-start">
          <ImageGallery
            images={product.images}
            name={product.name}
            dim={!product.in_stock}
          />
        </div>

        <div className="flex flex-col gap-5">
          <div className="flex flex-col gap-1.5">
            {product.brand && (
              <Link
                to={`/search?brand=${encodeURIComponent(product.brand)}`}
                className="self-start text-caption font-semibold tracking-wide text-brand-600 uppercase hover:underline"
              >
                {product.brand}
              </Link>
            )}
            <h1 className="text-title font-bold">{product.name}</h1>
            {/* Episode 049: the rating is a link to the reviews further down */}
            {product.rating_count > 0 ? (
              <a href="#reviews" className="self-start hover:underline">
                <Rating
                  value={Number(product.rating)}
                  count={product.rating_count}
                />
              </a>
            ) : (
              <p className="text-caption text-muted">No reviews yet</p>
            )}
          </div>

          <PriceBlock product={product} />
          <div>
            <StockBadge product={product} />
          </div>
          <div ref={buyRef}>
            <BuyButtons product={product} />
          </div>
          <Highlights items={product.highlights} />
          <OffersList productId={product.id} />
          <DeliveryCheck productId={product.id} />

          <p className="text-caption text-muted">SKU: {product.sku}</p>
        </div>
      </div>

      {/* Episode 047: below the fold — read more, compare, keep shopping */}
      <div className="mt-8 grid gap-8 rounded-card bg-surface p-4 shadow-card md:p-6 lg:grid-cols-2 lg:gap-12">
        <Description text={product.description} />
        <Specifications specs={product.specifications} />
      </div>
      <div className="mt-6 flex flex-col gap-6">
        <Reviews key={product.id} productId={product.id} />
        <SimilarProducts productId={product.id} />
        <RecentlyViewed currentId={product.id} />
      </div>

      {/* phones: the buy bar appears when the big buttons are off the screen */}
      <StickyBuyBar product={product} show={buyInView === false} />
    </Container>
  );
}

// The tree has parents with children: Electronics → Audio. Return the path to the slug.
function categoryPath(nodes: CategoryNode[], slug: string): CategoryNode[] {
  for (const node of nodes) {
    if (node.slug === slug) return [node];
    const below = categoryPath(node.children ?? [], slug);
    if (below.length) return [node, ...below];
  }
  return [];
}

function ProductNotFound() {
  return (
    <PlaceholderPage title="Product not found">
      <p className="text-body">
        This product does not exist or is no longer sold.
      </p>
    </PlaceholderPage>
  );
}

// Same shape as the real page, so nothing jumps when the product arrives.
function ProductPageSkeleton() {
  return (
    <div aria-hidden="true">
      <Container className="py-4 md:py-8">
        <Skeleton className="h-4 w-64" />
        <div className="mt-4 grid gap-6 md:grid-cols-2 lg:gap-12">
          <Skeleton className="aspect-square w-full" />
          <div className="flex flex-col gap-4">
            <Skeleton className="h-4 w-24" />
            <Skeleton className="h-8 w-4/5" />
            <Skeleton className="h-5 w-40" />
            <Skeleton className="h-9 w-56" />
            <Skeleton className="h-12 w-full max-w-md" />
            <Skeleton className="h-24 w-full" />
          </div>
        </div>
      </Container>
    </div>
  );
}
