import { useEffect, useState } from 'react';

// A tiny page switch until React Router arrives with the real pages:
// "#/design" shows the design system, anything else the setup page.
export function useHashPage(): string {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const onChange = () => setHash(window.location.hash);
    window.addEventListener('hashchange', onChange);
    return () => window.removeEventListener('hashchange', onChange);
  }, []);
  return hash === '#/design' ? 'design' : 'home';
}
