import { useSyncExternalStore } from 'react';

// Episode 041 kept only a NUMBER in React state: a reload set the cart back to 0.
// Episode 046: Add to Cart needs to know WHICH products and how many, and it must survive a
// reload. So the cart now works like the wishlist (Episode 044): it lives in localStorage,
// every component subscribes with useSyncExternalStore, and two tabs stay in sync.
// The cart episodes (056–057) move it to the server; components keep calling useCart().
const KEY = 'shopsphere.cart';
const MAX_PER_PRODUCT = 10; // a store limit; the cart page (Episode 057) shows it

export type CartLines = Readonly<Record<string, number>>; // { "12": 2 } = product 12, quantity 2
const EMPTY: CartLines = {};

let cachedRaw: string | null = null;
let cachedLines: CartLines = EMPTY;
const listeners = new Set<() => void>();

function readRaw(): string | null {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null; // storage blocked: an empty cart
  }
}

// Same object while the stored text is the same, or React would re-render forever.
function getSnapshot(): CartLines {
  const raw = readRaw();
  if (raw !== cachedRaw) {
    cachedRaw = raw;
    cachedLines = parse(raw);
  }
  return cachedLines;
}

// Only keep entries that make sense: product id → whole number 1..10. Anything else is dropped.
function parse(raw: string | null): CartLines {
  try {
    const value: unknown = raw ? JSON.parse(raw) : {};
    if (!value || typeof value !== 'object' || Array.isArray(value))
      return EMPTY;
    const lines: Record<string, number> = {};
    for (const [id, qty] of Object.entries(value)) {
      if (/^\d+$/.test(id) && Number.isInteger(qty) && (qty as number) > 0)
        lines[id] = Math.min(qty as number, MAX_PER_PRODUCT);
    }
    return lines;
  } catch {
    return EMPTY;
  }
}

function subscribe(onChange: () => void) {
  listeners.add(onChange);
  window.addEventListener('storage', onChange); // another tab changed the cart
  return () => {
    listeners.delete(onChange);
    window.removeEventListener('storage', onChange);
  };
}

function write(lines: CartLines) {
  try {
    localStorage.setItem(KEY, JSON.stringify(lines));
  } catch {
    // storage full or blocked: the cart works until the page reloads
  }
  listeners.forEach((notify) => notify());
}

export function addToCart(productId: number, quantity = 1) {
  const lines = getSnapshot();
  const now = lines[productId] ?? 0;
  write({ ...lines, [productId]: Math.min(now + quantity, MAX_PER_PRODUCT) });
}

export interface CartState {
  lines: CartLines;
  count: number; // total pieces: 2 mice + 1 keyboard = 3 (the header badge)
  quantityOf: (productId: number) => number;
  add: (productId: number, quantity?: number) => void;
}

// Read the cart from any component: const { count, add } = useCart()
export function useCart(): CartState {
  const lines = useSyncExternalStore(subscribe, getSnapshot, () => EMPTY);
  return {
    lines,
    count: Object.values(lines).reduce((sum, qty) => sum + qty, 0),
    quantityOf: (productId) => lines[productId] ?? 0,
    add: addToCart,
  };
}
