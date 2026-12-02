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

Run the data-loading and calculation tests from the repository root.

```powershell
uv run --locked python -m unittest discover -s tests
```

For full-stack startup, see the [root README](../README.md). For schema changes and migration commands, see the [database guide](../database/README.md).
