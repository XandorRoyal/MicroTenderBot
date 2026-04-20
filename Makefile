
.PHONY run
run:
	poetry run python -m tender_bot

.PHONY docker-run
docker-run:
	docker compose up