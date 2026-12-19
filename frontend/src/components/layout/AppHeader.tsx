import { Container } from '@/components/layout/Container';
import { cn } from '@/lib/cn';
import { config } from '@/lib/config';

const LINKS = [
  { href: '#/', page: 'home', label: 'Setup' },
  { href: '#/design', page: 'design', label: 'Design system' },
];

// Episode 039: brand bar + two links. Search, categories and the cart come in Episode 041.
export function AppHeader({ page }: { page: string }) {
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
        <nav className="ml-auto flex gap-1">
          {LINKS.map((link) => (
            <a
              key={link.page}
              href={link.href}
              aria-current={page === link.page ? 'page' : undefined}
              className={cn(
                'rounded-lg px-3 py-1.5 text-caption font-semibold',
                page === link.page
                  ? 'bg-white/20 text-white'
                  : 'text-brand-100 hover:bg-white/10',
              )}
            >
              {link.label}
            </a>
          ))}
        </nav>
      </Container>
    </header>
  );
}
