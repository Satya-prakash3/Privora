# -------------------------------------------------------------
# ConsentManagement — Makefile for local/dev/Docker workflows
# -------------------------------------------------------------
# Usage:
#   make up          – build & start the complete environment
#   make down        – stop & remove containers/networks/volumes
#   make restart     – restart all services
#   make logs        – follow container logs
#   make ps          – list running containers
#
# Development / Django commands (run inside the `backend` service):
#   make shell       – drop into a bash shell inside the container
#   make check       – run django.check
#   make migrate     – run pending migrations
#   make makemigrations  – create new migrations
#   make createsuperuser – create an admin user
#   make collectstatic – collect static files (production)
#
# Testing / Linting / Formatting:
#   make test        – run pytest
#   make lint        – run ruff check
#   make format      – run ruff format
#
# CI / Production helpers:
#   make up          – alias for “docker compose up --build -d”
#   make down        – alias for “docker compose down”
#
#   make help        – display this help message
#
# -------------------------------------------------------------

# Default target: show help if no target is given
.PHONY: help

COMPOSE = docker compose
# -----------------------------------------------------------------
# Help target: print this file's targets and descriptions
# -----------------------------------------------------------------
help:
	@grep -E '^[a-zA-Z_-]+:.*?## ' "$(MAKEFILE_LIST)" | sort | awk 'BEGIN {FS = ":.*?## "} {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# -----------------------------------------------------------------
# Core services
# -----------------------------------------------------------------
up:            ## Build and start the full environment
	$(COMPOSE) up --build -d

down:          ## Stop and remove containers, networks and orphan volumes
	$(COMPOSE) down --remove-orphans

restart:       ## Restart all services
	$(COMPOSE) restart

force-restart: ## Force-recreate and start
	$(COMPOSE) up -d --force-recreate

logs:          ## Follow container logs
	$(COMPOSE) logs -f

ps:            ## List running containers
	$(COMPOSE) ps

shell:         ## Drop into a bash shell inside the `backend` container
	$(COMPOSE) exec backend bash

# -----------------------------------------------------------------
# Django management commands (via `python -m django` — no manage.py needed)
# -----------------------------------------------------------------
check:                  ## Run Django system checks
	$(COMPOSE) exec backend python -m django check

migrate:                ## Run pending database migrations
	$(COMPOSE) exec backend python -m django migrate

makemigrations:         ## Create new migration files from model changes
	$(COMPOSE) exec backend python -m django makemigrations

createsuperuser:        ## Create an admin user (interactive)
	$(COMPOSE) exec backend python -m django createsuperuser

collectstatic:          ## Collect static files for production
	$(COMPOSE) exec backend python -m django collectstatic --noinput

# -----------------------------------------------------------------
# Testing & linting (adjust pytest args as needed)
# -----------------------------------------------------------------
test:                   ## Run pytest
	$(COMPOSE) exec backend pytest

lint:                   ## Run ruff check
	$(COMPOSE) exec backend ruff check .

format:                 ## Run ruff format
	$(COMPOSE) exec backend ruff format .

# -----------------------------------------------------------------
# Miscellaneous / development convenience targets
# -----------------------------------------------------------------
dev: up                 ## Alias for “up” – start the stack

clean: down             ## Stop containers and remove orphan volumes
	@echo "✅  All containers and orphan volumes removed."

# -----------------------------------------------------------------
# End of Makefile
# -----------------------------------------------------------------