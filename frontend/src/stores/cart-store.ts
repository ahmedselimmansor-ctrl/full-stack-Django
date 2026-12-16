import { create } from "zustand";

interface CartUIState {
  /** Number of items shown in the navbar badge; synced from the server cart. */
  itemCount: number;
  checkoutOrderId: string | null;
  setItemCount: (n: number) => void;
  setCheckoutOrderId: (id: string | null) => void;
}

export const useCartStore = create<CartUIState>()((set) => ({
  itemCount: 0,
  checkoutOrderId: null,
  setItemCount: (itemCount) => set({ itemCount }),
  setCheckoutOrderId: (checkoutOrderId) => set({ checkoutOrderId }),
}));
