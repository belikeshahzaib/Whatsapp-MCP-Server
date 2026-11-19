import os
import hmac
import hashlib
import asyncio
import json

from src.database.repository import (
    get_or_create_chat,
    add_incoming_message,
    update_message_status
)
from fastapi.responses import StreamingResponse
from src.webhook.event_manager import subscribe, unsubscribe, broadcast_event
from src.webhook.parser import parse_webhook
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse
from dotenv import load_dotenv

from fastapi import Query
load_dotenv()

app = FastAPI(title="WhatsApp Webhook Server")

VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")
APP_SECRET = os.getenv("META_APP_SECRET")

@app.get("/webhook")
async def verify_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    if mode == "subscribe" and token == VERIFY_TOKEN and VERIFY_TOKEN:
        return PlainTextResponse(challenge or "")

    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_webhook(request: Request):
    """Receive and verify WhatsApp webhook events."""

    if not APP_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Webhook app secret is not configured"
        )

    body = await request.body()

    signature = request.headers.get("X-Hub-Signature-256")

    if not signature:
        raise HTTPException(status_code=401, detail="Missing signature")

    expected_signature = "sha256=" + hmac.new(
        APP_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(signature, expected_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    try:
        payload = await request.json()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    events = parse_webhook(payload)

    events = parse_webhook(payload)


    for event in events:
        print("Webhook event:", event)
    
        if event["event_type"] == "incoming_message":
            if event["message_type"] == "text" and event["text"]:
            
                chat_id = get_or_create_chat(event["from"])
    
                inserted = add_incoming_message(
                    chat_id=chat_id,
                    wa_message_id=event["message_id"],
                    sender="user",
                    content=event["text"]
                )
    
                if not inserted:
                    print("Duplicate WhatsApp message ignored!")
    
        elif event["event_type"] == "message_status":
            updated = update_message_status(
                wa_message_id=event["message_id"],
                status=event["status"]
            )
    
            if updated:
                print(f"Message status updated: {event['status']}")
            else:
                print("Status received, but message not found in database.")
    
        await broadcast_event(event)
    
    return {
        "status": "received",
        "events_processed": len(events),
        "events": events
    }


@app.get("/events")
async def stream_events():

    async def event_generator():
        queue = await subscribe()

        try:
            while True:
                try:
                    event = await asyncio.wait_for(
                        queue.get(),
                        timeout=15
                    )

                    yield f"data: {json.dumps(event)}\n\n"

                except asyncio.TimeoutError:
                    # Keep idle connections alive
                    yield ": keep-alive\n\n"

        except asyncio.CancelledError:
            raise

        finally:
            unsubscribe(queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )