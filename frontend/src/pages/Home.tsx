import { Link, useSearchParams } from "react-router-dom";
import { ProductCard } from "@/components/ProductCard";
import { Skeleton } from "@/components/ui/skeleton";
import { useProducts } from "@/hooks/useProducts";

export function Home() {
  const [searchParams] = useSearchParams();
  const q = searchParams.get("q") ?? "";
  const { data, isLoading, isError } = useProducts(q ? { q } : {});

  return (
    <div>
      <div className="mb-6 flex items-baseline justify-between">
        <h1 className="text-2xl font-bold">{q ? `Results for "${q}"` : "All products"}</h1>
        {data && <span className="text-sm text-muted-foreground">{data.count} items</span>}
      </div>
      {isError && <p role="alert">Could not load products. Is the API up?</p>}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4" data-testid="product-grid">
        {isLoading
          ? Array.from({ length: 8 }).map((_, i) => <Skeleton key={i} className="h-72" />)
          : data?.results.map((product) => <ProductCard key={product.id} product={product} />)}
      </div>
      {data && data.count === 0 && (
        <p className="mt-8 text-center text-muted-foreground">
          No products found.{" "}
          <Link to="/" className="underline">
            Browse everything
          </Link>
        </p>
      )}
    </div>
  );
}
