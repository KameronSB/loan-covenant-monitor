import logging
from time import perf_counter
from typing import Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

app = FastAPI()
logger = logging.getLogger("uvicorn.error")


@app.middleware("http")
async def log_request(request: Request, call_next):
    try:
        request_id = str(UUID(request.headers.get("x-request-id", "")))
    except ValueError:
        request_id = str(uuid4())

    started = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        route = getattr(request.scope.get("route"), "path", "<unmatched>")
        if route != "/healthz" or status != 200:
            logger.log(
                logging.ERROR if status >= 500 else logging.INFO,
                "api_request method=%s path=%s status=%d elapsed_ms=%.1f messages=%s request_id=%s",
                request.method, route, status, (perf_counter() - started) * 1000,
                getattr(request.state, "message_count", "-"), request_id,
            )


@app.get("/healthz", include_in_schema=False)
async def health():
    return {"status": "ok"}


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1)


@app.post("/api/chat")
async def chat(request: ChatRequest, http_request: Request):
    http_request.state.message_count = len(request.messages)
    latest_message = request.messages[-1]
    return {"reply": f"Python received: {latest_message.content}"}
