export interface Product {
  id: string;
  name: string;
  category: string;
  provider: string;
  description: string;
  longDescription: string;
  price: number;
  unit: string;
  context: string;
  latency: string;
  tags: string[];
  color: string;
  icon: string;
  featured?: boolean;
}

export interface CartItem {
  product_id: string;
  quantity: number;
  product: Product;
  line_total: number;
}

export interface Cart {
  session_id: string;
  items: CartItem[];
  count: number;
  total: number;
}
