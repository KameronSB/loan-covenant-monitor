# Loan Covenant Monitor

**Open the app:** [Frontend (connected to FastAPI)](http://127.0.0.1:5173) · [Backend API docs](http://127.0.0.1:8000/docs). Both URLs require the local services to be running (see [Docker Compose setup](#run-with-docker-compose)).

Alder Ridge Components reports the same leverage ratio in two consecutive quarters. In January it is within its loan covenant. In April it is above the limit. The borrower's finances stayed the same, but the agreement lowered the maximum.

Loan Covenant Monitor is a fintech portfolio project built around that case. The goal is to let a credit analyst select a fiscal quarter, see how much headroom the borrower has, and trace the assessment to the financial inputs and the clause that sets the limit.

**Available today.** The home route compares the January and April 2025 covenant outcomes for Alder Ridge. Open **AI chat** at `/chat` to send a message from React through Vite to FastAPI. The endpoint echoes the latest message. AI-generated answers and the quarterly analyst view are future work.

## The two-quarter example

Alder Ridge is fictional. In both quarters it has $510m of debt, $60m of eligible cash and $100m of trailing twelve-month adjusted EBITDA. Its acquisition election is inactive. The simplified demo ratio is (510 − 60) / 100 = 4.50×. Signed headroom is the applicable maximum minus the borrower ratio.

| Fiscal quarter end | Borrower ratio | Base maximum | Signed headroom | Expected assessment | Source clause |
| --- | ---: | ---: | ---: | --- | --- |
| 3 Jan 2025 | 4.50× | 4.75× | +0.25× | Within limit | §7.01(iii) |
| 4 Apr 2025 | 4.50× | 4.25× | −0.25× | Above limit | §7.01(iv) |

The limits come from §2 of Fox Factory Holding Corp.’s Third Amendment of 31 July 2024, which replaces §7.01 of the credit agreement. The demo uses this historical version of the clause. All borrower figures and supporting records are synthetic. [Read the amendment on SEC EDGAR](https://www.sec.gov/Archives/edgar/data/1424929/000142492924000128/foxf2024-09x2710xqex101.htm)

## Dataset

| File | Contents |
| --- | --- |
| [terms.json](data/terms.json) | Five hand-reviewed base limits, their fiscal dates or date ranges, and the clause locator for each. |
| [snapshots.json](data/snapshots.json) | Eight quarterly submissions for Alder Ridge, including financial inputs in USD millions, acquisition election status and an evidence ID. |
| [borrower_pack.csv](data/borrower_pack.csv) | Seven supporting records. The July 2026 submission deliberately references a missing record to exercise the review path. |

The October 2025 snapshot is a precision check. Its leverage is 4.0001× against a 4.00× maximum. Rounding before comparison would hide the excess.

## Run with Docker Compose

In the repository root, set `POSTGRES_PASSWORD` in your local `.env` file. Choose a password on first setup and keep the existing value when reusing the database volume. Set `POSTGRES_PORT` if the default host port 5432 is occupied.

Run these commands from the repository root to start PostgreSQL, apply the schema migrations, and launch FastAPI and Vite.

```powershell
docker compose up -d --wait db
docker compose run --rm --no-deps api uv run --locked alembic -c database/alembic.ini upgrade head
docker compose up
```

With Make installed, `make lcm-up` runs the same sequence. For schema work alone, `make lcm-migrate` runs the first two steps.

| Action | Command |
| --- | --- |
| Start all three services in the background after applying migrations | `docker compose up -d --wait` |
| Follow live logs for a background run (Ctrl+C ends the log view) | `docker compose logs -f frontend api` |
| Check container status, including stopped containers | `docker compose ps --all` |
| Stop the app and keep its containers for later | `docker compose stop` |
| Stop and remove the containers and project network, keeping named volumes | `docker compose down` |

After startup, open the [app](http://127.0.0.1:5173) or the [FastAPI docs](http://127.0.0.1:8000/docs). PostgreSQL stores its data in the `postgres_data` named volume.

## Add a database migration

From the repository root on the host, generate a revision file. Replace the example message with a description of your change.

```powershell
uv run --locked alembic -c database/alembic.ini revision -m "add borrower industry"
```

Edit the generated file in `database/migrations/versions/`, then apply it with the Compose upgrade command above. The [database guide](database/README.md) covers writing both migration directions, checking revision status, and testing a rollback.

## Run locally on Windows

Use PowerShell, Git, uv, and Node.js with npm. The project uses Python 3.12 and has been run with Node.js 24.19 and npm 11.

For a first-time setup, clone the repository and start the backend in one terminal.

```powershell
git clone https://github.com/KameronSB/loan-covenant-monitor.git
Set-Location .\loan-covenant-monitor
uv sync --locked
uv run --locked fastapi dev backend/main.py
```

If you already have the repository, start at its root with `uv sync --locked`. FastAPI serves its interactive API docs at [127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Open a second terminal at the repository root and start the frontend.

```powershell
Set-Location .\frontend
npm.cmd ci
npm.cmd run dev
```

Open the URL printed by Vite, select **AI chat**, and send `hello`. With both servers running, the reply should be `Python received: hello`. For the route map, styles, and build commands, see the [frontend README](frontend/README.md).

## Planned milestones

1. Quarterly assessment. Expose the existing Python leverage and headroom calculations through FastAPI and show the inputs and source clause in React. Missing evidence or an unsupported acquisition election should return Needs review. See the [backend guide](backend/README.md) for the calculation code and test command.
2. Covenant extraction. Use LangChain to extract candidate dates and limits with exact source quotes. Evaluate them against the hand-reviewed schedule, including whether each quote supports its assigned date and limit.
3. Analyst review. Use LangGraph to pause a case for analyst input, record the decision and resume the assessment.
