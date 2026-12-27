.PHONY: up down build logs migrate seed test shell lint

up:
	docker compose up --build

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f web

migrate:
	docker compose run --rm web python manage.py migrate

seed:
	docker compose run --rm web python manage.py seed_dev_tenancy

seed-models:
	docker compose run --rm web python manage.py seed_dev_models

test:
	docker compose --profile test run --rm test

shell:
	docker compose run --rm web python manage.py shell

lint:
	docker compose run --rm web ruff check .
