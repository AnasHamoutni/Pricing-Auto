.PHONY: help up down restart logs build clean test demo seed migrate

help:
	@echo "Actuelia Afrique - Auto Pricing Suite"
	@echo ""
	@echo "Available commands:"
	@echo "  make up        - Start all services"
	@echo "  make down      - Stop all services"
	@echo "  make restart   - Restart all services"
	@echo "  make build     - Build all containers"
	@echo "  make logs      - Show logs"
	@echo "  make clean     - Clean containers and volumes"
	@echo "  make test      - Run backend tests"
	@echo "  make demo      - Run complete demo with synthetic data"
	@echo "  make seed      - Generate synthetic data"
	@echo "  make migrate   - Run database migrations"

up:
	@echo "Starting Actuelia Auto Pricing Suite..."
	@cp -n .env.example .env 2>/dev/null || true
	docker-compose up -d
	@echo ""
	@echo "✅ Services started!"
	@echo "Frontend: http://localhost:5173"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"
	@echo "Flower (Celery): http://localhost:5555"

down:
	@echo "Stopping services..."
	docker-compose down

restart: down up

build:
	@echo "Building containers..."
	docker-compose build

logs:
	docker-compose logs -f

clean:
	@echo "Cleaning up..."
	docker-compose down -v
	rm -rf postgres_data redis_data

test:
	@echo "Running backend tests..."
	docker-compose exec backend pytest tests/ -v --cov=app --cov-report=html

migrate:
	@echo "Running database migrations..."
	docker-compose exec backend alembic upgrade head

seed:
	@echo "Generating synthetic data..."
	docker-compose exec backend python scripts/generate_synthetic_data.py

demo:
	@echo "Running complete demo pipeline..."
	@echo "1. Generating synthetic data..."
	docker-compose exec backend python scripts/generate_synthetic_data.py
	@echo "2. Running demo pipeline..."
	docker-compose exec backend python scripts/run_demo.py
	@echo "✅ Demo complete! Check http://localhost:5173"

install-frontend:
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

install-backend:
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt

shell-backend:
	docker-compose exec backend bash

shell-db:
	docker-compose exec postgres psql -U actuelia -d auto_pricing
