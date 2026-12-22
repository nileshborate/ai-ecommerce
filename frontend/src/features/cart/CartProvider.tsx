import { useMemo, useState, type ReactNode } from 'react';
import { CartContext } from './cartContext';

// Holds the count in React state and gives it to every component below it.
export function CartProvider({ children }: { children: ReactNode }) {
  const [count, setCount] = useState(0);
  // useMemo: the same object until count changes, so readers re-render only when needed
  const value = useMemo(
    () => ({ count, add: (quantity = 1) => setCount((c) => c + quantity) }),
    [count],
  );
  return <CartContext value={value}>{children}</CartContext>;
}
