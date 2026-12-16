import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ProductCard } from "@/components/ProductCard";
import type { Product } from "@/types";

const product: Product = {
  id: 1,
  name: "AeroBook Pro 14",
  slug: "aerobook-pro-14",
  description: "Ultralight laptop.",
  brand: { id: 1, name: "Aurora" },
  category: { id: 1, name: "Laptops", slug: "laptops" },
  price: "1299.00",
  stock: 10,
  image: null,
};

describe("ProductCard", () => {
  it("renders name, brand and formatted price", () => {
    render(
      <MemoryRouter>
        <ProductCard product={product} />
      </MemoryRouter>
    );
    expect(screen.getByText("AeroBook Pro 14")).toBeInTheDocument();
    expect(screen.getByText("Aurora")).toBeInTheDocument();
    expect(screen.getByText("$1,299.00")).toBeInTheDocument();
    expect(screen.getByText("In stock")).toBeInTheDocument();
  });

  it("links to the product page", () => {
    render(
      <MemoryRouter>
        <ProductCard product={product} />
      </MemoryRouter>
    );
    expect(screen.getByRole("link")).toHaveAttribute("href", "/products/aerobook-pro-14");
  });
});
