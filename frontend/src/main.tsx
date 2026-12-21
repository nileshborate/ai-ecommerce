import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import '@fontsource-variable/inter'; // the Inter font, served by Vite (no Google request)
import '@/styles/index.css'; // Tailwind + our design tokens
import App from '@/App';
import { queryClient } from '@/api/queryClient';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {/* Episode 040: every component below can use React Query, all sharing ONE cache */}
    <QueryClientProvider client={queryClient}>
      <App />
      {import.meta.env.DEV && (
        <ReactQueryDevtools buttonPosition="bottom-left" />
      )}
    </QueryClientProvider>
  </StrictMode>,
);
