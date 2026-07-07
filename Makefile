.PHONY: install run-web run-bot test docker-up docker-down

install:
	python -m venv venv
	. venv/bin/activate && pip install -r requirements.txt

run-web:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-bot:
	python -m app.bot.runner

test:
	pytest -q

docker-up:
	docker compose up --build

docker-down:
	docker compose down
