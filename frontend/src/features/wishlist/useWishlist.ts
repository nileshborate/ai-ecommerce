import { useSyncExternalStore } from 'react';

// Episode 044: the wishlist heart needs to remember which products you saved.
// For now the list lives in the browser (localStorage), so it survives a reload.
// Episode 051 moves it to the server (wishlist table + API); components keep calling
// useWishlist() and do not change.
//
// Why useSyncExternalStore (like useReducedMotion in Episode 042)?
// The list lives OUTSIDE React. Every card that shows a heart subscribes to it, so a click
// on one heart re-renders that card AND the header counter, with no prop drilling.
const KEY = 'shopsphere.wishlist';
const EMPTY: readonly number[] = [];

let cachedRaw: string | null = null;
let cachedIds: readonly number[] = EMPTY;
const listeners = new Set<() => void>();

function readRaw(): string | null {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null; // private mode or storage blocked: behave like an empty list
  }
}

// getSnapshot must return the SAME array while nothing changed, or React re-renders forever.
// So we parse only when the stored text is different from last time.
function getSnapshot(): readonly number[] {
  const raw = readRaw();
  if (raw !== cachedRaw) {
    cachedRaw = raw;
    try {
      const parsed: unknown = raw ? JSON.parse(raw) : [];
      cachedIds = Array.isArray(parsed)
        ? parsed.filter((x): x is number => Number.isInteger(x))
        : EMPTY;
    } catch {
      cachedIds = EMPTY; // someone wrote garbage in DevTools: start again
    }
  }
  return cachedIds;
}

function getServerSnapshot(): readonly number[] {
  return EMPTY;
}

function subscribe(onChange: () => void) {
  listeners.add(onChange);
  // The 'storage' event fires when ANOTHER tab changes localStorage: both tabs stay in sync.
  window.addEventListener('storage', onChange);
  return () => {
    listeners.delete(onChange);
    window.removeEventListener('storage', onChange);
  };
}

function write(ids: readonly number[]) {
  try {
    localStorage.setItem(KEY, JSON.stringify(ids));
  } catch {
    // storage full or blocked: ignore, the heart simply does not stay after reload
  }
  listeners.forEach((notify) => notify()); // this tab: tell every subscribed component
}

export function toggleWishlist(id: number) {
  const ids = getSnapshot();
  write(ids.includes(id) ? ids.filter((x) => x !== id) : [...ids, id]);
}

export function useWishlist() {
  const ids = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  return {
    ids,
    count: ids.length,
    has: (id: number) => ids.includes(id),
    toggle: toggleWishlist,
  };
}
