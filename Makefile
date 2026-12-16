.PHONY: up down build migrate seed logs test test-backend test-frontend

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

migrate:
	docker compose exec api python manage.py migrate

seed:
	docker compose exec api python manage.py seed_demo

superuser:
	docker compose exec api python manage.py csu

logs:
	docker compose logs -f api worker

test-backend:
	docker compose run --rm backend-test

test-frontend:
	docker compose run --rm frontend-test
