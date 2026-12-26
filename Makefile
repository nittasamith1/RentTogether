.PHONY: help backend frontend migrate test test-concurrency lint build docker-up docker-down

PYTHON ?= .venv/Scripts/python.exe

help:
	@echo "RentTogether Developer Commands:"
	@echo "  make backend          Start Django development server (:8000)"
	@echo "  make frontend         Start Vite React development server (:5173)"
	@echo "  make migrate          Apply Django database migrations"
	@echo "  make test             Run backend Django tests and frontend Vitest suite"
	@echo "  make test-concurrency Run 50-thread anti-double-booking benchmark"
	@echo "  make lint             Run Ruff, ESLint, and TypeScript checks"
	@echo "  make build            Build production frontend bundle"
	@echo "  make docker-up        Start backend + frontend containers via Docker Compose"

backend:
	$(PYTHON) backend/manage.py runserver

frontend:
	npm --prefix frontend run dev

migrate:
	$(PYTHON) backend/manage.py migrate

test:
	$(PYTHON) backend/manage.py test apps
	npm --prefix frontend run test

test-concurrency:
	$(PYTHON) backend/tests/benchmark_concurrency.py

lint:
	$(PYTHON) -m ruff check backend
	npm --prefix frontend run lint
	npm --prefix frontend exec tsc -- --noEmit

build:
	npm --prefix frontend run build

docker-up:
	docker compose up --build

docker-down:
	docker compose down
