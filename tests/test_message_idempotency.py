from uuid import uuid4
from src.database.repository import (
    get_or_create_chat,
    add_incoming_message
)

phone = "923009999999"
chat_id = get_or_create_chat(phone)

wa_id = f"wamid.IDEMPOTENCY_TEST_{uuid4().hex}"

# First delivery should be inserted
first = add_incoming_message(
    chat_id=chat_id,
    wa_message_id=wa_id,
    sender="user",
    content="Testing idempotency"
)

# Second delivery with the same WhatsApp ID should be ignored
second = add_incoming_message(
    chat_id=chat_id,
    wa_message_id=wa_id,
    sender="user",
    content="Testing idempotency"
)

assert first is True
assert second is False

print("First message inserted!")
print("Duplicate message ignored!")
print("IDEMPOTENCY TEST PASSED!")
