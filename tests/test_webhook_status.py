
from src.webhook.parser import parse_webhook


def test_parse_message_status():

    payload = {
        "entry": [{
            "changes": [{
                "value": {
                    "statuses": [{
                        "id": "wamid.TEST123",
                        "recipient_id": "923001234567",
                        "status": "delivered",
                        "timestamp": "1795000000"
                    }]
                }
            }]
        }]
    }

    events = parse_webhook(payload)

    assert len(events) == 1
    assert events[0]["event_type"] == "message_status"
    assert events[0]["message_id"] == "wamid.TEST123"
    assert events[0]["status"] == "delivered"

    print("WhatsApp delivery status parsing passed!")


if __name__ == "__main__":
    test_parse_message_status()
