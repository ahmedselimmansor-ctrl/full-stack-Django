import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { api } from "@/lib/api";
import type { Order } from "@/types";

export function useOrders() {
  return useQuery({
    queryKey: ["orders"],
    queryFn: async () => {
      const { data } = await api.get<Order[]>("/orders/");
      return data;
    },
    retry: false,
  });
}

export function useOrder(number: string | undefined) {
  return useQuery({
    queryKey: ["order", number],
    queryFn: async () => {
      const { data } = await api.get<Order>(`/orders/${number}/`);
      return data;
    },
    enabled: Boolean(number),
  });
}

export function useCheckout() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (shippingAddress: string) => {
      const { data } = await api.post<Order>("/orders/", {
        shipping_address: shippingAddress,
      });
      return data;
    },
    onSuccess: () => {
      qc.setQueryData(["cart"], { items: [], subtotal: "0.00", item_count: 0, id: 0 });
      qc.invalidateQueries({ queryKey: ["orders"] });
    },
  });
}

export function usePay() {
  const qc = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: async (orderNumber: string) => {
      // With Stripe keys configured the backend returns a client_secret for
      // the Stripe Elements form; without them the order is marked paid.
      const { data } = await api.post("/payments/intent/", { order_number: orderNumber });
      return data as { client_secret: string; order_number: string; status?: string };
    },
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ["orders"] });
      qc.invalidateQueries({ queryKey: ["order", data.order_number] });
      navigate(`/orders/${data.order_number}`);
    },
  });
}

export function useCancelOrder() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (orderNumber: string) => {
      const { data } = await api.post<Order>(`/orders/${orderNumber}/cancel/`);
      return data;
    },
    onSuccess: (order) => {
      qc.invalidateQueries({ queryKey: ["orders"] });
      qc.invalidateQueries({ queryKey: ["order", order.number] });
    },
  });
}
