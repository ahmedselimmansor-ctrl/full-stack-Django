import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useCheckout, usePay } from "@/hooks/useOrders";
import { useAuthStore } from "@/stores/auth-store";

export function Checkout() {
  const user = useAuthStore((s) => s.user);
  const checkout = useCheckout();
  const pay = usePay();
  const navigate = useNavigate();
  const [address, setAddress] = useState("");
  const [orderNumber, setOrderNumber] = useState<string | null>(null);

  if (!user) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Checkout</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-muted-foreground">
            Please <Link to="/login" className="underline">log in</Link> to check out.
          </p>
        </CardContent>
      </Card>
    );
  }

  if (orderNumber) {
    return (
      <Card className="mx-auto max-w-lg text-center">
        <CardHeader>
          <CardTitle>Order {orderNumber} placed</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <p>Complete your payment to confirm the order.</p>
          <Button
            data-testid="pay-now"
            disabled={pay.isPending}
            onClick={() => pay.mutate(orderNumber)}
          >
            {pay.isPending ? "Processing..." : "Pay now"}
          </Button>
          <p className="text-sm text-muted-foreground">
            <Link to={`/orders/${orderNumber}`} className="underline">
              View order status
            </Link>
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="mx-auto max-w-lg">
      <CardHeader>
        <CardTitle>Checkout</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-1">
          <Label htmlFor="address">Shipping address</Label>
          <Textarea
            id="address"
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            placeholder="Street, city, postcode"
            data-testid="shipping-address"
          />
        </div>
        {checkout.isError && (
          <p role="alert" className="text-sm text-destructive">
            {(checkout.error as { response?: { data?: { detail?: string } } }).response?.data?.detail ??
              "Checkout failed."}
          </p>
        )}
        <Button
          className="w-full"
          data-testid="place-order"
          disabled={address.trim().length < 10 || checkout.isPending}
          onClick={() =>
            checkout.mutate(address, {
              onSuccess: (order) => setOrderNumber(order.number),
            })
          }
        >
          {checkout.isPending ? "Placing order..." : "Place order"}
        </Button>
        <Button variant="ghost" className="w-full" onClick={() => navigate("/cart")}>
          Back to cart
        </Button>
      </CardContent>
    </Card>
  );
}
