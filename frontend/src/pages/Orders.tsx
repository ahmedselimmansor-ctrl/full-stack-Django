import { Link } from "react-router-dom";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useOrders } from "@/hooks/useOrders";
import { useAuthStore } from "@/stores/auth-store";
import { formatPrice } from "@/lib/utils";

const statusVariant: Record<string, "default" | "success" | "secondary" | "destructive"> = {
  pending: "secondary",
  paid: "success",
  processing: "default",
  shipped: "default",
  delivered: "success",
  cancelled: "destructive",
  expired: "destructive",
};

export function Orders() {
  const user = useAuthStore((s) => s.user);
  const { data: orders, isLoading } = useOrders();

  if (!user) return <p className="text-muted-foreground">Please log in to see your orders.</p>;
  if (isLoading) return <Skeleton className="h-64" />;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Your orders</h1>
      {!orders || orders.length === 0 ? (
        <p className="text-muted-foreground">No orders yet.</p>
      ) : (
        orders.map((order) => (
          <Link
            key={order.number}
            to={`/orders/${order.number}`}
            data-testid="order-row"
            className="flex items-center justify-between rounded-lg border p-4 hover:bg-accent"
          >
            <div>
              <p className="font-medium">{order.number}</p>
              <p className="text-sm text-muted-foreground">
                {new Date(order.created_at).toLocaleString()}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <Badge variant={statusVariant[order.status] ?? "secondary"}>{order.status}</Badge>
              <span className="font-semibold">{formatPrice(order.total)}</span>
            </div>
          </Link>
        ))
      )}
    </div>
  );
}
