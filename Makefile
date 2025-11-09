DOCKER_COMPOSE_SERVER=./docker-compose.yml
DOCKER_COMPOSE_LOCAL=./docker-compose.local.yml

.PHONY: remove-volumes
remove-volumes:
	@echo "Removing all Docker volumes..."
	docker compose -f $(DOCKER_COMPOSE_LOCAL) down --volumes

up-local:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) up -d --build

down-local:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) down

build-local:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) build

format:
	ruff format --config=./pyproject.toml
	ruff check --fix --config=./pyproject.toml

migrations:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) exec annotations_api alembic revision --autogenerate -m "$(m)"

migrate:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) exec annotations_api alembic upgrade head

logs:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) logs -f

shell:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) exec annotations_api /bin/bash

psql:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) exec annotations_postgres psql -U $$POSTGRES_USER -d $$POSTGRES_DB

test:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) exec annotations_api pytest

status:
	docker compose -f $(DOCKER_COMPOSE_LOCAL) ps


up:
	docker compose -f $(DOCKER_COMPOSE_SERVER) up -d --build
