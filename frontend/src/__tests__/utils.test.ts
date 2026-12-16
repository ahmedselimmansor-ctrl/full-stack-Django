import { describe, expect, it } from "vitest";
import { cn, formatPrice } from "@/lib/utils";

describe("cn", () => {
  it("merges class names", () => {
    expect(cn("a", "b")).toBe("a b");
  });
  it("dedupes conflicting tailwind classes", () => {
    expect(cn("px-2", "px-4")).toBe("px-4");
  });
});

describe("formatPrice", () => {
  it("formats a string price", () => {
    expect(formatPrice("1299.00")).toBe("$1,299.00");
  });
  it("formats a number price", () => {
    expect(formatPrice(5)).toBe("$5.00");
  });
});
