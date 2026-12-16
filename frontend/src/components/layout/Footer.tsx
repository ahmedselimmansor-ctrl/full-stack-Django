export function Footer() {
  return (
    <footer className="border-t py-6">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 text-sm text-muted-foreground">
        <span>ShopFront - Django + React demo store</span>
        <a href="/admin/" className="hover:underline">
          Admin
        </a>
      </div>
    </footer>
  );
}
