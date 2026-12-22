import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { RouterProvider } from 'react-router';
import '@fontsource-variable/inter'; // the Inter font, served by Vite (no Google request)
import '@/styles/index.css'; // Tailwind + our design tokens
import { queryClient } from '@/api/queryClient';
import { CartProvider } from '@/features/cart/CartProvider';
import { router } from '@/router';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {/* Episode 040: every component below can use React Query, all sharing ONE cache */}
    <QueryClientProvider client={queryClient}>
      {/* Episode 041: the cart count for every page, then the router decides the page */}
      <CartProvider>
        <RouterProvider router={router} />
      </CartProvider>
      {import.meta.env.DEV && (
        <ReactQueryDevtools buttonPosition="bottom-left" />
      )}
    </QueryClientProvider>
  </StrictMode>,
);
