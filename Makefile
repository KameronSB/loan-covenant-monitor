.PHONY: lcm-up lcm-down lcm-ps lcm-logs lcm-migrate

lcm-up: lcm-migrate ; docker compose up
lcm-down: ; docker compose down
lcm-ps:   ; docker compose ps
lcm-logs: ; docker compose logs --tail 100 -f

lcm-migrate:
	docker compose up -d --build --wait db
	docker compose run --rm --no-deps api uv run --locked alembic -c database/alembic.ini upgrade head
