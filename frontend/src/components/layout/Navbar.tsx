import { Link, useNavigate } from "react-router-dom";
import { LogOut, ShoppingCart } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useAuthStore } from "@/stores/auth-store";
import { useCartStore } from "@/stores/cart-store";

export function Navbar() {
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);
  const itemCount = useCartStore((s) => s.itemCount);
  const navigate = useNavigate();

  return (
    <header className="border-b" data-testid="navbar">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-4 px-4">
        <Link to="/" className="text-lg font-bold">
          ShopFront
        </Link>
        <form
          className="flex-1 max-w-md"
          onSubmit={(e) => {
            e.preventDefault();
            const q = new FormData(e.currentTarget).get("q");
            navigate(q ? `/?q=${encodeURIComponent(q as string)}` : "/");
          }}
        >
          <Input name="q" placeholder="Search products..." aria-label="Search products" />
        </form>
        <nav className="ml-auto flex items-center gap-3">
          {user ? (
            <>
              <Link to="/orders" className="text-sm font-medium hover:underline">
                Orders
              </Link>
              <Button variant="ghost" size="icon" aria-label="Logout" onClick={() => logout()}>
                <LogOut className="h-4 w-4" />
              </Button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-sm font-medium hover:underline">
                Login
              </Link>
              <Link to="/register" className="text-sm font-medium hover:underline">
                Register
              </Link>
            </>
          )}
          <Button asChild variant="outline" data-testid="cart-link">
            <Link to="/cart" className="relative">
              <ShoppingCart className="h-4 w-4" />
              Cart
              {itemCount > 0 && (
                <span
                  data-testid="cart-count"
                  className="absolute -top-2 -right-2 flex h-5 w-5 items-center justify-center rounded-full bg-primary text-xs text-primary-foreground"
                >
                  {itemCount}
                </span>
              )}
            </Link>
          </Button>
        </nav>
      </div>
    </header>
  );
}
