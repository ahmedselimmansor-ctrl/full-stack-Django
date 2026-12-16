import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useCart, useUpdateCartItem } from "@/hooks/useCart";
import { useAuthStore } from "@/stores/auth-store";
import { formatPrice } from "@/lib/utils";

export function Cart() {
  const user = useAuthStore((s) => s.user);
  const { data: cart, isLoading } = useCart();
  const updateItem = useUpdateCartItem();

  if (!user) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Your cart</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground">
            Please <Link to="/login" className="underline">log in</Link> to view your cart.
          </p>
        </CardContent>
      </Card>
    );
  }
  if (isLoading) return <Skeleton className="h-64" />;

  return (
    <Card data-testid="cart">
      <CardHeader>
        <CardTitle>Your cart</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {!cart || cart.items.length === 0 ? (
          <p className="text-muted-foreground" data-testid="cart-empty">
            Your cart is empty. <Link to="/" className="underline">Keep shopping.</Link>
          </p>
        ) : (
          cart.items.map((item) => (
            <div key={item.id} className="flex items-center justify-between border-b pb-4">
              <div>
                <Link to={`/products/${item.product.slug}`} className="font-medium hover:underline">
                  {item.product.name}
                </Link>
                <p className="text-sm text-muted-foreground">{formatPrice(item.product.price)} each</p>
              </div>
              <div className="flex items-center gap-3">
                <Button
                  variant="outline"
                  size="sm"
                  aria-label={`Decrease ${item.product.name}`}
                  onClick={() => updateItem.mutate({ productId: item.product.id, quantity: item.quantity - 1 })}
                >
                  -
                </Button>
                <span data-testid="item-quantity">{item.quantity}</span>
                <Button
                  variant="outline"
                  size="sm"
                  aria-label={`Increase ${item.product.name}`}
                  onClick={() => updateItem.mutate({ productId: item.product.id, quantity: item.quantity + 1 })}
                >
                  +
                </Button>
                <span className="w-20 text-right font-medium">{formatPrice(item.line_total)}</span>
              </div>
            </div>
          ))
        )}
      </CardContent>
      {cart && cart.items.length > 0 && (
        <CardFooter className="justify-between">
          <span className="text-lg font-semibold">Subtotal: {formatPrice(cart.subtotal)}</span>
          <Button asChild data-testid="checkout-btn">
            <Link to="/checkout">Checkout</Link>
          </Button>
        </CardFooter>
      )}
    </Card>
  );
}
