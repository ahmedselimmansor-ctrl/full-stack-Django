import { beforeEach, describe, expect, it } from "vitest";
import { useAuthStore } from "@/stores/auth-store";
import { useCartStore } from "@/stores/cart-store";

describe("auth store", () => {
  beforeEach(() => useAuthStore.getState().logout());

  it("starts logged out", () => {
    expect(useAuthStore.getState().user).toBeNull();
  });

  it("stores a session", () => {
    const user = { id: 1, email: "a@b.c", username: "a" };
    useAuthStore.getState().setSession(user, "access-token", "refresh-token");
    expect(useAuthStore.getState().accessToken).toBe("access-token");
    expect(useAuthStore.getState().user?.email).toBe("a@b.c");
  });

  it("logout clears everything", () => {
    useAuthStore.getState().setSession(
      { id: 1, email: "a@b.c", username: "a" },
      "access",
      "refresh"
    );
    useAuthStore.getState().logout();
    expect(useAuthStore.getState().accessToken).toBeNull();
    expect(useAuthStore.getState().user).toBeNull();
  });
});

describe("cart store", () => {
  it("tracks item count", () => {
    useCartStore.getState().setItemCount(3);
    expect(useCartStore.getState().itemCount).toBe(3);
    useCartStore.getState().setItemCount(0);
    expect(useCartStore.getState().itemCount).toBe(0);
  });
});
