
import hmac
import hashlib

from fastapi.testclient import TestClient
from src.webhook.server import app, APP_SECRET
from src.database.repository import get_or_create_chat, get_messages

client = TestClient(app)


def generate_signature(body):
    return "sha256=" + hmac.new(
        APP_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()


def test_valid_webhook_signature():
    body = b'{"object":"whatsapp_business_account","entry":[]}'

    response = client.post(
        "/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": generate_signature(body)
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "received"

    print("Valid webhook signature accepted!")


def test_invalid_webhook_signature():
    body = b'{"object":"whatsapp_business_account","entry":[]}'

    response = client.post(
        "/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": "sha256=invalid_signature"
        }
    )

    assert response.status_code == 401

    print("Invalid webhook signature rejected!")


def test_webhook_idempotency():
    wa_id = "wamid.WEBHOOK_IDEMPOTENCY_001"
    phone = "923008888888"

    body = f'''{{
        "object": "whatsapp_business_account",
        "entry": [{{
            "changes": [{{
                "value": {{
                    "messages": [{{
                        "id": "{wa_id}",
                        "from": "{phone}",
                        "timestamp": "1795000000",
                        "type": "text",
                        "text": {{"body": "Idempotency test"}}
                    }}]
                }}
            }}]
        }}]
    }}'''.encode()

    headers = {
        "Content-Type": "application/json",
        "X-Hub-Signature-256": generate_signature(body)
    }

    # Deliver the exact same webhook twice
    first = client.post("/webhook", content=body, headers=headers)
    second = client.post("/webhook", content=body, headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200

    # Verify only one database record exists
    chat_id = get_or_create_chat(phone)
    result = get_messages(chat_id, limit=100)

    matching = [
        message for message in result["messages"]
        if message["content"] == "Idempotency test"
    ]

    assert len(matching) == 1

    print("First webhook processed!")
    print("Duplicate webhook ignored!")
    print("WEBHOOK IDEMPOTENCY TEST PASSED!")


if __name__ == "__main__":
    test_valid_webhook_signature()
    test_invalid_webhook_signature()
    test_webhook_idempotency()
