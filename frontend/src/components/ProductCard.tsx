import { Link } from "react-router-dom";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { formatPrice } from "@/lib/utils";
import type { Product } from "@/types";

export function ProductCard({ product }: { product: Product }) {
  return (
    <Link to={`/products/${product.slug}`} data-testid="product-card" data-slug={product.slug}>
      <Card className="h-full transition-shadow hover:shadow-md">
        <CardHeader>
          <div className="mb-2 flex h-32 items-center justify-center rounded-md bg-muted text-4xl">
            {product.image ? (
              <img src={product.image} alt={product.name} className="h-full w-full rounded-md object-cover" />
            ) : (
              <span aria-hidden>🛍️</span>
            )}
          </div>
          <CardTitle className="text-base">{product.name}</CardTitle>
          {product.brand && <Badge variant="secondary">{product.brand.name}</Badge>}
        </CardHeader>
        <CardContent className="line-clamp-2 text-sm text-muted-foreground">
          {product.description}
        </CardContent>
        <CardFooter className="justify-between">
          <span className="font-semibold">{formatPrice(product.price)}</span>
          {product.stock > 0 ? (
            <span className="text-xs text-green-600">In stock</span>
          ) : (
            <span className="text-xs text-muted-foreground">Out of stock</span>
          )}
        </CardFooter>
      </Card>
    </Link>
  );
}
