
def parse_webhook(payload: dict) -> list:
    """Extract incoming WhatsApp messages and status updates."""

    events = []

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            # Incoming messages
            for message in value.get("messages", []):
                event = {
                    "event_type": "incoming_message",
                    "message_id": message.get("id"),
                    "from": message.get("from"),
                    "timestamp": message.get("timestamp"),
                    "message_type": message.get("type"),
                    "text": None
                }

                if message.get("type") == "text":
                    event["text"] = message.get(
                        "text", {}
                    ).get("body")

                events.append(event)

            # Delivery status updates
            for status in value.get("statuses", []):
                events.append({
                    "event_type": "message_status",
                    "message_id": status.get("id"),
                    "recipient_id": status.get("recipient_id"),
                    "status": status.get("status"),
                    "timestamp": status.get("timestamp")
                })

    return events
