
from src.webhook.parser import parse_webhook


def test_parse_incoming_message():

    payload = {
        "entry": [{
            "changes": [{
                "value": {
                    "messages": [{
                        "id": "wamid.TEST123",
                        "from": "923001234567",
                        "timestamp": "1795000000",
                        "type": "text",
                        "text": {
                            "body": "Hello Ali!"
                        }
                    }]
                }
            }]
        }]
    }

    events = parse_webhook(payload)

    assert len(events) == 1
    assert events[0]["event_type"] == "incoming_message"
    assert events[0]["from"] == "923001234567"
    assert events[0]["text"] == "Hello Ali!"

    print("Incoming message parsing passed!")


if __name__ == "__main__":
    test_parse_incoming_message()
