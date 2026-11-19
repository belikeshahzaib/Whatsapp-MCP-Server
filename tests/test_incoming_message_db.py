from src.database.repository import (
    get_or_create_chat,
    get_messages
)

phone = "923001234567"

chat_id = get_or_create_chat(phone)

result = get_messages(chat_id)

print("Messages in chat:", result["messages"])

assert any(
    message["content"] == "Hello Ali!"
    for message in result["messages"]
)

print("Incoming message successfully stored in database!")