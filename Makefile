.PHONY: install check lint format typecheck test run-backend build run stop clean

install:
	cd backend && uv sync

lint:
	cd backend && uv run ruff check src tests

format:
	cd backend && uv run ruff format src tests

typecheck:
	cd backend && uv run ty check src tests

test:
	cd backend && uv run pytest

check: lint typecheck test

run-backend:
	cd backend && uv run uvicorn main:app --app-dir src --reload --host 0.0.0.0 --port 8000

build:
	docker compose build

run:
	docker compose up

stop:
	docker compose down

clean:
	rm -rf backend/.pytest_cache backend/.ruff_cache
	find backend -type d -name "__pycache__" -exec rm -rf {} +
