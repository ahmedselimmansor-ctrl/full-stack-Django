import { useParams } from "react-router-dom";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useCancelOrder, useOrder, usePay } from "@/hooks/useOrders";
import { formatPrice } from "@/lib/utils";

export function OrderDetail() {
  const { number } = useParams<{ number: string }>();
  const { data: order, isLoading } = useOrder(number);
  const pay = usePay();
  const cancel = useCancelOrder();

  if (isLoading) return <Skeleton className="h-64" />;
  if (!order) return <p role="alert">Order not found.</p>;

  return (
    <Card className="mx-auto max-w-2xl" data-testid="order-detail">
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>Order {order.number}</CardTitle>
        <Badge variant={order.status === "paid" ? "success" : "secondary"} data-testid="order-status">
          {order.status}
        </Badge>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          {order.items.map((item) => (
            <div key={item.id} className="flex justify-between text-sm">
              <span>
                {item.quantity} x {item.product_name}
              </span>
              <span>{formatPrice(item.line_total)}</span>
            </div>
          ))}
        </div>
        <div className="space-y-1 border-t pt-4 text-sm">
          <div className="flex justify-between">
            <span>Subtotal</span>
            <span>{formatPrice(order.subtotal)}</span>
          </div>
          <div className="flex justify-between">
            <span>Shipping</span>
            <span>{formatPrice(order.shipping)}</span>
          </div>
          <div className="flex justify-between font-semibold">
            <span>Total</span>
            <span data-testid="order-total">{formatPrice(order.total)}</span>
          </div>
        </div>
        <p className="text-sm text-muted-foreground">Ships to: {order.shipping_address}</p>
        {order.status === "pending" && (
          <div className="flex gap-2">
            <Button disabled={pay.isPending} onClick={() => pay.mutate(order.number)}>
              {pay.isPending ? "Processing..." : "Pay now"}
            </Button>
            <Button variant="outline" disabled={cancel.isPending} onClick={() => cancel.mutate(order.number)}>
              Cancel order
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
