import type { ReactNode } from 'react';
import { Link } from 'react-router';
import { Container } from '@/components/layout/Container';
import { Card } from '@/components/ui/Card';
import { useWishlist } from '@/features/wishlist/useWishlist';

// Episode 041: every link in the header already has a page. Pages that come later show
// which episode builds them, so no link ever leads to an empty screen.
export function PlaceholderPage({
  title,
  episode,
  children,
}: {
  title: string;
  episode: string;
  children?: ReactNode;
}) {
  return (
    <Container className="py-8">
      <Card className="flex flex-col items-start gap-3 p-6 md:p-8">
        <h1 className="text-title font-bold">{title}</h1>
        <p className="text-body text-muted">This page is built in {episode}.</p>
        {children}
        <Link to="/" className="text-body font-semibold text-brand-600">
          ← Back to the store
        </Link>
      </Card>
    </Container>
  );
}

export const CartPage = () => (
  <PlaceholderPage title="Your cart" episode="the cart episodes" />
);
export const AccountPage = () => (
  <PlaceholderPage
    title="Your account"
    episode="Episodes 052–053 (login, register, My Account)"
  />
);

export const ProductPage = () => (
  <PlaceholderPage title="Product details" episode="Episodes 046–047" />
); // Episode 043: /p/12

// Episode 044: the header heart links here. The real wishlist page (saved on the server) is Episode 051.
export function WishlistPage() {
  const { count } = useWishlist();
  return (
    <PlaceholderPage
      title="Your wishlist"
      episode="Episode 051 (wishlist table + API)"
    >
      <p className="text-body font-semibold">
        {count} {count === 1 ? 'product' : 'products'} saved in this browser
      </p>
    </PlaceholderPage>
  );
}
