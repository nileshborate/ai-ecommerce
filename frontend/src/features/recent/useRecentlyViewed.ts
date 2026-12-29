import { useSyncExternalStore } from 'react';

// Episode 047: "Recently viewed" for shoppers who are NOT logged in: the list lives in this
// browser (localStorage), the same pattern as the wishlist (044) and the cart (046).
//   • only product IDS are stored: price and stock change, so the page asks the server
//     for fresh data (GET /products/by-ids)
//   • newest first, at most 12, the same product only once (viewed again = moves to the front)
// A logged-in history on the server can come later; the components keep calling this hook.
const KEY = 'shopsphere.recent';
const MAX = 12;
const EMPTY: readonly number[] = [];

let cachedRaw: string | null = null;
let cachedIds: readonly number[] = EMPTY;
const listeners = new Set<() => void>();

function readRaw(): string | null {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null;
  }
}

// Same array while the stored text is the same (useSyncExternalStore needs that).
function getSnapshot(): readonly number[] {
  const raw = readRaw();
  if (raw !== cachedRaw) {
    cachedRaw = raw;
    cachedIds = parse(raw);
  }
  return cachedIds;
}

// Keep only positive whole numbers; anything else (typed in DevTools) is ignored.
function parse(raw: string | null): readonly number[] {
  try {
    const value: unknown = raw ? JSON.parse(raw) : [];
    if (!Array.isArray(value)) return EMPTY;
    return value
      .filter((id): id is number => Number.isInteger(id) && id > 0)
      .slice(0, MAX);
  } catch {
    return EMPTY;
  }
}

function subscribe(onChange: () => void) {
  listeners.add(onChange);
  window.addEventListener('storage', onChange); // another tab viewed a product
  return () => {
    listeners.delete(onChange);
    window.removeEventListener('storage', onChange);
  };
}

function write(ids: readonly number[]) {
  try {
    localStorage.setItem(KEY, JSON.stringify(ids));
  } catch {
    // storage full or blocked: no history, the page still works
  }
  listeners.forEach((notify) => notify());
}

// [7, 12, 31] + view 12 → [12, 7, 31]: to the front, never twice, at most 12.
export function addRecentlyViewed(productId: number) {
  const ids = getSnapshot();
  if (ids[0] === productId) return; // already first: no write, no re-render
  write([productId, ...ids.filter((id) => id !== productId)].slice(0, MAX));
}

export function clearRecentlyViewed() {
  write([]);
}

export function useRecentlyViewed(): readonly number[] {
  return useSyncExternalStore(subscribe, getSnapshot, () => EMPTY);
}
