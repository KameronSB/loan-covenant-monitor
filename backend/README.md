# Backend

FastAPI serves the chat endpoint and health check. The Python calculation code loads the project fixtures and computes leverage and signed headroom using `Decimal`. The current API exposes chat and health only.

## Run locally

From the **repository root**, install the locked Python dependencies and start the development server. The chat endpoint runs independently of PostgreSQL.

```powershell
uv sync --locked
uv run --locked fastapi dev backend/main.py
```

Open the [interactive API docs](http://127.0.0.1:8000/docs) to try the chat request.

| Endpoint | Example request | Example response |
| --- | --- | --- |
| `GET /healthz` | No body | `{"status":"ok"}` |
| `POST /api/chat` | `{"messages":[{"role":"user","content":"hello"}]}` | `{"reply":"Python received: hello"}` |

## Code and tests

[main.py](main.py) defines the routes. [data.py](data.py) loads the fixtures from [data/](../data), [models.py](models.py) defines their Pydantic models, and [calculations.py](calculations.py) calculates leverage and headroom.

Run the unit and mocked endpoint tests from the repository root. They require no running database or API server.

```powershell
uv run --locked python -m unittest discover -s tests -v
```

### Optional PostgreSQL integration tests

The integration tests check SQL, transaction rollback and document ownership against a separate database. Create it once in the existing PostgreSQL container.

```powershell
docker compose up -d --wait db
docker compose exec db createdb -U covenant covenant_monitor_test
```

Apply migrations to the test database whenever the schema changes.

```powershell
docker compose run --rm --no-deps -e DATABASE_URL=postgresql+psycopg://covenant@db:5432/covenant_monitor_test api uv run --locked alembic -c database/alembic.ini upgrade head
```

Run the full test suite, including the PostgreSQL tests.

```powershell
docker compose run --rm --no-deps -v "${PWD}/tests:/app/tests:ro" -e RUN_CASE_DB_TESTS=1 -e TEST_DATABASE_URL=postgresql+psycopg://covenant@db:5432/covenant_monitor_test api uv run --locked python -m unittest discover -s tests -v
```

Each integration test rolls back its changes automatically.

For full-stack startup, see the [root README](../README.md). For schema changes and migration commands, see the [database guide](../database/README.md).
