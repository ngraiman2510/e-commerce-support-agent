import type { Cart, Product } from "../types";

const BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  if (!response.ok) {
    let message = `API request failed (${response.status})`;
    try {
      const body: unknown = await response.json();
      if (
        typeof body === "object" &&
        body !== null &&
        "detail" in body &&
        typeof body.detail === "string"
      ) {
        message = body.detail;
      }
    } catch {}
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export const api = {
  getProducts: () => request<Product[]>("/products"),
  getProduct: (id: string) =>
    request<Product>(`/products/${encodeURIComponent(id)}`),
  getCart: (sessionId: string) =>
    request<Cart>(`/cart/${encodeURIComponent(sessionId)}`),
  addToCart: (sessionId: string, productId: string, quantity = 1) =>
    request<Cart>(`/cart/${encodeURIComponent(sessionId)}/items`, {
      method: "POST",
      body: JSON.stringify({ product_id: productId, quantity }),
    }),
  updateCartQuantity: (
    sessionId: string,
    productId: string,
    quantity: number,
  ) =>
    request<Cart>(
      `/cart/${encodeURIComponent(sessionId)}/items/${encodeURIComponent(productId)}`,
      {
        method: "PATCH",
        body: JSON.stringify({ quantity }),
      },
    ),
  removeFromCart: (sessionId: string, productId: string) =>
    request<Cart>(
      `/cart/${encodeURIComponent(sessionId)}/items/${encodeURIComponent(productId)}`,
      { method: "DELETE" },
    ),
};
