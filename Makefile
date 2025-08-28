.PHONY: up db logs down backend frontend fmt lint hooks

up:
	docker compose -f infra/docker-compose.yml up -d db
	sleep 2

logs:
	docker compose -f infra/docker-compose.yml logs -f --tail=200

down:
	docker compose -f infra/docker-compose.yml down -v

backend:
	cd backend && poetry install && poetry run uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && pnpm install && pnpm dev --host

fmt:
	pre-commit run --all-files

lint:
	pre-commit run --all-files

hooks:
	pre-commit install
