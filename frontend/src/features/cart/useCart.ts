import { useContext } from 'react';
import { CartContext, type CartState } from './cartContext';

// Read the cart from any component: const { count, add } = useCart()
export function useCart(): CartState {
  const cart = useContext(CartContext);
  if (!cart) throw new Error('useCart must be used inside <CartProvider>');
  return cart;
}
