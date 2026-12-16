import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect } from "react";
import { api } from "@/lib/api";
import { useCartStore } from "@/stores/cart-store";
import type { Cart } from "@/types";

export function useCart() {
  const setItemCount = useCartStore((s) => s.setItemCount);
  const query = useQuery({
    queryKey: ["cart"],
    queryFn: async () => {
      const { data } = await api.get<Cart>("/cart/");
      return data;
    },
    retry: false,
  });
  useEffect(() => {
    if (query.data) setItemCount(query.data.item_count);
  }, [query.data, setItemCount]);
  return query;
}

export function useUpdateCartItem() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: { productId: number; quantity: number }) => {
      const { data } = await api.post<Cart>("/cart/items/", {
        product_id: vars.productId,
        quantity: vars.quantity,
      });
      return data;
    },
    onSuccess: (cart) => {
      qc.setQueryData(["cart"], cart);
      useCartStore.getState().setItemCount(cart.item_count);
    },
  });
}
