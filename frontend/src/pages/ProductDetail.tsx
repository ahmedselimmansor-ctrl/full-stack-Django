import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { useProduct } from "@/hooks/useProducts";
import { useUpdateCartItem } from "@/hooks/useCart";
import { useAuthStore } from "@/stores/auth-store";
import { formatPrice } from "@/lib/utils";

export function ProductDetail() {
  const { slug } = useParams<{ slug: string }>();
  const { data: product, isLoading } = useProduct(slug);
  const addItem = useUpdateCartItem();
  const user = useAuthStore((s) => s.user);
  const [quantity, setQuantity] = useState(1);

  if (isLoading) return <p className="text-muted-foreground">Loading...</p>;
  if (!product) return <p role="alert">Product not found.</p>;

  return (
    <div className="grid gap-8 md:grid-cols-2">
      <div className="flex h-80 items-center justify-center rounded-lg bg-muted text-8xl">
        {product.image ? (
          <img src={product.image} alt={product.name} className="h-full w-full rounded-lg object-cover" />
        ) : (
          <span aria-hidden>🛍️</span>
        )}
      </div>
      <div>
        <p className="text-sm text-muted-foreground">{product.category.name}</p>
        <h1 className="text-3xl font-bold">{product.name}</h1>
        <p className="mt-4">{product.description}</p>
        <p className="mt-6 text-2xl font-semibold">{formatPrice(product.price)}</p>
        <p className="mt-1 text-sm">
          {product.stock > 0 ? `${product.stock} in stock` : "Out of stock"}
        </p>
        <div className="mt-6 flex items-center gap-3">
          <input
            type="number"
            min={1}
            max={product.stock}
            value={quantity}
            onChange={(e) => setQuantity(Math.max(1, Number(e.target.value)))}
            className="h-10 w-20 rounded-md border border-input px-3"
            aria-label="Quantity"
          />
          <Button
            disabled={product.stock === 0 || addItem.isPending}
            onClick={() => addItem.mutate({ productId: product.id, quantity })}
            data-testid="add-to-cart"
          >
            {user ? "Add to cart" : "Login to add"}
          </Button>
        </div>
        {!user && (
          <p className="mt-2 text-sm text-muted-foreground">
            <Link to="/login" className="underline">
              Log in
            </Link>{" "}
            to add items to your cart.
          </p>
        )}
        {addItem.isSuccess && user && (
          <p className="mt-3 text-sm text-green-600" role="status">
            Added to cart.
          </p>
        )}
      </div>
    </div>
  );
}
