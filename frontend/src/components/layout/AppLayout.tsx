import { Outlet, ScrollRestoration } from 'react-router';
import { BreakpointBadge } from '@/components/dev/BreakpointBadge';
import { AppHeader } from './AppHeader';
import { BottomNav } from './BottomNav';

// Episode 041: the frame around EVERY page. Only the <Outlet /> changes when the URL changes;
// the header and the bottom nav stay, so the cart count and the menus never reload.
export function AppLayout() {
  return (
    <>
      <AppHeader />
      <main className="pb-20 md:pb-0">
        <Outlet />
      </main>
      <BottomNav />
      <ScrollRestoration />
      {import.meta.env.DEV && <BreakpointBadge />}
    </>
  );
}
