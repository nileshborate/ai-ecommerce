import { BreakpointBadge } from '@/components/dev/BreakpointBadge';
import { AppHeader } from '@/components/layout/AppHeader';
import { HomePage } from '@/pages/HomePage';

// Episode 038: one page for now. React Router comes with the real pages.
export default function App() {
  return (
    <>
      <AppHeader />
      <HomePage />
      {import.meta.env.DEV && <BreakpointBadge />}
    </>
  );
}
