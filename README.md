# ShopFront - Full-stack E-commerce

Django DRF + React storefront with JWT auth, Elasticsearch search, Stripe payments,
Celery/Redis async jobs, and a Grafana/Prometheus/Loki observability stack. All secrets
live in `.env` (see `.env.example`).

## Stack

| Layer      | Tech |
|------------|------|
| Frontend   | React 18, React Router, Zustand, TanStack Query, Axios, shadcn-style UI (Tailwind), Vite |
| Backend    | Django 5, DRF, JWT (SimpleJWT), django-health-check, CORS, django-prometheus |
| Database   | PostgreSQL 16 + Django ORM |
| Search     | Elasticsearch 8 (with automatic ORM fallback) |
| Async      | Celery + Redis (emails, scheduled reindexing, stale-order cleanup via Celery Beat) |
| Payments   | Stripe PaymentIntents + webhook |
| Web        | Nginx (SPA + reverse proxy) |
| Observe    | Prometheus, Grafana, Loki, Promtail |
| Testing    | pytest (backend), vitest (frontend), Playwright (e2e) |

## Quick start

```bash
cp .env.example .env      # edit secrets (Stripe keys optional)
make build                # docker compose build
make up                   # start everything
# entrypoint auto-runs: migrate, collectstatic, superuser creation, search reindex
make seed                 # demo catalog data
```

Then:

- Storefront: http://localhost:8080
- Django admin: http://localhost:8080/admin/ (admin@example.com / admin123 from .env)
- Health check: http://localhost:8080/health/
- Metrics: http://localhost:8080/metrics/
- Grafana: http://localhost:3001 (admin / admin, "Ecommerce Overview" dashboard provisioned)
- Prometheus: http://localhost:9090

## Payments

With `STRIPE_SECRET_KEY` empty, checkout runs in smoke-test mode: the order is
confirmed (status `paid`) without a gateway call, so the whole flow works offline.
Set real Stripe test keys plus `STRIPE_WEBHOOK_SECRET` to enable real PaymentIntents;
expose `POST /api/payments/webhook/stripe/` to Stripe for order confirmation.

## API overview

```
POST /api/auth/register/          register, returns JWT pair
POST /api/auth/token/             login (email + password)
POST /api/auth/token/refresh/     refresh access token
GET  /api/auth/me/                current user
GET  /api/catalog/products/?q=&category=&in_stock=true   search (ES -> ORM fallback)
GET  /api/catalog/products/<slug>/
GET  /api/cart/                   user cart (auth)
POST /api/cart/items/             add/update item {product_id, quantity} (0 removes)
POST /api/orders/                 checkout {shipping_address}
GET  /api/orders/                 order history
GET  /api/orders/<number>/        order detail
POST /api/orders/<number>/cancel/
POST /api/payments/intent/        Stripe PaymentIntent (or mark-paid in smoke mode)
POST /api/payments/webhook/stripe/
GET  /health/                     db/cache/storage checks
GET  /metrics/                    Prometheus metrics
```

## Tests

```bash
make test-backend    # pytest in the backend-test service
make test-frontend   # vitest in the frontend-test service
# e2e (needs the stack running):
docker compose run --rm --network host -e E2E_BASE_URL=http://localhost:8080 \
  --entrypoint npx frontend-test playwright test
```

## Celery jobs

- Worker: transactional emails (order confirmation / status changes)
- Beat schedule: `sync-search-index` every 5 min, `expire-stale-orders` every 15 min
