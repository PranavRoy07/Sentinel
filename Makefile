.PHONY: up down dev-api dev-web train eval analytics test lint

up:
	docker compose up --build

down:
	docker compose down -v

train:
	python ml/train.py

eval:
	python evals/run_evals.py

analytics:
	python analytics/run_analytics.py

test:
	python -m unittest discover -s services/api/tests -v

dev-api:
	cd services/api && uvicorn app.main:app --reload --port 8000

dev-web:
	cd apps/web && npm run dev
