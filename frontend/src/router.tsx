import { createBrowserRouter } from 'react-router';
import { AppLayout } from '@/components/layout/AppLayout';
import { CategoriesPage } from '@/pages/CategoriesPage';
import { CategoryPage } from '@/pages/CategoryPage';
import { DesignSystemPage } from '@/pages/design/DesignSystemPage';
import { HomePage } from '@/pages/HomePage';
import { SetupCheckPage } from '@/pages/dev/SetupCheckPage';
import { NotFoundPage, RouteError } from '@/pages/NotFoundPage';
import { AccountPage, CartPage, WishlistPage } from '@/pages/PlaceholderPage';
import { ProductPage } from '@/pages/ProductPage';
import { SearchPage } from '@/pages/SearchPage';

// Episode 041: every URL of the store in one list. Client-side routing: clicking a link
// changes the URL and swaps the page WITHOUT reloading, and Back/Forward just work.
export const router = createBrowserRouter([
  {
    element: <AppLayout />, // header + bottom nav around every page
    errorElement: <RouteError />,
    children: [
      { index: true, element: <HomePage /> }, // /
      { path: 'categories', element: <CategoriesPage /> }, // /categories
      { path: 'c/:slug', element: <CategoryPage /> }, // /c/electronics
      { path: 'search', element: <SearchPage /> }, // /search?q=yoga
      { path: 'p/:slugId', element: <ProductPage /> }, // Episode 046: /p/boat-airdopes-141-12
      { path: 'cart', element: <CartPage /> },
      { path: 'wishlist', element: <WishlistPage /> }, // Episode 044 (real page: EP051)
      { path: 'account', element: <AccountPage /> },
      { path: 'design', element: <DesignSystemPage /> },
      { path: 'dev', element: <SetupCheckPage /> }, // Episode 042: the old setup-check page
      { path: '*', element: <NotFoundPage /> }, // everything else
    ],
  },
]);
