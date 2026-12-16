import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { Paginated, Product } from "@/types";

export function useProducts(params: { q?: string; category?: string; page?: number } = {}) {
  return useQuery({
    queryKey: ["products", params],
    queryFn: async () => {
      const { data } = await api.get<Paginated<Product>>("/catalog/products/", { params });
      return data;
    },
  });
}

export function useProduct(slug: string | undefined) {
  return useQuery({
    queryKey: ["product", slug],
    queryFn: async () => {
      const { data } = await api.get<Product>(`/catalog/products/${slug}/`);
      return data;
    },
    enabled: Boolean(slug),
  });
}
