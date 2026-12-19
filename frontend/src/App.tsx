import { BreakpointBadge } from '@/components/dev/BreakpointBadge';
import { AppHeader } from '@/components/layout/AppHeader';
import { useHashPage } from '@/hooks/useHashPage';
import { DesignSystemPage } from '@/pages/design/DesignSystemPage';
import { HomePage } from '@/pages/HomePage';

// Episode 039: two pages, switched by the URL hash. React Router comes with the real pages.
export default function App() {
  const page = useHashPage();
  return (
    <>
      <AppHeader page={page} />
      {page === 'design' ? <DesignSystemPage /> : <HomePage />}
      {import.meta.env.DEV && <BreakpointBadge />}
    </>
  );
}
