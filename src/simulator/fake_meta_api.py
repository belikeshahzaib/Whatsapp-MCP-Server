
import os
import uuid
import time
import json
import hmac
import hashlib

import httpx

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Request


load_dotenv()

app = FastAPI(title="Fake Meta WhatsApp API")

sent_messages = []

APP_SECRET = os.getenv("META_APP_SECRET")

WEBHOOK_URL = os.getenv(
    "SIMULATOR_WEBHOOK_URL",
    "http://127.0.0.1:8000/webhook"
)


@app.get("/health")
def health_check():
    return {
        "status": "running",
        "service": "Fake Meta WhatsApp API"
    }


async def deliver_webhook(payload: dict):

    if not APP_SECRET:
        raise HTTPException(
            status_code=500,
            detail="META_APP_SECRET is not configured"
        )

    # Serialize once so the signature matches the exact body sent.
    body = json.dumps(payload).encode("utf-8")

    signature = "sha256=" + hmac.new(
        APP_SECRET.encode("utf-8"),
        body,
        hashlib.sha256
    ).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-Hub-Signature-256": signature
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                WEBHOOK_URL,
                content=body,
                headers=headers
            )

            response.raise_for_status()

            return response.json()

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=error.response.status_code,
            detail=f"Webhook rejected event: {error.response.text}"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to webhook server"
        )


@app.post("/{api_version}/{phone_number_id}/messages")
async def send_message(
    api_version: str,
    phone_number_id: str,
    request: Request,
    authorization: str | None = Header(default=None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing access token"
        )

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    if payload.get("messaging_product") != "whatsapp":
        raise HTTPException(
            status_code=400,
            detail="Invalid messaging_product"
        )

    recipient = payload.get("to")
    message_type = payload.get("type")
    text_data = payload.get("text", {})

    if not recipient or message_type != "text":
        raise HTTPException(
            status_code=400,
            detail="Invalid message request"
        )

    message_body = text_data.get("body")

    if not isinstance(message_body, str) or not message_body.strip():
        raise HTTPException(
            status_code=400,
            detail="Message body is missing"
        )

    message_id = f"wamid.FAKE_{uuid.uuid4().hex}"

    sent_messages.append({
        "message_id": message_id,
        "recipient": recipient,
        "message": message_body,
        "api_version": api_version,
        "phone_number_id": phone_number_id,
        "payload": payload
    })

    print("\nFake Meta API received a message!")
    print(f"Recipient: {recipient}")
    print(f"Message: {message_body}")
    print(f"WhatsApp ID: {message_id}")

    return {
        "messaging_product": "whatsapp",
        "contacts": [
            {
                "input": recipient,
                "wa_id": recipient
            }
        ],
        "messages": [
            {
                "id": message_id
            }
        ]
    }


@app.post("/simulate/incoming")
async def simulate_incoming(request: Request):

    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    sender = data.get("from")
    message_text = data.get("text")

    if not sender or not message_text:
        raise HTTPException(
            status_code=400,
            detail="Both 'from' and 'text' are required"
        )

    message_id = f"wamid.INCOMING_{uuid.uuid4().hex}"

    payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "messages": [{
                        "id": message_id,
                        "from": sender,
                        "timestamp": str(int(time.time())),
                        "type": "text",
                        "text": {
                            "body": message_text
                        }
                    }]
                }
            }]
        }]
    }

    result = await deliver_webhook(payload)

    print("\nSimulated incoming WhatsApp message!")
    print(f"Sender: {sender}")
    print(f"Message: {message_text}")
    print(f"WhatsApp ID: {message_id}")

    return {
        "status": "incoming message delivered",
        "message_id": message_id,
        "webhook_response": result
    }


@app.post("/simulate/status")
async def simulate_status(request: Request):

    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    message_id = data.get("message_id")
    status = data.get("status")

    allowed_statuses = {
        "sent",
        "delivered",
        "read",
        "failed"
    }

    if not message_id or status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Valid message_id and status are required"
        )

    message = next(
        (
            item for item in sent_messages
            if item["message_id"] == message_id
        ),
        None
    )

    if not message:
        raise HTTPException(
            status_code=404,
            detail="Simulated outgoing message not found"
        )

    payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "changes": [{
                "value": {
                    "statuses": [{
                        "id": message_id,
                        "recipient_id": message["recipient"],
                        "status": status,
                        "timestamp": str(int(time.time()))
                    }]
                }
            }]
        }]
    }

    result = await deliver_webhook(payload)

    print("\nSimulated message status update!")
    print(f"WhatsApp ID: {message_id}")
    print(f"Status: {status}")

    return {
        "status": "status event delivered",
        "message_id": message_id,
        "new_status": status,
        "webhook_response": result
    }


@app.get("/sent-messages")
def get_sent_messages():
    return {
        "count": len(sent_messages),
        "messages": sent_messages
    }
