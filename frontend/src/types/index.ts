export interface Category {
  id: number;
  name: string;
  slug: string;
}

export interface Brand {
  id: number;
  name: string;
}

export interface Product {
  id: number;
  name: string;
  slug: string;
  description: string;
  brand: Brand | null;
  category: Category;
  price: string;
  stock: number;
  image: string | null;
}

export interface CartItem {
  id: number;
  product: {
    id: number;
    name: string;
    slug: string;
    price: string;
    image: string | null;
  };
  quantity: number;
  line_total: string;
}

export interface Cart {
  id: number;
  items: CartItem[];
  subtotal: string;
  item_count: number;
}

export interface OrderItem {
  id: number;
  product: number | null;
  product_name: string;
  unit_price: string;
  quantity: number;
  line_total: string;
}

export interface Order {
  id: number;
  number: string;
  status: string;
  shipping_address: string;
  subtotal: string;
  shipping: string;
  total: string;
  items: OrderItem[];
  created_at: string;
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface User {
  id: number;
  email: string;
  username: string;
}
