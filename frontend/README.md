# Loan Covenant Monitor frontend

The frontend follows Alder Ridge Components through two covenant tests. The borrower holds leverage at 4.50× while its agreement steps down from 4.75× to 4.25×.

| Route | Screen |
| --- | --- |
| `/` | **Case study** plots borrower leverage against the agreement maximum. The quarterly table gives signed headroom, assessment, and source clause. |
| `/ask` | **Ask** contains expandable reading notes on the headroom calculation, the change in limits, and the source agreement. |
| `/chat` | **AI chat** connects to the Python echo endpoint. Each successful submission adds the message and reply to a session-local transcript. |

## Run locally

To run Vite, FastAPI, and PostgreSQL together, follow the [Docker Compose setup](../README.md#run-with-docker-compose). Compose configures Vite to forward requests under `/api` to `http://api:8000`. For API examples and backend tests, see the [backend guide](../backend/README.md).

From the repository root, start FastAPI for chat in one terminal.

```powershell
uv sync --locked
uv run --locked fastapi dev backend/main.py
```

Start Vite in a second terminal and open the local URL it prints.

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

The case study and reading notes work with Vite alone. For chat, Vite proxies `/api` to `http://127.0.0.1:8000`. The form sends the conversation to `POST /api/chat` as `{ "messages": [{ "role": "user", "content": "hello" }] }`. A successful reply appears as a Python message. A failed request leaves the draft available for retry. Leaving the chat route or reloading clears the transcript.

## Components and styling

The frontend uses React, TypeScript, Tailwind CSS v4, and shadcn/ui with the Base Nova preset. The editable [UI components](src/components/ui) supply the comparison table, notes accordion, chat textarea, and send button. Import components through `@/`, which resolves to `src/`.

To add a registry component, run the local shadcn CLI from `frontend/`. For example:

```powershell
npx.cmd shadcn add dialog
```

[components.json](components.json) defines the preset, stylesheet, and generated file locations. Review the generated source and dependency changes when adding components.

| File | What to edit |
| --- | --- |
| [main.tsx](src/main.tsx) | Routes, masthead navigation, and footer links. |
| [App.tsx](src/App.tsx) and [App.css](src/App.css) | Borrower narrative, leverage chart, quarterly comparison, source citation, and responsive case layout. |
| [AskPage.tsx](src/AskPage.tsx) | Reading notes and the initially expanded question. |
| [ChatPage.tsx](src/ChatPage.tsx) | Message submission, pending and error states, and transcript. |
| [index.css](src/index.css) | Shared typography, paper and ink colors, shadcn theme variables, and styles for notes and chat. |
| [vite.config.ts](vite.config.ts) | React and Tailwind plugins, import alias, and development API proxy. |

## Check a change

Run `npm.cmd run lint` for Oxlint and `npm.cmd run build` for the TypeScript check and production build. Run `npm.cmd run preview` to inspect the built assets in `dist/`. For a production deployment, configure the host to serve the app entry point for client routes and forward `/api` to FastAPI.
