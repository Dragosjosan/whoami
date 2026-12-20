.PHONY: install install-backend install-frontend check lint format typecheck test build-frontend run-backend run-frontend build run stop deploy-prod logs-prod clean

install: install-backend install-frontend

install-backend:
	cd backend && uv sync

install-frontend:
	cd frontend && npm install

lint:
	cd backend && uv run ruff check src tests

format:
	cd backend && uv run ruff format src tests

typecheck:
	cd backend && uv run ty check src tests
	cd frontend && npm run typecheck

test:
	cd backend && uv run pytest

build-frontend:
	cd frontend && npm run build

check: lint typecheck test

run-backend:
	cd backend && uv run uvicorn main:app --app-dir src --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm run dev

build:
	docker compose build

run:
	docker compose up

stop:
	docker compose down

deploy-prod:
	@test -f .env || (echo "Missing .env file. Copy .env.example to .env and configure your API key first." && exit 1)
	docker compose up -d --build --wait

logs-prod:
	docker compose logs -f

clean:
	rm -rf backend/.pytest_cache backend/.ruff_cache frontend/dist
	find backend -type d -name "__pycache__" -exec rm -rf {} +
