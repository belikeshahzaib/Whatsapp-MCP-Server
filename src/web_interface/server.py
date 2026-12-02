from pathlib import Path

import httpx
from fastapi.responses import StreamingResponse
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.database.repository import (
    list_chats,
    get_messages,
)
from src.whatsapp.client import WhatsAppClient


app = FastAPI(title="WhatsApp Web Interface")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

FAKE_API_URL = "http://127.0.0.1:8001"


app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


class SendMessageRequest(BaseModel):
    recipient: str
    message: str


class IncomingMessageRequest(BaseModel):
    sender: str
    message: str


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/chats")
def chats():
    return list_chats()


@app.get("/api/chats/{chat_id}/messages")
def chat_messages(chat_id: int):
    return get_messages(chat_id)


@app.post("/api/messages")
def send_message(data: SendMessageRequest):
    try:
        client = WhatsAppClient()

        return client.send_text_message(
            recipient=data.recipient,
            message=data.message
        )

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/api/simulate/incoming")
async def simulate_incoming(data: IncomingMessageRequest):
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{FAKE_API_URL}/simulate/incoming",
                json={
                    "from": data.sender,
                    "text": data.message
                }
            )

            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=error.response.status_code,
            detail=error.response.text
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to Fake Meta API"
        )

@app.get("/api/events")
async def live_events():
    async def event_stream():
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "GET",
                f"{FAKE_API_URL.replace(':8001', ':8000')}/events"
            ) as response:
                response.raise_for_status()

                async for line in response.aiter_lines():
                    if line:
                        yield line + "\n"
                    else:
                        yield "\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )