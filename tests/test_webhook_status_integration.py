
import hmac
import hashlib

from fastapi.testclient import TestClient

from src.webhook.server import app, APP_SECRET
from src.database.repository import (
    get_or_create_chat,
    add_incoming_message,
    get_messages
)

client = TestClient(app)


def generate_signature(body):
    return "sha256=" + hmac.new(
        APP_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()


def test_status_webhook_integration():

    phone = "923007777777"
    wa_id = "wamid.STATUS_WEBHOOK_TEST_001"

    # Create a message that already exists in our database
    chat_id = get_or_create_chat(phone)

    add_incoming_message(
        chat_id=chat_id,
        wa_message_id=wa_id,
        sender="user",
        content="Integration status test"
    )

    # Simulate Meta sending a read receipt
    body = f'''{{
        "object": "whatsapp_business_account",
        "entry": [{{
            "changes": [{{
                "value": {{
                    "statuses": [{{
                        "id": "{wa_id}",
                        "recipient_id": "{phone}",
                        "status": "read",
                        "timestamp": "1795000000"
                    }}]
                }}
            }}]
        }}]
    }}'''.encode()

    response = client.post(
        "/webhook",
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": generate_signature(body)
        }
    )

    assert response.status_code == 200

    result = response.json()
    assert result["events_processed"] == 1
    assert result["events"][0]["status"] == "read"

    # Verify database
    messages = get_messages(chat_id, limit=100)

    message = next(
        msg for msg in messages["messages"]
        if msg.get("wa_message_id") == wa_id
    )

    assert message["status"] == "read"

    print("Webhook received read receipt!")
    print("Database updated correctly!")
    print("STATUS WEBHOOK INTEGRATION TEST PASSED!")


if __name__ == "__main__":
    test_status_webhook_integration()
