from uuid import uuid4
from src.database.repository import (
    get_or_create_chat,
    add_incoming_message,
    update_message_status,
    get_messages
)

phone = "923007777777"
wa_id = f"wamid.STATUS_TEST_{uuid4().hex}"

chat_id = get_or_create_chat(phone)

# Create a test message
inserted = add_incoming_message(
    chat_id=chat_id,
    wa_message_id=wa_id,
    sender="user",
    content="Status test message"
)

assert inserted is True

# Update status to delivered
updated = update_message_status(wa_id, "delivered")
assert updated is True

# Retrieve message and verify status
result = get_messages(chat_id, limit=100)

message = next(
    msg for msg in result["messages"]
    if msg.get("wa_message_id") == wa_id
)

assert message["status"] == "delivered"

print("Message successfully marked as delivered!")

# Update status to read
update_message_status(wa_id, "read")

result = get_messages(chat_id, limit=100)

message = next(
    msg for msg in result["messages"]
    if msg.get("wa_message_id") == wa_id
)

assert message["status"] == "read"

print("Message successfully marked as read!")
print("MESSAGE STATUS DATABASE TEST PASSED!")
