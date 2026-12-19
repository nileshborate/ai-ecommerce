import { Container } from '@/components/layout/Container';
import { config } from '@/lib/config';

// Episode 038: just the brand bar. Search, categories and the cart come in Episode 041.
export function AppHeader() {
  return (
    <header className="bg-brand-600 text-white shadow-card">
      <Container className="flex h-14 items-center gap-3 md:h-16">
        <img
          src="/favicon.svg"
          alt=""
          className="size-8 rounded-lg ring-2 ring-white/30"
        />
        <span className="text-lg font-extrabold tracking-tight md:text-xl">
          {config.appName}
        </span>
        <span className="ml-auto hidden text-sm text-brand-100 sm:block">
          Storefront setup • Episode 38
        </span>
      </Container>
    </header>
  );
}
