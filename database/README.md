# Database

Docker Compose runs PostgreSQL 17 with the pgvector image. Alembic manages the schema for `covenant_monitor`. The initial revision creates `borrowers` with an integer primary key and a unique, required name.

Run the following commands from the **repository root**. Set `POSTGRES_PASSWORD` in the root `.env` file before running Compose. Inside Compose, Alembic connects to `db:5432` as `covenant` using the password passed to the API container. The optional `POSTGRES_PORT` setting controls the port published on the host.

## Create a migration file

Use uv on the host to generate a file in your checkout. The API container mounts the database directory read-only. Creating a revision with this command works with PostgreSQL stopped.

```powershell
uv run --locked alembic -c database/alembic.ini revision -m "add borrower industry"
```

1. Open the new `<revision>_add_borrower_industry.py` file under [migrations/versions](migrations/versions). Alembic fills in `revision` and links `down_revision` to its parent.
2. Write the forward schema change in `upgrade()` and its reversal in `downgrade()`. This project defines migrations by hand because [env.py](migrations/env.py) has no model metadata configured for autogeneration.
3. Test the revision on a local development database and commit the generated file with the code that uses the schema.

## Apply and inspect migrations

Start the database and upgrade it to the latest revision. With Make installed, `make lcm-migrate` runs both commands.

```powershell
docker compose up -d --wait db
docker compose run --rm --no-deps api uv run --locked alembic -c database/alembic.ini upgrade head
```

Check the applied revision inside Compose. Compare it with the latest revision in the checkout and inspect the revision chain on the host.

```powershell
docker compose run --rm --no-deps api uv run --locked alembic -c database/alembic.ini current
uv run --locked alembic -c database/alembic.ini heads
uv run --locked alembic -c database/alembic.ini history --verbose
```

## Test a rollback

On a disposable development database at the new revision, roll back one step, then reapply it. Review `downgrade()` first since it can delete data. For example, downgrading the initial revision drops the entire `borrowers` table.

```powershell
docker compose run --rm --no-deps api uv run --locked alembic -c database/alembic.ini downgrade -1
docker compose run --rm --no-deps api uv run --locked alembic -c database/alembic.ini upgrade head
```
