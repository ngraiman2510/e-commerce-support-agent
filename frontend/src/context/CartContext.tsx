import { createContext, useCallback, useContext, useEffect, useMemo, useState, type PropsWithChildren } from "react";
import { api } from "../services/api";
import { getSessionId } from "../services/session";
import type { CartItem } from "../types";

interface CartContextValue {
  items: CartItem[];
  count: number;
  total: number;
  loading: boolean;
  error: string;
  addItem: (productId: string, quantity?: number) => Promise<void>;
  removeItem: (productId: string) => Promise<void>;
  setQuantity: (productId: string, quantity: number) => Promise<void>;
  refreshCart: () => Promise<void>;
}

const CartContext = createContext<CartContextValue | undefined>(undefined);
const sessionId = getSessionId();

export function CartProvider({ children }: PropsWithChildren) {
  const [items, setItems] = useState<CartItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const refreshCart = useCallback(async () => {
    try {
      const cart = await api.getCart(sessionId);
      setItems(cart.items || []);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load cart");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void refreshCart(); }, [refreshCart]);

  const addItem = useCallback(async (productId: string, quantity = 1) => {
    const cart = await api.addToCart(sessionId, productId, quantity);
    setItems(cart.items || []);
    setError("");
  }, []);

  const removeItem = useCallback(async (productId: string) => {
    const cart = await api.removeFromCart(sessionId, productId);
    setItems(cart.items || []);
    setError("");
  }, []);

  const setQuantity = useCallback(async (productId: string, quantity: number) => {
    if (quantity < 1) return removeItem(productId);
    const cart = await api.updateCartQuantity(sessionId, productId, quantity);
    setItems(cart.items || []);
    setError("");
  }, [removeItem]);

  const count = items.reduce((sum, item) => sum + item.quantity, 0);
  const total = items.reduce((sum, item) => sum + item.line_total, 0);
  const value = useMemo(() => ({
    items, count, total, loading, error, addItem, removeItem, setQuantity, refreshCart
  }), [items, count, total, loading, error, addItem, removeItem, setQuantity, refreshCart]);

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}

export function useCart(): CartContextValue {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error("useCart must be used within a CartProvider");
  }
  return context;
}
