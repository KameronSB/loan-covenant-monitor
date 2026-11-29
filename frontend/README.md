# Loan Covenant Monitor frontend

Home (`/`) shows the Alder Ridge two-quarter covenant case study. AI chat (`/chat`) lets you send a message to the FastAPI echo endpoint and displays the conversation as a transcript. Ask (/ask) contains expandable notes on the calculation and its source.

## Local development

Start FastAPI from the repository root in one terminal and Vite from `frontend/` in another. The [project setup guide](../README.md#run-locally-on-windows) includes installation commands for both.

Run these commands from `frontend/`.

| Command | Purpose |
| --- | --- |
| `npm.cmd ci` | Install the dependencies pinned in the lockfile. |
| `npm.cmd run dev` | Start the Vite development server with live updates. |
| `npm.cmd run lint` | Check the frontend source with Oxlint. |
| `npm.cmd run build` | Type-check the project and build production assets in `dist/`. |
| `npm.cmd run preview` | Serve the built assets locally after a build. |

## How a chat message travels

1. The chat form sends the conversation history to `POST /api/chat`. Each message has a `role` (`user` or `assistant`) and a `content` string.
2. During development, Vite forwards requests under `/api` to FastAPI at `http://127.0.0.1:8000`.
3. FastAPI returns a JSON reply such as `{"reply":"Python received: hello"}`. React displays both sides of the exchange. On a failed request, the draft stays in the text box for retry.

Conversation history lives in the chat component. Reloading the page or navigating to Home clears it.

## Where to make changes

| File | What it controls |
| --- | --- |
| [src/main.tsx](src/main.tsx) | Shared navigation and React Router routes. Register a new screen here. |
| [src/ChatPage.tsx](src/ChatPage.tsx) | Chat form, request handling, conversation state, and transcript markup. |
| [src/index.css](src/index.css) | Tailwind import and shared base styles. |
| [src/App.tsx](src/App.tsx) and [src/App.css](src/App.css) | Home screen and its styles. |
| [vite.config.ts](vite.config.ts) | React and Tailwind plugins and the development API proxy. |
| [backend/main.py](../backend/main.py) | FastAPI endpoint, request schema, and echo reply. |
