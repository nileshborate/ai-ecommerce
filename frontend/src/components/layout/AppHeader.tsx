import { useState } from 'react';
import { Link, NavLink } from 'react-router';
import { useCategoryTree } from '@/api/queries';
import { Container } from '@/components/layout/Container';
import { MenuIcon } from '@/components/ui/icons';
import { cn } from '@/lib/cn';
import { config } from '@/lib/config';
import { AccountMenu } from './AccountMenu';
import { CartLink } from './CartLink';
import { WishlistLink } from './WishlistLink';
import { CategoryMenu } from './CategoryMenu';
import { MobileMenu } from './MobileMenu';
import { SearchBar } from './SearchBar';

// Episode 041: the real store header, built from the header wireframe of Episode 039.
// Phone:  ☰  logo ............ cart      Laptop:  logo  [ search ............ ]  account  cart
//         [ search ............... ]               All categories ▾  Audio  Books  ...  Design system
export function AppHeader() {
  const [menuOpen, setMenuOpen] = useState(false);
  const { data: tree } = useCategoryTree();

  return (
    <header className="sticky top-0 z-30 bg-brand-600 text-white shadow-card">
      <Container className="flex flex-wrap items-center gap-x-3 gap-y-2 py-2 md:flex-nowrap md:gap-6 md:py-3">
        <button
          type="button"
          onClick={() => setMenuOpen(true)}
          aria-label="Open menu"
          className="rounded-lg p-1 hover:bg-white/10 md:hidden"
        >
          <MenuIcon />
        </button>
        <Link to="/" className="flex items-center gap-2">
          <img
            src="/favicon.svg"
            alt=""
            className="size-8 rounded-lg ring-2 ring-white/30"
          />
          <span className="text-lg font-extrabold tracking-tight md:text-xl">
            {config.appName}
          </span>
        </Link>

        {/* order-last + basis-full: on phones the search drops to its own row */}
        <SearchBar className="order-last basis-full md:order-none md:max-w-2xl md:flex-1 md:basis-auto" />

        <div className="ml-auto flex items-center gap-1">
          <div className="hidden md:block">
            <AccountMenu />
          </div>
          <WishlistLink /> {/* Episode 044 */}
          <CartLink />
        </div>
      </Container>

      {/* Second row, laptop only: mega-menu + top categories */}
      <nav aria-label="Categories" className="hidden bg-brand-700 md:block">
        <Container className="flex h-11 items-center gap-1">
          <CategoryMenu />
          {/* only the links may be cut off on a narrow laptop, never the mega-menu panel */}
          <div className="flex min-w-0 flex-1 items-center gap-1 overflow-hidden">
            {tree?.slice(0, 6).map((parent) => (
              <NavLink
                key={parent.id}
                to={`/c/${parent.slug}`}
                className={({ isActive }) =>
                  cn(
                    'rounded-lg px-3 py-1.5 text-caption whitespace-nowrap hover:bg-white/10',
                    isActive && 'bg-white/20 font-semibold',
                  )
                }
              >
                {parent.name}
              </NavLink>
            ))}
          </div>
          <NavLink
            to="/design"
            className={({ isActive }) =>
              cn(
                'rounded-lg px-3 py-1.5 text-caption whitespace-nowrap text-brand-100 hover:bg-white/10',
                isActive && 'bg-white/20 text-white',
              )
            }
          >
            Design system
          </NavLink>
        </Container>
      </nav>

      <MobileMenu open={menuOpen} onClose={() => setMenuOpen(false)} />
    </header>
  );
}
