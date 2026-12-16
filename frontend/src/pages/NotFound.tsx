import { Link } from "react-router-dom";

export function NotFound() {
  return (
    <div className="py-20 text-center">
      <h1 className="text-4xl font-bold">404</h1>
      <p className="mt-2 text-muted-foreground">
        Page not found. <Link to="/" className="underline">Go home</Link>
      </p>
    </div>
  );
}
