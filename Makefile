# Makefile for local development with Docker Compose

.DEFAULT_GOAL := help

help:
	@echo "Usage: make [target]"
	@echo "  up        - start docker-compose (dev)"
	@echo "  down      - stop docker-compose"
	@echo "  build     - build images (dev)"
	@echo "  clean     - remove dangling images/containers"
	@echo "  prod      - run production compose (no reload)"
	@echo "  logs      - follow logs (dev)"

up:
	docker compose up --build

down:
	docker compose down

build:
	docker compose build

prod:
	docker compose -f docker-compose.prod.yml up --build

logs:
	docker compose logs -f

clean:
	docker system prune -f
