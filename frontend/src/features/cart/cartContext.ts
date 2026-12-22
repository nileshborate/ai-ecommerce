import { createContext } from 'react';

// Episode 041: the cart COUNT lives in one place, so the header, the bottom nav and every
// page read the same number. The real cart (saved on the server) replaces the inside later;
// the components that use useCart() will not change.
export interface CartState {
  count: number;
  add: (quantity?: number) => void;
}

export const CartContext = createContext<CartState | null>(null);
