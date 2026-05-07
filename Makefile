.PHONY: dev dev-infra stop backend frontend migrate migrate-create test lint clean

# Start full dev environment
dev: dev-infra
	@echo "Starting backend and frontend..."
	@$(MAKE) -j2 backend frontend

# Start just DB + Redis
dev-infra:
	docker compose up -d --wait

# Stop all infrastructure
stop:
	docker compose down

# Run backend dev server
backend:
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run frontend dev server
frontend:
	cd frontend && npm run dev

# Run database migrations
migrate:
	cd backend && . .venv/bin/activate && alembic upgrade head

# Create a new migration
migrate-create:
	cd backend && . .venv/bin/activate && alembic revision --autogenerate -m "$(name)"

# Run tests
test:
	cd backend && . .venv/bin/activate && pytest tests/ -v

# Lint backend
lint:
	cd backend && . .venv/bin/activate && ruff check app/ && ruff format --check app/

# Set up backend venv and install deps
install-backend:
	cd backend && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

# Set up frontend deps
install-frontend:
	cd frontend && npm install

# Full install
install: install-backend install-frontend

# Remove generated files
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; \
	find . -name "*.pyc" -delete 2>/dev/null; \
	rm -rf backend/.venv frontend/node_modules frontend/.svelte-kit; \
	docker compose down -v
