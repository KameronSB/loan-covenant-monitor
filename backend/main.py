from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI()


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1)


@app.post("/api/chat")
async def chat(request: ChatRequest):
    latest_message = request.messages[-1]
    return {"reply": f"Python received: {latest_message.content}"}
