# ---- deps ----
FROM node:22-alpine AS deps
WORKDIR /app
COPY package.json ./
RUN npm install --no-audit --no-fund

# ---- build ----
FROM deps AS build
COPY . .
RUN npm run build

# ---- test (used via `docker compose run frontend-test`) ----
FROM deps AS test
RUN apk add --no-cache bash
COPY . .
CMD ["npm", "run", "test", "--", "--run"]

# ---- runtime: nginx serves the SPA and reverse-proxies the API ----
FROM nginx:alpine AS runtime
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80

# ---- e2e: Playwright browsers on glibc (run with --network host) ----
FROM mcr.microsoft.com/playwright:v1.49.1-noble AS e2e
WORKDIR /app
COPY package.json ./
RUN npm install --no-audit --no-fund
COPY . .
CMD ["npx", "playwright", "test"]
